from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from app.core.config import Settings
from app.models import CodeGrowthEdit, CodeGrowthProposal, CodeGrowthRequest
from app.services.code_growth import (
    CodeGrowthError,
    apply_code_growth_proposal,
    create_code_growth_proposal,
    list_code_growth_proposals,
    save_code_growth_proposal,
)


def make_settings(tmp_path: Path) -> Settings:
    repo_root = tmp_path / "repo"
    data_dir = repo_root / "data"
    return Settings(
        repo_root=repo_root,
        data_dir=data_dir,
        saves_dir=data_dir / "saves",
        backups_dir=data_dir / "backups",
        logs_dir=data_dir / "logs",
        storage_path=data_dir / "saves" / "pet_record.json",
        prompts_dir=repo_root / "prompts",
        schemas_dir=repo_root / "schemas",
        llm_failure_log_path=data_dir / "logs" / "llm_runtime_failures.jsonl",
        ollama_base_url="http://127.0.0.1:9",
        ollama_model="",
        ollama_enabled=False,
        ollama_timeout_seconds=0.01,
        cors_origins=[],
        experimental_growth=False,
        legacy_rituals=False,
    )


def test_apply_code_growth_proposal_replaces_file_and_keeps_backup(tmp_path: Path) -> None:
    settings = make_settings(tmp_path)
    target = settings.repo_root / "prompts" / "system_prompt.md"
    target.parent.mkdir(parents=True)
    target.write_text("Byteling can grow carefully.\n", encoding="utf-8")
    proposal = CodeGrowthProposal(
        title="Careful growth",
        summary="Tightens the local growth wording.",
        goal="Grow over time",
        edits=[
            CodeGrowthEdit(
                path="prompts/system_prompt.md",
                find="grow carefully",
                replace="grow carefully with review",
                reason="Make growth reviewable.",
            )
        ],
    )
    save_code_growth_proposal(settings, proposal)

    result = apply_code_growth_proposal(settings, proposal.proposal_id)

    assert result.proposal.status == "applied"
    assert result.applied_paths == ["prompts/system_prompt.md"]
    assert target.read_text(encoding="utf-8") == "Byteling can grow carefully with review.\n"
    assert result.backup_paths
    assert (settings.repo_root / result.backup_paths[0]).exists()


def test_code_growth_rejects_path_escape(tmp_path: Path) -> None:
    settings = make_settings(tmp_path)
    proposal = CodeGrowthProposal(
        title="Bad path",
        summary="Should not leave the repo.",
        edits=[
            CodeGrowthEdit(
                path="../outside.py",
                find="x",
                replace="y",
                reason="Unsafe.",
            )
        ],
    )

    with pytest.raises(CodeGrowthError):
        save_code_growth_proposal(settings, proposal)


def test_code_growth_fallback_seeds_modelfile(tmp_path: Path) -> None:
    settings = make_settings(tmp_path)
    target = settings.repo_root / "ollama" / "Modelfile"
    target.parent.mkdir(parents=True)
    target.write_text("FROM qwen3.5:9b\n", encoding="utf-8")

    proposal = asyncio.run(create_code_growth_proposal(settings, CodeGrowthRequest(goal="Let Ollama grow safely.")))

    assert proposal.source == "fallback"
    assert proposal.edits[0].path == "ollama/Modelfile"
    assert "Growth loop" in proposal.edits[0].replace
    assert list_code_growth_proposals(settings).proposals[0].proposal_id == proposal.proposal_id
