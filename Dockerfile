FROM python:3.11-slim

WORKDIR /app

# System-Dependencies für verschiedene PDF-Loader
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libmagic1 \
    libgl1 \
    libglib2.0-0 \
    poppler-utils \
    tesseract-ocr \
    libreoffice \
    libxml2-dev \
    libxslt1-dev \
    antiword \
    unrtf \
    pandoc \
    && rm -rf /var/lib/apt/lists/*

# Python-Dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# App-Code kopieren
COPY app/ /app/app/

# Verzeichnisse erstellen
RUN mkdir -p /app/uploads /app/test_files

# Port exposieren
EXPOSE 8000

# Healthcheck
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/api/loaders')"

# App starten
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
