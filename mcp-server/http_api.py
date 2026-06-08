import uuid

import asyncpg
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from langchain_core.messages import AIMessage, HumanMessage
from pydantic import BaseModel

from config import settings
from graphs.chatbot_graph import chat_graph
from utils.pdf_parser import parse_pdf
from utils.text_splitter import split_pages
from utils.vector_store import similarity_search, store_chunks

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

INSERT_SESSION  = "INSERT INTO app.chat_sessions (id, title) VALUES ($1, $2)"
INSERT_MESSAGE  = "INSERT INTO app.chat_messages (id, session_id, role, content) VALUES ($1, $2, $3, $4)"
INSERT_DOCUMENT = "INSERT INTO app.documents (id, filename) VALUES ($1, $2)"
GET_HISTORY     = "SELECT role, content FROM app.chat_messages WHERE session_id = $1 ORDER BY created_at ASC"
GET_MESSAGES    = "SELECT * FROM app.chat_messages WHERE session_id = $1 ORDER BY created_at ASC"


class SessionRequest(BaseModel):
    title: str | None = None

class ChatRequest(BaseModel):
    session_id: str
    message: str


async def get_conn():
    return await asyncpg.connect(settings.DATABASE_URL)

async def db_execute(sql, *args):
    conn = await get_conn()
    try:
        await conn.execute(sql, *args)
    finally:
        await conn.close()

async def db_fetch(sql, *args):
    conn = await get_conn()
    try:
        return [dict(row) for row in await conn.fetch(sql, *args)]
    finally:
        await conn.close()


# sessions 

@app.post("/sessions")
async def create_session(request: SessionRequest):
    sid = str(uuid.uuid4())
    title = request.title or "New Chat"
    await db_execute(INSERT_SESSION, sid, title)
    return {"session_id": sid, "title": title}

@app.get("/sessions")
async def get_sessions():
    return await db_fetch("SELECT * FROM app.chat_sessions ORDER BY created_at DESC")

@app.get("/sessions/{session_id}")
async def get_session(session_id: str):
    conn = await get_conn()
    try:
        session = await conn.fetchrow("SELECT * FROM app.chat_sessions WHERE id = $1", session_id)
        if not session:
            raise HTTPException(status_code=404, detail="Session not found")
        messages = await conn.fetch(GET_MESSAGES, session_id)
        return {"session": dict(session), "messages": [dict(m) for m in messages]}
    finally:
        await conn.close()

@app.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    await db_execute("DELETE FROM app.chat_sessions WHERE id = $1", session_id)
    return {"deleted": session_id}


# chat

@app.post("/chat")
async def chat(request: ChatRequest):
    rows = await db_fetch(GET_HISTORY, request.session_id)
    history = [HumanMessage(content=r["content"]) if r["role"] == "user" else AIMessage(content=r["content"]) for r in rows]

    chunks = await similarity_search(request.message, top_k=10)
    user_message = request.message
    if chunks:
        context = "\n\n".join(f"[{c.get('filename','doc')} | Page {c['page_number']}]: {c['content']}" for c in chunks)
        user_message = f"Context from document:\n{context}\n\nQuestion: {request.message}"

    history.append(HumanMessage(content=user_message))
    ai_response = chat_graph.invoke({"messages": history, "response": ""})["response"]

    await db_execute(INSERT_MESSAGE, str(uuid.uuid4()), request.session_id, "user", request.message)
    await db_execute(INSERT_MESSAGE, str(uuid.uuid4()), request.session_id, "assistant", ai_response)

    return {"response": ai_response}


# documents 

@app.post("/embed")
async def embed_document(file: UploadFile = File(...)):
    document_id = str(uuid.uuid4())
    await db_execute(INSERT_DOCUMENT, document_id, file.filename)

    chunks = split_pages(parse_pdf(await file.read()))
    await store_chunks(document_id, chunks)

    await db_execute("UPDATE app.documents SET embed_status = 'done' WHERE id = $1", document_id)
    return {"document_id": document_id, "filename": file.filename, "chunks": len(chunks)}

@app.get("/documents")
async def get_documents():
    return await db_fetch("SELECT * FROM app.documents ORDER BY created_at DESC")

@app.delete("/documents/{document_id}")
async def delete_document(document_id: str):
    await db_execute("DELETE FROM app.documents WHERE id = $1", document_id)
    return {"deleted": document_id}
