FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PORT=10000 LKL_DATA_DIR=/var/data LKL_TEST_MODE=1 LKL_COOKIE_SECURE=1
WORKDIR /app
COPY backend/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt gunicorn
COPY backend /app/backend
COPY chart_engine.py rules_db.json de440s.bsp /app/
COPY backend/city_coordinates_test.json /app/backend/city_coordinates_test.json
COPY website /app/website
EXPOSE 10000
CMD ["gunicorn", "--bind", "0.0.0.0:10000", "--workers", "1", "--threads", "4", "--timeout", "120", "backend.app:app"]
