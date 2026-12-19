import { ComponentFixture, TestBed } from '@angular/core/testing';
import { RCAComponent } from './rca.component';

describe('RCAComponent', () => {
  let fixture: ComponentFixture<RCAComponent>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      declarations: [RCAComponent],
    }).compileComponents();

    fixture = TestBed.createComponent(RCAComponent);
    fixture.detectChanges();
  });

  it('should render a basic root cause analysis panel', () => {
    expect(fixture.nativeElement.textContent).toContain('Root Cause Analysis');
    expect(fixture.nativeElement.textContent).toContain(
      'RCA content will be added here.'
    );
  });
});
