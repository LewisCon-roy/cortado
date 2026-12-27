import { HttpErrorResponse } from '@angular/common/http';
import { Component, ElementRef, Renderer2 } from '@angular/core';
import { LogicalZIndex } from 'golden-layout';
import { finalize } from 'rxjs/operators';
import { LayoutChangeDirective } from 'src/app/directives/layout-change/layout-change.directive';
import {
  AitiaPmHypothesisType,
  RcaAnalysisParameter,
  RcaAnalysisResponse,
  RcaMethod,
} from 'src/app/services/rootCauseAnalysisService/model';
import { RootCauseAnalysisService } from 'src/app/services/rootCauseAnalysisService/root-cause-analysis.service';

interface AitiaHypothesisDefinition {
  type: AitiaPmHypothesisType;
  label: string;
  description: string;
  available: boolean;
  defaultArguments: Record<string, unknown>;
}

interface AitiaHypothesisInput {
  type: AitiaPmHypothesisType;
  argumentsJson: string;
}

interface RcaParameterInput {
  name: string;
  valueJson: string;
}

@Component({
  selector: 'app-rca',
  templateUrl: './rca.component.html',
  styleUrls: ['./rca.component.scss'],
})
export class RCAComponent extends LayoutChangeDirective {
  selectedRcaMethod: RcaMethod = 'AITIA_PM';
  hypothesesText = '';
  effectsText = '';
  aitiaHypotheses: AitiaHypothesisInput[] = [];
  readonly aitiaHypothesisOptions: AitiaHypothesisDefinition[] = [
    {
      type: 'observe_exists',
      label: 'Observe existing activities, resources, or attributes',
      description:
        'Arguments: activities (boolean), resources (boolean), attributes ' +
        '(event-data column names, not activity labels). Use “Observe one ' +
        'activity or attribute value” with concept:name to select one activity.',
      available: true,
      defaultArguments: { activities: true, resources: false, attributes: [] },
    },
    {
      type: 'observe_not_exists_attribute',
      label: 'Observe a missing attribute value',
      description:
        'Arguments: attribute_name (string), value (string), by_time (number or null).',
      available: true,
      defaultArguments: { attribute_name: '', value: '', by_time: null },
    },
    {
      type: 'observe_and',
      label: 'Observe when all values occur',
      description: 'Arguments: attribute (string), values (array of values).',
      available: true,
      defaultArguments: { attribute: '', values: [] },
    },
    {
      type: 'observe_or',
      label: 'Observe when any value occurs',
      description: 'Arguments: attribute (string), values (array of values).',
      available: true,
      defaultArguments: { attribute: '', values: [] },
    },
    {
      type: 'observe_not_exists_activity_resource_combo',
      label:
        'Observe a missing activity/resource combination (not implemented)',
      description:
        'Arguments: activity (string), resource (string), by_time (number). This generator is not implemented.',
      available: false,
      defaultArguments: { activity: '', resource: '', by_time: 0 },
    },
    {
      type: 'observe_activity_resource_relations',
      label: 'Observe activity/resource relations',
      description:
        'Arguments: activities (array containing two activity names).',
      available: true,
      defaultArguments: { activities: ['', ''] },
    },
    {
      type: 'observe_directly_follows',
      label: 'Observe directly-follows relations',
      description:
        'Arguments: activity1 (string), activity2 (string), negate (boolean).',
      available: true,
      defaultArguments: {
        activity1: '',
        activity2: '',
        negate: false,
      },
    },
    {
      type: 'observe_follows_within',
      label: 'Observe follows within a time margin',
      description:
        'Arguments: activity1 (string), activity2 (string), margin (number), negative (boolean).',
      available: true,
      defaultArguments: {
        activity1: '',
        activity2: '',
        margin: 1,
        negative: false,
      },
    },
    {
      type: 'observe_case_delay',
      label: 'Observe delayed cases',
      description:
        'Arguments: threshold (number; absolute duration above 1, proportion at or below 1).',
      available: true,
      defaultArguments: { threshold: 0.5 },
    },
    {
      type: 'observe_exists_single_value',
      label: 'Observe one activity or attribute value',
      description:
        'Arguments: attribute (event-data column), value (string). To select ' +
        'one activity, use attribute "concept:name" and its activity name as value.',
      available: true,
      defaultArguments: { attribute: 'concept:name', value: '' },
    },
  ];
  parameterErrorMessage: string | null = null;
  parametersByMethod: Record<RcaMethod, RcaParameterInput[]> = {
    AITIA_PM: [],
    ENRICHED_EVENT_LOG: [],
    GRANGER_CAUSALITY: [],
    STRUCTURAL_EQUATION_MODELS: [],
  };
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

    this.analysisResult = null;
    this.errorMessage = null;
    this.parameterErrorMessage = null;
    const parameters = this.buildParameters();
    if (parameters === null) {
      return;
    }

    this.isLoading = true;

    this.rcaService
      .runAnalysis(this.selectedRcaMethod, parameters)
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

  get methodParameters(): RcaParameterInput[] {
    return this.parametersByMethod[this.selectedRcaMethod];
  }

  addParameter(): void {
    this.methodParameters.push({ name: '', valueJson: '""' });
  }

  addAitiaHypothesis(): void {
    this.aitiaHypotheses.push(this.createAitiaHypothesis('observe_exists'));
  }

  removeAitiaHypothesis(index: number): void {
    this.aitiaHypotheses.splice(index, 1);
  }

  setAitiaHypothesisType(
    hypothesis: AitiaHypothesisInput,
    type: AitiaPmHypothesisType
  ): void {
    hypothesis.type = type;
    hypothesis.argumentsJson = JSON.stringify(
      this.getAitiaHypothesisDefinition(type).defaultArguments,
      null,
      2
    );
  }

  getAitiaHypothesisDefinition(
    type: AitiaPmHypothesisType
  ): AitiaHypothesisDefinition {
    const definition = this.aitiaHypothesisOptions.find(
      (option) => option.type === type
    );
    if (!definition) {
      throw new Error(`Unknown AITIA-PM hypothesis type: ${type}`);
    }
    return definition;
  }

  removeParameter(index: number): void {
    this.methodParameters.splice(index, 1);
  }

  private buildParameters(): RcaAnalysisParameter[] | null {
    if (this.selectedRcaMethod === 'AITIA_PM') {
      return this.buildAitiaParameters();
    }

    const parameters: RcaAnalysisParameter[] = [];
    const names = new Set<string>();

    for (const parameter of this.methodParameters) {
      const name = parameter.name.trim();
      if (!name) {
        this.parameterErrorMessage = 'Enter a name for each added parameter.';
        return null;
      }

      if (names.has(name)) {
        this.parameterErrorMessage = `Parameter name "${name}" is duplicated.`;
        return null;
      }

      let value: unknown;
      try {
        value = JSON.parse(parameter.valueJson);
      } catch (error: unknown) {
        if (!(error instanceof SyntaxError)) {
          throw error;
        }
        this.parameterErrorMessage = `Value for "${name}" must be valid JSON.`;
        return null;
      }

      names.add(name);
      parameters.push({ name, value });
    }

    if (this.selectedRcaMethod === 'GRANGER_CAUSALITY') {
      const hypotheses = this.hypothesesText
        .split('\n')
        .map((hypothesis) => hypothesis.trim())
        .filter((hypothesis) => hypothesis.length > 0);

      if (hypotheses.length > 0) {
        if (names.has('hypotheses')) {
          this.parameterErrorMessage =
            'The "hypotheses" parameter is already provided by the hypotheses field.';
          return null;
        }
        parameters.push({ name: 'hypotheses', value: hypotheses });
      }
    }

    return parameters;
  }

  private buildAitiaParameters(): RcaAnalysisParameter[] | null {
    const parameters: RcaAnalysisParameter[] = [];
    const effects = this.effectsText
      .split('\n')
      .map((effect) => effect.trim())
      .filter((effect) => effect.length > 0);

    if (effects.length > 0) {
      parameters.push({ name: 'effects', value: effects });
    }

    for (const hypothesis of this.aitiaHypotheses) {
      if (!this.getAitiaHypothesisDefinition(hypothesis.type).available) {
        this.parameterErrorMessage =
          'The selected AITIA-PM hypothesis generator is not implemented.';
        return null;
      }

      let value: unknown;
      try {
        value = JSON.parse(hypothesis.argumentsJson);
      } catch (error: unknown) {
        if (!(error instanceof SyntaxError)) {
          throw error;
        }
        this.parameterErrorMessage = `Arguments for "${hypothesis.type}" must be valid JSON.`;
        return null;
      }

      if (value === null || typeof value !== 'object' || Array.isArray(value)) {
        this.parameterErrorMessage = `Arguments for "${hypothesis.type}" must be a JSON object.`;
        return null;
      }

      parameters.push({ name: hypothesis.type, value });
    }

    return parameters;
  }

  private createAitiaHypothesis(
    type: AitiaPmHypothesisType
  ): AitiaHypothesisInput {
    return {
      type,
      argumentsJson: JSON.stringify(
        this.getAitiaHypothesisDefinition(type).defaultArguments,
        null,
        2
      ),
    };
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
