from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field


class BasePetModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class GrowthStage(str, Enum):
    egg = "Egg"
    infant = "Infant"
    toddler = "Toddler"
    learner = "Learner"
    companion = "Companion"
    sage_companion = "Sage Companion"
    elder_companion = "Elder Companion"
    ancient_companion = "Ancient Companion"
    cosmic_companion = "Cosmic Companion"


class LifeState(str, Enum):
    alive = "alive"
    dead = "dead"


class ActionType(str, Enum):
    feed = "feed"
    sleep = "sleep"
    clean = "clean"
    learn = "learn"
    play = "play"
    pat = "pat"
    talk = "talk"
    use_item = "use_item"


class Emotion(str, Enum):
    neutral = "neutral"
    happy = "happy"
    content = "content"
    excited = "excited"
    sleepy = "sleepy"
    sad = "sad"
    curious = "curious"
    proud = "proud"
    shy = "shy"
    sick = "sick"
    upset = "upset"


class Animation(str, Enum):
    idle = "idle"
    blink = "blink"
    hop = "hop"
    talk = "talk"
    nod = "nod"
    gesture = "gesture"
    happy_bounce = "happy_bounce"
    drink_milk = "drink_milk"
    drink = "drink"
    eat = "eat"
    sleep = "sleep"
    clean = "clean"
    bathe = "bathe"
    study = "study"
    focus = "focus"
    play = "play"
    smoke = "smoke"
    cigar = "cigar"
    breathe = "breathe"
    thinking = "thinking"
    responding = "responding"
    crave = "crave"
    evolve = "evolve"
    cuddle = "cuddle"
    refuse = "refuse"


class Intent(str, Enum):
    idle = "idle"
    consume_item = "consume_item"
    sleep = "sleep"
    learn = "learn"
    play = "play"
    clean = "clean"
    seek_affection = "seek_affection"
    celebrate = "celebrate"
    refuse_action = "refuse_action"


class NeedHint(str, Enum):
    none = "none"
    food = "food"
    sleep = "sleep"
    hygiene = "hygiene"
    play = "play"
    learning = "learning"
    affection = "affection"
    craving = "craving"


class SafeStateComment(str, Enum):
    ok = "ok"
    feeding_success = "feeding_success"
    sleeping_success = "sleeping_success"
    cleaning_success = "cleaning_success"
    learning_success = "learning_success"
    invalid_stage_item = "invalid_stage_item"
    overfed = "overfed"
    too_tired = "too_tired"
    not_hungry = "not_hungry"
    fallback = "fallback"


class PetState(BasePetModel):
    pet_id: str = Field(default_factory=lambda: f"pet_{uuid4().hex[:12]}")
    pet_name: str = "Byteling"
    species: Literal["Byteling"] = "Byteling"
    player_name: str = "Player"
    player_role: str = "caregiver"
    business_role: str = "CEO"
    company_name: str = "Qbit"
    project_name: str = "Project Hatchling"
    body_color: str = "#ffc857"
    eye_shape: Literal["round", "sleepy", "spark", "soft"] = "round"
    profile_completed: bool = False
    growth_stage: GrowthStage = GrowthStage.egg
    level: int = Field(default=1, ge=1)
    xp: int = Field(default=0, ge=0)
    hunger: int = Field(default=35, ge=0, le=100)
    energy: int = Field(default=80, ge=0, le=100)
    hygiene: int = Field(default=100, ge=0, le=100)
    curiosity: int = Field(default=20, ge=0, le=100)
    mood: int = Field(default=70, ge=0, le=100)
    trust: int = Field(default=0, ge=0, le=100)
    health: int = Field(default=95, ge=0, le=100)
    focus: int = Field(default=20, ge=0, le=100)
    coffee_tolerance: int = Field(default=0, ge=0, le=100)
    smoke_dependency: int = Field(default=0, ge=0, le=100)
    vocabulary_level: int = Field(default=0, ge=0)
    knowledge_level: int = Field(default=0, ge=0)
    bond_level: int = Field(default=0, ge=0)
    current_room: str = "Nursery"
    unlocked_skills: list[str] = Field(default_factory=list)
    unlocked_items: list[str] = Field(default_factory=list)
    memory_summary: str = "A new hatchling is waiting to meet its person."
    last_seen_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    last_care_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    last_smoke_break_at: datetime | None = None
    attention_prompt_level: int = Field(default=0, ge=0, le=4)
    life_state: LifeState = LifeState.alive
    died_at: datetime | None = None
    death_reason: str | None = None


class PetEvent(BasePetModel):
    event_id: str = Field(default_factory=lambda: f"event_{uuid4().hex[:12]}")
    kind: str
    title: str
    detail: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class PetDerivedState(BasePetModel):
    dominant_need: NeedHint = NeedHint.none
    is_sleepy: bool = False
    is_hungry: bool = False
    is_dirty: bool = False
    is_ready_to_evolve: bool = False
    temperament: str = "balanced"
    xp_to_next_level: int = 25
    next_growth_stage: GrowthStage = GrowthStage.egg
    stage_progress: float = 0.0
    is_dead: bool = False
    needs_attention: bool = False
    attention_minutes: int = 0
    care_status: Literal["steady", "calling", "urgent", "critical", "dead"] = "steady"
    growth_variant: str = "egg-1"
    visual_scale: float = 1.0
    visual_emotion: Emotion = Emotion.neutral
    visual_animation: Animation = Animation.idle
    body_traits: list[str] = Field(default_factory=list)
    craving_minutes: int = 0
    is_hooked: bool = False


class PetResponse(BasePetModel):
    speech: str
    emotion: Emotion
    animation: Animation
    intent: Intent
    need_hint: NeedHint
    memory_note: str
    safe_state_comment: SafeStateComment


class PetRecord(BasePetModel):
    session_id: str = Field(default_factory=lambda: f"session_{uuid4().hex[:12]}")
    session_started_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    state: PetState
    events: list[PetEvent] = Field(default_factory=list)
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class PetView(BasePetModel):
    session_id: str
    session_started_at: datetime
    state: PetState
    derived: PetDerivedState
    recent_events: list[PetEvent] = Field(default_factory=list)


class WakeResult(PetView):
    wake_response: "PetResponse | None" = None
    offline_minutes: int = Field(default=0, ge=0)
    first_run: bool = False


class InteractionResult(PetView):
    response: PetResponse
    primary_event: PetEvent | None = None
    response_source: Literal["deterministic", "ollama"] = "deterministic"
    used_model: str | None = None


class CreatePetRequest(BasePetModel):
    pet_name: str = Field(min_length=1, max_length=32)
    player_name: str = Field(min_length=1, max_length=32)
    player_role: str = Field(default="caregiver", min_length=1, max_length=40)
    business_role: str = Field(default="CEO", min_length=1, max_length=48)
    company_name: str = Field(default="Qbit", min_length=1, max_length=64)
    project_name: str = Field(default="Project Hatchling", min_length=1, max_length=64)
    body_color: str = Field(default="#ffc857", pattern=r"^#[0-9A-Fa-f]{6}$")
    eye_shape: Literal["round", "sleepy", "spark", "soft"] = "round"


class UpdatePetProfileRequest(BasePetModel):
    pet_name: str = Field(min_length=1, max_length=32)
    player_name: str = Field(min_length=1, max_length=32)
    player_role: str = Field(default="caregiver", min_length=1, max_length=40)
    business_role: str = Field(default="CEO", min_length=1, max_length=48)
    company_name: str = Field(default="Qbit", min_length=1, max_length=64)
    project_name: str = Field(default="Project Hatchling", min_length=1, max_length=64)
    body_color: str = Field(default="#ffc857", pattern=r"^#[0-9A-Fa-f]{6}$")
    eye_shape: Literal["round", "sleepy", "spark", "soft"] = "round"


class TickRequest(BasePetModel):
    minutes_elapsed: int | None = Field(default=None, ge=0)


class MemoryResponse(BasePetModel):
    summary: str
    recent_events: list[PetEvent] = Field(default_factory=list)


class InteractionRequest(BasePetModel):
    action_type: ActionType
    item_id: str | None = Field(default=None, max_length=64)
    item_label: str | None = Field(default=None, max_length=64)
    interaction_text: str | None = Field(default=None, max_length=160)
    use_ollama: bool = False
    ollama_model: str | None = Field(default=None, max_length=128)


class DebugLLMRequest(BasePetModel):
    state: PetState
    interaction: InteractionRequest
    recent_events: list[PetEvent] = Field(default_factory=list)


class DebugTimeJumpRequest(BasePetModel):
    minutes_without_care: int = Field(ge=0, le=7 * 24 * 60)


class DebugHealthResponse(BasePetModel):
    ok: bool = True
    storage_path: str
    ollama_enabled: bool
    ollama_model: str
    ollama_base_url: str
    ollama_timeout_seconds: float
    last_event_count: int = 0


class SessionSummary(BasePetModel):
    session_id: str
    pet_name: str
    player_name: str
    growth_stage: GrowthStage
    level: int
    life_state: LifeState
    updated_at: datetime


class SessionsResponse(BasePetModel):
    current_session_id: str
    sessions: list[SessionSummary] = Field(default_factory=list)


class VersionSummary(BasePetModel):
    version_id: str
    session_id: str
    pet_name: str
    level: int
    growth_stage: GrowthStage
    life_state: LifeState
    saved_at: datetime


class VersionsResponse(BasePetModel):
    versions: list[VersionSummary] = Field(default_factory=list)


class CodeGrowthEdit(BasePetModel):
    path: str = Field(min_length=1, max_length=260)
    mode: Literal["replace", "append"] = "replace"
    find: str | None = Field(default=None, max_length=8000)
    replace: str = Field(min_length=1, max_length=16000)
    reason: str = Field(default="", max_length=320)


class CodeGrowthProposal(BasePetModel):
    proposal_id: str = Field(default_factory=lambda: f"growth_{uuid4().hex[:12]}")
    title: str = Field(min_length=1, max_length=120)
    summary: str = Field(min_length=1, max_length=600)
    rationale: str = Field(default="", max_length=1200)
    goal: str = Field(default="", max_length=500)
    source: Literal["ollama", "fallback"] = "fallback"
    model: str | None = Field(default=None, max_length=128)
    status: Literal["drafted", "applied", "failed"] = "drafted"
    edits: list[CodeGrowthEdit] = Field(default_factory=list, max_length=6)
    checks: list[str] = Field(default_factory=list, max_length=8)
    risks: list[str] = Field(default_factory=list, max_length=8)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    applied_at: datetime | None = None
    error: str | None = Field(default=None, max_length=1000)


class CodeGrowthRequest(BasePetModel):
    goal: str = Field(default="Find one small, reversible way for Byteling to grow the project code.", max_length=500)
    ollama_model: str | None = Field(default=None, max_length=128)
    allow_fallback: bool = True
    include_files: list[str] = Field(default_factory=list, max_length=12)


class CodeGrowthApplyResult(BasePetModel):
    proposal: CodeGrowthProposal
    applied_paths: list[str] = Field(default_factory=list)
    backup_paths: list[str] = Field(default_factory=list)


class CodeGrowthListResponse(BasePetModel):
    proposals: list[CodeGrowthProposal] = Field(default_factory=list)


class OllamaModelInfo(BasePetModel):
    name: str
    source: Literal["local", "cloud"] = "local"
    family: str | None = None
    parameter_size: str | None = None
    quantization_level: str | None = None
    size_bytes: int | None = None
    remote_host: str | None = None


class OllamaModelsResponse(BasePetModel):
    ok: bool = True
    default_model: str
    models: list[OllamaModelInfo] = Field(default_factory=list)
    error: str | None = None
