from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

from app.services.simulation import create_default_record
from app.services.state_store import StateStore, _parse_version_stamp


def make_store(root: Path) -> StateStore:
    return StateStore(
        storage_path=root / "saves" / "pet_record.json",
        backups_dir=root / "backups",
        sessions_dir=root / "sessions",
        versions_dir=root / "versions",
    )


def test_save_version_keeps_multiple_quick_checkpoints(tmp_path: Path) -> None:
    store = make_store(tmp_path)
    record = create_default_record("Byteling", "Stefan")

    first = store.save_version(record)
    second = store.save_version(record)

    assert first.version_id != second.version_id
    assert len(store.list_versions()) == 2


def test_load_version_restores_checkpoint(tmp_path: Path) -> None:
    store = make_store(tmp_path)
    record = create_default_record("Byteling", "Stefan")
    record.state.level = 8
    saved = store.save_version(record)
    record.state.level = 9
    store.save(record)

    restored = store.load_version(saved.version_id)

    assert restored.state.level == 8
    assert store.load().state.level == 8


def test_parse_legacy_second_precision_version_stamp() -> None:
    fallback = datetime(2026, 4, 12, tzinfo=timezone.utc)

    saved_at = _parse_version_stamp("session_de192824fb8e-20260412T003950Z", fallback)

    assert saved_at == datetime(2026, 4, 12, 0, 39, 50, tzinfo=timezone.utc)
