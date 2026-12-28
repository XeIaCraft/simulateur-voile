import { chromium } from 'playwright-core';
import { existsSync } from 'node:fs';
import { pathToFileURL, fileURLToPath } from 'node:url';
const CHROME = process.env.CHROME_PATH || ['/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium'].find(existsSync);
export async function ouvrir({ largeur = 390, hauteur = 760, dpr = 1, libre = false, avant = null } = {}) {
  const nav = await chromium.launch({ executablePath: CHROME, args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--allow-file-access-from-files'] }), page = await nav.newPage({ viewport: { width: largeur, height: hauteur }, deviceScaleFactor: dpr }), erreurs = [];
  page.setDefaultTimeout(600000); page.on('pageerror', e => erreurs.push(String(e))); page.on('console', m => { if (m.type() === 'error') erreurs.push(m.text()); });
  if (!libre) await page.addInitScript('window.__stop = 1');                  // la boucle d'affichage est arrêtée : les tests avancent le temps eux-mêmes
  if (avant) await page.addInitScript(avant);
  await page.goto(pathToFileURL(fileURLToPath(new URL('../www/index.html', import.meta.url))).href); await page.waitForFunction('window.voile'); return { nav, page, erreurs };
}
