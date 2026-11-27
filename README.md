
# Observability and Incident Response Lab

A hands-on DevOps project demonstrating containerized application
monitoring and incident response using Kubernetes, Prometheus,
Grafana, and Alertmanager.

## Tech Stack

- Python / FastAPI
- Docker
- Kubernetes (kind)
- Helm
- Prometheus
- Grafana
- Alertmanager

## Architecture

FastAPI Orders API (2 Kubernetes pods)
        |
        v
Kubernetes Service
        |
        v
Prometheus (ServiceMonitor)
        |
        v
Grafana Dashboards

## Features

- REST API for creating and listing orders
- Dockerized Python application
- Kubernetes Deployment with two replicas
- Readiness and liveness health checks
- Prometheus metrics endpoint
- Custom orders_created_total metric
- Grafana request-rate visualization
- Controlled HTTP error and latency simulation

## Project Status

In progress.

Completed:
- FastAPI application and Docker image
- Kubernetes deployment and networking
- Prometheus and Grafana installation
- ServiceMonitor configuration
- Request-rate dashboard

Remaining:
- Verify HTTP error-rate dashboard
- Complete p95 latency dashboard
- Configure Alertmanager alerts
- Perform incident drills and write postmortems

## Local Deployment

Build the Docker image:

    docker build -t orders-api:1.0 .

Load it into kind:

    kind load docker-image orders-api:1.0 --name obs

Deploy the application:

    kubectl apply --context kind-obs -f k8s/deployment.yaml
    kubectl apply --context kind-obs -f k8s/service.yaml

Install the monitoring stack:

    helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
    helm repo update
    helm install monitoring prometheus-community/kube-prometheus-stack --namespace monitoring --create-namespace --kube-context kind-obs

Configure Prometheus scraping:

    kubectl apply --context kind-obs -f k8s/servicemonitor.yaml

## Future Improvements

- Automated alerting
- Incident simulation reports
- Grafana dashboard exports
- CI/CD pipeline
