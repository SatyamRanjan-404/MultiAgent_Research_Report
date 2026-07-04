from typing import List
from litellm import embedding
import uuid
import os
from sqlalchemy.orm import Session
from models import DocumentChunk
from db import SessionLocal

def embed_text(text: str) -> List[float]:
    """Generates an embedding for the text using LiteLLM."""
    # Assuming Gemini embedding text-embedding-004 by default for 768 dims
    # If no key, mock it with zeros
    if not os.getenv("GEMINI_API_KEY") and not os.getenv("GROQ_API_KEY"):
        return [0.0] * 768
    
    try:
        response = embedding(
            model="gemini/text-embedding-004", # Adjust based on available key
            input=text
        )
        return response.data[0]["embedding"]
    except Exception as e:
        print(f"Embedding failed: {e}")
        return [0.0] * 768

def store_chunk(job_id: str, source_url: str, content: str):
    vec = embed_text(content)
    with SessionLocal() as db:
        chunk = DocumentChunk(
            id=str(uuid.uuid4()),
            job_id=job_id,
            source_url=source_url,
            content=content,
            embedding=vec
        )
        db.add(chunk)
        db.commit()

def retrieve_context(job_id: str, query: str, top_k: int = 3) -> List[dict]:
    query_vec = embed_text(query)
    with SessionLocal() as db:
        results = db.query(DocumentChunk).filter(
            DocumentChunk.job_id == job_id
        ).order_by(
            DocumentChunk.embedding.cosine_distance(query_vec)
        ).limit(top_k).all()
        
        return [{"source": r.source_url, "content": r.content} for r in results]
