import unittest
from unittest.mock import patch

from endpoints.alignments import InfixType
from fastapi import HTTPException
from pm4py.objects.log.obj import Event, Trace

import cache.cache as cache
from backend.api.routes.rca.rca import (
    AitiaPmHypothesisType,
    RcaAnalysisParameter,
    RcaAnalysisRequest,
    RcaMethod,
    RcaVariant,
    analyse,
)


class RcaRouteTest(unittest.TestCase):
    def test_unimplemented_methods_return_explicit_not_implemented_errors(self):
        variant = RcaVariant(
            variant={},
            count=1,
            infixType=InfixType.NOT_AN_INFIX,
        )

        for method in RcaMethod:
            if method == RcaMethod.AITIA_PM:
                continue
            with self.subTest(method=method):
                request = RcaAnalysisRequest(
                    method=method,
                    variants=[variant],
                )

                with self.assertRaises(HTTPException) as error:
                    analyse(request)

                self.assertEqual(error.exception.status_code, 501)
                self.assertIn(method.value, error.exception.detail)

    def test_aitia_analysis_passes_selected_trace_data_and_parameters(self):
        trace = Trace(
            [Event({"concept:name": "Review", "time:timestamp": "2024-01-01"})],
            attributes={"concept:name": "case-1"},
        )
        request = RcaAnalysisRequest(
            method=RcaMethod.AITIA_PM,
            variants=[
                RcaVariant(
                    bid=4,
                    variant={},
                    count=1,
                    infixType=InfixType.NOT_AN_INFIX,
                )
            ],
            parameters=[
                RcaAnalysisParameter(
                    name="observe_case_delay", value={"threshold": 1}
                ),
                RcaAnalysisParameter(
                    name="observe_case_delay", value={"threshold": 2}
                ),
            ],
        )

        with patch.object(cache, "variants", {4: (None, [trace], None, None)}):
            with patch("backend.api.routes.rca.rca.AITIA_PM") as aitia:
                aitia.return_value.main.return_value = [{"cause": "A", "effect": "B"}]

                result = analyse(request)

        self.assertEqual(result.results, [{"cause": "A", "effect": "B"}])
        aitia.assert_called_once()
        data, hypotheses = aitia.call_args.args
        self.assertIn("case:concept:name", data.columns)
        self.assertEqual(
            hypotheses,
            [
                {"name": "observe_case_delay", "arguments": {"threshold": 1}},
                {"name": "observe_case_delay", "arguments": {"threshold": 2}},
            ],
        )

    def test_request_accepts_method_specific_json_parameters(self):
        request = RcaAnalysisRequest(
            method=RcaMethod.GRANGER_CAUSALITY,
            variants=[
                RcaVariant(
                    variant={},
                    count=1,
                    infixType=InfixType.NOT_AN_INFIX,
                )
            ],
            parameters=[
                RcaAnalysisParameter(name="max_lag", value=3),
                RcaAnalysisParameter(name="hypotheses", value=["A -> B"]),
                RcaAnalysisParameter(name="options", value={"enabled": True}),
            ],
        )

        self.assertEqual(
            request.parameters,
            [
                RcaAnalysisParameter(name="max_lag", value=3),
                RcaAnalysisParameter(name="hypotheses", value=["A -> B"]),
                RcaAnalysisParameter(name="options", value={"enabled": True}),
            ],
        )

    def test_parameter_name_must_not_be_blank(self):
        with self.assertRaises(ValueError):
            RcaAnalysisParameter(name="  ", value=1)

    def test_aitia_request_accepts_hypothesis_types_with_json_arguments(self):
        request = RcaAnalysisRequest(
            method=RcaMethod.AITIA_PM,
            variants=[
                RcaVariant(
                    variant={},
                    count=1,
                    infixType=InfixType.NOT_AN_INFIX,
                )
            ],
            parameters=[
                RcaAnalysisParameter(
                    name=AitiaPmHypothesisType.OBSERVE_EXISTS.value,
                    value={
                        "activities": True,
                        "resources": False,
                        "attributes": ["case:priority"],
                    },
                ),
                RcaAnalysisParameter(
                    name=AitiaPmHypothesisType.OBSERVE_CASE_DELAY.value,
                    value={"threshold": 0.5},
                ),
            ],
        )

        self.assertEqual(len(request.parameters), 2)

    def test_aitia_request_accepts_effects_parameter(self):
        request = RcaAnalysisRequest(
            method=RcaMethod.AITIA_PM,
            variants=[
                RcaVariant(
                    variant={},
                    count=1,
                    infixType=InfixType.NOT_AN_INFIX,
                )
            ],
            parameters=[
                RcaAnalysisParameter(name="effects", value=["Cancel Order", "Escalate"])
            ],
        )

        self.assertEqual(
            request.parameters,
            [RcaAnalysisParameter(name="effects", value=["Cancel Order", "Escalate"])],
        )

    def test_aitia_request_rejects_unknown_hypothesis_types(self):
        with self.assertRaises(ValueError):
            RcaAnalysisRequest(
                method=RcaMethod.AITIA_PM,
                variants=[
                    RcaVariant(
                        variant={},
                        count=1,
                        infixType=InfixType.NOT_AN_INFIX,
                    )
                ],
                parameters=[
                    RcaAnalysisParameter(name="unknown_observation", value={})
                ],
            )

    def test_aitia_request_requires_hypothesis_arguments_to_be_objects(self):
        with self.assertRaises(ValueError):
            RcaAnalysisRequest(
                method=RcaMethod.AITIA_PM,
                variants=[
                    RcaVariant(
                        variant={},
                        count=1,
                        infixType=InfixType.NOT_AN_INFIX,
                    )
                ],
                parameters=[
                    RcaAnalysisParameter(
                        name=AitiaPmHypothesisType.OBSERVE_CASE_DELAY.value,
                        value=0.5,
                    )
                ],
            )


if __name__ == "__main__":
    unittest.main()
