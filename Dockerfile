FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy project files
COPY requirements.txt .
COPY src/ src/
COPY tests/ tests/
COPY config.json .
COPY run_metrics.py .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Create data directory for metrics
RUN mkdir -p data

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Default command runs metrics collection for 3600 seconds (1 hour)
CMD ["python", "run_metrics.py", "--duration", "3600"]
