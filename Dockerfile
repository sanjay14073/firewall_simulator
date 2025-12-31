# Base image
FROM python:3.13.5-slim

# Set working directory
WORKDIR /app

# Install required system packages
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        iptables \
        iproute2 \
        bash && \
    rm -rf /var/lib/apt/lists/*

# Copy requirements first (better caching)
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copy application code (including startup.sh)
COPY . .

# Ensure startup script is executable
RUN chmod +x startup.sh

# Disable Python buffering for logs
ENV PYTHONUNBUFFERED=1

# Use startup script as entrypoint
ENTRYPOINT ["./startup.sh"]
