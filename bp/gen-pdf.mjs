import puppeteer from 'puppeteer-core';
import { resolve, dirname } from 'path';
import { fileURLToPath } from 'url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const htmlPath = resolve(__dirname, 'flyai-transit-bp-v3.html');
const pdfPath = resolve(__dirname, 'flyai-transit-bp-v3.pdf');

const browser = await puppeteer.launch({
  executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  headless: true,
  args: ['--no-sandbox'],
});

const page = await browser.newPage();
await page.setViewport({ width: 1280, height: 840 });
await page.goto(`file://${htmlPath}`, { waitUntil: 'networkidle0', timeout: 30000 });

// Wait for fonts
await page.evaluate(() => document.fonts.ready);

// Force all reveal elements visible + force counters to final values
await page.evaluate(() => {
  // Show all reveal elements
  document.querySelectorAll('.reveal, .reveal-left, .reveal-right, .reveal-scale')
    .forEach(el => el.classList.add('visible'));

  // Force stat counters to their target values
  document.querySelectorAll('.stat-num[data-target]').forEach(el => {
    const target = parseFloat(el.dataset.target);
    if (isNaN(target)) return;
    const suffix = el.dataset.suffix || '';
    const prefix = el.dataset.prefix || '';
    const decimals = parseInt(el.dataset.decimals) || 0;
    el.textContent = prefix + target.toFixed(decimals) + suffix;
  });
});

// Let rendering settle
await new Promise(r => setTimeout(r, 2000));

await page.pdf({
  path: pdfPath,
  width: '1280px',
  height: '840px',
  printBackground: true,
  margin: { top: 0, right: 0, bottom: 0, left: 0 },
});

await browser.close();
console.log(`PDF saved: ${pdfPath}`);
