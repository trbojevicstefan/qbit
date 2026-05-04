from __future__ import annotations

from fastapi import APIRouter, HTTPException

from ..core.config import get_settings
from ..models import CodeGrowthApplyResult, CodeGrowthListResponse, CodeGrowthProposal, CodeGrowthRequest
from ..services.code_growth import CodeGrowthError, apply_code_growth_proposal, create_code_growth_proposal, list_code_growth_proposals


router = APIRouter(prefix="/api/growth", tags=["growth"])
settings = get_settings()


@router.get("/proposals", response_model=CodeGrowthListResponse)
async def list_proposals() -> CodeGrowthListResponse:
    return list_code_growth_proposals(settings)


@router.post("/proposals", response_model=CodeGrowthProposal)
async def create_proposal(payload: CodeGrowthRequest) -> CodeGrowthProposal:
    try:
        return await create_code_growth_proposal(settings, payload)
    except CodeGrowthError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post("/proposals/{proposal_id}/apply", response_model=CodeGrowthApplyResult)
async def apply_proposal(proposal_id: str) -> CodeGrowthApplyResult:
    try:
        return apply_code_growth_proposal(settings, proposal_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Growth proposal not found") from exc
    except CodeGrowthError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
