from enum import Enum
from typing import Any, Callable, Dict, List, Optional

from endpoints.alignments import InfixType
from endpoints.rca.AITIA_PM.main import AITIA_PM
from fastapi import APIRouter, HTTPException
import pm4py
from pm4py.objects.log.obj import EventLog
from pydantic import BaseModel, Field, field_validator, model_validator

import cache.cache as cache

router = APIRouter(tags=["rootCauseAnalysis"], prefix="/rca")


class RcaMethod(str, Enum):
    AITIA_PM = "AITIA_PM"
    ENRICHED_EVENT_LOG = "ENRICHED_EVENT_LOG"
    GRANGER_CAUSALITY = "GRANGER_CAUSALITY"
    STRUCTURAL_EQUATION_MODELS = "STRUCTURAL_EQUATION_MODELS"


class AitiaPmHypothesisType(str, Enum):
    OBSERVE_EXISTS = "observe_exists"
    OBSERVE_NOT_EXISTS_ATTRIBUTE = "observe_not_exists_attribute"
    OBSERVE_AND = "observe_and"
    OBSERVE_OR = "observe_or"
    OBSERVE_NOT_EXISTS_ACTIVITY_RESOURCE_COMBO = (
        "observe_not_exists_activity_resource_combo"
    )
    OBSERVE_ACTIVITY_RESOURCE_RELATIONS = "observe_activity_resource_relations"
    OBSERVE_DIRECTLY_FOLLOWS = "observe_directly_follows"
    OBSERVE_FOLLOWS_WITHIN = "observe_follows_within"
    OBSERVE_CASE_DELAY = "observe_case_delay"
    OBSERVE_EXISTS_SINGLE_VALUE = "observe_exists_single_value"


class RcaVariant(BaseModel):
    variant: Dict[str, Any]
    count: int
    infixType: InfixType
    bid: Optional[int] = None


class RcaAnalysisParameter(BaseModel):
    name: str = Field(min_length=1)
    value: Any

    @field_validator("name")
    @classmethod
    def name_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Parameter names must not be blank.")
        return value


class RcaAnalysisRequest(BaseModel):
    method: RcaMethod
    variants: List[RcaVariant] = Field(min_length=1)
    parameters: List[RcaAnalysisParameter] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_aitia_hypothesis_types(self) -> "RcaAnalysisRequest":
        if self.method == RcaMethod.AITIA_PM:
            supported_types = {hypothesis.value for hypothesis in AitiaPmHypothesisType}
            supported_types.add("effects")
            invalid_types = [
                parameter.name
                for parameter in self.parameters
                if parameter.name not in supported_types
            ]
            if invalid_types:
                raise ValueError(
                    "Unsupported AITIA-PM hypothesis type(s): "
                    + ", ".join(invalid_types)
                )
            invalid_arguments = [
                parameter.name
                for parameter in self.parameters
                if parameter.name != "effects"
                and not isinstance(parameter.value, dict)
            ]
            if invalid_arguments:
                raise ValueError(
                    "AITIA-PM hypothesis arguments must be JSON objects for: "
                    + ", ".join(invalid_arguments)
                )
            invalid_effects = [
                parameter.name
                for parameter in self.parameters
                if parameter.name == "effects"
                and not (
                    isinstance(parameter.value, str)
                    or (
                        isinstance(parameter.value, list)
                        and all(isinstance(effect, str) and effect.strip() for effect in parameter.value)
                    )
                )
            ]
            if invalid_effects:
                raise ValueError(
                    "AITIA-PM effects must be a string or a JSON array of strings."
                )
        return self


class RcaAnalysisResponse(BaseModel):
    method: RcaMethod
    results: Any


def _not_implemented(request: RcaAnalysisRequest) -> Any:
    raise HTTPException(
        status_code=501,
        detail=f"RCA method '{request.method.value}' has not been implemented yet.",
    )


def _run_aitia_pm(request: RcaAnalysisRequest) -> Any:
    variant_ids = []
    for variant in request.variants:
        if variant.bid is None:
            raise HTTPException(
                status_code=400,
                detail="Each selected variant must include its backend ID.",
            )
        variant_ids.append(variant.bid)

    missing_variants = [bid for bid in variant_ids if bid not in cache.variants]
    if missing_variants:
        raise HTTPException(
            status_code=400,
            detail=f"Selected variant IDs are not available: {missing_variants}.",
        )

    variants_without_traces = [
        bid for bid in variant_ids if not cache.variants[bid][1]
    ]
    if variants_without_traces:
        raise HTTPException(
            status_code=400,
            detail=(
                "AITIA-PM requires event data for every selected variant. "
                f"No event data is available for: {variants_without_traces}."
            ),
        )

    traces = [
        trace
        for bid in variant_ids
        for trace in cache.variants[bid][1]
    ]
    data = pm4py.convert_to_dataframe(EventLog(traces))
    # print(data.head)
    hypotheses = [
        {"name": parameter.name, "arguments": parameter.value}
        for parameter in request.parameters
        if parameter.name != "effects"
    ]
    effects_parameters = [
        parameter.value
        for parameter in request.parameters
        if parameter.name == "effects"
    ]
    effects = effects_parameters[0] if effects_parameters else None
    if isinstance(effects, str):
        effects = [effects]
    try:
        result = AITIA_PM(data, hypotheses, effects=effects).main()
        print(result)
        return result
    except (TypeError, ValueError) as error:
        raise HTTPException(status_code=422, detail=str(error)) from error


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
