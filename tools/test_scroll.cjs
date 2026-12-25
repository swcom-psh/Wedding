// Run with Node.js and Playwright Chromium: node tools/test_scroll.cjs
const assert = require('node:assert/strict');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const { chromium } = require('playwright');

async function check(browser, reducedMotion) {
  const page = await browser.newPage({
    viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, reducedMotion,
  });
  page.setDefaultTimeout(5000);
  const items = ['one', 'two'].map(id => ({ id, name: id, message: id, time: 1 }));
  // 실제 방명록과 외부 서비스에는 요청을 보내지 않아요.
  await page.route('**/*', route => {
    const url = new URL(route.request().url());
    if (url.protocol === 'file:') return route.continue();
    if (url.hostname === 'script.google.com' && route.request().method() === 'GET')
      return route.fulfill({ json: { items }, headers: { 'Access-Control-Allow-Origin': '*' } });
    return route.abort();
  });
  await page.goto(pathToFileURL(path.resolve(__dirname, '../index.html')).href);

  async function roundTrip(selector, dialog, close) {
    const opener = page.locator(selector).first();
    await opener.evaluate(el => el.scrollIntoView({ block: 'center', behavior: 'instant' }));
    await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
    await page.waitForFunction(() =>
      [...document.querySelectorAll('.reveal.in')].every(el => !el.getAnimations().length));
    const before = await page.evaluate(() => scrollY);
    assert.ok(before > 500);
    const box = await opener.boundingBox();
    await page.touchscreen.tap(box.x + box.width / 2, box.y + box.height / 2);
    await page.locator(dialog + '.open').waitFor();
    await close();
    await page.locator(dialog + '.open').waitFor({ state: 'detached' });
    // popstate 직후에 브라우저가 뒤늦게 스크롤을 복원하는 경우까지 확인해요.
    await page.waitForTimeout(500);
    const after = await page.evaluate(() => scrollY);
    console.log(reducedMotion, selector, before, '->', after);
    assert.ok(Math.abs(before - after) <= 1, selector + ' moved the page');
  }

  await page.locator('#guestbook').scrollIntoViewIfNeeded();
  await page.locator('#gb-list .gb-read').first().waitFor();
  await roundTrip('#gb-all', '#gb-all-sheet', () => page.tap('#gb-all-sheet [data-close]'));
  await roundTrip('#gb-write', '#gb-write-sheet', () => page.goBack());
  await roundTrip('.stamp', '#lightbox', () => page.tap('.lb-close'));
  await page.close();
}

(async () => {
  const browser = await chromium.launch();
  try {
    for (const motion of ['reduce', 'no-preference']) await check(browser, motion);
  } finally {
    await browser.close();
  }
})().catch(err => { console.error(err); process.exitCode = 1; });
