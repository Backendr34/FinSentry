"""
IntelliCredit – FastAPI Backend Entry Point
==========================================
Run with: uvicorn main:app --reload --port 8000
"""
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from api.routes import upload, analyze, research, score, loan, cam

app = FastAPI(
    title="IntelliCredit API",
    description="AI-Powered Corporate Credit Appraisal Engine",
    version="1.0.0",
)

# ── CORS ──────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ───────────────────────────────────────────────────────────────
app.include_router(upload.router,   prefix="/api")
app.include_router(analyze.router,  prefix="/api")
app.include_router(research.router, prefix="/api")
app.include_router(score.router,    prefix="/api")
app.include_router(loan.router,     prefix="/api")
app.include_router(cam.router,      prefix="/api")

# ── Serve generated PDFs ─────────────────────────────────────────────────
os.makedirs("generated_cams", exist_ok=True)
os.makedirs("uploads",        exist_ok=True)
app.mount("/files", StaticFiles(directory="generated_cams"), name="files")


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "IntelliCredit API v1.0.0"}
