"""Sample Nginx at a fixed rate across a deployment."""
import csv
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.request import ProxyHandler, build_opener

RATE = 5
TIMEOUT = 1


def sample(url):
    start = time.monotonic()
    stamp = datetime.now(timezone.utc).isoformat()
    try:
        with build_opener(ProxyHandler({})).open(url, timeout=TIMEOUT) as response:
            response.read()
            result = str(response.status)
    except HTTPError as error:
        result = str(error.code)
    except (TimeoutError, URLError, OSError) as error:
        result = "timeout" if isinstance(getattr(error, "reason", error), TimeoutError) else "connection"
    return start, stamp, result, round((time.monotonic() - start) * 1000, 2)


def monitor(url, stop, ready):
    rows = []
    with ThreadPoolExecutor(max_workers=RATE * 2) as pool:
        start = time.monotonic()
        while not stop.is_set():
            rows.append(pool.submit(sample, url))
            if len(rows) == 1:
                rows[0].result()
                ready.set()
            stop.wait(max(0, start + len(rows) / RATE - time.monotonic()))
    results = sorted(row.result() for row in rows)
    with open("requests.csv", "w", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["timestamp_utc", "result", "duration_ms"])
        writer.writerows(row[1:] for row in results)
    failures = [row for row in results if row[2] != "200"]
    print(f"Rate {RATE}/s, timeout {TIMEOUT}s, requests {len(results)}, "
          f"failures {len(failures)} ({100 * len(failures) / len(results):.2f}%)")
    if failures:
        recovery = next((row for row in results if row[0] > failures[-1][0] and row[2] == "200"), None)
        if recovery:
            print(f"Estimated downtime {recovery[0] - failures[0][0]:.3f}s "
                  f"from {failures[0][1]} to {recovery[1]}")
        else:
            print("No successful response after the last failure")
    else:
        print(f"No failures observed at {1 / RATE:.1f}s sampling intervals")
