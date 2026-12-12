// Optional live check. Requires Playwright plus the selected browser.
// Run: node scripts/test_profile_frames.cjs [chromium|firefox|webkit]
// This tests the signed-out github.com profile, not a local Markdown preview.
const assert = require('node:assert/strict');
const playwright = require('playwright');

const images = '.markdown-body img[src*="assets/profile-"]';
const assets = /\/assets\/profile-(?:korridot|research|nova|learning)\.de\.svg(?:\?|$)/;

async function check(browser, viewport) {
  const page = await browser.newPage({ viewport, locale: 'de-DE' });
  const gates = new Map();
  try {
    await page.route(assets, async route => {
      const file = new URL(route.request().url()).pathname.split('/').pop();
      await new Promise(resolve => gates.set(file, resolve));
      await route.continue();
    });
    await page.addInitScript(selector => {
      window.cardFrames = [];
      requestAnimationFrame(function tick() {
        const cards = [...document.querySelectorAll(selector)];
        const next = document.querySelectorAll('.markdown-body h2')[1];
        if (cards.length === 4 && next) {
          const table = cards[0].closest('table');
          const origin = table.getBoundingClientRect();
          // Ignore movement outside the README, including the GitHub header.
          const links = [...table.querySelectorAll('a')].filter(a => !a.querySelector('img'));
          window.cardFrames.push([...cards, ...links, next].flatMap(element => {
            const r = element.getBoundingClientRect();
            return [r.x - origin.x, r.y - origin.y, r.width, r.height];
          }));
        }
        requestAnimationFrame(tick);
      });
    }, images);

    await page.goto('https://github.com/Juri-Halveth', { waitUntil: 'domcontentloaded' });
    const cards = page.locator(images);
    await cards.nth(3).scrollIntoViewIfNeeded();
    await page.waitForFunction(() => window.cardFrames.length >= 2);
    assert.equal(gates.size, 4, 'Expected four pending SVG requests');
    for (const index of [3, 0, 2, 1]) {
      const card = cards.nth(index);
      const file = await card.evaluate(img => {
        if (img.complete || img.alt.trim() || !img.parentElement.getAttribute('aria-label')?.trim()) {
          throw Error('Expected a pending, visually empty card with a named link');
        }
        return new URL(img.src).pathname.split('/').pop();
      });
      gates.get(file)();
      await card.evaluate(img => img.decode());
      await page.evaluate(() => new Promise(resolve =>
        requestAnimationFrame(() => requestAnimationFrame(() => resolve()))));
    }
    const frames = await page.evaluate(() => window.cardFrames);
    const last = frames.at(-1);
    assert.equal(last.length, (4 + 8 + 1) * 4);
    for (const frame of frames) {
      assert.equal(frame.length, last.length);
      assert(frame.every((v, i) => Math.abs(v - last[i]) <= 1),
        'Card, link or following heading moved by more than one CSS pixel');
    }
    console.log(viewport.width, 'px,', frames.length, 'stable profile frames');
  } finally {
    for (const release of gates.values()) release();
    await page.close();
  }
}

async function main() {
  const engine = process.argv[2] || 'chromium';
  assert(['chromium', 'firefox', 'webkit'].includes(engine));
  const browser = await playwright[engine].launch();
  try {
    await check(browser, { width: 1440, height: 1000 });
    await check(browser, { width: 390, height: 844 });
  } finally {
    await browser.close();
  }
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
