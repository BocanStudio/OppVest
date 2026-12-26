// Offline Chromium smoke; HTML rendered by Flask, all browser requests intercepted.
const assert = require('node:assert/strict');
const { readFile } = require('node:fs/promises');
const path = require('node:path');
const { chromium } = require('playwright');
const [htmlFile, staticDir] = process.argv.slice(2);
const origin = 'http://oppvest.invalid';
const wait = (page, selector, pattern) => page.waitForFunction(
  ([selector, pattern]) => new RegExp(pattern).test(document.querySelector(selector)?.textContent || ''),
  [selector, pattern],
);

(async () => {
  const browser = await chromium.launch({
    timeout: 5000,
    args: ['--disable-background-networking', '--host-resolver-rules=MAP * ~NOTFOUND'],
  });
  try {
    const html = await readFile(htmlFile, 'utf8');
    for (const width of [390, 1440]) {
      const context = await browser.newContext({ viewport: { width, height: 850 }, serviceWorkers: 'block', reducedMotion: 'reduce' });
      const page = await context.newPage();
      const errors = [];
      const posts = [];
      const missed = [];
      page.on('pageerror', (error) => errors.push(error.message));
      page.on('console', (message) => {
        if (/reader@example\.invalid|synthetic diagnostic/.test(message.text())) errors.push('form data logged');
      });
      await context.route('**/*', async (route) => {
        const url = new URL(route.request().url());
        if (url.origin !== origin) return route.abort();
        if (url.pathname === '/') return route.fulfill({ contentType: 'text/html', body: html });
        if (['/subscribe', '/feedback'].includes(url.pathname)) {
          assert.equal(route.request().method(), 'POST');
          posts.push(url.pathname);
          return posts.filter(p => p === url.pathname).length > 1
            ? route.fulfill({ json: { ok: true } })
            : route.fulfill({ status: 503, json: { ok: false, detail: 'synthetic diagnostic' } });
        }
        if (/^\/static\/(?:css|js|img)\/[\w.-]+$/.test(url.pathname)) {
          return route.fulfill({ path: path.join(staticDir, url.pathname.slice('/static/'.length)) });
        }
        missed.push(url.pathname);
        return route.abort();
      });
      await page.goto(origin);
      assert.equal(await page.getByRole('heading', { name: 'Development Status' }).isVisible(), true);
      assert.equal(await page.locator('#kpi, [id^="kpi-"], [data-tooltip]').count(), 0);
      assert.equal(await page.getByRole('heading', { name: 'Key Performance Indicators' }).count(), 0);
      const duplicateIds = await page.locator('[id]').evaluateAll(els => els.map(e => e.id).filter((id, i, ids) => ids.indexOf(id) !== i));
      const missingAnchors = await page.locator('a[href^="#"]:not([in-progress])').evaluateAll(
        links => links.map(link => link.hash.slice(1)).filter(id => !document.getElementById(id)),
      );
      assert.deepEqual(missingAnchors, []);
      assert.deepEqual(duplicateIds, []);
      if (width < 1000) {
        const menu = page.getByRole('button', { name: 'Menu' });
        const nav = page.locator('#mobile-menu');
        const about = nav.locator('a[href="#about"]');
        await menu.press('Enter');
        assert.equal(await menu.getAttribute('aria-expanded'), 'true');
        await about.focus();
        await page.keyboard.press('Escape');
        await nav.waitFor({ state: 'hidden' });
        assert.equal(await menu.getAttribute('aria-expanded'), 'false');
        assert.equal(await menu.evaluate(el => el === document.activeElement), true);
        await page.keyboard.press('Enter');
        await about.press('Enter');
        assert.equal(await menu.getAttribute('aria-expanded'), 'false');
        assert.equal(await page.evaluate(() => document.activeElement.id), 'about');
        assert.equal(new URL(page.url()).hash, '#about');
      }
      const trigger = page.locator('a[in-progress]:visible').first();
      await trigger.press('Enter');
      const dialog = page.getByRole('dialog', { name: 'Coming soon' });
      await dialog.waitFor();
      assert.equal(await page.evaluate(() => document.activeElement.textContent.trim()), 'Close');
      await page.keyboard.press('Shift+Tab');
      assert.equal(await page.evaluate(() => document.activeElement.getAttribute('aria-label')), 'Dismiss');
      await page.keyboard.press('Escape');
      await dialog.waitFor({ state: 'hidden' });
      assert.equal(await trigger.evaluate(el => el === document.activeElement), true);
      const subscribe = page.getByRole('form', { name: 'Subscribe to OppVest updates' }).getByRole('textbox', { name: 'Email', exact: true });
      await subscribe.fill('reader@example.invalid');
      await subscribe.press('Enter');
      await wait(page, '#subscribe-error[role="alert"]', '^Could not subscribe');
      assert.equal(await subscribe.inputValue(), 'reader@example.invalid');
      assert.equal(await page.locator('#subscribe-success').textContent(), '');
      await subscribe.press('Enter');
      await wait(page, '#subscribe-success[role="status"]', '^Request received');
      assert.equal(await subscribe.inputValue(), '');
      assert.equal(await page.locator('#subscribe-error').textContent(), '');
      assert.equal(await page.locator('#feedback-panel').isVisible(), false);
      await page.locator('#submit-button').press('Enter');
      assert.equal(await page.evaluate(() => document.activeElement.id), 'feedback-name');
      await page.locator('#submit-form').getByLabel('Email').fill('reader@example.invalid');
      await page.getByLabel('Message (10 to 1000 characters)').fill('Synthetic test message');
      await page.locator('#feedback-send').press('Enter');
      await wait(page, '#submit-error[role="alert"]', '^Could not send feedback');
      await page.locator('#feedback-send').press('Enter');
      await wait(page, '#submit-success[role="status"]', 'submitted');
      assert.equal(await page.locator('#submit-error').textContent(), '');
      assert.deepEqual(posts, ['/subscribe', '/subscribe', '/feedback', '/feedback']);
      assert.deepEqual(errors, []);
      assert.deepEqual(missed, [], 'unexpected same-origin requests (including any retired KPI fetch)');
      console.log(`${width}px: status visible, no KPI markup or fetch; nav, assets, keyboard modal and mocked forms passed`);
      await context.close();
    }
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
