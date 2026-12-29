import { test as base } from '@playwright/test';
import { CategoryPage } from '../../pages/category.page';
import { GuidePage } from '../../pages/guide.page';
import { HomePage } from '../../pages/home.page';
import { SearchPage } from '../../pages/search.page';

type GuideFixtures = {
  homePage: HomePage;
  guidePage: GuidePage;
  categoryPage: CategoryPage;
  searchPage: SearchPage;
};

export const test = base.extend<GuideFixtures>({
  homePage: async ({ page }, use) => {
    await use(new HomePage(page));
  },
  guidePage: async ({ page }, use) => {
    await use(new GuidePage(page));
  },
  categoryPage: async ({ page }, use) => {
    await use(new CategoryPage(page));
  },
  searchPage: async ({ page }, use) => {
    await use(new SearchPage(page));
  },
});

export { expect } from '@playwright/test';
