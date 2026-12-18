
import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.health import router as health_router
from app.routes.audio import router as audio_router
from app.routes.recipes import router as recipes_router
from app.routes.auth import router as auth_router
from app.routes.cooking import router as cooking_router
from app.routes.images import router as images_router


app = FastAPI(
    title="Andaaz Se API",
    description=(
        "AI-powered multilingual traditional Indian "
        "recipe preservation platform"
    ),
    version="1.0.0"
)

default_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "http://localhost:4173",
    "http://127.0.0.1:4173",
]
extra_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "").split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(dict.fromkeys(default_origins + extra_origins)),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(health_router)
app.include_router(auth_router)
app.include_router(audio_router)
app.include_router(images_router)
app.include_router(recipes_router)
app.include_router(cooking_router)


@app.get("/")
def root():
    return {
        "project": "Andaaz Se",
        "message": "Backend is running successfully!",
        "status": "online"
    }
