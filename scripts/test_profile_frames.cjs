// Optional live check. Requires Playwright plus the selected browser.
// Run: node scripts/test_profile_frames.cjs [chromium|firefox|webkit]
// This tests the signed-out github.com profile, not a local Markdown preview.
const assert = require('node:assert/strict');
const playwright = require('playwright');

const images = '.markdown-body img[src*="/assets/"]';
const assets = /\/assets\/(?:halveth-mark|profile-[a-z]+|link-[a-z]+)\.de\.svg(?:\?|$)/;
const imageCount = 9;
const frontCount = 5; // Banner and four main projects are visible before expanding.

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
    await page.addInitScript(({ selector, count }) => {
      window.cardFrames = [];
      requestAnimationFrame(function tick() {
        const cards = [...document.querySelectorAll(selector)];
        const next = document.querySelector('.markdown-body summary');
        if (cards.length === count && next?.closest('details[open]')) {
          const article = next.closest('.markdown-body');
          const origin = article.getBoundingClientRect();
          // Include the banner, all eight targets and the persistent footer links.
          const links = [...article.querySelectorAll('a')].filter(a =>
            !a.closest('details') && !a.querySelector('img') && !a.classList.contains('anchor'));
          window.cardFrames.push([...cards, ...links, next].flatMap(element => {
            const r = element.getBoundingClientRect();
            return [r.x - origin.x, r.y - origin.y, r.width, r.height];
          }));
        }
        requestAnimationFrame(tick);
      });
    }, { selector: images, count: imageCount });

    await page.goto('https://github.com/Juri-Halveth', { waitUntil: 'domcontentloaded' });
    const cards = page.locator(images);
    await cards.nth(frontCount - 1).waitFor();
    assert.equal(await page.locator(images + ':visible').count(), frontCount);
    await page.locator('.markdown-body summary').click();
    await cards.nth(imageCount - 1).scrollIntoViewIfNeeded();
    await page.waitForFunction(() => window.cardFrames.length >= 2);
    assert.equal(gates.size, imageCount, 'Expected all profile images to be pending');
    for (const index of [4, 1, 0, 8, 3, 7, 5, 2, 6]) {
      const card = cards.nth(index);
      const file = await card.evaluate(img => {
        if (img.complete || img.getAttribute('alt') !== '' || !img.parentElement.getAttribute('aria-label')?.trim()) {
          throw Error('Expected a pending, visually empty card with a named link');
        }
        return new URL(img.src).pathname.split('/').pop();
      });
      gates.get(file)();
      const decoded = await card.evaluate(img => img.decode().then(() => true, () => false));
      assert.equal(decoded, !(failFirst && index === 1));
      await page.evaluate(() => new Promise(resolve =>
        requestAnimationFrame(() => requestAnimationFrame(() => resolve()))));
    }
    const frames = await page.evaluate(() => window.cardFrames);
    const last = frames.at(-1);
    assert.equal(last.length, (imageCount + 7 + 1) * 4);
    // Compare the starts of the first two project links in the actual wrapper.
    const cols = await cards.evaluateAll(list => list.slice(1, 3).map(i => i.getBoundingClientRect().left));
    assert.equal(Math.abs(cols[1] - cols[0]) < 1, viewport.width === 390);
    assert(await page.locator('.markdown-body').first().evaluate(el => el.scrollWidth <= el.clientWidth + 1));
    assert.equal(await page.locator('.markdown-body details[open] li').count(), 8);
    await page.locator('.markdown-body summary').click();
    assert.equal(await page.locator(images + ':visible').count(), frontCount);
    for (const frame of frames) {
      assert.equal(frame.length, last.length);
      assert(frame.every((v, i) => Math.abs(v - last[i]) <= 1),
        'Illustration, link or disclosure moved by more than one CSS pixel');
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
  const page = await browser.newPage({ viewport: { width: 1440, height: 1180 }, colorScheme: 'light' });
  const session = await page.context().newCDPSession(page);
  const frames = [];
  session.on('Page.screencastFrame', ({ data, sessionId }) => {
    frames.push(data);
    session.send('Page.screencastFrameAck', { sessionId }).catch(() => {});
  });
  const ready = async () => {
    const cards = page.locator(images + ':visible');
    await cards.nth(frontCount - 1).waitFor();
    await cards.evaluateAll(list => Promise.all(list.map(img => img.decode())));
    await page.evaluate(() => new Promise(resolve =>
      requestAnimationFrame(() => requestAnimationFrame(() => resolve()))));
  };
  try {
    await page.goto('https://github.com/Juri-Halveth');
    await ready();
    const rects = await page.locator(images + ':visible').evaluateAll(list => list.map(img => {
      const { x, y, width, height } = img.getBoundingClientRect();
      return [x, y, width, height].map(Math.round);
    }));
    assert.equal(rects.length, frontCount);
    assert(rects.every(([x, y, w, h]) => x >= 0 && y >= 0 && x + w <= 1440 && y + h <= 1180));
    await session.send('Page.startScreencast', { format: 'png', everyNthFrame: 1 });
    for (let i = 0; i < 3; i++) {
      const start = frames.length;
      await page.reload();
      await ready();
      assert(frames.length > start, 'No browser frame captured during reload');
    }
    await session.send('Page.stopScreencast');
    // Inspect the five initially visible dark SVG interiors in an isolated blank document.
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
          // Allow for the gutters, bright symbols, text and browser font rendering.
          if (dark < w * h * 0.75) return { index, card };
        }
      }
      return null;
    }, { frames, rects });
    assert.equal(blank, null, 'Card disappeared during reload: ' + JSON.stringify(blank));
    console.log('Three warm reloads,', frames.length, 'captured frames with all five visible illustrations');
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
    for (const viewport of [{ width: 1440, height: 1180 }, { width: 390, height: 844 }]) {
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
