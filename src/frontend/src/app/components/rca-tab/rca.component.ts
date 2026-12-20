import { HttpErrorResponse } from '@angular/common/http';
import { Component, ElementRef, Renderer2 } from '@angular/core';
import { LogicalZIndex } from 'golden-layout';
import { finalize } from 'rxjs/operators';
import { LayoutChangeDirective } from 'src/app/directives/layout-change/layout-change.directive';
import {
  RcaAnalysisResponse,
  RcaMethod,
} from 'src/app/services/rootCauseAnalysisService/model';
import { RootCauseAnalysisService } from 'src/app/services/rootCauseAnalysisService/root-cause-analysis.service';

@Component({
  selector: 'app-rca',
  templateUrl: './rca.component.html',
  styleUrls: ['./rca.component.scss'],
})
export class RCAComponent extends LayoutChangeDirective {
  selectedRcaMethod: RcaMethod = 'AITIA-PM';
  hypothesesText = '';
  analysisResult: RcaAnalysisResponse | null = null;
  errorMessage: string | null = null;
  isLoading = false;

  constructor(
    renderer: Renderer2,
    elRef: ElementRef,
    private rcaService: RootCauseAnalysisService
  ) {
    super(elRef.nativeElement, renderer);
  }

  runAnalysis(): void {
    if (this.isLoading) {
      return;
    }

    this.isLoading = true;
    this.analysisResult = null;
    this.errorMessage = null;

    // TODO: add splitting for differnt algorithms maybe do this in the backend
    // current placeholder
    const hypotheses =
      this.selectedRcaMethod === 'GRANGER_CAUSALITY'
        ? this.hypothesesText
            .split('\n')
            .map((hypothesis) => hypothesis.trim())
            .filter((hypothesis) => hypothesis.length > 0)
        : [];

    this.rcaService
      .runAnalysis(this.selectedRcaMethod, hypotheses)
      .pipe(finalize(() => (this.isLoading = false)))
      .subscribe({
        next: (result) => {
          this.analysisResult = result;
        },
        error: (error: unknown) => {
          this.errorMessage = this.getErrorMessage(error);
        },
      });
  }

  private getErrorMessage(error: unknown): string {
    if (error instanceof HttpErrorResponse) {
      const detail = error.error?.detail;
      return typeof detail === 'string' ? detail : error.message;
    }

    if (error instanceof Error) {
      return error.message;
    }

    return 'RCA analysis failed.';
  }

  handleResponsiveChange(
    left: number,
    top: number,
    width: number,
    height: number
  ): void {}

  handleVisibilityChange(visibility: boolean): void {}

  handleZIndexChange(
    logicalZIndex: LogicalZIndex,
    defaultZIndex: string
  ): void {}
}

export namespace RCAComponent {
  export const componentName = 'RCAComponent';
}
