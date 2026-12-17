
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.health import router as health_router
from app.routes.audio import router as audio_router
from app.routes.recipes import router as recipes_router


app = FastAPI(
    title="Andaaz Se API",
    description=(
        "AI-powered multilingual traditional Indian "
        "recipe preservation platform"
    ),
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(health_router)
app.include_router(audio_router)
app.include_router(recipes_router)


@app.get("/")
def root():
    return {
        "project": "Andaaz Se",
        "message": "Backend is running successfully!",
        "status": "online"
    }
