import { InfixType } from 'src/app/objects/Variants/infix_selection';

export type RcaMethod =
  | 'AITIA-PM'
  | 'GRANGER_CAUSALITY'
  | 'ENRICHED_EVENT_LOG'
  | 'STRUCTURAL_EQUATION_MODELS';

export interface RcaVariant {
  variant: unknown;
  count: number;
  infixType: InfixType;
}

export interface RcaAnalysisResponse {
  method: RcaMethod;
  results: unknown;
}
