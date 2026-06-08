import uuid
import numpy
import asyncpg
from sentence_transformers import SentenceTransformer

from config import settings

model = SentenceTransformer("all-MiniLM-L6-v2")


async def _conn():
    conn = await asyncpg.connect(settings.DATABASE_URL)
    await conn.execute("SET search_path TO vectors, public")
    await conn.execute("SET ivfflat.probes = 100")
    return conn


async def store_chunks(document_id: str, chunks: list[dict]) -> None:
    embeddings = model.encode([c["content"] for c in chunks], batch_size=32)
    conn = await _conn()
    try:
        for i, (chunk, emb) in enumerate(zip(chunks, embeddings)):
            vec = str(emb.tolist())
            await conn.execute(
                f"INSERT INTO document_chunks (id, document_id, chunk_index, page_number, content, embedding) "
                f"VALUES ($1, $2, $3, $4, $5, '{vec}'::vector)",
                str(uuid.uuid4()), document_id, i, chunk["page_number"], chunk["content"],
            )
    finally:
        await conn.close()


async def similarity_search(query: str, top_k: int = 5) -> list[dict]:
    emb = model.encode([query])[0]
    vec = str(emb.tolist())
    conn = await _conn()
    try:
        
        rows = await conn.fetch(
            f"SELECT DISTINCT ON (dc.document_id, dc.page_number) dc.document_id, dc.page_number, dc.content, "
            f"d.filename, 1 - (dc.embedding <=> '{vec}'::vector) AS similarity "
            f"FROM document_chunks dc JOIN app.documents d ON d.id = dc.document_id "
            f"ORDER BY dc.document_id, dc.page_number, dc.embedding <=> '{vec}'::vector"
        )
        results = sorted([dict(r) for r in rows], key=lambda x: x["similarity"], reverse=True)
        return results[:top_k]
    finally:
        await conn.close()
