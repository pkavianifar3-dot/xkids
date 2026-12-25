import { expect, test } from '@playwright/test';

test('home page renders', async ({ page }) => {
  const response = await page.goto('./');
  expect(response.status()).toBe(200);
  await expect(page).toHaveTitle(/\S/);
  await expect(page.locator('h1').first()).toBeVisible();
});

test('missing nested route shows the custom 404', async ({ page }) => {
  const response = await page.goto('./__xkids_smoke_missing__/nested/');
  expect(response.status()).toBe(404);
  await expect(page.locator('h1').first()).toBeVisible();
  await expect(page.locator('main a, section a').first()).toBeVisible();
});

test('robots and resources referenced by the home page are served', async ({ page, request }) => {
  const rootResponse = await page.goto('./');
  const root = new URL(rootResponse.url());
  const robots = await request.get(new URL('robots.txt', root).href);
  expect(robots.ok()).toBeTruthy();
  expect(await robots.text()).toMatch(/^User-agent:/mi);

  const links = await page.locator('link[rel=stylesheet], link[rel~=icon], script[src], img[src], main a[href]')
    .evaluateAll(nodes => nodes.map(node => ({ url: node.href || node.src, isLink: node.tagName === 'A' })));
  const unique = new Map();
  for (const { url, isLink } of links) {
    const parsed = new URL(url);
    if (parsed.origin === root.origin && !parsed.search && parsed.pathname !== root.pathname) {
      unique.set(parsed.origin + parsed.pathname, isLink);
    }
  }
  for (const [url, isLink] of [...unique].slice(0, 30)) {
    const response = await request.get(url);
    expect(response.ok(), url).toBeTruthy();
    if (isLink && /\/(?:[^/.]+\/)?$|\.html$/i.test(new URL(url).pathname)) {
      expect(response.headers()['content-type'], url).toMatch(/text\/html/i);
    }
  }
});
