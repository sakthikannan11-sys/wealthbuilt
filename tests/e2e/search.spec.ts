import { ctcGuide } from '../../support/guides';
import { test } from '../fixtures/pages';

test.describe('search for a guide', () => {
  test.beforeEach(async ({ homePage, searchPage }) => {
    await homePage.open();
    await searchPage.open();
  });

  test('finds a guide by a word in its title', async ({ searchPage, guidePage }) => {
    await searchPage.search('assign');
    await searchPage.expectResult(ctcGuide);
    await searchPage.openResult(ctcGuide);
    await guidePage.expectGuide(ctcGuide);
  });

  test('shows an empty state when nothing matches', async ({ searchPage }) => {
    await searchPage.search('zzzz-not-a-guide');
    await searchPage.expectNoMatches();
  });
});
