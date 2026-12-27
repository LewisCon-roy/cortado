import { ComponentFixture, TestBed } from '@angular/core/testing';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { of } from 'rxjs';
import { RcaAnalysisResponse } from 'src/app/services/rootCauseAnalysisService/model';
import { RCAComponent } from './rca.component';
import { RootCauseAnalysisService } from 'src/app/services/rootCauseAnalysisService/root-cause-analysis.service';

describe('RCAComponent', () => {
  let fixture: ComponentFixture<RCAComponent>;
  let rcaService: jasmine.SpyObj<RootCauseAnalysisService>;

  beforeEach(async () => {
    rcaService = jasmine.createSpyObj('RootCauseAnalysisService', [
      'runAnalysis',
    ]);
    rcaService.runAnalysis.and.returnValue(
      of<RcaAnalysisResponse>({
        method: 'GRANGER_CAUSALITY',
        results: { findings: [] },
      })
    );

    await TestBed.configureTestingModule({
      imports: [CommonModule, FormsModule],
      declarations: [RCAComponent],
      providers: [{ provide: RootCauseAnalysisService, useValue: rcaService }],
    }).compileComponents();

    fixture = TestBed.createComponent(RCAComponent);
    fixture.detectChanges();
  });

  it('renders the method selector and shows hypotheses for Granger Causality', () => {
    const select: HTMLSelectElement =
      fixture.nativeElement.querySelector('#rca-method');
    expect(select.options.length).toBe(4);
    expect(
      fixture.nativeElement.querySelector('#rca-method-2-input')
    ).toBeNull();

    fixture.componentInstance.selectedRcaMethod = 'GRANGER_CAUSALITY';
    fixture.detectChanges();

    expect(
      fixture.nativeElement.querySelector('#rca-method-2-input')
    ).not.toBeNull();
  });

  it('sends hypotheses and custom method parameters as a parameter list', () => {
    fixture.componentInstance.selectedRcaMethod = 'GRANGER_CAUSALITY';
    fixture.componentInstance.hypothesesText = 'first hypothesis\n second one ';
    fixture.componentInstance.addParameter();
    fixture.componentInstance.methodParameters[0].name = 'max_lag';
    fixture.componentInstance.methodParameters[0].valueJson = '3';
    fixture.componentInstance.runAnalysis();

    expect(rcaService.runAnalysis).toHaveBeenCalledWith('GRANGER_CAUSALITY', [
      { name: 'max_lag', value: 3 },
      { name: 'hypotheses', value: ['first hypothesis', 'second one'] },
    ]);
  });

  it('sends AITIA-PM hypothesis types with their JSON arguments', () => {
    fixture.componentInstance.addAitiaHypothesis();
    fixture.componentInstance.aitiaHypotheses[0].argumentsJson =
      '{"activities": true, "resources": false, "attributes": ["priority"]}';
    fixture.componentInstance.addAitiaHypothesis();
    fixture.componentInstance.setAitiaHypothesisType(
      fixture.componentInstance.aitiaHypotheses[1],
      'observe_case_delay'
    );
    fixture.componentInstance.aitiaHypotheses[1].argumentsJson =
      '{"threshold": 0.5}';

    fixture.componentInstance.runAnalysis();

    expect(rcaService.runAnalysis).toHaveBeenCalledWith('AITIA_PM', [
      {
        name: 'observe_exists',
        value: {
          activities: true,
          resources: false,
          attributes: ['priority'],
        },
      },
      { name: 'observe_case_delay', value: { threshold: 0.5 } },
    ]);
  });

  it('sends AITIA-PM effects as a parameter list', () => {
    fixture.componentInstance.effectsText = 'Cancel Order\n Escalate ';

    fixture.componentInstance.runAnalysis();

    expect(rcaService.runAnalysis).toHaveBeenCalledWith('AITIA_PM', [
      { name: 'effects', value: ['Cancel Order', 'Escalate'] },
    ]);
  });

  it('defaults specific activity observations to the concept:name column', () => {
    fixture.componentInstance.addAitiaHypothesis();
    fixture.componentInstance.setAitiaHypothesisType(
      fixture.componentInstance.aitiaHypotheses[0],
      'observe_exists_single_value'
    );

    expect(
      JSON.parse(fixture.componentInstance.aitiaHypotheses[0].argumentsJson)
    ).toEqual({ attribute: 'concept:name', value: '' });
  });

  it('keeps parameter drafts separate for each method', () => {
    fixture.componentInstance.selectedRcaMethod = 'ENRICHED_EVENT_LOG';
    fixture.componentInstance.addParameter();
    fixture.componentInstance.methodParameters[0].name = 'only_for_enriched';

    fixture.componentInstance.selectedRcaMethod = 'STRUCTURAL_EQUATION_MODELS';
    expect(fixture.componentInstance.methodParameters).toEqual([]);

    fixture.componentInstance.selectedRcaMethod = 'ENRICHED_EVENT_LOG';
    expect(fixture.componentInstance.methodParameters[0].name).toBe(
      'only_for_enriched'
    );
  });

  it('does not send AITIA-PM hypothesis arguments with invalid JSON', () => {
    fixture.componentInstance.addAitiaHypothesis();
    fixture.componentInstance.aitiaHypotheses[0].argumentsJson = '{invalid';
    fixture.componentInstance.runAnalysis();

    expect(rcaService.runAnalysis).not.toHaveBeenCalled();
    expect(fixture.componentInstance.parameterErrorMessage).toContain(
      'valid JSON'
    );
  });

  it('does not send parameters with invalid JSON values', () => {
    fixture.componentInstance.selectedRcaMethod = 'ENRICHED_EVENT_LOG';
    fixture.componentInstance.addParameter();
    fixture.componentInstance.methodParameters[0].name = 'max_lag';
    fixture.componentInstance.methodParameters[0].valueJson = 'not-json';
    fixture.componentInstance.runAnalysis();

    expect(rcaService.runAnalysis).not.toHaveBeenCalled();
    expect(fixture.componentInstance.parameterErrorMessage).toContain(
      'valid JSON'
    );
  });
});
