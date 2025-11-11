# Document Loader Tester

Eine Webapplikation zum Testen und Vergleichen verschiedener LangChain Document Loader für PDF-Dateien.

## Features

- **4 verschiedene LangChain Document Loader** zum direkten Vergleich:
  - `PyPDFLoader` - Standard PDF Loader
  - `PDFPlumberLoader` - Spezialisiert auf Tabellen und komplexe Layouts
  - `UnstructuredPDFLoader` - Erkennt Dokumentstruktur
  - `PyMuPDFLoader` - Schnelle Text- und Bildextraktion

- **Performance-Messung**: Zeigt Verarbeitungszeit für jeden Loader
- **Qualitätsmetriken**:
  - Anzahl extrahierter Zeichen und Wörter
  - Durchschnittliche Zeichen/Wörter pro Seite
  - Leere Seiten Erkennung
- **Seitenvorschau**: Direkter Vergleich der extrahierten Inhalte
- **Upload-Funktion**: Eigene PDFs testen
- **Responsive Weboberfläche**: Modernes Design mit FastAPI Backend

## Projekt-Struktur

```
.
├── app/
│   ├── main.py              # FastAPI Backend
│   └── static/
│       └── index.html       # Frontend
├── test_files/              # Hier PDFs zum Testen ablegen
│   └── hr_handbuch.pdf      # (Beispiel)
├── uploads/                 # Hochgeladene Dateien
├── docker-compose.yml       # Docker Compose Konfiguration
├── Dockerfile              # Container Definition
├── requirements.txt        # Python Dependencies
└── README.md              # Diese Datei
```

## Schnellstart

### Voraussetzungen

- Docker und Docker Compose installiert
- (Optional) Eine oder mehrere PDF-Testdateien

### Installation & Start

1. **Test-PDFs vorbereiten** (optional):
   ```bash
   # Kopiere deine Test-PDFs in den test_files Ordner
   cp dein_dokument.pdf test_files/

   # Oder nutze das vorhandene hr_handbuch.pdf
   cp hr_handbuch.pdf test_files/
   ```

2. **Docker Container starten**:
   ```bash
   docker-compose up --build
   ```

3. **App öffnen**:
   Öffne deinen Browser und gehe zu: `http://localhost:8000`

Das wars! Die App ist jetzt bereit.

## Verwendung

### PDFs testen

1. **Datei auswählen**:
   - Wähle eine Datei aus dem Dropdown (aus `test_files/`)
   - Oder lade eine neue PDF hoch

2. **Loader auswählen**:
   - Alle Loader sind standardmäßig aktiviert
   - Du kannst einzelne Loader abwählen

3. **Vergleichen**:
   - Klicke auf "Loader vergleichen"
   - Die App lädt die PDF mit allen ausgewählten Loadern
   - Ergebnisse werden übersichtlich angezeigt

### Ergebnisse interpretieren

Die App zeigt für jeden Loader:

- **Performance**: Wie schnell war die Verarbeitung?
- **Qualität**:
  - Wie viele Zeichen/Wörter wurden extrahiert?
  - Gibt es leere Seiten?
  - Durchschnittliche Dichte pro Seite
- **Inhalte**: Vorschau der ersten 500 Zeichen pro Seite
- **Vollständiger Text**: "Vollständig laden" Button für komplette Seiten

## Loader manuell austauschen

### Im laufenden Container

Du kannst die Loader-Implementierung direkt anpassen:

1. **Öffne** `app/main.py`

2. **Füge einen neuen Loader hinzu** in `AVAILABLE_LOADERS`:
   ```python
   from langchain_community.document_loaders import DeinNeuerLoader

   AVAILABLE_LOADERS = {
       "PyPDFLoader": PyPDFLoader,
       "PDFPlumberLoader": PDFPlumberLoader,
       "UnstructuredPDFLoader": UnstructuredPDFLoader,
       "PyMuPDFLoader": PyMuPDFLoader,
       "DeinNeuerLoader": DeinNeuerLoader,  # NEU
   }
   ```

3. **Installiere Dependencies** (falls nötig):
   ```bash
   # Im Container oder in requirements.txt
   pip install dein-neues-paket
   ```

4. **Container neu starten**:
   ```bash
   docker-compose restart
   ```

Der neue Loader erscheint automatisch in der Weboberfläche!

### Ohne Docker (lokale Entwicklung)

```bash
# Virtuelle Umgebung erstellen
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Dependencies installieren
pip install -r requirements.txt

# App starten
cd app
python main.py

# Oder mit uvicorn
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## API Endpoints

Die App bietet folgende REST API Endpoints:

- `GET /` - Weboberfläche
- `GET /api/loaders` - Liste verfügbarer Loader
- `GET /api/test-files` - Liste der Test-PDFs
- `POST /api/upload` - PDF hochladen
- `POST /api/compare` - Loader vergleichen
- `GET /api/document/{filename}/loader/{loader_name}/page/{page_num}` - Vollständigen Seiteninhalt laden

### Beispiel API Call

```bash
curl -X POST "http://localhost:8000/api/compare" \
  -H "Content-Type: application/json" \
  -d '{
    "filename": "hr_handbuch.pdf",
    "loaders": ["PyPDFLoader", "PDFPlumberLoader"]
  }'
```

## Troubleshooting

### Container startet nicht

```bash
# Logs anschauen
docker-compose logs -f

# Container neu bauen
docker-compose down
docker-compose up --build
```

### Loader funktioniert nicht

Manche Loader benötigen zusätzliche System-Dependencies. Diese sind im `Dockerfile` definiert:
- `poppler-utils` - Für PDF-Konvertierung
- `tesseract-ocr` - Für OCR
- `libreoffice` - Für Office-Dokumente

### Port 8000 bereits belegt

Ändere den Port in `docker-compose.yml`:
```yaml
ports:
  - "8001:8000"  # Nutze Port 8001 statt 8000
```

## Erweiterungen

### Weitere Dokumenttypen

Die App kann leicht erweitert werden für:
- Word Dokumente (`.docx`)
- Markdown (`.md`)
- HTML
- CSV/Excel

Füge einfach die entsprechenden LangChain Loader hinzu!

### Weitere Metriken

Du kannst in `calculate_quality_metrics()` (app/main.py:50) weitere Metriken hinzufügen:
- Sonderzeichen-Anteil
- Durchschnittliche Wortlänge
- Sprach-Erkennung
- Duplikate-Erkennung

## Lizenz

Dieses Projekt ist ein Test-Tool und kann frei verwendet werden.

## Support

Bei Fragen oder Problemen erstelle ein Issue oder öffne eine Pull Request.
