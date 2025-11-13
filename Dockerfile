FROM python:3.11-slim

WORKDIR /app
COPY . /app
RUN pip install --no-cache-dir -r requirements.txt

# Default config lives in /app/config.json
CMD ["python", "run_metrics.py", "--config", "config.json"]
