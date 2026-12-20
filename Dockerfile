FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 LKL_DATA_DIR=/tmp/lkl-data
WORKDIR /app
COPY backend/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt && useradd --system --uid 10001 appuser && mkdir -p /tmp/lkl-data && chown -R appuser:appuser /tmp/lkl-data && mkdir -p /data && chown appuser:appuser /data
COPY backend/ /app/
COPY chart_engine.py /app/chart_engine.py
COPY rules_db.json /app/rules_db.json
COPY de440s.bsp /app/de440s.bsp
RUN mkdir -p /app/website
COPY website/razorpay-test-checkout.html /app/website/razorpay-test-checkout.html
EXPOSE 8080`r`nCMD ["sh", "-c", "chown -R appuser:appuser /data && exec su -s /bin/sh appuser -c 'gunicorn --bind 0.0.0.0:${PORT:-8080} --workers 1 --timeout 120 --worker-tmp-dir /dev/shm app:app'"]
