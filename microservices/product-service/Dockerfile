# =============================================================================
# Dockerfile — product-service
# =============================================================================
# Responsible Role : Docker Engineer
# Description      : Builds a Docker image for the Product Service microservice.
#                    Handles product catalog, inventory, and pricing.
#
# BUILD STEPS:
#   cd product-service && mvn clean package -DskipTests
#   docker build -t your-dockerhub-user/product-service:latest .
#   docker run -p 8083:8080 your-dockerhub-user/product-service:latest
#   curl http://localhost:8083/product-service/actuator/health
# =============================================================================

FROM tomcat:9.0-jdk11-openjdk-slim

LABEL maintainer="devops-team@example.com"
LABEL service="product-service"
LABEL version="1.0"
LABEL description="Product microservice — handles product catalog, inventory, and pricing"

RUN rm -rf /usr/local/tomcat/webapps/*

COPY target/product-service.war /usr/local/tomcat/webapps/product-service.war

ENV CATALINA_OPTS="-Xms256m -Xmx512m -XX:+UseG1GC"

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
  CMD curl -f http://localhost:8080/product-service/actuator/health || exit 1

CMD ["catalina.sh", "run"]
