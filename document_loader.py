from langchain.document_loaders import PyPDFLoader

# PDF laden
loader = PyPDFLoader("hr_handbuch.pdf")
documents = loader.load()

# Was kommt raus?
print(f"Anzahl Seiten: {len(documents)}")
print(f"Erste Seite: {documents[0].page_content[:200]}...")
print(f"Metadaten: {documents[0].metadata}")

# # Output:
# # Anzahl Seiten: 42
# # Erste Seite: "MITARBEITERHANDBUCH\nVersion 2.0\n\nInhalt:\n1. Urlaubsregelung..."
# # Metadaten: {'source': 'hr_handbuch.pdf', 'page': 0}
# ```
#
# **Was passiert intern?**
# ```
# 1. PDF öffnen
# 2. Text extrahieren (mit OCR bei gescannten PDFs)
# 3. Pro Seite ein "Document"-Objekt erstellen
# 4. Metadaten anhängen (Seitennummer, Dateiname)
