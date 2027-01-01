import os, json, uuid, datetime
from flask import Flask, request

app = Flask(__name__)
SERVICE = "payment-service"
LOG_DIR = os.getenv("LOG_DIR", "/var/log/app")
os.makedirs(LOG_DIR, exist_ok=True)
LOG_PATH = os.path.join(LOG_DIR, SERVICE + ".log")


def log(level, correlation_id, message):
    entry = {"@timestamp": datetime.datetime.utcnow().isoformat() + "Z",
             "level": level, "service": SERVICE,
             "correlation_id": correlation_id, "message": message}
    line = json.dumps(entry)
    with open(LOG_PATH, "a") as f:
        f.write(line + "\n")
    print(line, flush=True)


@app.route("/pay")
def pay():
    correlation_id = request.headers.get("X-Correlation-ID") or str(uuid.uuid4())
    log("INFO", correlation_id, "Payment request received")
    log("INFO", correlation_id, "Payment processed successfully")
    return {"correlation_id": correlation_id, "status": "paid"}


@app.route("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8002)
