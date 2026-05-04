from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .core.config import get_settings
from .routes.debug import router as debug_router
from .routes.growth import router as growth_router
from .routes.pet import router as pet_router, store


settings = get_settings()

app = FastAPI(title="Project Hatchling API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(pet_router)
app.include_router(debug_router)
app.include_router(growth_router)


@app.on_event("startup")
async def _startup() -> None:
    store.load()


@app.get("/")
async def root() -> dict[str, str]:
    return {"name": "Project Hatchling API", "status": "ok"}
