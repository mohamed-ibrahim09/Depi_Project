# =============================================================================
# Dockerfile — user-service
# =============================================================================
# Responsible Role : Docker Engineer
# Description      : Builds a Docker image for the User Service microservice.
#                    Based on official Tomcat + JDK 11 image.
#                    The Maven-built WAR file is deployed to Tomcat's webapps.
#
# BUILD STEPS:
#   # Build the WAR first:
#   cd user-service && mvn clean package -DskipTests
#
#   # Build the Docker image:
#   docker build -t your-dockerhub-user/user-service:latest .
#
#   # Run locally to test:
#   docker run -p 8081:8080 your-dockerhub-user/user-service:latest
#   curl http://localhost:8081/user-service/actuator/health
#
# VERIFICATION:
#   docker ps
#   docker logs <container-id>
# =============================================================================

# ── Base image: Official Tomcat with JDK 11 ──────────────────────────────────
# Using tomcat:9.0-jdk11-openjdk-slim for a smaller footprint.
# 'latest' is avoided to ensure reproducible builds.
FROM tomcat:9.0-jdk11-openjdk-slim

# ── Image metadata ────────────────────────────────────────────────────────────
LABEL maintainer="devops-team@example.com"
LABEL service="user-service"
LABEL version="1.0"
LABEL description="User microservice — handles user registration, authentication, and profiles"

# ── Remove the default ROOT application (security best practice) ──────────────
# Prevents Tomcat's sample application from being accessible
RUN rm -rf /usr/local/tomcat/webapps/*

# ── Copy the Maven-built WAR into Tomcat's webapps directory ─────────────────
# The WAR name becomes the context path: /user-service/
# Adjust 'target/user-service.war' to match your actual Maven artifact name.
COPY target/user-service.war /usr/local/tomcat/webapps/user-service.war

# ── Configure Tomcat for production ──────────────────────────────────────────
# Set JVM memory options via CATALINA_OPTS
ENV CATALINA_OPTS="-Xms256m -Xmx512m -XX:+UseG1GC"

# ── Expose the Tomcat port ───────────────────────────────────────────────────
# Kubernetes will map this to whatever port the Service defines.
EXPOSE 8080

# ── Health check (Docker-level) ───────────────────────────────────────────────
# Requires curl inside the container. Kubernetes probes are configured in k8s/deployment.yml
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
  CMD curl -f http://localhost:8080/user-service/actuator/health || exit 1

# ── Start Tomcat ──────────────────────────────────────────────────────────────
CMD ["catalina.sh", "run"]
