FROM python:3.11-slim

WORKDIR /app
COPY . /app
RUN pip install --no-cache-dir -r requirements.txt

VOLUME ["/app/data"]

ENTRYPOINT ["python","collector.py"]
CMD ["--config","config.json"]
