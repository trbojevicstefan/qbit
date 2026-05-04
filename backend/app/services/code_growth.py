from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path, PurePosixPath
from shutil import copy2
from typing import Any

import httpx
from pydantic import ValidationError

from ..core.config import Settings
from ..models import CodeGrowthApplyResult, CodeGrowthEdit, CodeGrowthListResponse, CodeGrowthProposal, CodeGrowthRequest


ALLOWED_ROOTS = (
    Path("backend") / "app",
    Path("frontend") / "src",
    Path("ollama"),
    Path("prompts"),
    Path("schemas"),
)
ALLOWED_SUFFIXES = {".css", ".json", ".md", ".py", ".ts", ".tsx"}
BLOCKED_PARTS = {".git", ".runtime", ".venv", "__pycache__", "data", "dist", "node_modules", "output"}
DEFAULT_CONTEXT_FILES = (
    "ollama/Modelfile",
    "prompts/system_prompt.md",
    "prompts/developer_rules.md",
    "backend/app/models.py",
    "backend/app/services/simulation.py",
    "frontend/src/types.ts",
    "frontend/src/App.tsx",
    "frontend/src/styles.css",
)


class CodeGrowthError(ValueError):
    pass


def _utc_stamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def _growth_dir(settings: Settings) -> Path:
    path = settings.data_dir / "code_growth"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _proposal_dir(settings: Settings) -> Path:
    path = _growth_dir(settings) / "proposals"
    path.mkdir(parents=True, exist_ok=True)
    return path


def _backup_dir(settings: Settings, proposal_id: str) -> Path:
    path = _growth_dir(settings) / "backups" / proposal_id
    path.mkdir(parents=True, exist_ok=True)
    return path


def _proposal_path(settings: Settings, proposal_id: str) -> Path:
    safe_id = "".join(char for char in proposal_id if char.isalnum() or char in {"_", "-"})
    if not safe_id:
        raise CodeGrowthError("Proposal id is not valid.")
    return _proposal_dir(settings) / f"{safe_id}.json"


def _normalize_relative_path(raw_path: str) -> Path:
    clean = raw_path.replace("\\", "/").strip().lstrip("/")
    if not clean:
        raise CodeGrowthError("Edit path is empty.")
    pure_path = PurePosixPath(clean)
    if pure_path.is_absolute() or ".." in pure_path.parts:
        raise CodeGrowthError(f"Edit path is not allowed: {raw_path}")
    relative = Path(*pure_path.parts)
    if any(part in BLOCKED_PARTS for part in relative.parts):
        raise CodeGrowthError(f"Edit path uses a blocked folder: {raw_path}")
    if relative.name != "Modelfile" and relative.suffix not in ALLOWED_SUFFIXES:
        raise CodeGrowthError(f"Edit path has an unsupported extension: {raw_path}")
    if not any(relative.is_relative_to(root) for root in ALLOWED_ROOTS):
        allowed = ", ".join(root.as_posix() for root in ALLOWED_ROOTS)
        raise CodeGrowthError(f"Edit path must stay inside: {allowed}")
    return relative


def _resolve_edit_path(settings: Settings, raw_path: str) -> tuple[Path, Path]:
    relative = _normalize_relative_path(raw_path)
    repo_root = settings.repo_root.resolve()
    absolute = (repo_root / relative).resolve()
    if not absolute.is_relative_to(repo_root):
        raise CodeGrowthError(f"Edit path escapes the project: {raw_path}")
    return relative, absolute


def _clip_text(value: str, limit: int = 8000) -> str:
    if len(value) <= limit:
        return value
    keep = limit // 2
    return f"{value[:keep]}\n\n[... clipped for growth planner ...]\n\n{value[-keep:]}"


def _read_context_file(settings: Settings, raw_path: str) -> dict[str, str] | None:
    try:
        relative, absolute = _resolve_edit_path(settings, raw_path)
    except CodeGrowthError:
        return None
    if not absolute.exists() or not absolute.is_file():
        return None
    return {"path": relative.as_posix(), "content": _clip_text(absolute.read_text(encoding="utf-8"), limit=9000)}


def _project_context(settings: Settings, request: CodeGrowthRequest) -> list[dict[str, str]]:
    requested_paths = request.include_files or list(DEFAULT_CONTEXT_FILES)
    seen: set[str] = set()
    context: list[dict[str, str]] = []
    for raw_path in requested_paths:
        item = _read_context_file(settings, raw_path)
        if not item or item["path"] in seen:
            continue
        seen.add(item["path"])
        context.append(item)
    return context


def _save_proposal(settings: Settings, proposal: CodeGrowthProposal) -> CodeGrowthProposal:
    payload = json.dumps(proposal.model_dump(mode="json"), indent=2, ensure_ascii=True)
    _proposal_path(settings, proposal.proposal_id).write_text(payload, encoding="utf-8")
    return proposal


def _load_proposal(settings: Settings, proposal_id: str) -> CodeGrowthProposal:
    path = _proposal_path(settings, proposal_id)
    if not path.exists():
        raise FileNotFoundError(proposal_id)
    return CodeGrowthProposal.model_validate(json.loads(path.read_text(encoding="utf-8")))


def list_code_growth_proposals(settings: Settings) -> CodeGrowthListResponse:
    proposals: list[CodeGrowthProposal] = []
    for path in _proposal_dir(settings).glob("growth_*.json"):
        try:
            proposals.append(CodeGrowthProposal.model_validate(json.loads(path.read_text(encoding="utf-8"))))
        except (json.JSONDecodeError, ValidationError, ValueError):
            continue
    proposals.sort(key=lambda proposal: proposal.created_at, reverse=True)
    return CodeGrowthListResponse(proposals=proposals)


def save_code_growth_proposal(settings: Settings, proposal: CodeGrowthProposal) -> CodeGrowthProposal:
    return _save_proposal(settings, _validate_proposal(settings, proposal))


def _validate_edit(settings: Settings, edit: CodeGrowthEdit) -> tuple[Path, Path]:
    relative, absolute = _resolve_edit_path(settings, edit.path)
    if not absolute.exists() or not absolute.is_file():
        raise CodeGrowthError(f"Target file does not exist: {relative.as_posix()}")
    if edit.mode == "replace":
        if not edit.find:
            raise CodeGrowthError(f"Replace edit needs `find`: {relative.as_posix()}")
        content = absolute.read_text(encoding="utf-8")
        if edit.find not in content:
            raise CodeGrowthError(f"Find text was not found in {relative.as_posix()}")
    return relative, absolute


def _validate_proposal(settings: Settings, proposal: CodeGrowthProposal) -> CodeGrowthProposal:
    if not proposal.edits:
        raise CodeGrowthError("Proposal has no edits.")
    for edit in proposal.edits:
        _validate_edit(settings, edit)
    return proposal


def _proposal_from_payload(settings: Settings, payload: dict[str, Any], request: CodeGrowthRequest, model: str) -> CodeGrowthProposal:
    proposal = CodeGrowthProposal(
        title=str(payload.get("title") or "Byteling code growth"),
        summary=str(payload.get("summary") or "A small code growth proposal from Ollama."),
        rationale=str(payload.get("rationale") or ""),
        goal=request.goal,
        source="ollama",
        model=model,
        edits=[CodeGrowthEdit.model_validate(edit) for edit in payload.get("edits", []) if isinstance(edit, dict)],
        checks=[str(item) for item in payload.get("checks", []) if isinstance(item, str)],
        risks=[str(item) for item in payload.get("risks", []) if isinstance(item, str)],
    )
    return _validate_proposal(settings, proposal)


def _fallback_proposal(settings: Settings, request: CodeGrowthRequest, error: str | None = None) -> CodeGrowthProposal:
    relative, absolute = _resolve_edit_path(settings, "ollama/Modelfile")
    modelfile = absolute.read_text(encoding="utf-8")
    growth_rule = (
        "When the player asks for code growth, propose small, reversible, reviewable project changes. "
        "Prefer exact patches, explain risk briefly, and never hide file edits from the player."
    )
    system_anchor = "The engine owns the simulation. You only produce short, stage-appropriate pet reactions and allowed intents."

    already_seeded = growth_rule in modelfile
    if already_seeded:
        replace = modelfile
    elif system_anchor in modelfile:
        replace = modelfile.replace(system_anchor, f"{system_anchor} {growth_rule}", 1)
    else:
        replace = modelfile.rstrip() + f"\n\n# Growth loop\n# {growth_rule}\n"

    return CodeGrowthProposal(
        title="Seed the growth loop" if not already_seeded else "Growth loop already seeded",
        summary=(
            "Adds a self-growth rule to the local Ollama Modelfile so future model builds remember to propose small, reviewable code changes."
            if not already_seeded
            else "Keeps the local Ollama Modelfile growth rule stable without stacking duplicate fallback notes."
        ),
        rationale="Ollama was unavailable or returned an invalid proposal, so the app drafted a conservative growth seed instead.",
        goal=request.goal,
        source="fallback",
        model=request.ollama_model,
        edits=[
            CodeGrowthEdit(
                path=relative.as_posix(),
                mode="replace",
                find=modelfile,
                replace=replace,
                reason="Keep code growth explicit, reversible, and visible in the local model setup.",
            )
        ],
        checks=["Review the Modelfile comment.", "Rebuild the Ollama model if you want the new rule baked into the model."],
        risks=["This edits the Modelfile text only; it does not rebuild the model automatically."],
        error=error,
    )


def _growth_messages(settings: Settings, request: CodeGrowthRequest) -> list[dict[str, str]]:
    payload = {
        "goal": request.goal,
        "allowed_roots": [root.as_posix() for root in ALLOWED_ROOTS],
        "allowed_suffixes": sorted(ALLOWED_SUFFIXES),
        "edit_contract": {
            "title": "short proposal name",
            "summary": "what changes and why",
            "rationale": "why this is a small growth step",
            "edits": [
                {
                    "path": "repo-relative path",
                    "mode": "replace or append",
                    "find": "exact text to replace when mode is replace",
                    "replace": "new text",
                    "reason": "why this edit helps",
                }
            ],
            "checks": ["commands or manual checks"],
            "risks": ["brief risk notes"],
        },
        "files": _project_context(settings, request),
    }
    return [
        {
            "role": "system",
            "content": (
                "You are Byteling's local code-growth planner. Output valid JSON only. "
                "Propose at most three small edits using exact snippets from the provided files. "
                "Do not invent files, do not edit outside the allowlist, and do not include markdown."
            ),
        },
        {
            "role": "user",
            "content": json.dumps(payload, ensure_ascii=True),
        },
    ]


async def create_code_growth_proposal(settings: Settings, request: CodeGrowthRequest) -> CodeGrowthProposal:
    configured_model = settings.ollama_model if settings.ollama_enabled else ""
    model = (request.ollama_model if request.ollama_model is not None else configured_model).strip()
    if model:
        try:
            async with httpx.AsyncClient(base_url=settings.ollama_base_url.rstrip("/"), timeout=settings.ollama_timeout_seconds) as client:
                response = await client.post(
                    "/api/chat",
                    json={
                        "model": model,
                        "messages": _growth_messages(settings, request),
                        "stream": False,
                        "format": "json",
                        "think": False,
                        "options": {"temperature": 0.35, "num_predict": 1800},
                    },
                )
                response.raise_for_status()
                data = response.json()
            content = data.get("message", {}).get("content", "")
            if not isinstance(content, str) or not content.strip():
                raise CodeGrowthError("Ollama returned an empty growth proposal.")
            proposal = _proposal_from_payload(settings, json.loads(content), request, model)
            return _save_proposal(settings, proposal)
        except (httpx.HTTPError, json.JSONDecodeError, ValidationError, CodeGrowthError, TypeError, ValueError) as exc:
            if not request.allow_fallback:
                raise CodeGrowthError(str(exc)) from exc
            proposal = _fallback_proposal(settings, request, error=str(exc))
            return _save_proposal(settings, proposal)

    proposal = _fallback_proposal(settings, request, error="No Ollama model selected.")
    return _save_proposal(settings, proposal)


def apply_code_growth_proposal(settings: Settings, proposal_id: str) -> CodeGrowthApplyResult:
    proposal = _load_proposal(settings, proposal_id)
    if proposal.status == "applied":
        return CodeGrowthApplyResult(proposal=proposal, applied_paths=[], backup_paths=[])

    try:
        _validate_proposal(settings, proposal)
        next_contents: dict[Path, str] = {}
        relative_paths: dict[Path, Path] = {}

        for edit in proposal.edits:
            relative, absolute = _resolve_edit_path(settings, edit.path)
            relative_paths[absolute] = relative
            content = next_contents.get(absolute, absolute.read_text(encoding="utf-8"))
            if edit.mode == "append":
                joiner = "" if content.endswith(("\n", "\r\n")) or edit.replace.startswith(("\n", "\r\n")) else "\n"
                next_contents[absolute] = content + joiner + edit.replace
            else:
                if not edit.find or edit.find not in content:
                    raise CodeGrowthError(f"Find text was not found in {relative.as_posix()}")
                next_contents[absolute] = content.replace(edit.find, edit.replace, 1)

        backups: list[str] = []
        applied: list[str] = []
        backup_root = _backup_dir(settings, proposal.proposal_id)
        for absolute, content in next_contents.items():
            relative = relative_paths[absolute]
            backup_path = backup_root / f"{_utc_stamp()}-{relative.as_posix().replace('/', '__')}"
            backup_path.parent.mkdir(parents=True, exist_ok=True)
            copy2(absolute, backup_path)
            absolute.write_text(content, encoding="utf-8")
            applied.append(relative.as_posix())
            backups.append(str(backup_path.relative_to(settings.repo_root)))

        proposal.status = "applied"
        proposal.applied_at = datetime.now(timezone.utc)
        proposal.error = None
        _save_proposal(settings, proposal)
        return CodeGrowthApplyResult(proposal=proposal, applied_paths=applied, backup_paths=backups)
    except (OSError, CodeGrowthError) as exc:
        proposal.status = "failed"
        proposal.error = str(exc)
        _save_proposal(settings, proposal)
        raise CodeGrowthError(str(exc)) from exc
