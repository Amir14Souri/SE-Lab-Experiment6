FROM nginxinc/nginx-unprivileged:1.28-alpine
ARG APP_VERSION=local
LABEL org.opencontainers.image.revision=${APP_VERSION}

COPY nginx/default.conf /etc/nginx/conf.d/default.conf
COPY frontend/ /srv/frontend/
