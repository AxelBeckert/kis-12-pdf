from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import time
import os
from pathlib import Path

# LangChain Document Loaders
from langchain_community.document_loaders import (
    PyPDFLoader,
    PDFPlumberLoader,
    UnstructuredPDFLoader,
    PyMuPDFLoader,
)

app = FastAPI(title="Document Loader Tester", version="1.0.0")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Statisches Verzeichnis für Frontend
app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Testdateien Verzeichnis
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

TEST_FILES_DIR = Path("test_files")
TEST_FILES_DIR.mkdir(exist_ok=True)


class LoaderResult(BaseModel):
    loader_name: str
    num_documents: int
    processing_time: float
    documents: List[Dict[str, Any]]
    error: Optional[str] = None
    quality_metrics: Optional[Dict[str, Any]] = None


class ComparisonRequest(BaseModel):
    filename: str
    loaders: Optional[List[str]] = None


class ComparisonResponse(BaseModel):
    file_name: str
    results: List[LoaderResult]


AVAILABLE_LOADERS = {
    "PyPDFLoader": PyPDFLoader,
    "PDFPlumberLoader": PDFPlumberLoader,
    "UnstructuredPDFLoader": UnstructuredPDFLoader,
    "PyMuPDFLoader": PyMuPDFLoader,
}


def calculate_quality_metrics(documents) -> Dict[str, Any]:
    """Berechnet einfache Qualitätsmetriken für die extrahierten Dokumente"""
    if not documents:
        return {}

    total_chars = sum(len(doc.page_content) for doc in documents)
    total_words = sum(len(doc.page_content.split()) for doc in documents)
    avg_chars_per_page = total_chars / len(documents) if documents else 0
    avg_words_per_page = total_words / len(documents) if documents else 0

    # Prüfe auf leere Seiten
    empty_pages = sum(1 for doc in documents if len(doc.page_content.strip()) < 10)

    return {
        "total_characters": total_chars,
        "total_words": total_words,
        "avg_chars_per_page": round(avg_chars_per_page, 2),
        "avg_words_per_page": round(avg_words_per_page, 2),
        "empty_pages": empty_pages,
        "empty_pages_percentage": round((empty_pages / len(documents) * 100), 2) if documents else 0
    }


def load_with_loader(loader_class, file_path: str) -> LoaderResult:
    """Lädt ein Dokument mit einem spezifischen Loader und misst die Performance"""
    loader_name = loader_class.__name__

    try:
        start_time = time.time()
        loader = loader_class(file_path)
        documents = loader.load()
        processing_time = time.time() - start_time

        # Konvertiere Dokumente zu Dict für JSON-Serialisierung
        docs_dict = [
            {
                "page_content": doc.page_content[:500] + "..." if len(doc.page_content) > 500 else doc.page_content,
                "page_content_full_length": len(doc.page_content),
                "metadata": doc.metadata
            }
            for doc in documents
        ]

        quality_metrics = calculate_quality_metrics(documents)

        return LoaderResult(
            loader_name=loader_name,
            num_documents=len(documents),
            processing_time=round(processing_time, 3),
            documents=docs_dict,
            quality_metrics=quality_metrics
        )

    except Exception as e:
        # Detaillierte Fehlermeldung erstellen
        error_msg = f"{type(e).__name__}: {str(e)}"

        # Spezielle Hinweise für bekannte Probleme
        if "not a zip file" in str(e).lower():
            error_msg += " (Hinweis: Die PDF-Struktur ist möglicherweise nicht kompatibel mit diesem Loader)"
        elif "no module named" in str(e).lower():
            error_msg += " (Hinweis: Fehlende Abhängigkeit - bitte Docker Container neu bauen)"

        return LoaderResult(
            loader_name=loader_name,
            num_documents=0,
            processing_time=0,
            documents=[],
            error=error_msg
        )


@app.get("/", response_class=HTMLResponse)
async def root():
    """Serviert das Frontend"""
    with open("app/static/index.html", "r", encoding="utf-8") as f:
        return f.read()


@app.get("/api/loaders")
async def get_available_loaders():
    """Gibt eine Liste aller verfügbaren Loader zurück"""
    return {"loaders": list(AVAILABLE_LOADERS.keys())}


@app.get("/api/test-files")
async def get_test_files():
    """Gibt eine Liste aller Test-PDFs zurück"""
    test_files = [f.name for f in TEST_FILES_DIR.glob("*.pdf")]
    return {"files": test_files}


@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    """Lädt eine Datei hoch"""
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Nur PDF-Dateien sind erlaubt")

    file_path = UPLOAD_DIR / file.filename

    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)

    return {"filename": file.filename, "path": str(file_path)}


@app.post("/api/compare")
async def compare_loaders(request: ComparisonRequest) -> ComparisonResponse:
    """
    Vergleicht verschiedene Loader für eine gegebene Datei
    """
    # Suche Datei in test_files oder uploads
    file_path = None
    if (TEST_FILES_DIR / request.filename).exists():
        file_path = str(TEST_FILES_DIR / request.filename)
    elif (UPLOAD_DIR / request.filename).exists():
        file_path = str(UPLOAD_DIR / request.filename)
    else:
        raise HTTPException(status_code=404, detail=f"Datei {request.filename} nicht gefunden")

    # Wenn keine Loader angegeben, nutze alle
    loaders = request.loaders if request.loaders else list(AVAILABLE_LOADERS.keys())

    # Validiere Loader
    for loader in loaders:
        if loader not in AVAILABLE_LOADERS:
            raise HTTPException(status_code=400, detail=f"Unbekannter Loader: {loader}")

    # Teste alle Loader
    results = []
    for loader_name in loaders:
        loader_class = AVAILABLE_LOADERS[loader_name]
        result = load_with_loader(loader_class, file_path)
        results.append(result)

    return ComparisonResponse(
        file_name=request.filename,
        results=results
    )


@app.get("/api/document/{filename}/loader/{loader_name}/page/{page_num}")
async def get_full_page_content(filename: str, loader_name: str, page_num: int):
    """Gibt den vollständigen Inhalt einer spezifischen Seite zurück"""
    if loader_name not in AVAILABLE_LOADERS:
        raise HTTPException(status_code=400, detail=f"Unbekannter Loader: {loader_name}")

    # Suche Datei
    file_path = None
    if (TEST_FILES_DIR / filename).exists():
        file_path = str(TEST_FILES_DIR / filename)
    elif (UPLOAD_DIR / filename).exists():
        file_path = str(UPLOAD_DIR / filename)
    else:
        raise HTTPException(status_code=404, detail=f"Datei {filename} nicht gefunden")

    try:
        loader_class = AVAILABLE_LOADERS[loader_name]
        loader = loader_class(file_path)
        documents = loader.load()

        if page_num < 0 or page_num >= len(documents):
            raise HTTPException(status_code=404, detail=f"Seite {page_num} existiert nicht")

        doc = documents[page_num]
        return {
            "page_num": page_num,
            "content": doc.page_content,
            "metadata": doc.metadata
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
