import { expect } from '@playwright/test';
import { type Guide } from '../support/guides';
import { BasePage } from './base.page';

export class HomePage extends BasePage {
  async open(): Promise<void> {
    await this.page.goto('/');
    await expect(this.page.getByRole('heading', { level: 1 })).toBeVisible();
    await this.expectHeader();
  }

  async expectGuideListed(guide: Guide): Promise<void> {
    await expect(this.byTestId(`guide-card-${guide.slug}`)).toBeVisible();
    await expect(this.byTestId(`guide-card-${guide.slug}`)).toContainText(guide.title);
  }

  async openGuide(guide: Guide): Promise<void> {
    await this.byTestId(`guide-card-${guide.slug}`).click();
  }

  async expectCategory(slug: string, label: string): Promise<void> {
    await expect(this.byTestId(`category-card-${slug}`)).toContainText(label);
  }

  async openCategory(slug: string): Promise<void> {
    await this.byTestId(`category-card-${slug}`).click();
  }
}
