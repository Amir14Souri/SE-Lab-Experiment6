FROM eclipse-temurin:17-jdk-alpine AS build
WORKDIR /workspace/backend

COPY backend/.mvn/ .mvn/
COPY backend/mvnw backend/pom.xml ./
RUN --mount=type=cache,target=/root/.m2 \
    sh mvnw -B -ntp dependency:go-offline

COPY backend/src/main/ src/main/
COPY frontend/ /workspace/frontend/
RUN --mount=type=cache,target=/root/.m2 \
    sh mvnw -B -ntp -Dmaven.test.skip=true package

FROM eclipse-temurin:17-jre-alpine
WORKDIR /app
RUN addgroup -S -g 10001 selab && adduser -S -D -H -u 10001 -G selab selab
COPY --from=build /workspace/backend/target/selab-*.jar app.jar
USER 10001:10001

ARG APP_VERSION=local
LABEL org.opencontainers.image.revision=${APP_VERSION}
ENV APP_VERSION=${APP_VERSION}
ENV JAVA_TOOL_OPTIONS="-XX:MaxRAMPercentage=50.0" \
    MANAGEMENT_ENDPOINT_HEALTH_PROBES_ENABLED=true \
    MANAGEMENT_ENDPOINT_HEALTH_GROUP_READINESS_INCLUDE=readinessState,db
EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=3s --start-period=60s --retries=5 \
    CMD wget -q -O /dev/null "http://127.0.0.1:${SERVER_PORT:-8080}/actuator/health/readiness" || exit 1
ENTRYPOINT ["java", "-jar", "app.jar"]
