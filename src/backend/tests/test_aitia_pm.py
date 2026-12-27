import unittest
from unittest.mock import patch

import pandas as pd

from endpoints.rca.AITIA_PM.main import AITIA_PM
from endpoints.rca.AITIA_PM.Hypothesizer import Hypothesizer


class AitiaPmTest(unittest.TestCase):
    @patch("endpoints.rca.AITIA_PM.main.Inference")
    @patch("endpoints.rca.AITIA_PM.main.Hypothesizer")
    def test_main_unpacks_each_hypothesis_and_returns_inference_results(
        self, hypothesizer_class, inference_class
    ):
        data = pd.DataFrame(
            {
                "case:concept:name": ["case-1"],
                "concept:name": ["Review"],
                "time:timestamp": [0],
            }
        )
        hypotheses = [
            {
                "name": "observe_exists",
                "arguments": {
                    "activities": True,
                    "resources": False,
                    "attributes": ["priority"],
                },
            },
            {
                "name": "observe_exists",
                "arguments": {
                    "activities": False,
                    "resources": True,
                    "attributes": [],
                },
            },
        ]
        hypothesizer = hypothesizer_class.return_value
        hypothesizer.data = data
        hypothesizer.observations = pd.DataFrame(
            {
                "case:concept:name": ["case-1", "case-2"],
                "observation": ["Review", "Investigate"],
                "time:timestamp": [0, 1],
            }
        )
        inference = inference_class.return_value
        inference.alphabet = ["Review"]
        inference.calculate_average_epsilons.return_value = [{"cause": "A"}]

        results = AITIA_PM(data, hypotheses).main()

        hypothesizer_class.assert_called_once_with(data)
        hypothesizer.prepare_event_log.assert_called_once_with("hours")
        self.assertEqual(hypothesizer.observe_exists.call_count, 2)
        hypothesizer.observe_exists_single_value.assert_called_once_with(
            attribute="concept:name",
            value="Cancel Order",
        )
        hypothesizer.observe_exists.assert_any_call(
            activities=True,
            resources=False,
            attributes={"priority"},
        )
        hypothesizer.observe_exists.assert_any_call(
            activities=False,
            resources=True,
            attributes=set(),
        )
        inference_class.assert_called_once_with(
            hypothesizer.observations, pb=False, total_traces=1
        )
        inference.generate_hypotheses_for_effects.assert_called_once_with(
            causes=["Review"], effects=["Cancel Order"]
        )
        self.assertEqual(results, [{"cause": "A"}])

    @patch("endpoints.rca.AITIA_PM.main.Inference")
    def test_single_activity_run_returns_epsilon_list(self, inference_class):
        data = pd.DataFrame(
            {
                "case:concept:name": ["case-1", "case-1", "case-2"],
                "concept:name": ["send reminder", "Cancel Order", "Cancel Order"],
                "time:timestamp": [0, 3600, 0],
            }
        )
        inference = inference_class.return_value
        inference.alphabet = ["send reminder", "Cancel Order"]
        inference.calculate_average_epsilons.return_value = []

        result = AITIA_PM(
            data,
            [
                {
                    "name": "observe_exists_single_value",
                    "arguments": {
                        "attribute": "concept:name",
                        "value": "send reminder",
                    },
                }
            ],
        ).main()

        inference.generate_hypotheses_for_effects.assert_called_once_with(
            causes=["send reminder", "Cancel Order"], effects=["Cancel Order"]
        )
        self.assertEqual(result, [])

    @patch("endpoints.rca.AITIA_PM.main.Inference")
    def test_main_uses_requested_effects(self, inference_class):
        data = pd.DataFrame(
            {
                "case:concept:name": ["case-1", "case-1"],
                "concept:name": ["send reminder", "Cancel Order"],
                "time:timestamp": [0, 3600],
            }
        )
        inference = inference_class.return_value
        inference.alphabet = ["send reminder", "Cancel Order"]
        inference.calculate_average_epsilons.return_value = []

        AITIA_PM(data, [], effects=["Cancel Order", "Escalate"]).main()

        inference.generate_hypotheses_for_effects.assert_called_once_with(
            causes=["send reminder", "Cancel Order"],
            effects=["Cancel Order", "Escalate"],
        )

    def test_single_activity_cause_produces_a_causal_epsilon_result(self):
        data = pd.DataFrame(
            {
                "case:concept:name": [
                    "case-1",
                    "case-1",
                    "case-2",
                    "case-3",
                ],
                "concept:name": [
                    "send reminder",
                    "Cancel Order",
                    "Cancel Order",
                    "Other activity",
                ],
                "time:timestamp": [0, 3600, 0, 0],
            }
        )
        hypotheses = [
            {
                "name": "observe_exists_single_value",
                "arguments": {
                    "attribute": "concept:name",
                    "value": "send reminder",
                },
            }
        ]

        results = AITIA_PM(data, hypotheses).main()

        self.assertIn(
            {
                "cause": "send reminder",
                "effect": "Cancel Order",
                "epsilon": None,
            },
            results,
        )

    def test_multiple_causes_return_numeric_average_epsilon_results(self):
        data = pd.DataFrame(
            {
                "case:concept:name": [
                    "case-1",
                    "case-1",
                    "case-1",
                    "case-2",
                    "case-2",
                    "case-3",
                    "case-3",
                    "case-4",
                ],
                "concept:name": [
                    "send reminder",
                    "Escalate",
                    "Cancel Order",
                    "send reminder",
                    "Cancel Order",
                    "Escalate",
                    "Cancel Order",
                    "Other activity",
                ],
                "time:timestamp": [0, 1800, 3600, 0, 3600, 0, 3600, 0],
            }
        )
        hypotheses = [
            {
                "name": "observe_exists_single_value",
                "arguments": {
                    "attribute": "concept:name",
                    "value": activity,
                },
            }
            for activity in ("send reminder", "Escalate")
        ]

        results = AITIA_PM(data, hypotheses).main()

        self.assertIn(
            {
                "cause": "send reminder",
                "effect": "Cancel Order",
                "epsilon": 0.0,
            },
            results,
        )
        self.assertIn(
            {
                "cause": "Escalate",
                "effect": "Cancel Order",
                "epsilon": 0.0,
            },
            results,
        )

    def test_activity_label_as_attribute_suggests_specific_activity_hypothesis(self):
        data = pd.DataFrame(
            {
                "case:concept:name": ["case-1"],
                "concept:name": ["cancel order"],
                "time:timestamp": [0],
            }
        )
        hypothesizer = Hypothesizer(data)
        hypothesizer.prepare_event_log("hours")

        with self.assertRaisesRegex(
            ValueError,
            "observe_exists_single_value.*concept:name",
        ):
            hypothesizer.observe_exists(attributes={"cancel order"})

    def test_specific_activity_value_is_observed_through_concept_name(self):
        data = pd.DataFrame(
            {
                "case:concept:name": ["case-1", "case-2"],
                "concept:name": ["cancel order", "review order"],
                "time:timestamp": [0, 3600],
            }
        )
        hypothesizer = Hypothesizer(data)
        hypothesizer.prepare_event_log("hours")

        hypothesizer.observe_exists_single_value(
            attribute="concept:name",
            value="cancel order",
        )

        self.assertEqual(
            hypothesizer.observations["observation"].tolist(), ["cancel order"]
        )
        self.assertEqual(
            hypothesizer.observations["case:concept:name"].tolist(), ["case-1"]
        )


if __name__ == "__main__":
    unittest.main()
