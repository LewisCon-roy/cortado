import { HttpClient } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable, throwError } from 'rxjs';
import { InfixType } from 'src/app/objects/Variants/infix_selection';
import { ROUTES } from 'src/app/constants/backend_route_constants';
import { VariantService } from '../variantService/variant.service';
import {
  RcaAnalysisParameter,
  RcaAnalysisResponse,
  RcaMethod,
  RcaVariant,
} from './model';
import { catchError } from 'rxjs/operators';

@Injectable({
  providedIn: 'root',
})
export class RootCauseAnalysisService {
  constructor(
    private httpClient: HttpClient,
    private variantService: VariantService
  ) {}

  runAnalysis(
    method: RcaMethod,
    parameters: RcaAnalysisParameter[] = []
  ): Observable<RcaAnalysisResponse> {
    const selectedVariants = this.variantService.variants.filter(
      (variant) => variant.isSelected
    );

    if (selectedVariants.length === 0) {
      return throwError(
        () => new Error('Select at least one variant before running RCA.')
      );
    }

    const variants: RcaVariant[] = selectedVariants.map((variant) => ({
      variant: variant.variant.serialize(),
      bid: variant.bid,
      count:
        variant.infixType === InfixType.NOT_AN_INFIX
          ? variant.count
          : variant.fragmentStatistics?.traceOccurrences ?? variant.count,
      infixType: variant.infixType,
    }));

    return this.httpClient.post<RcaAnalysisResponse>(
      ROUTES.HTTP_BASE_URL + ROUTES.RCA + 'analyse',
      {
        method,
        variants,
        parameters,
      }
    );
  }
}
