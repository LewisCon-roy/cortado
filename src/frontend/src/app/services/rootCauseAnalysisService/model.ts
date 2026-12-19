import { InfixType } from 'src/app/objects/Variants/infix_selection';

export type RcaMethod = 'AITIA-PM' | '2' | '3' | '4';

export interface RcaVariant {
  variant: unknown;
  count: number;
  infixType: InfixType;
}

export interface RcaAnalysisResponse {
  method: RcaMethod;
  results: unknown;
}
