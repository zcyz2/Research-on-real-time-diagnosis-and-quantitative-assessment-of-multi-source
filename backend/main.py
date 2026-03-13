from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import diagnosis

app = FastAPI(title="Plant Stress Diagnosis API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

app.include_router(diagnosis.router, prefix="/api/v1")

# 增加请求体大小限制到 50MB
import uvicorn
uvicorn.Config.max_body_size = 50 * 1024 * 1024
