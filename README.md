# Wealthbuilt

Money rules, shown in rupees.

Short playbooks on budgeting, debt, insurance, investing, retirement, and tax. One worked rupee example in each guide.

The public site is [wealthbuilt.vercel.app](https://wealthbuilt.vercel.app/). Guides are Markdown in `content/`. `python serve.py` turns them into the site. The end-to-end tests use Playwright and a page object model, in the same shape as Playwright-Framework-Testaidemo.

## Setup

Node.js 20 or newer, and Python 3. Styles are Tailwind utility classes. `src/tailwind.css` is the source, and `npm run css` writes `static/style.css`.

```bash
npm ci
npm run css
npx playwright install
```

`npx playwright install` downloads Chromium, Firefox, and WebKit. Use `npx playwright install chromium` if you only want the Chromium project.

## Run

```bash
npm test                 # Chromium, Firefox, and WebKit
npm run test:chromium   # Chromium only
npm run test:headed     # Chromium with the browser visible
npm run report           # open the HTML report
npm run typecheck        # check the TypeScript without running tests
```

Playwright starts `python serve.py` on http://127.0.0.1:4173 before the tests. If that preview is already running, the tests reuse it.

## Tests

| File | What it covers |
| --- | --- |
| `tests/e2e/home.spec.ts` | Essential guide card, category counts, and opening a guide |
| `tests/e2e/search.spec.ts` | Search by title, the empty state, and opening a result |
| `tests/e2e/category.spec.ts` | A category with a guide, and an empty category |

The home and search tests open **From CTC to the money you can assign** and check the reader question and the ₹27,633.33 example.

## Architecture overview

Specs describe what the reader does. Page objects know how to do it on the site. Fixtures hand the page objects to each test. The guides module holds the titles and example amounts.

```mermaid
flowchart TD
  config["playwright.config.ts<br/>base URL, timeouts, retries,<br/>Chromium, Firefox, WebKit"]
  specs["Specs<br/>tests/e2e/*.spec.ts"]
  fixtures["Page object fixtures<br/>tests/fixtures/pages.ts"]
  pages["Page objects<br/>pages/*.page.ts"]
  base["BasePage<br/>pages/base.page.ts"]
  data["Guide data<br/>support/guides.ts"]
  app["Wealthbuilt<br/>python serve.py"]

  config -->|runs in each browser| specs
  specs -->|asks for page objects by name| fixtures
  fixtures -->|creates new ones for each test| pages
  specs -->|titles and example amounts| data
  pages -->|formats checks with| data
  pages -->|extends| base
  pages -->|drives through data-testid locators| app
```

### Layers

- **Specs** (`tests/e2e/`): one file per feature. A test reads as the reader's journey. Specs don't use locators of their own.
- **Fixtures** (`tests/fixtures/pages.ts`): extends Playwright's `test` with a fixture for each page object.
- **Page objects** (`pages/`): one class per screen. Methods are actions, such as `openGuide`, or checks named `expect…`.
- **BasePage** (`pages/base.page.ts`): shared `byTestId` helper and the header check.
- **Guide data** (`support/guides.ts`): the guide title, slug, and the rupee amount the test expects.
- **Config** (`playwright.config.ts`): base URL `http://127.0.0.1:4173`; timeouts of 90 s per test, 15 s per action and assertion, and 30 s per navigation; two retries and one worker on CI.

### Design rules

- **Locators use `data-testid` only.** The site publishes those ids as the selector contract.
- **Expected values come from `support/guides.ts`, not from literals in the spec.**
- **Each test starts clean.** Playwright gives every test a new browser context.

### Adding a test

1. Add any new guide used by tests to `support/guides.ts`.
2. Add the actions and checks to the page object for that screen. For a new screen, create a class that extends `BasePage` and register a fixture in `tests/fixtures/pages.ts`.
3. Write the spec in `tests/e2e/`, importing `test` from `../fixtures/pages`.
4. Run `npm run typecheck`, then `npx playwright test tests/e2e/<name>.spec.ts`.

## Project structure

```text
Wealthbuilt/
├── .github/
│   └── workflows/
│         └── playwright.yml          CI: type-check, run the suite, upload the HTML report
├── pages/                            Page objects; locators use data-testid
│   ├── base.page.ts                  Shared base class and the header check
│   ├── home.page.ts                  Home: essential guides and category cards
│   ├── guide.page.ts                 A guide's title, question, and example amount
│   ├── category.page.ts              Category title, guide link, and empty state
│   └── search.page.ts                Search dialog, a match, and the empty state
├── support/
│   └── guides.ts                     Guide titles, slugs, and example amounts
├── tests/
│   ├── e2e/                          Specs, one per feature
│   │   ├── home.spec.ts
│   │   ├── search.spec.ts
│   │   └── category.spec.ts
│   └── fixtures/
│         └── pages.ts                A fixture for each page object
├── content/                          The guides, as Markdown
├── static/                           CSS, JavaScript, and images
├── templates/                        Blank guide
├── serve.py                          Local preview and the Vercel build
├── playwright.config.ts              Base URL, timeouts, retries, and browser projects
├── tsconfig.json
└── package.json
```

Specs import `test` from `tests/fixtures/pages.ts` instead of `@playwright/test`, so each test can ask for page objects such as `homePage` or `searchPage` by name.

Running the tests writes `playwright-report/` and `test-results/`. Both are git-ignored.

## CI

`.github/workflows/playwright.yml` type-checks the project and runs the suite on pushes and pull requests to `main`, `master`, or `vercel`, then uploads the HTML report as an artifact.
