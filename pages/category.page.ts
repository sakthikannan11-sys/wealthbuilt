import { expect } from '@playwright/test';
import { BasePage } from './base.page';

export class CategoryPage extends BasePage {
  async expectTitle(name: string): Promise<void> {
    await expect(this.page.getByRole('heading', { level: 1, name })).toBeVisible();
  }

  async expectEmpty(): Promise<void> {
    await expect(this.byTestId('category-empty')).toContainText('No guide is filed here yet.');
  }

  async expectGuideLink(title: string): Promise<void> {
    await expect(this.page.getByRole('link', { name: title })).toBeVisible();
  }
}
