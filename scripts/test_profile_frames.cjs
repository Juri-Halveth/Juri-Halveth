// Optional live check. Requires Playwright plus the selected browser.
// Run: node scripts/test_profile_frames.cjs [chromium|firefox|webkit]
// This tests the signed-out github.com profile, not a local Markdown preview.
const assert = require('node:assert/strict');
const playwright = require('playwright');

const images = '.markdown-body img[src*="assets/profile-"]';
const assets = /\/assets\/profile-(?:korridot|research|nova|learning)\.de\.svg(?:\?|$)/;

async function check(browser, viewport, failFirst = false) {
  const page = await browser.newPage({ viewport, locale: 'de-DE' });
  const gates = new Map();
  try {
    await page.route(assets, async route => {
      const file = new URL(route.request().url()).pathname.split('/').pop();
      await new Promise(resolve => gates.set(file, resolve));
      if (failFirst && file === 'profile-korridot.de.svg') await route.abort();
      else await route.continue();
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
      const decoded = await card.evaluate(img => img.decode().then(() => true, () => false));
      assert.equal(decoded, !(failFirst && index === 0));
      await page.evaluate(() => new Promise(resolve =>
        requestAnimationFrame(() => requestAnimationFrame(() => resolve()))));
    }
    const frames = await page.evaluate(() => window.cardFrames);
    const last = frames.at(-1);
    assert.equal(last.length, (4 + 8 + 1) * 4);
    for (const frame of frames) {
      assert.equal(frame.length, last.length);
      // The failed image can shrink to a native broken-image icon. All links
      // and the other three images must keep their geometry.
      assert(frame.every((v, i) => (failFirst && i < 4) || Math.abs(v - last[i]) <= 1),
        'Card, link or following heading moved by more than one CSS pixel');
    }
    console.log(viewport.width, 'px,', failFirst ? 'one failed image,' : 'all loaded,', frames.length, 'stable frames');
  } finally {
    for (const release of gates.values()) release();
    await page.close();
  }
}

// Check painted pixels across document replacement, including the interval
// before the new DOM contains cards. Playwright routing disables HTTP caching,
// so this needs a fresh, unrouted context separate from the delayed-image tests.
async function checkReload(browser) {
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 }, colorScheme: 'light' });
  const session = await page.context().newCDPSession(page);
  const frames = [];
  session.on('Page.screencastFrame', ({ data, sessionId }) => {
    frames.push(data);
    session.send('Page.screencastFrameAck', { sessionId }).catch(() => {});
  });
  const ready = async () => {
    const cards = page.locator(images);
    await cards.nth(3).waitFor();
    await cards.evaluateAll(list => Promise.all(list.map(img => img.decode())));
    await page.evaluate(() => new Promise(resolve =>
      requestAnimationFrame(() => requestAnimationFrame(() => resolve()))));
  };
  try {
    await page.goto('https://github.com/Juri-Halveth');
    await ready();
    const rects = await page.locator(images).evaluateAll(list => list.map(img => {
      const { x, y, width, height } = img.getBoundingClientRect();
      return [x, y, width, height].map(Math.round);
    }));
    assert.equal(rects.length, 4);
    await session.send('Page.startScreencast', { format: 'png', everyNthFrame: 1 });
    for (let i = 0; i < 3; i++) {
      const start = frames.length;
      await page.reload();
      await ready();
      assert(frames.length > start, 'No browser frame captured during reload');
    }
    await session.send('Page.stopScreencast');
    // Inspect only the four dark SVG interiors in an isolated blank document.
    await page.goto('about:blank');
    const blank = await page.evaluate(async ({ frames, rects }) => {
      const canvas = document.createElement('canvas');
      const ctx = canvas.getContext('2d', { willReadFrequently: true });
      for (const [index, data] of frames.entries()) {
        const image = new Image();
        image.src = 'data:image/png;base64,' + data;
        await image.decode();
        canvas.width = image.width;
        canvas.height = image.height;
        ctx.drawImage(image, 0, 0);
        for (const [card, [x, y, w, h]] of rects.entries()) {
          const pixels = ctx.getImageData(x, y, w, h).data;
          let dark = 0;
          for (let j = 0; j < pixels.length; j += 4) {
            if (pixels[j + 3] && pixels[j] < 100 && pixels[j + 1] < 100 && pixels[j + 2] < 100) dark++;
          }
          // Current artwork has over 90% dark pixels. Allow for font rendering.
          if (dark < w * h * 0.75) return { index, card };
        }
      }
      return null;
    }, { frames, rects });
    assert.equal(blank, null, 'Card disappeared during reload: ' + JSON.stringify(blank));
    console.log('Three warm reloads,', frames.length, 'captured frames with all four cards');
  } finally {
    await page.close();
  }
}

async function main() {
  const engine = process.argv[2] || 'chromium';
  assert(['chromium', 'firefox', 'webkit'].includes(engine));
  const browser = await playwright[engine].launch();
  try {
    if (engine === 'chromium') await checkReload(browser);
    for (const viewport of [{ width: 1440, height: 1000 }, { width: 390, height: 844 }]) {
      await check(browser, viewport);
      await check(browser, viewport, true);
    }
  } finally {
    await browser.close();
  }
}

main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
