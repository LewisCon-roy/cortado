from enum import Enum
from typing import Any, Callable, Dict, List

from endpoints.alignments import InfixType
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(tags=["rootCauseAnalysis"], prefix="/rca")


class RcaMethod(str, Enum):
    AITIA_PM = "AITIA_PM"
    ENRICHED_EVENT_LOG = "ENRICHED_EVENT_LOG"
    GRANGER_CAUSALITY = "GRANGER_CAUSALITY"
    STRUCTURAL_EQUATION_MODELS = "STRUCTURAL_EQUATION_MODELS"


class RcaVariant(BaseModel):
    variant: Dict[str, Any]
    count: int
    infixType: InfixType


class RcaAnalysisRequest(BaseModel):
    method: RcaMethod
    variants: List[RcaVariant] = Field(min_length=1)
    hypotheses: List[str] = Field(default_factory=list)


class RcaAnalysisResponse(BaseModel):
    method: RcaMethod
    results: Any


def _not_implemented(request: RcaAnalysisRequest) -> Any:
    raise HTTPException(
        status_code=501,
        detail=f"RCA method '{request.method.value}' has not been implemented yet.",
    )


def _run_aitia_pm(request: RcaAnalysisRequest) -> Any:
    # TODO implement
    print("running aitia")
    return _not_implemented(request)


def _run_enriched_event_log(request: RcaAnalysisRequest) -> Any:
    # TODO implement
    print("running enriched")
    return _not_implemented(request)


def _run_granger_causality(request: RcaAnalysisRequest) -> Any:
    # TODO implement
    print("running granger")
    return _not_implemented(request)


def _run_structural_equation_models(request: RcaAnalysisRequest) -> Any:
    # TODO implement
    print("running SEM")
    return _not_implemented(request)


METHOD_RUNNERS: Dict[RcaMethod, Callable[[RcaAnalysisRequest], Any]] = {
    RcaMethod.AITIA_PM: _run_aitia_pm,
    RcaMethod.ENRICHED_EVENT_LOG: _run_enriched_event_log,
    RcaMethod.GRANGER_CAUSALITY: _run_granger_causality,
    RcaMethod.STRUCTURAL_EQUATION_MODELS: _run_structural_equation_models,
}


@router.post("/analyse", response_model=RcaAnalysisResponse)
def analyse(payload: RcaAnalysisRequest) -> RcaAnalysisResponse:
    results = METHOD_RUNNERS[payload.method](payload)
    return RcaAnalysisResponse(method=payload.method, results=results)
