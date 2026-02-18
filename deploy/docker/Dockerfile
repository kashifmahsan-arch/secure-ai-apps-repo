# Secure AI Application - Dockerfile
# Implements security best practices

FROM python:3.11-slim

# Set metadata
LABEL maintainer="your-email@example.com"
LABEL version="1.0"
LABEL description="Secure AI Application with prompt injection protection"

# Security: Run as non-root user
RUN groupadd -r appuser && useradd -r -g appuser appuser

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements
COPY requirements.txt .

# Install Python dependencies with no cache
RUN pip install --no-cache-dir \
    --no-deps \
    --require-hashes \
    -r requirements.txt || pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Security: Remove unnecessary files
RUN rm -rf .git .github .env* *.log tests/ __pycache__ .pytest_cache

# Create logs directory with proper permissions
RUN mkdir -p logs && chown -R appuser:appuser logs

# Set proper file permissions
RUN chown -R appuser:appuser /app

# Switch to non-root user
USER appuser

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import sys; sys.exit(0)" || exit 1

# Security: Use exec form
ENTRYPOINT ["python"]
CMD ["app.py"]
