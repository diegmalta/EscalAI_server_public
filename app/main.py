#./venv/Scripts/Activate.ps1
#uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
#ngrok http 8000
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db
from app.routers import auth, requests, engajamento, exercicios, areas_corporais


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title="Escala API", lifespan=lifespan)

# Configuração de CORS com variável de ambiente
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000")
origins_list = [origin.strip() for origin in ALLOWED_ORIGINS.split(",")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(requests.router)
app.include_router(engajamento.router)
app.include_router(exercicios.router)
app.include_router(areas_corporais.router)