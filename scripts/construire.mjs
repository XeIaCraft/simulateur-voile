// Assemble src/ en une page unique.
//   www/index.html           application Android : bibliothèque et polices embarquées, aucun réseau
//   www/version.json         numéro, nouveautés et empreinte de chaque fichier, pour les mises à jour
//   dist/artefact.html       version à coller dans un artefact Claude : tout dans un seul fichier, polices en ligne
import { readFileSync as lire, writeFileSync as ecrire, mkdirSync, copyFileSync, readdirSync, cpSync, rmSync } from 'node:fs';
import { buildSync } from 'esbuild'; import { createHash } from 'node:crypto'; import { execFileSync } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const ORDRE = ['scene', 'modeles', 'allege', 'voiles', 'greement', 'equipage', 'terres', 'world', 'embruns', 'deck', 'bouts', 'bord', 'globe', 'arbres', 'pied', 'souffle', 'maree', 'lieux', 'cadrans', 'vr', 'maj', 'feux', 'questions', 'figures', 'dessins', 'series', 'permis', 'cas', 'scenes', 'carte', 'balisage', 'mer', 'meteo', 'reel', 'voyage', 'large', 'vue', 'cabine', 'avaries', 'homme', 'peche', 'mature', 'ecran', 'tuto', 'manette', 'game'];                 // l'ordre compte : portée commune, game.js démarre le jeu
const src = f => lire(new URL(`../src/${f}`, import.meta.url), 'utf8'), racine = p => new URL(`../${p}`, import.meta.url);
const page = src('page.html'), code = `<script>\n${src('phys.js')}</script>\n<script>\n(async () => {\nconst ATELIER = ${JSON.stringify(src('atelier.js')).replace(/<\/script/g, '<\\/script')};\n${ORDRE.map(f => src(f + '.js')).join('')}})();\n</script>\n</body>\n</html>\n`;
const LIB = '<script src="three.min.js"></script>', POL = /<link rel="stylesheet" href="https:\/\/fonts\.googleapis\.com[^>]+>/;
if (!page.includes(LIB) || !POL.test(page)) throw new Error('page.html : balise three.js ou polices introuvable, le script de construction doit être adapté');
rmSync(racine('www'), { recursive: true, force: true }); for (const d of ['www/polices', 'dist']) mkdirSync(racine(d), { recursive: true });
const lib = buildSync({ entryPoints: [fileURLToPath(new URL('bibliotheque.js', import.meta.url))], bundle: true, minify: true, format: 'iife', target: 'chrome100', define: { 'import.meta.url': 'document.baseURI' }, legalComments: 'none', write: false }).outputFiles[0].text; ecrire(racine('www/three.min.js'), lib);
let css = ''; for (const [fam, nom, poids] of [['barlow', 'Barlow', [500, 600]], ['barlow-condensed', 'Barlow Condensed', [500, 600, 700]], ['caveat', 'Caveat', [500]]]) for (const p of poids) { const f = `${fam}-latin-${p}-normal.woff2`; copyFileSync(racine(`node_modules/@fontsource/${fam}/files/${f}`), racine(`www/polices/${f}`)); css += `@font-face{font-family:"${nom}";font-weight:${p};font-display:swap;src:url(polices/${f}) format("woff2")}\n`; }
cpSync(racine('ressources'), racine('www/ressources'), { recursive: true }); cpSync(racine('node_modules/three/examples/jsm/libs/basis'), racine('www/basis'), { recursive: true, filter: f => !f.endsWith('.md') });
// Une erreur avant le premier affichage est signalée tout de suite à Android, qui remet la version précédente.
const garde = `<script>for (const n of ['error', 'unhandledrejection']) addEventListener(n, e => { if (window.__prêt || window.__planté) return; window.__planté = true; window.Capacitor?.Plugins?.Maj?.echec({ message: String(e.message || e.reason) }); });</script>\n`;
const app = page.replace('user-scalable=no"', 'user-scalable=no,viewport-fit=cover"').replace(LIB, garde + '<script src="three.min.js"></script>').replace(POL, `<style>\n${css}</style>`) + code; ecrire(racine('www/index.html'), app);
const seul = {}; for (const d of ['ressources/', 'basis/']) for (const f of readdirSync(racine('www/' + d))) seul[d + f] = lire(racine('www/' + d + f)).toString('base64');
ecrire(racine('dist/artefact.html'), page.replace(LIB, () => `<script>${lib.replace(/<\/script/g, '<\\/script')}</script>\n<script>window.__ressources = ${JSON.stringify(seul)}</script>`) + code);

// ----- fiche de version -----
const sha = d => createHash('sha256').update(d).digest('hex'), git = (...a) => execFileSync('git', a, { cwd: fileURLToPath(racine('.')), encoding: 'utf8' }).trim();
const liste = (d = '') => readdirSync(racine('www/' + d), { withFileTypes: true }).flatMap(f => f.isDirectory() ? liste(d + f.name + '/') : [d + f.name]).sort();
// « natif » change quand la partie Android change : une mise à jour du jeu ne suffit plus, il faut installer l'APK.
const verrou = JSON.parse(lire(racine('package-lock.json'), 'utf8')).packages, natif = sha(git('ls-files', '-s', '--', 'android', 'capacitor.config.json', ':!android/app/src/test', ':!android/app/src/debug') + Object.keys(verrou).filter(k => k.startsWith('node_modules/@capacitor/')).map(k => k + verrou[k].version).join()).slice(0, 16);
const version = +(process.env.GITHUB_RUN_NUMBER || 1), fichiers = liste().map(c => { const d = lire(racine('www/' + c)); return { c, h: sha(d), t: d.length }; });
ecrire(racine('www/version.json'), JSON.stringify({ version, nom: `0.1.${version}`, canal: process.env.GITHUB_REF_NAME === 'main' ? 'stable' : 'essai', natif, commit: git('rev-parse', '--short', 'HEAD'), notes: src('nouveautes.txt').trim(), fichiers }));
console.log(`www/index.html ${(app.length / 1024).toFixed(0)} Ko, ${fichiers.length} fichiers, ${(fichiers.reduce((s, f) => s + f.t, 0) / 1048576).toFixed(1)} Mo`);
