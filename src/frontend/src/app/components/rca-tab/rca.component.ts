import { Component, ElementRef, Renderer2 } from '@angular/core';
import { LogicalZIndex } from 'golden-layout';
import { LayoutChangeDirective } from 'src/app/directives/layout-change/layout-change.directive';

@Component({
  selector: 'app-rca',
  templateUrl: './rca.component.html',
  styleUrls: ['./rca.component.scss'],
})
export class RCAComponent extends LayoutChangeDirective {
  selectedRcaMethod = 'AITIA-PM';

  constructor(renderer: Renderer2, elRef: ElementRef) {
    super(elRef.nativeElement, renderer);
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
