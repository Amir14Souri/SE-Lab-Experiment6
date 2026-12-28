"""Exercise two releases on one runner, retaining the database across the switch."""
import json
import os
import subprocess
import sys
import threading
import time
from urllib.error import HTTPError
from urllib.request import ProxyHandler, Request, build_opener

from probe import monitor

BASE = f"http://127.0.0.1:{os.getenv('NGINX_PORT', '8080')}/api"
COMPOSE = ["docker", "compose", "-f", "docker-compose.prod.yml"]


def compose(settings, *args):
    return subprocess.check_output(COMPOSE + list(args), env=settings, text=True).strip()


def api(path, user=None, body=None, method=None):
    headers = {"Content-Type": "application/json"}
    if user:
        headers["X-Demo-User-Id"] = str(user)
    data = json.dumps(body).encode() if body else None
    request = Request(BASE + path, data=data, headers=headers, method=method)
    with build_opener(ProxyHandler({})).open(request, timeout=5) as response:
        if response.status != 200:
            raise RuntimeError(f"{path}: HTTP {response.status}")
        return json.load(response)


def wait_for_replicas(settings, count):
    deadline = time.monotonic() + 180
    while time.monotonic() < deadline:
        ids = compose(settings, "ps", "-aq", "backend").splitlines()
        states = subprocess.check_output(
            ["docker", "inspect", "--format", "{{.Name}} {{.State.Status}} {{.State.Health.Status}}", *ids],
            text=True,
        ).splitlines()
        print("Readiness:", *states, flush=True)
        if any(" exited " in state or state.endswith(" unhealthy") for state in states):
            raise RuntimeError("Backend health check failed")
        if len(states) == count and all(state.endswith(" healthy") for state in states):
            return
        time.sleep(5)
    raise RuntimeError(f"Expected {count} healthy replicas within 180 seconds")


def start(settings, initial=False):
    print("Starting", settings["BACKEND_TAG"], "database host", settings["DB_HOST"], flush=True)
    if initial:
        compose(settings, "up", "-d", "--wait", "--wait-timeout", "60", "db")
        # Only one instance may seed an empty database.
        compose(settings, "up", "-d", "--no-deps", "--scale", "backend=1", "backend")
        wait_for_replicas(settings, 1)
    else:
        compose(settings, "stop", "backend")
    compose(settings, "up", "-d", "--no-deps", "--scale", "backend=3", "backend")
    wait_for_replicas(settings, 3)
    compose(settings, "up", "-d", "--no-deps", "--force-recreate", "nginx")


def verify(settings, saved=None):
    expected = settings["BACKEND_TAG"]
    for _ in range(10):
        try:
            identity = api("/whoami")
            break
        except OSError:
            time.sleep(1)
    else:
        raise RuntimeError("Nginx did not respond")
    print("HTTP 200 /api/whoami", identity, flush=True)
    if identity["version"] != expected:
        raise RuntimeError(f"Expected version {expected}")
    if saved is None:
        users = api("/users")
        instructor = next(user["id"] for user in users if user["role"] == "INSTRUCTOR")
        student = next(user["id"] for user in users if user["role"] == "STUDENT")
        submission = api("/me/submissions", student)[0]
        try:
            api(f"/submissions/{submission['id']}", student, method="DELETE")
        except HTTPError as error:
            if error.code not in (404, 405, 500):
                raise
            print(f"Release rejected deletion with HTTP {error.code}")
        else:
            raise RuntimeError("Unexpected deletion endpoint in release")
        title = f"Deployment check {expected[:12]}"
        course = api("/courses", instructor, {"code": "CI" + expected[:12], "title": title})
        saved = instructor, course["id"], title
    instructor, course_id, title = saved
    course = api(f"/courses/{course_id}", instructor)
    if course["title"] != title:
        raise RuntimeError("Saved course changed")
    print(f"Verified course {course_id}: {title}. Healthy release: {expected}", flush=True)
    return saved


def release(tag, host="db"):
    return dict(os.environ, BACKEND_TAG=tag, NGINX_TAG=tag, DB_HOST=host)


def main():
    healthy = release(sys.argv[1])
    candidate = release(sys.argv[2], os.getenv("CANDIDATE_DB_HOST", "db"))
    try:
        start(healthy, initial=True)
        saved = verify(healthy)
    except Exception:
        print("Initial deployment failed. No healthy version to restore.", flush=True)
        raise
    if candidate["BACKEND_TAG"] == healthy["BACKEND_TAG"]:
        return
    print("Saved healthy tags and settings for rollback", healthy["BACKEND_TAG"])
    stop, ready = threading.Event(), threading.Event()
    sampler = threading.Thread(target=monitor, args=(BASE + "/whoami", stop, ready))
    sampler.start()
    try:
        if not ready.wait(10):
            raise RuntimeError("Probe did not start")
        started = time.monotonic()
        try:
            start(candidate)
            verify(candidate, saved)
            print(f"Deployment duration: {time.monotonic() - started:.2f}s")
        except Exception as error:
            print(f"Deployment failed: {error}. Restoring {healthy['BACKEND_TAG']}", flush=True)
            try:
                start(healthy)
                verify(healthy, saved)
            except Exception:
                print("Rollback failed", flush=True)
                raise
            print("Rollback succeeded. The candidate deployment remains failed.", flush=True)
            raise
        finally:
            time.sleep(1)
    finally:
        stop.set()
        sampler.join()


if __name__ == "__main__":
    main()
