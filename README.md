# Lab 3: Monitoring, Logging & DevSecOps

A single Flask demo app with centralized logging (ELK), metrics (Prometheus/Grafana), feature flag, load test, Selenium smoke test, and CI security scans.

## Prerequisites
- Docker Desktop / Docker Engine and Docker Compose v2
- Python 3.12 (for local unit tests)
- Optional: Locust, Selenium, Chrome/Chromium for test demos

## Start the observability stack
From the project root:
```bash
docker compose up --build -d
docker compose ps
```
URLs:
- App: http://localhost:5000
- Health: http://localhost:5000/health
- Metrics: http://localhost:5000/metrics
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000 (demo login admin / admin; change it outside a lab)
- Kibana: http://localhost:5601
- Elasticsearch: http://localhost:9200

## Task 1 — ELK centralized logs
The Flask application emits structured log events to stdout and forwards JSON events to Logstash HTTP input on port 5044. Logstash writes them to Elasticsearch. You can also send a manual sample event:
```bash
curl -X POST http://localhost:5044 -H "Content-Type: application/json" \
  -d '{"time":"2026-11-02T12:00:00Z","level":"INFO","logger":"manual-test","message":"central log test"}'
```
In Kibana, open **Stack Management → Data Views**, create `lab3-logs-*`, choose `@timestamp`, then open **Discover** and search `message : "central log test"`.
The application container logs can also be inspected using `docker compose logs app`.

## Task 2 — DevSecOps pipeline
Workflow: `.github/workflows/devsecops.yml`.
- Unit tests run on push and pull request.
- Bandit checks Python code for common security issues.
- pip-audit checks Python dependencies for known vulnerabilities.
- Trivy scans the built image for HIGH/CRITICAL findings.
A scan may report vulnerabilities depending on upstream packages and current databases; review and remediate rather than suppressing blindly.

## Task 3 — Prometheus and Grafana
Prometheus scrapes `app:5000/metrics` every 15 seconds. Open Prometheus and query:
- `flask_http_request_total`
- `flask_http_request_duration_seconds`
In Grafana, the provisioned Prometheus datasource is ready. Create a dashboard panel using `rate(flask_http_request_total[1m])` to view request rate. Hit the app endpoints to generate traffic.

## Task 4 — Feature flag, load and browser testing
Feature flag:
```bash
FEATURE_GREETING=false docker compose up --build -d app
# Turn it on again
FEATURE_GREETING=true docker compose up --build -d app
```
Load test:
```bash
python -m pip install locust
locust -f loadtest/locustfile.py --host http://localhost:5000
```
Open http://localhost:8089, set users and spawn rate, and run. Record request rate, failures, and response-time percentiles.
Unit tests:
```bash
python -m unittest discover -s tests -p 'test_app.py'
```
Selenium smoke test (install Selenium and a matching browser driver):
```bash
python -m pip install selenium
python tests/selenium_smoke.py
```
The Selenium script checks that the homepage loads and contains the welcome text. Save a screenshot using `driver.save_screenshot("selenium-home.png")` before quitting if a screenshot is required.

## Task 5 — Report and evidence
Use `Lab3_Report.docx` in this project. Replace the evidence placeholders with screenshots from your own run:
1. `docker compose ps`
2. Kibana Discover showing a matching log record
3. Prometheus query/target page
4. Grafana dashboard panel
5. GitHub Actions security workflow result
6. Locust results and Selenium test output

## Stop and clean up
```bash
docker compose down
# Delete persisted Elasticsearch data only if you want to reset the lab:
docker compose down -v
```

## Lab safety note
This is a local learning stack. Elasticsearch security is disabled and Grafana uses demo credentials; do not expose these ports publicly or reuse these settings in production. Pin/upgrade images and dependencies, use secrets, enable authentication/TLS, and restrict network access before any real deployment.
