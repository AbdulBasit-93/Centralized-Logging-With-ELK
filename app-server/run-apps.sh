#!/bin/bash
# Run on VM 2 (the app server). Starts both services writing logs to /var/log/app
set -e
sudo mkdir -p /var/log/app && sudo chmod 777 /var/log/app
python3 -m venv venv && source venv/bin/activate
pip install -q -r order-service/requirements.txt
( cd payment-service && LOG_DIR=/var/log/app nohup gunicorn --workers 1 --bind 0.0.0.0:8002 app:app > /tmp/payment.out 2>&1 & )
sleep 2
( cd order-service && LOG_DIR=/var/log/app PAYMENT_URL=http://localhost:8002 nohup gunicorn --workers 1 --bind 0.0.0.0:8001 app:app > /tmp/order.out 2>&1 & )
echo "Apps started. order-service :8001  payment-service :8002  logs -> /var/log/app/"
