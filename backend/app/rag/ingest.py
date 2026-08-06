import os
import uuid
from pathlib import Path
from typing import List
from backend.app.rag.vector_store import DocumentChunk, vector_store

DOCS_DIR = Path(__file__).resolve().parent / "knowledge_documents"

def chunk_markdown_file(file_path: Path) -> List[DocumentChunk]:
    if not file_path.exists():
        return []
    
    with open(file_path, "r", encoding="utf-8") as f:
        text = f.read()

    doc_name = file_path.name
    # Infer doc_type from filename or content
    if "sow" in doc_name.lower():
        doc_type = "sow"
    elif "policy" in doc_name.lower() or "kyc" in doc_name.lower():
        doc_type = "policy"
    else:
        doc_type = "product_catalog"

    # Split document by markdown section headers (## )
    sections = text.split("\n## ")
    chunks = []
    
    doc_title = sections[0].split("\n")[0].replace("#", "").strip() if len(sections) > 0 else doc_name

    for i, sec in enumerate(sections):
        sec_text = sec.strip()
        if not sec_text:
            continue
        
        # If not first section, prefix with ## header
        if i > 0:
            sec_text = "## " + sec_text
        
        lines = sec_text.split("\n")
        section_title = lines[0].replace("#", "").strip()

        chunk_id = f"{doc_name}_{i}_{uuid.uuid4().hex[:6]}"
        metadata = {
            "doc_name": doc_name,
            "doc_type": doc_type,
            "doc_title": doc_title,
            "section": section_title,
            "file_path": str(file_path)
        }
        chunks.append(DocumentChunk(chunk_id=chunk_id, content=sec_text, metadata=metadata))

    return chunks

def ingest_all_documents() -> int:
    """Discovers and ingests all Policy, SOW, and Product Catalog files in knowledge_documents directory."""
    if not DOCS_DIR.exists():
        os.makedirs(DOCS_DIR, exist_ok=True)
    
    all_chunks = []
    for file_path in DOCS_DIR.glob("*.md"):
        chunks = chunk_markdown_file(file_path)
        all_chunks.extend(chunks)

    vector_store.add_chunks(all_chunks)
    print(f"[RAG Ingestion] Ingested {len(all_chunks)} chunks from {DOCS_DIR}")
    return len(all_chunks)

if __name__ == "__main__":
    ingest_all_documents()
