import { ctcGuide } from '../../support/guides';
import { test } from '../fixtures/pages';

test.describe('home', () => {
  test('lists the essential guide and the category counts', async ({ homePage }) => {
    await homePage.open();
    await homePage.expectGuideListed(ctcGuide);
    await homePage.expectCategory('budgeting', '1 guide');
    await homePage.expectCategory('estate-planning', '0 guides');
  });

  test('opens a guide from Start Here', async ({ homePage, guidePage }) => {
    await homePage.open();
    await homePage.openGuide(ctcGuide);
    await guidePage.expectGuide(ctcGuide);
  });
});
