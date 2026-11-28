import logging, os, json, urllib.request, urllib.error
from flask import Flask, jsonify, render_template_string
from prometheus_flask_exporter import PrometheusMetrics

app = Flask(__name__)
PrometheusMetrics(app)
logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"),
                    format='{"time":"%(asctime)s","level":"%(levelname)s","logger":"%(name)s","message":"%(message)s"}')

class LogstashHTTPHandler(logging.Handler):
    """Send JSON log events to Logstash; console logging remains available as fallback."""
    def emit(self, record):
        event = {
            "time": self.formatter.formatTime(record) if self.formatter else self.format(record),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        try:
            payload = json.dumps(event).encode("utf-8")
            request = urllib.request.Request(
                os.getenv("LOGSTASH_URL", "http://logstash:5044"),
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            urllib.request.urlopen(request, timeout=1).close()
        except Exception:
            # Do not make a user request fail because the log collector is temporarily unavailable.
            self.handleError(record)

logstash_handler = LogstashHTTPHandler()
logstash_handler.setLevel(logging.INFO)
logstash_handler.setFormatter(logging.Formatter("%(asctime)s"))
logging.getLogger().addHandler(logstash_handler)
logger = logging.getLogger("lab3-app")
FEATURE_GREETING = os.getenv("FEATURE_GREETING", "true").lower() == "true"

@app.get("/")
def home():
    logger.info("Home page requested")
    message = "Welcome to Lab 3 monitoring demo!" if FEATURE_GREETING else "Welcome. Greeting feature is disabled."
    return render_template_string("<h1>{{ message }}</h1><p>Metrics: <a href='/metrics'>/metrics</a></p>", message=message)

@app.get("/health")
def health():
    return jsonify(status="healthy"), 200

@app.get("/api/items")
def items():
    logger.info("Items API requested")
    return jsonify(items=[{"id": 1, "name": "Keyboard"}, {"id": 2, "name": "Mouse"}])

@app.get("/api/error-demo")
def error_demo():
    logger.error("Demonstration error event")
    return jsonify(error="Demonstration error logged"), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
