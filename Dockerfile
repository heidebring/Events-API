# Offizielles Python-Basisimage
FROM python:3.12-slim

# Arbeitsverzeichnis im Container festlegen
WORKDIR /app

# requirements.txt kopieren
COPY requirements.txt .

# Python-Abhängigkeiten installieren
RUN pip install --no-cache-dir -r requirements.txt

# Gesamten Anwendungscode kopieren
COPY . .

# Port 5000 freigeben
EXPOSE 5000

# Flask-Anwendung starten
CMD ["python", "app.py"]
