from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException

from ..core.config import get_settings
from ..models import (
    CreatePetRequest,
    InteractionRequest,
    InteractionResult,
    MemoryResponse,
    PetRecord,
    PetView,
    SessionsResponse,
    TickRequest,
    UpdatePetProfileRequest,
    VersionSummary,
    VersionsResponse,
    WakeResult,
)
from ..services.llm_client import try_generate_runtime_response
from ..services.simulation import apply_offline_decay, apply_tick, build_state_view, create_default_record, simulate_interaction, wake_pet
from ..services.state_store import StateStore

router = APIRouter(prefix="/api/pet", tags=["pet"])
settings = get_settings()
store = StateStore.from_settings(settings)


def _load_record() -> PetRecord:
    return store.load()


def _save(record: PetRecord) -> None:
    store.save(record)


@router.post("/create", response_model=PetView)
async def create_pet(payload: CreatePetRequest) -> PetView:
    record = create_default_record(
        payload.pet_name,
        payload.player_name,
        player_role=payload.player_role,
        business_role=payload.business_role,
        company_name=payload.company_name,
        project_name=payload.project_name,
        body_color=payload.body_color,
        eye_shape=payload.eye_shape,
        profile_completed=True,
    )
    _save(record)
    return build_state_view(record)


@router.get("/state", response_model=PetView)
async def get_state() -> PetView:
    record = _load_record()
    return build_state_view(record)


@router.post("/wake", response_model=WakeResult)
async def wake() -> WakeResult:
    record = _load_record()
    view, wake_response, offline_minutes, first_run = wake_pet(record)
    _save(record)
    return WakeResult(
        session_id=view.session_id,
        session_started_at=view.session_started_at,
        state=view.state,
        derived=view.derived,
        recent_events=view.recent_events,
        wake_response=wake_response,
        offline_minutes=offline_minutes,
        first_run=first_run,
    )


@router.post("/tick", response_model=PetView)
async def tick(payload: TickRequest | None = None) -> PetView:
    record = _load_record()
    result = apply_tick(record, minutes_elapsed=(payload.minutes_elapsed if payload else None))
    _save(record)
    return result


@router.get("/memory", response_model=MemoryResponse)
async def get_memory() -> MemoryResponse:
    record = _load_record()
    return MemoryResponse(summary=record.state.memory_summary, recent_events=record.events[-12:])


@router.post("/profile", response_model=PetView)
async def update_profile(payload: UpdatePetProfileRequest) -> PetView:
    record = _load_record()
    state = record.state
    state.pet_name = payload.pet_name
    state.player_name = payload.player_name
    state.player_role = payload.player_role
    state.business_role = payload.business_role
    state.company_name = payload.company_name
    state.project_name = payload.project_name
    state.body_color = payload.body_color
    state.eye_shape = payload.eye_shape
    state.profile_completed = True
    _save(record)
    return build_state_view(record)


@router.get("/sessions", response_model=SessionsResponse)
async def list_sessions() -> SessionsResponse:
    record = _load_record()
    _save(record)
    return SessionsResponse(current_session_id=record.session_id, sessions=store.list_sessions())


@router.post("/sessions/{session_id}/load", response_model=PetView)
async def load_session(session_id: str) -> PetView:
    try:
        record = store.load_session(session_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Session not found") from exc
    return build_state_view(record)


@router.get("/versions", response_model=VersionsResponse)
async def list_versions() -> VersionsResponse:
    return VersionsResponse(versions=store.list_versions())


@router.post("/versions", response_model=VersionSummary)
async def save_version() -> VersionSummary:
    record = _load_record()
    _save(record)
    return store.save_version(record)


@router.post("/versions/{version_id}/load", response_model=PetView)
async def load_version(version_id: str) -> PetView:
    try:
        record = store.load_version(version_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Version not found") from exc
    return build_state_view(record)


@router.post("/sleep", response_model=InteractionResult)
async def sleep() -> InteractionResult:
    return await interact(InteractionRequest(action_type="sleep"))


@router.post("/learn", response_model=InteractionResult)
async def learn() -> InteractionResult:
    return await interact(InteractionRequest(action_type="learn", item_id="flash_card", item_label="Flash Card"))


@router.post("/play", response_model=InteractionResult)
async def play() -> InteractionResult:
    return await interact(InteractionRequest(action_type="play", item_id="toy_block", item_label="Toy Block"))


@router.post("/interact", response_model=InteractionResult)
async def interact(payload: InteractionRequest) -> InteractionResult:
    record = _load_record()
    now = datetime.now(timezone.utc)
    elapsed = max(0, int((now - record.state.last_seen_at).total_seconds() // 60))
    apply_offline_decay(record, elapsed, now=now)

    if record.state.life_state.value == "dead":
        maybe_llm_response = None
        used_model = None
    elif settings.ollama_enabled:
        view = build_state_view(record)
        used_model = payload.ollama_model or settings.ollama_model
        maybe_llm_response = await try_generate_runtime_response(settings, view, payload, model=used_model)
    elif payload.use_ollama or payload.ollama_model:
        view = build_state_view(record)
        used_model = payload.ollama_model or settings.ollama_model
        maybe_llm_response = await try_generate_runtime_response(settings, view, payload, model=used_model, force=True)
    else:
        maybe_llm_response = None
        used_model = None

    result = simulate_interaction(record, payload, now=now)
    if maybe_llm_response is not None:
        result.response = maybe_llm_response
        result.response_source = "ollama"
        result.used_model = used_model

    _save(record)
    return result


@router.post("/reset", response_model=PetView)
async def reset_pet(payload: CreatePetRequest) -> PetView:
    record = create_default_record(
        payload.pet_name,
        payload.player_name,
        player_role=payload.player_role,
        business_role=payload.business_role,
        company_name=payload.company_name,
        project_name=payload.project_name,
        body_color=payload.body_color,
        eye_shape=payload.eye_shape,
        profile_completed=True,
    )
    _save(record)
    return build_state_view(record)
