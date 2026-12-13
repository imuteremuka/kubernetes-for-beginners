# k8s-demo-app image
# Build examples:
#   docker build -t k8s-demo-app:1.0 --build-arg APP_VERSION=1.0 --build-arg APP_COLOR=blue demo-app/
#   docker build -t k8s-demo-app:2.0 --build-arg APP_VERSION=2.0 --build-arg APP_COLOR=green demo-app/
FROM python:3.13-slim

ARG APP_VERSION=dev
ARG APP_COLOR=blue
ARG FAIL_ON_START=false

ENV APP_VERSION=${APP_VERSION} \
    APP_COLOR=${APP_COLOR} \
    FAIL_ON_START=${FAIL_ON_START} \
    PORT=8080 \
    DATA_DIR=/data \
    PYTHONUNBUFFERED=1

LABEL org.opencontainers.image.source="https://github.com/imuteremuka/kubernetes-for-beginners" \
      org.opencontainers.image.description="Demo app for the Kubernetes for Beginners course"

# Run as a normal user, not root (we talk about why in lesson 12)
RUN useradd --uid 10001 --create-home app \
    && mkdir -p /data \
    && chown app:app /data

WORKDIR /app
COPY app.py .

USER 10001
EXPOSE 8080

CMD ["python", "app.py"]
