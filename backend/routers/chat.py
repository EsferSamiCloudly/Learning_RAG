import httpx
from fastapi import APIRouter,HTTPException
from pydantic import BaseModel
from config import settings
router=APIRouter()

class SessionRequest(BaseModel):
    title: str | None=None

class MessageRequest(BaseModel):
    session_id: str
    message: str


@router.post("/sessions")
async def create_session(request: SessionRequest):
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{settings.MCP_SERVER_URL}/sessions",
            json={"title": request.title},
        )
        if response.status_code != 200:
            raise HTTPException(status_code=500, detail="Failed to create session")
        return response.json()


@router.get("/sessions")
async def get_sessions():
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{settings.MCP_SERVER_URL}/sessions")
        if response.status_code != 200:
            raise HTTPException(status_code=500, detail="Failed to get sessions")
        return response.json()


@router.get("/sessions/{session_id}")
async def get_session(session_id: str):
    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{settings.MCP_SERVER_URL}/sessions/{session_id}"
        )
        if response.status_code != 200:
            raise HTTPException(status_code=500, detail="Session not found")
        return response.json()


@router.post("/sessions/{session_id}/message")
async def send_message(session_id: str, request: MessageRequest):
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            f"{settings.MCP_SERVER_URL}/chat",
            json={
                "session_id": session_id,
                "message": request.message,
            },
        )
        if response.status_code != 200:
            raise HTTPException(status_code=500, detail="Failed to get response")
        return response.json()


@router.delete("/sessions/{session_id}")
async def delete_session(session_id: str):
    async with httpx.AsyncClient() as client:
        response = await client.delete(
            f"{settings.MCP_SERVER_URL}/sessions/{session_id}"
        )
        if response.status_code != 200:
            raise HTTPException(status_code=500, detail="Failed to delete session")
        return response.json()
