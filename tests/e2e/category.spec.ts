import { ctcGuide } from '../../support/guides';
import { test } from '../fixtures/pages';

test.describe('category pages', () => {
  test('opens a category that has a guide', async ({ homePage, categoryPage }) => {
    await homePage.open();
    await homePage.openCategory('budgeting');
    await categoryPage.expectTitle('Budgeting');
    await categoryPage.expectGuideLink(ctcGuide.title);
  });

  test('shows the empty state when a category has no guide', async ({ homePage, categoryPage }) => {
    await homePage.open();
    await homePage.openCategory('investments');
    await categoryPage.expectTitle('Investments');
    await categoryPage.expectEmpty();
  });
});
