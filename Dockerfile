FROM python:3.12-slim

WORKDIR /app

# Install system dependencies for Playwright and others
RUN apt-get update && apt-get install -y \
    wget \
    gnupg \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install Playwright browsers
RUN playwright install --with-deps

COPY . .

ENTRYPOINT ["python", "-m", "reconpilot.cli"]
CMD ["--help"]
