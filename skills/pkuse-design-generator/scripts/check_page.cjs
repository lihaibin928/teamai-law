const { chromium } = require('playwright');
const path = require('node:path');
const fs = require('node:fs');

const target = process.argv[2];
if (!target) {
  console.error('用法: node check_page.cjs <页面.html> [截图目录]');
  process.exit(2);
}
const url = 'file://' + path.resolve(target);
const outDir = process.argv[3] || '/tmp/pkuse-shots';
fs.mkdirSync(outDir, { recursive: true });

const VIEWPORTS = [
  { width: 1440, height: 900 },
  { width: 1280, height: 800 },
];

(async () => {
  const browser = await chromium.launch();
  let failed = false;

  for (const vp of VIEWPORTS) {
    const page = await browser.newPage({ viewport: vp });
    const errors = [];
    page.on('console', (m) => { if (m.type() === 'error') errors.push(m.text()); });
    page.on('pageerror', (e) => errors.push(String(e)));
    await page.goto(url, { waitUntil: 'load' });
    await page.waitForTimeout(800);

    const m = await page.evaluate(() => ({
      scrollWidth: document.documentElement.scrollWidth,
      innerWidth: window.innerWidth,
    }));
    const shot = path.join(outDir, `${vp.width}.png`);
    await page.screenshot({ path: shot, fullPage: true });

    const bad = m.scrollWidth > m.innerWidth;
    if (bad) failed = true;
    console.log(`${vp.width}: ${shot} scrollWidth=${m.scrollWidth} innerWidth=${m.innerWidth}${bad ? '  <-- 横向溢出' : ''}`);
    if (errors.length) {
      failed = true;
      console.log(`${vp.width} 控制台报错 ${errors.length} 条:`);
      errors.slice(0, 5).forEach((e) => console.log('  ' + e));
    }
    await page.close();
  }

  await browser.close();
  process.exit(failed ? 1 : 0);
})();
