// Assemble src/ en une page unique.
//   www/index.html           application Android : bibliothèque et polices embarquées, aucun réseau
//   dist/artefact.html       version à coller dans un artefact Claude : bibliothèque et polices en ligne
import { readFileSync as lire, writeFileSync as ecrire, mkdirSync, copyFileSync, readdirSync, existsSync, cpSync } from 'node:fs';
const ORDRE = ['scene', 'world', 'deck', 'vr', 'game'];                       // l'ordre compte : portée commune, game.js démarre le jeu
const src = f => lire(new URL(`../src/${f}`, import.meta.url), 'utf8'), racine = p => new URL(`../${p}`, import.meta.url);
const page = src('page.html'), code = `<script>\n${src('phys.js')}</script>\n<script>\n{\n${ORDRE.map(f => src(f + '.js')).join('')}}\n</script>\n</body>\n</html>\n`;
const LIB = '<script src="https://cdn.jsdelivr.net/npm/three@0.160.1/build/three.min.js"></script>', POL = /<link rel="stylesheet" href="https:\/\/fonts\.googleapis\.com[^>]+>/;
if (!page.includes(LIB) || !POL.test(page)) throw new Error('page.html : balise three.js ou polices introuvable, le script de construction doit être adapté');
for (const d of ['www/polices', 'dist']) mkdirSync(racine(d), { recursive: true });
ecrire(racine('dist/artefact.html'), page + code);
let css = ''; for (const [fam, nom, poids] of [['barlow', 'Barlow', [500, 600]], ['barlow-condensed', 'Barlow Condensed', [500, 600, 700]]]) for (const p of poids) { const f = `${fam}-latin-${p}-normal.woff2`; copyFileSync(racine(`node_modules/@fontsource/${fam}/files/${f}`), racine(`www/polices/${f}`)); css += `@font-face{font-family:"${nom}";font-weight:${p};font-display:swap;src:url(polices/${f}) format("woff2")}\n`; }
copyFileSync(racine('lib/three-0.160.1.min.js'), racine('www/three.min.js')); if (existsSync(racine('ressources'))) cpSync(racine('ressources'), racine('www/ressources'), { recursive: true });
const app = page.replace('user-scalable=no"', 'user-scalable=no,viewport-fit=cover"').replace(LIB, '<script src="three.min.js"></script>').replace(POL, `<style>\n${css}</style>`) + code; ecrire(racine('www/index.html'), app); console.log(`www/index.html ${(app.length / 1024).toFixed(0)} Ko, polices ${readdirSync(racine('www/polices')).length}`);
