import { expect } from '@playwright/test';
import { type Guide } from '../support/guides';
import { BasePage } from './base.page';

export class SearchPage extends BasePage {
  async open(): Promise<void> {
    await this.byTestId('search-open').click();
    await expect(this.byTestId('search-input')).toBeVisible();
  }

  async search(query: string): Promise<void> {
    await this.byTestId('search-input').fill(query);
  }

  async expectResult(guide: Guide): Promise<void> {
    await expect(this.byTestId('search-results').getByTestId('search-result')).toContainText(guide.title);
  }

  async expectNoMatches(): Promise<void> {
    await expect(this.byTestId('search-empty')).toHaveText('No guides match that search.');
  }

  async openResult(guide: Guide): Promise<void> {
    await this.byTestId('search-results').getByRole('link', { name: guide.title }).click();
  }
}
