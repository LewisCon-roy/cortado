import { InfixType } from 'src/app/objects/Variants/infix_selection';

export type RcaMethod =
  | 'AITIA_PM'
  | 'GRANGER_CAUSALITY'
  | 'ENRICHED_EVENT_LOG'
  | 'STRUCTURAL_EQUATION_MODELS';

export type AitiaPmHypothesisType =
  | 'observe_exists'
  | 'observe_not_exists_attribute'
  | 'observe_and'
  | 'observe_or'
  | 'observe_not_exists_activity_resource_combo'
  | 'observe_activity_resource_relations'
  | 'observe_directly_follows'
  | 'observe_follows_within'
  | 'observe_case_delay'
  | 'observe_exists_single_value';

export interface RcaAnalysisParameter {
  name: string;
  value: unknown;
}

export interface RcaVariant {
  variant: unknown;
  count: number;
  infixType: InfixType;
  bid: number;
}

export interface RcaAnalysisResponse {
  method: RcaMethod;
  results: unknown;
}
