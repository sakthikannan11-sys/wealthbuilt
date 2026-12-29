import { expect, type Locator, type Page } from '@playwright/test';

/** Shared page behavior for the Wealthbuilt guides. */
export abstract class BasePage {
  constructor(protected readonly page: Page) {}

  protected byTestId(testId: string): Locator {
    return this.page.getByTestId(testId);
  }

  /** The header on every page: the logo and the search button. */
  async expectHeader(): Promise<void> {
    await expect(this.byTestId('logo')).toBeVisible();
    await expect(this.byTestId('search-open')).toBeVisible();
  }
}
