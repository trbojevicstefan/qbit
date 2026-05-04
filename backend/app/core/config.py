from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import os


def _parse_bool(raw: str | None, default: bool = False) -> bool:
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _parse_csv(raw: str | None, default: list[str]) -> list[str]:
    if raw is None or not raw.strip():
        return default
    return [part.strip() for part in raw.split(",") if part.strip()]


@dataclass(frozen=True, slots=True)
class Settings:
    repo_root: Path
    data_dir: Path
    saves_dir: Path
    backups_dir: Path
    logs_dir: Path
    storage_path: Path
    prompts_dir: Path
    schemas_dir: Path
    llm_failure_log_path: Path
    ollama_base_url: str
    ollama_model: str
    ollama_enabled: bool
    ollama_timeout_seconds: float
    cors_origins: list[str]
    experimental_growth: bool
    legacy_rituals: bool


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    repo_root = Path(__file__).resolve().parents[3]
    data_dir = repo_root / "data"
    saves_dir = data_dir / "saves"
    backups_dir = data_dir / "backups"
    logs_dir = data_dir / "logs"
    storage_path = repo_root / os.getenv("PET_STORAGE_PATH", "data/saves/pet_record.json")
    prompts_dir = repo_root / "prompts"
    schemas_dir = repo_root / "schemas"

    return Settings(
        repo_root=repo_root,
        data_dir=data_dir,
        saves_dir=saves_dir,
        backups_dir=backups_dir,
        logs_dir=logs_dir,
        storage_path=storage_path,
        prompts_dir=prompts_dir,
        schemas_dir=schemas_dir,
        llm_failure_log_path=repo_root / os.getenv("LLM_FAILURE_LOG_PATH", "data/logs/llm_runtime_failures.jsonl"),
        ollama_base_url=os.getenv("OLLAMA_BASE_URL", "http://localhost:11434"),
        ollama_model=os.getenv("OLLAMA_MODEL", "hatchling-qwen:latest"),
        ollama_enabled=_parse_bool(os.getenv("OLLAMA_ENABLED"), default=False),
        ollama_timeout_seconds=float(os.getenv("OLLAMA_TIMEOUT_SECONDS", "15")),
        cors_origins=_parse_csv(os.getenv("BACKEND_CORS_ORIGINS"), ["http://localhost:5173"]),
        experimental_growth=_parse_bool(os.getenv("EXPERIMENTAL_GROWTH"), default=False),
        legacy_rituals=_parse_bool(os.getenv("LEGACY_RITUALS"), default=False),
    )
