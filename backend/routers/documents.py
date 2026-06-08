import httpx
from fastapi import APIRouter, File, HTTPException, UploadFile

from config import settings

router = APIRouter()


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files allowed")

    contents = await file.read()

    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            f"{settings.MCP_SERVER_URL}/embed",
            files={"file": (file.filename, contents, "application/pdf")},
        )
        if response.status_code != 200:
            raise HTTPException(status_code=500, detail="Failed to embed document")
        return response.json()


@router.get("/")
async def get_documents():
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{settings.MCP_SERVER_URL}/documents")
        if response.status_code != 200:
            raise HTTPException(status_code=500, detail="Failed to get documents")
        return response.json()


@router.delete("/{document_id}")
async def delete_document(document_id: str):
    async with httpx.AsyncClient() as client:
        response = await client.delete(
            f"{settings.MCP_SERVER_URL}/documents/{document_id}"
        )
        if response.status_code != 200:
            raise HTTPException(status_code=500, detail="Failed to delete document")
        return response.json()