const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ deviceScaleFactor: 2.5, viewport: { width: 1200, height: 1000 } });
  for (const n of process.argv.slice(2)) {
    await p.goto('file://' + __dirname + '/' + n + '.html');
    await p.locator('.fig').first().screenshot({ path: __dirname + '/' + n + '.png' });
  }
  await b.close();
})();
