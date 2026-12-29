import { expect } from '@playwright/test';
import { type Guide } from '../support/guides';
import { BasePage } from './base.page';

export class GuidePage extends BasePage {
  async expectGuide(guide: Guide): Promise<void> {
    await expect(this.page).toHaveURL(new RegExp(`${guide.categorySlug}/${guide.slug}/?$`));
    await expect(this.byTestId('guide-title')).toHaveText(guide.title);
    await expect(this.byTestId('reader-question')).toContainText(guide.readerQuestion);
    await expect(this.page.getByText(guide.exampleAmount, { exact: false }).first()).toBeVisible();
  }
}
