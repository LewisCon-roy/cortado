from typing import Any, Dict, List
from .Hypothesizer import Hypothesizer
from .Inference import Inference
import datetime


class AITIA_PM:
    def __init__(
        self,
        data,
        hypotheses: List[Dict[str, Any]],
        define_search_space: bool = True,
        effects: List[str] = None,
    ):
        self.hyp = Hypothesizer(data)
        self.define_search_space = define_search_space
        self.hypotheses = hypotheses
        if isinstance(effects, str):
            self.effects = [effects]
        else:
            self.effects = effects

    def main(self):
        if self.define_search_space:
            start = datetime.datetime.now().replace(microsecond=0)
            self.hyp.prepare_event_log("hours")
            for hypothesis in self.hypotheses:
                self._add_hypothesis(hypothesis["name"], hypothesis["arguments"])
            self.hyp.filter_observations_NaN()
            end = datetime.datetime.now().replace(microsecond=0)

        print(f"observations:  {self.hyp.observations}")

        start2 = datetime.datetime.now().replace(microsecond=0)

        inference = Inference(self.hyp.observations, pb=False)
        inference.generate_hypotheses_for_effects(
            causes=inference.alphabet, effects=self.effects
        )
        inference.test_for_prima_facie()
        epsilons = inference.calculate_average_epsilons()

        end2 = datetime.datetime.now().replace(microsecond=0)
        print(f"=== Total Hypothesiser time:\t\t {(end-start)}. ===")
        print(f"=== Total Inference time:\t\t{end2-start2}. ===")
        if self.define_search_space:
            print(f"=== Total AITIA-PM time:\t\t{end2-start}. ===")

        return epsilons

    def _add_hypothesis(self, name: str, arguments: Dict[str, Any]) -> None:
        observation_methods = {
            "observe_exists": self.hyp.observe_exists,
            "observe_not_exists_attribute": self.hyp.observe_not_exists_attribute,
            "observe_and": self.hyp.observe_and,
            "observe_or": self.hyp.observe_or,
            "observe_activity_resource_relations": (
                self.hyp.observe_activity_resource_relations
            ),
            "observe_directly_follows": self.hyp.observe_directly_follows,
            "observe_follows_within": self.hyp.observe_follows_within,
            "observe_case_delay": self.hyp.observe_case_delay,
            "observe_exists_single_value": self.hyp.observe_exists_single_value,
        }
        method = observation_methods.get(name)
        if method is None:
            raise ValueError(f"Unsupported AITIA-PM hypothesis type: {name}.")

        unpacked_arguments = dict(arguments)
        if name == "observe_exists" and isinstance(
            unpacked_arguments.get("attributes"), list
        ):
            unpacked_arguments["attributes"] = set(unpacked_arguments["attributes"])
        elif name == "observe_and" and isinstance(
            unpacked_arguments.get("values"), list
        ):
            unpacked_arguments["values"] = set(unpacked_arguments["values"])
        elif name == "observe_activity_resource_relations" and isinstance(
            unpacked_arguments.get("activities"), list
        ):
            unpacked_arguments["activities"] = tuple(unpacked_arguments["activities"])

        method(**unpacked_arguments)
