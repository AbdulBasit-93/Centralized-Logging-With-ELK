import os, json, uuid, datetime, requests
from flask import Flask, request

app = Flask(__name__)
SERVICE = "order-service"
PAYMENT_URL = os.getenv("PAYMENT_URL", "http://localhost:8002")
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


@app.route("/order")
def order():
    correlation_id = request.headers.get("X-Correlation-ID") or str(uuid.uuid4())
    log("INFO", correlation_id, "Order received")
    try:
        r = requests.get(PAYMENT_URL + "/pay",
                         headers={"X-Correlation-ID": correlation_id}, timeout=5)
        log("INFO", correlation_id, "Payment service responded: " + str(r.json().get("status")))
    except Exception as e:
        log("ERROR", correlation_id, "Payment call failed: " + str(e))
    log("INFO", correlation_id, "Order completed")
    return {"correlation_id": correlation_id, "status": "order placed"}


@app.route("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8001)
