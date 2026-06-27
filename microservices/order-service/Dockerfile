# =============================================================================
# Dockerfile — order-service
# =============================================================================
# Responsible Role : Docker Engineer
# Description      : Builds a Docker image for the Order Service microservice.
#                    Handles order creation, tracking, and history.
#
# BUILD STEPS:
#   cd order-service && mvn clean package -DskipTests
#   docker build -t your-dockerhub-user/order-service:latest .
#   docker run -p 8082:8080 your-dockerhub-user/order-service:latest
#   curl http://localhost:8082/order-service/actuator/health
# =============================================================================

FROM tomcat:9.0-jdk11-openjdk-slim

LABEL maintainer="devops-team@example.com"
LABEL service="order-service"
LABEL version="1.0"
LABEL description="Order microservice — handles order creation, management, and history"

# Remove default Tomcat sample apps
RUN rm -rf /usr/local/tomcat/webapps/*

# Copy the compiled WAR artifact
# The context path will be: /order-service/
COPY target/order-service.war /usr/local/tomcat/webapps/order-service.war

ENV CATALINA_OPTS="-Xms256m -Xmx512m -XX:+UseG1GC"

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
  CMD curl -f http://localhost:8080/order-service/actuator/health || exit 1

CMD ["catalina.sh", "run"]
