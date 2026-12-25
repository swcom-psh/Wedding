// Run with Node.js and Playwright Chromium: node tools/test_gallery.cjs
const { chromium } = require('playwright');
const assert = require('node:assert/strict');
const path = require('node:path');
const { pathToFileURL } = require('node:url');

(async () => {
  const browser = await chromium.launch();
  let resume;
  const pending = new Promise(resolve => { resume = resolve; });
  try {
    const page = await browser.newPage({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
    page.setDefaultTimeout(5000);
    // 7번 원본을 붙잡아 두고, 8번 사진이 화면에 뜬 뒤에 응답시켜요.
    await page.route('**/*', async route => {
      const url = new URL(route.request().url());
      if (url.protocol !== 'file:') return route.abort();
      if (url.pathname.endsWith('/gallery/07.jpg')) await pending;
      return route.continue();
    });
    await page.goto(pathToFileURL(path.resolve(__dirname, '../index.html')).href);
    const stamp = n => page.locator('.stamp').nth(n - 1).tap();
    const waitForPhoto = file => page.waitForFunction(file => {
      const img = document.querySelector('#lightbox.open .lb-stage img');
      return img?.naturalWidth && img.currentSrc.includes('/gallery/' + file + '?');
    }, file);
    await stamp(1);
    await waitForPhoto('01.jpg');
    const center = () => page.screenshot({ clip: { x: 90, y: 360, width: 210, height: 124 }, animations: 'disabled' });
    const first = await center();
    await page.tap('.lb-close');
    await page.waitForFunction(() => !history.state?.lb);
    await page.locator('#lightbox').waitFor({ state: 'hidden' });
    await stamp(7);
    await page.waitForFunction(() => document.querySelector('.lb-count').textContent.startsWith('7 /'));
    await page.waitForTimeout(400);
    assert.ok(!(await center()).equals(first), '07 selected but 01 is still displayed');
    await waitForPhoto('thumb/07.jpg');
    await page.tap('.lb-next');
    await waitForPhoto('08.jpg');
    resume();
    await page.waitForTimeout(400);
    await waitForPhoto('08.jpg');
    await page.tap('.lb-prev');
    await waitForPhoto('07.jpg');
    await page.tap('.lb-close');
    await page.locator('#lightbox').waitFor({ state: 'hidden' });
    await stamp(3);
    await page.touchscreen.tap(195, 404);
    await page.locator('#lightbox').waitFor({ state: 'hidden' });
    console.log('PASS: gallery preview, late response, reverse navigation, quick close');
  } finally {
    resume();
    await browser.close();
  }
})().catch(err => { console.error(err); process.exitCode = 1; });
