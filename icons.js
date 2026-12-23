// Рисует PNG-иконки из SVG через встроенный Chromium.
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const [svgPath, out] = process.argv.slice(2);
(async () => {
  const svg = fs.readFileSync(svgPath, 'utf8');
  const b = await chromium.launch();
  for (const [name, size] of [['icon-192.png', 192], ['icon-512.png', 512], ['apple-touch-icon.png', 180]]) {
    const p = await b.newPage({ viewport: { width: size, height: size } });
    await p.setContent(`<style>*{margin:0}svg{display:block;width:${size}px;height:${size}px}</style>${svg}`);
    await p.screenshot({ path: path.join(out, name) });
    await p.close();
  }
  await b.close();
})();
