import { ComponentFixture, TestBed } from '@angular/core/testing';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { of } from 'rxjs';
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
      of({ method: '2', results: { findings: [] } })
    );

    await TestBed.configureTestingModule({
      imports: [CommonModule, FormsModule],
      declarations: [RCAComponent],
      providers: [
        { provide: RootCauseAnalysisService, useValue: rcaService },
      ],
    }).compileComponents();

    fixture = TestBed.createComponent(RCAComponent);
    fixture.detectChanges();
  });

  it('renders the method selector and shows hypotheses input for method 2', () => {
    const select: HTMLSelectElement =
      fixture.nativeElement.querySelector('#rca-method');
    expect(select.options.length).toBe(4);
    expect(
      fixture.nativeElement.querySelector('#rca-method-2-input')
    ).toBeNull();

    fixture.componentInstance.selectedRcaMethod = '2';
    fixture.detectChanges();

    expect(
      fixture.nativeElement.querySelector('#rca-method-2-input')
    ).not.toBeNull();
  });

  it('sends the selected method and hypotheses as a list', () => {
    fixture.componentInstance.selectedRcaMethod = '2';
    fixture.componentInstance.hypothesesText = 'first hypothesis\n second one ';
    fixture.componentInstance.runAnalysis();

    expect(rcaService.runAnalysis).toHaveBeenCalledWith('2', [
      'first hypothesis',
      'second one',
    ]);
  });
});
