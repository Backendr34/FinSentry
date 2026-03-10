"""
Upload Route – POST /api/upload
Accepts a PDF file upload, saves it, and returns a document_id.
"""
import os
import uuid
import shutil
from fastapi import APIRouter, UploadFile, File, HTTPException
from dotenv import load_dotenv
from models.schemas import UploadResponse

load_dotenv()
router = APIRouter(tags=["Upload"])

UPLOAD_DIR   = os.getenv("UPLOAD_DIR", "uploads")
MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", 50))


@router.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """
    Upload a PDF document for processing.
    Saves to disk and returns a unique document_id.
    """
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    # Size check
    content = await file.read()
    if len(content) > MAX_UPLOAD_MB * 1024 * 1024:
        raise HTTPException(status_code=413, detail=f"File exceeds {MAX_UPLOAD_MB} MB limit")

    os.makedirs(UPLOAD_DIR, exist_ok=True)
    doc_id   = str(uuid.uuid4())
    save_path = os.path.join(UPLOAD_DIR, f"{doc_id}.pdf")

    with open(save_path, "wb") as f:
        f.write(content)

    # Quick page count using PyMuPDF
    page_count = 1
    try:
        import fitz
        doc = fitz.open(save_path)
        page_count = doc.page_count
        doc.close()
    except Exception:
        pass

    return UploadResponse(
        document_id=doc_id,
        filename=file.filename,
        pages=page_count,
        message="Document uploaded successfully",
    )
