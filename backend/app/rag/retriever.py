from typing import Dict, Any, List, Optional
from backend.app.rag.vector_store import vector_store
from backend.app.rag.ingest import ingest_all_documents

# Ensure documents are ingested into vector store
if len(vector_store.chunks) == 0:
    ingest_all_documents()

def query_rag_knowledge(
    user_query: str,
    doc_type_filter: Optional[str] = None,
    top_k: int = 3
) -> Dict[str, Any]:
    """Retrieves relevant document chunks and synthesizes a grounded answer with source references."""
    # Perform vector similarity search
    results = vector_store.similarity_search(query=user_query, top_k=top_k, doc_type_filter=doc_type_filter)
    
    if not results:
        # Fallback search if filter returned 0 results
        results = vector_store.similarity_search(query=user_query, top_k=top_k)

    sources = []
    context_text_blocks = []

    for item in results:
        meta = item["metadata"]
        sources.append({
            "document_name": meta.get("doc_name"),
            "document_type": meta.get("doc_type"),
            "section": meta.get("section"),
            "relevance_score": item["score"]
        })
        context_text_blocks.append(f"--- Source: {meta.get('doc_name')} [{meta.get('section')}] ---\n{item['content']}")

    context_str = "\n\n".join(context_text_blocks)
    
    # Grounded answer synthesis logic
    if results:
        top_match = results[0]
        answer = f"Based on {top_match['metadata'].get('doc_name')} ({top_match['metadata'].get('section')}):\n\n"
        # Extract main points from top match
        content_lines = [l for l in top_match['content'].split("\n") if l.strip() and not l.startswith("#")]
        answer += "\n".join(content_lines[:6])
    else:
        answer = "No relevant policy or SOW documents were found matching your query."

    return {
        "query": user_query,
        "answer": answer,
        "context": context_str,
        "sources": sources,
        "chunks_retrieved": len(results)
    }
