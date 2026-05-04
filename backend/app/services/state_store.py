from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
import json
from pathlib import Path
from shutil import copy2
from threading import RLock

from pydantic import ValidationError

from ..core.config import Settings
from ..models import PetRecord, PetState, SessionSummary, VersionSummary
from .simulation import create_default_record, normalize_record_for_prd


def _utc_stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def _parse_version_stamp(stem: str, fallback: datetime) -> datetime:
    for stamp in reversed(stem.split("-")):
        for date_format in ("%Y%m%dT%H%M%SZ", "%Y%m%dT%H%M%S%fZ"):
            try:
                return datetime.strptime(stamp, date_format).replace(tzinfo=timezone.utc)
            except ValueError:
                continue
    return fallback


@dataclass(slots=True)
class StateStore:
    storage_path: Path
    backups_dir: Path
    sessions_dir: Path
    versions_dir: Path
    _lock: RLock = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self.backups_dir.mkdir(parents=True, exist_ok=True)
        self.sessions_dir.mkdir(parents=True, exist_ok=True)
        self.versions_dir.mkdir(parents=True, exist_ok=True)
        self._lock = RLock()

    @classmethod
    def from_settings(cls, settings: Settings) -> "StateStore":
        return cls(
            storage_path=settings.storage_path,
            backups_dir=settings.backups_dir,
            sessions_dir=settings.data_dir / "sessions",
            versions_dir=settings.data_dir / "versions",
        )

    def load(self, default_pet_name: str = "Byteling", default_player_name: str = "Player") -> PetRecord:
        with self._lock:
            if not self.storage_path.exists():
                record = create_default_record(default_pet_name, default_player_name)
                self.save(record)
                return record

            try:
                raw = self.storage_path.read_text(encoding="utf-8")
                data = json.loads(raw)
                return normalize_record_for_prd(PetRecord.model_validate(data))
            except (json.JSONDecodeError, ValidationError, ValueError):
                backup_name = f"corrupt-{_utc_stamp()}{self.storage_path.suffix}"
                copy2(self.storage_path, self.backups_dir / backup_name)
                record = create_default_record(default_pet_name, default_player_name)
                self.save(record)
                return record

    def save(self, record: PetRecord) -> None:
        with self._lock:
            normalize_record_for_prd(record)
            payload = json.dumps(record.model_dump(mode="json"), indent=2, ensure_ascii=True)
            temp_path = self.storage_path.with_suffix(self.storage_path.suffix + ".tmp")
            temp_path.write_text(payload, encoding="utf-8")

            if self.storage_path.exists():
                backup_name = f"{self.storage_path.stem}-{_utc_stamp()}{self.storage_path.suffix}"
                copy2(self.storage_path, self.backups_dir / backup_name)

            temp_path.replace(self.storage_path)
            self._save_session_snapshot(record)

    def replace_state(self, state: PetState, events: list | None = None) -> PetRecord:
        record = PetRecord(state=state, events=list(events or []))
        self.save(record)
        return record

    def _session_path(self, session_id: str) -> Path:
        safe_id = "".join(char for char in session_id if char.isalnum() or char in {"_", "-"})
        return self.sessions_dir / f"{safe_id}.json"

    def _save_session_snapshot(self, record: PetRecord) -> None:
        payload = json.dumps(record.model_dump(mode="json"), indent=2, ensure_ascii=True)
        self._session_path(record.session_id).write_text(payload, encoding="utf-8")

    def list_sessions(self) -> list[SessionSummary]:
        summaries: list[SessionSummary] = []
        with self._lock:
            for path in self.sessions_dir.glob("session_*.json"):
                try:
                    record = normalize_record_for_prd(PetRecord.model_validate(json.loads(path.read_text(encoding="utf-8"))))
                except (json.JSONDecodeError, ValidationError, ValueError):
                    continue
                summaries.append(
                    SessionSummary(
                        session_id=record.session_id,
                        pet_name=record.state.pet_name,
                        player_name=record.state.player_name,
                        growth_stage=record.state.growth_stage,
                        level=record.state.level,
                        life_state=record.state.life_state,
                        updated_at=record.updated_at,
                    )
                )
        return sorted(summaries, key=lambda summary: summary.updated_at, reverse=True)

    def load_session(self, session_id: str) -> PetRecord:
        with self._lock:
            path = self._session_path(session_id)
            raw = path.read_text(encoding="utf-8")
            record = normalize_record_for_prd(PetRecord.model_validate(json.loads(raw)))
            self.save(record)
            return record

    def _version_path(self, version_id: str) -> Path:
        safe_id = "".join(char for char in version_id if char.isalnum() or char in {"_", "-"})
        return self.versions_dir / f"{safe_id}.json"

    def save_version(self, record: PetRecord) -> VersionSummary:
        with self._lock:
            saved_at = datetime.now(timezone.utc)
            base_version_id = f"{record.session_id}-{saved_at.strftime('%Y%m%dT%H%M%S%fZ')}"
            version_id = base_version_id
            counter = 1
            while self._version_path(version_id).exists():
                counter += 1
                version_id = f"{base_version_id}-{counter}"
            normalize_record_for_prd(record)
            payload = json.dumps(record.model_dump(mode="json"), indent=2, ensure_ascii=True)
            self._version_path(version_id).write_text(payload, encoding="utf-8")
            return VersionSummary(
                version_id=version_id,
                session_id=record.session_id,
                pet_name=record.state.pet_name,
                level=record.state.level,
                growth_stage=record.state.growth_stage,
                life_state=record.state.life_state,
                saved_at=saved_at,
            )

    def load_version(self, version_id: str) -> PetRecord:
        with self._lock:
            path = self._version_path(version_id)
            raw = path.read_text(encoding="utf-8")
            record = normalize_record_for_prd(PetRecord.model_validate(json.loads(raw)))
            self.save(record)
            return record

    def list_versions(self) -> list[VersionSummary]:
        versions: list[VersionSummary] = []
        with self._lock:
            for path in self.versions_dir.glob("session_*.json"):
                try:
                    record = normalize_record_for_prd(PetRecord.model_validate(json.loads(path.read_text(encoding="utf-8"))))
                except (json.JSONDecodeError, ValidationError, ValueError):
                    continue
                stem = path.stem
                saved_at = _parse_version_stamp(stem, record.updated_at)
                versions.append(
                    VersionSummary(
                        version_id=stem,
                        session_id=record.session_id,
                        pet_name=record.state.pet_name,
                        level=record.state.level,
                        growth_stage=record.state.growth_stage,
                        life_state=record.state.life_state,
                        saved_at=saved_at,
                    )
                )
        return sorted(versions, key=lambda version: version.saved_at, reverse=True)
