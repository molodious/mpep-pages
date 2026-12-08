const { chromium } = require('playwright');
const path = require('path');

(async () => {
  const browser = await chromium.launch();
  let failed = false;

  try {
    const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
    const errors = [];
    page.on('pageerror', err => errors.push(err.message));

    const file = 'file://' + path.resolve(__dirname, '..', 'psychrometrics.html');
    await page.goto(file + '?selftest=1', { waitUntil: 'load', timeout: 30000 });
    await page.waitForTimeout(400);

    const result = await page.evaluate(() => window.MPEPSelfTest());
    console.log(`numeric self-test: ${result.pass} passed, ${result.fail} failed`);

    const rows = await page.locator('#pointsBody tr').count();
    const counter = await page.locator('#pointCount').innerText();
    console.log(`initial rows: ${rows}; counter: ${counter}`);
    if (rows !== 0 || !counter.includes('0 of 8')) {
      errors.push(`Expected blank start, got ${rows} row(s) and "${counter}"`);
    }

    const chartNodes = await page.locator('#chart > *').count();
    console.log(`chart nodes: ${chartNodes}`);
    if (chartNodes < 10) errors.push('Chart did not render enough SVG nodes');

    if (result.fail) errors.push(`${result.fail} numeric self-test failure(s)`);
    if (errors.length) {
      console.error(errors.join('\n'));
      failed = true;
    }
  } catch (err) {
    console.error(err && err.stack ? err.stack : err);
    failed = true;
  } finally {
    await browser.close();
  }

  if (failed) process.exit(1);
})();
