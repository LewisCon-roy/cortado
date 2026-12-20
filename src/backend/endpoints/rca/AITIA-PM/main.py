# Code adapted and modified from the AITIA-PM Github repository
# https://github.com/QM-BINF/AITIA-PM/blob/main/Hypothesizer.py

from Inference import Inference
from Hypothesizer import Hypothesizer
import os
import datetime

### ------------
### Main program
### ------------
data = os.path.join("Data", "Road_Traffic_Fine_Management_Process_Filtered.xes")
define_search_space = True

### ------------------------------------------------------
### Road Traffic Fine Management - 01/01/2011 - 18/06/2013
### ------------------------------------------------------

if __name__ == "__main__":
    if define_search_space:
        start = datetime.datetime.now().replace(microsecond=0)
        # Create Hypothesizer object and format the log
        hyp = Hypothesizer(data)

        hyp.prepare_event_log("hours")

        # Show the different log attributes
        print(hyp.data.columns)
        print(hyp.data.head())


        # Define the search space. Can be based on 
        # activities, resources, (case) attributes.
        # TODO how Am i going to go about implmenting this um maybe ask MC 
        # probably going to neec to add to UI and Adapt request
        # for now just get it working LOL....
        
        # Types of hypthosises
        # observe_exists(activities: bool = False, resources: bool = False, attributes: set = None)
        # Generates observations for existing activities, resources and specified
        # attributes in the event log. Combines selected attribute values into
        # observations for each event.

        # observe_not_exists_attribute(attribute_name: str, value: str, by_time: float = None)
        # Identifies cases where a specified attribute value does not occur.
        # If by_time is provided, checks whether the value occurs within the
        # specified time limit from the start of each case.

        # observe_and(attribute: str, values: set)
        # Identifies when all specified values of an attribute have occurred
        # within a case. Generates an observation when the complete combination
        # has occurred, resetting its counters to detect repeated combinations.

        # observe_or(attribute: str, values: list)
        # Identifies when at least one of the specified attribute values occurs.
        # Generates an observation for every matching event within each case.

        # observe_not_exists_activity_resource_combo(activity: str, resource: str, by_time: float)
        # Intended to identify activity-resource combinations that do not occur
        # or are not allowed. Currently not implemented.

        # observe_activity_resource_relations(activities: Tuple[str, str])
        # Identifies the resources responsible for performing specified activities
        # within each case. Combines the activity and resource pairs into a
        # single observation.

        # observe_directly_follows(activity1: str, activity2: str, negate: bool = False)
        # Identifies whether activity2 immediately follows activity1 within a case.
        # If negate=True, identifies when activity2 does not immediately follow activity1.

        # observe_follows_within(activity1: str, activity2: str, margin: float, negative: bool = False)
        # Identifies whether activity2 occurs after activity1 within the specified
        # time margin, allowing other activities to occur in between.
        # If negative=True, identifies when activity2 occurs at or after the
        # specified time limit rather than within it.

        # observe_case_delay(threshold: float)
        # Identifies cases whose duration exceeds a specified threshold.
        # Thresholds greater than 1 represent absolute time durations.
        # Thresholds between 0 and 1 represent proportions of the longest case duration.

        # observe_exists_single_value(attribute: str, value: str)
        # Identifies every occurrence of a specific value within a specified
        # attribute across the event log and adds each occurrence as an observation.

        print(hyp.data.head())

        # Filter out all possible NaN values, as well as 'double' observations of Send for Credit Collection
        hyp.filter_observations_NaN()
        hyp.observations = hyp.observations[hyp.observations['observation'] != "Send for Credit Collection - "]
        print(hyp.observations)

        end = datetime.datetime.now().replace(microsecond=0)
        print(f"=== Total Hypothesiser time:\t\t {(end-start)}. ===")

        # TODO maybe remove this line or could keep for testing purposes
        hyp.export_observations_to_csv(os.path.join("Data", "RTFM Search Space.csv"))


    start2 = datetime.datetime.now().replace(microsecond=0)

    # Create Inference object to learn root causes
    inference = Inference(os.path.join("Data", "RTFM Search Space.csv"), pb = True)
    inference.generate_hypotheses_for_effects(causes = inference.alphabet, effects = ["Send for Credit Collection"])
    inference.test_for_prima_facie()
    inference.calculate_average_epsilons(os.path.join("Output", "RTFM.csv"))

    end2 = datetime.datetime.now().replace(microsecond=0)
    print(f"=== Total Inference time:\t\t{end2-start2}. ===")

    if define_search_space:
        print(f"=== Total AITIA-PM time:\t\t{end2-start}. ===")