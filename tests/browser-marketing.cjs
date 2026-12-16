// Offline Chromium smoke; HTML rendered by Flask, all browser requests intercepted.
const assert = require('node:assert/strict');
const { readFile } = require('node:fs/promises');
const path = require('node:path');
const { chromium } = require('playwright');
const [htmlFile, staticDir, mode] = process.argv.slice(2);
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
      let kpiRequests = 0;
      page.on('pageerror', (error) => errors.push(error.message));
      page.on('console', (message) => {
        if (/reader@example\.invalid|synthetic diagnostic/.test(message.text())) errors.push('form data logged');
      });
      await context.route('**/*', async (route) => {
        const url = new URL(route.request().url());
        if (url.origin !== origin) return route.abort();
        if (url.pathname === '/') return route.fulfill({ contentType: 'text/html', body: html });
        if (url.pathname === '/api/kpi') {
          kpiRequests += 1;
          return route.fulfill({ json: { data: { mc_subscribed: 42 } } });
        }
        if (['/subscribe', '/feedback'].includes(url.pathname)) {
          assert.equal(route.request().method(), 'POST');
          posts.push(url.pathname);
          return url.pathname === '/subscribe' || posts.filter(p => p === '/feedback').length > 1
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
      await wait(page, '#kpi-mc-subscribed', '^42$');
      const duplicateIds = await page.locator('[id]').evaluateAll(els => els.map(e => e.id).filter((id, i, ids) => ids.indexOf(id) !== i));
      const missingAnchors = await page.locator('a[href^="#"]:not([in-progress])').evaluateAll(
        links => links.map(link => link.hash.slice(1)).filter(id => !document.getElementById(id)),
      );
      assert.deepEqual(missingAnchors, []);
      assert.deepEqual(missed, []);
      if (mode === 'baseline') {
        await page.locator('a[in-progress]:visible').first().press('Enter');
        console.log(`${width}px baseline: duplicate IDs ${duplicateIds.join(', ')}; modal focuses ${await page.evaluate(() => document.activeElement.tagName)}; feedback field labels ${await page.locator('#submit-form label').count()}`);
        await context.close();
        continue;
      }
      assert.deepEqual(duplicateIds, []);
      assert.equal(kpiRequests, 1);
      if (width < 1000) {
        const menu = page.getByRole('button', { name: 'Menu' });
        await menu.press('Enter');
        assert.equal(await menu.getAttribute('aria-expanded'), 'true');
        await page.locator('#mobile-menu a[href="#about"]').press('Enter');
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
      const subscribe = page.locator('#email');
      await subscribe.fill('reader@example.invalid');
      await subscribe.press('Enter');
      await wait(page, '#subscribe-success[role="status"]', 'Request received');
      assert.equal(await page.locator('#feedback-panel').isVisible(), false);
      await page.locator('#submit-button').press('Enter');
      assert.equal(await page.evaluate(() => document.activeElement.id), 'feedback-name');
      await page.locator('#submit-form').getByLabel('Email').fill('reader@example.invalid');
      await page.getByLabel('Message (10 to 1000 characters)').fill('Synthetic test message');
      await page.locator('#feedback-send').press('Enter');
      await wait(page, '#submit-error[role="alert"]', '^Could not send feedback');
      await page.locator('#feedback-send').press('Enter');
      await wait(page, '#submit-success[role="status"]', 'submitted');
      assert.deepEqual(posts, ['/subscribe', '/feedback', '/feedback']);
      assert.deepEqual(errors, []);
      console.log(`${width}px: nav, assets, keyboard modal, labels and mocked forms passed`);
      await context.close();
    }
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
