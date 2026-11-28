// Gera a imagem de compartilhamento (WhatsApp, redes sociais): assets/img/og-dr-david-brito-jr.jpg
// Uso: node tools/build_og.mjs   (requer `npm install`, o pacote playwright e o Google Chrome instalados)
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { createRequire } from 'node:module';
import sharp from 'sharp';

const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); }
catch { ({ chromium } = require('/opt/npm-tools/node_modules/playwright')); }

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const browser = await chromium.launch({ channel: 'chrome', args: ['--no-sandbox'] });
const page = await browser.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
await page.goto(pathToFileURL(path.join(root, 'src/og.html')).href, { waitUntil: 'load' });
await page.evaluate(() => document.fonts.ready);
await page.waitForTimeout(300);
const png = await page.screenshot({ type: 'png' });
await browser.close();
const out = path.join(root, 'assets/img/og-dr-david-brito-jr.jpg');
const info = await sharp(png).jpeg({ quality: 86, mozjpeg: true }).toFile(out);
console.log('og:image', info.width + 'x' + info.height, (info.size / 1024).toFixed(1) + ' KB');
