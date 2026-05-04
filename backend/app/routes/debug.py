from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter

from ..core.config import get_settings
from ..models import DebugHealthResponse, DebugLLMRequest, DebugTimeJumpRequest, OllamaModelsResponse, PetView
from ..services.llm_client import list_ollama_models, try_generate_runtime_response
from ..services.simulation import apply_tick, build_state_view, simulate_interaction
from ..services.state_store import StateStore

router = APIRouter(prefix="/api/debug", tags=["debug"])
settings = get_settings()
store = StateStore.from_settings(settings)


@router.get("/health", response_model=DebugHealthResponse)
async def health() -> DebugHealthResponse:
    record = store.load()
    return DebugHealthResponse(
        storage_path=str(settings.storage_path),
        ollama_enabled=settings.ollama_enabled,
        ollama_model=settings.ollama_model,
        ollama_base_url=settings.ollama_base_url,
        ollama_timeout_seconds=settings.ollama_timeout_seconds,
        last_event_count=len(record.events),
    )


@router.get("/models", response_model=OllamaModelsResponse)
async def models() -> OllamaModelsResponse:
    return await list_ollama_models(settings)


@router.post("/time-jump", response_model=PetView)
async def time_jump(payload: DebugTimeJumpRequest) -> PetView:
    record = store.load()
    now = datetime.now(timezone.utc)
    elapsed = payload.minutes_without_care
    record.state.last_care_at = now - timedelta(minutes=elapsed)
    record.state.last_seen_at = now - timedelta(minutes=elapsed)
    view = apply_tick(record, minutes_elapsed=elapsed, now=now)
    store.save(record)
    return view


@router.post("/llm")
async def debug_llm(payload: DebugLLMRequest) -> dict[str, object]:
    view = build_state_view(store.load())
    model = payload.interaction.ollama_model
    response = await try_generate_runtime_response(settings, view, payload.interaction, model=model, force=payload.interaction.use_ollama or bool(model))
    if response is None:
        simulated = simulate_interaction(store.load(), payload.interaction)
        return {"response": simulated.response.model_dump(mode="json"), "source": "fallback"}
    return {"response": response.model_dump(mode="json"), "source": "ollama"}
