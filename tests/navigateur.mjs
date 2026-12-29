import { chromium } from 'playwright-core';
import { existsSync, readFileSync } from 'node:fs';
import { createServer } from 'node:http';
const CHROME = process.env.CHROME_PATH || ['/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium'].find(existsSync);
const TYPES = { html: 'text/html', js: 'text/javascript', json: 'application/json', wasm: 'application/wasm', woff2: 'font/woff2' };
// Sert www/ comme le fait l'application : fetch() ne sait pas lire file://
const servir = () => new Promise(r => { const s = createServer((q, a) => { const f = new URL('../www' + (q.url === '/' ? '/index.html' : decodeURIComponent(q.url.split('?')[0])), import.meta.url); if (!existsSync(f)) return a.writeHead(q.url === '/favicon.ico' ? 204 : 404).end(); a.writeHead(200, { 'content-type': TYPES[f.pathname.split('.').pop()] || 'application/octet-stream' }); a.end(readFileSync(f)); }).listen(0, '127.0.0.1', () => { s.unref(); r(`http://127.0.0.1:${s.address().port}/`); }); });
export async function ouvrir({ largeur = 390, hauteur = 760, dpr = 1, libre = false, avant = null, reseau = false } = {}) {
  const nav = await chromium.launch({ executablePath: CHROME, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'], proxy: reseau && process.env.HTTPS_PROXY ? { server: process.env.HTTPS_PROXY, bypass: '127.0.0.1' } : undefined }), page = await nav.newPage({ viewport: { width: largeur, height: hauteur }, deviceScaleFactor: dpr }), erreurs = [];
  page.setDefaultTimeout(600000); page.on('pageerror', e => erreurs.push(String(e))); page.on('console', m => { if (m.type() === 'error') erreurs.push(m.text()); });
  if (!libre) await page.addInitScript('window.__stop = 1');                  // la boucle d'affichage est arrêtée : les tests avancent le temps eux-mêmes
  if (avant) await page.addInitScript(avant);
  await page.goto(await servir()); await page.waitForFunction('window.voile', null, { timeout: 240000 }).catch(async () => { await nav.close(); throw new Error('Le jeu ne démarre pas : ' + (erreurs.join(' | ') || 'aucun message')); });
  if (!libre) await page.evaluate(() => { window.voile.PCH.on = false; });   // pas de casier ni de tour mordu au hasard : tests/peche.mjs les remet et les essaie
  return { nav, page, erreurs };
}
