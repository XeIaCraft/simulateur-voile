// Publie www/ pour les mises à jour à l'ouverture de l'application (Depot.java). Lancé par GitHub Actions.
//   node scripts/publier.mjs fichiers              range les fichiers du jeu dans la branche « publication », sous leur empreinte
//   node scripts/publier.mjs fiche app.apk         écrit maj.json, joint à la version publiée
//   node scripts/publier.mjs local dossier [app.apk]   même chose dans un dossier, pour les essais
import { readFileSync as lire, writeFileSync as ecrire, mkdirSync, copyFileSync, existsSync, readdirSync, rmSync, mkdtempSync } from 'node:fs';
import { createHash } from 'node:crypto'; import { execFileSync } from 'node:child_process'; import { tmpdir } from 'node:os'; import { join } from 'node:path';
const [quoi, a, b] = process.argv.slice(2), depot = process.env.GITHUB_REPOSITORY || 'XeIaCraft/simulateur-voile', v = JSON.parse(lire('www/version.json', 'utf8'));
const apk = (f, url) => { const d = lire(f); return { url, h: createHash('sha256').update(d).digest('hex'), t: d.length }; };
const ranger = d => { mkdirSync(join(d, 'f'), { recursive: true }); for (const f of v.fichiers) if (!existsSync(join(d, 'f', f.h))) copyFileSync('www/' + f.c, join(d, 'f', f.h)); };
if (quoi === 'fiche') ecrire('maj.json', JSON.stringify({ ...v, base: `https://raw.githubusercontent.com/${depot}/publication/f/`, apk: apk(a, `https://github.com/${depot}/releases/download/${v.canal}/simulateur-voile.apk`) }));
else if (quoi === 'local') { const url = process.env.ADRESSE; ranger(a); mkdirSync(join(a, v.canal), { recursive: true }); if (b) copyFileSync(b, join(a, 'app.apk')); ecrire(join(a, v.canal, 'maj.json'), JSON.stringify({ ...v, base: url + 'f/', ...(b ? { apk: apk(b, url + 'app.apk') } : {}) })); }
else if (quoi === 'fichiers') {
  // Un seul commit, remplacé à chaque fois : la branche garde les fichiers des versions stable et essai, sans historique qui gonfle.
  for (let essai = 1; ; essai++) {
    const d = mkdtempSync(join(tmpdir(), 'publication-')), git = (...x) => execFileSync('git', ['-C', d, ...x], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] }).trim(), origine = execFileSync('git', ['remote', 'get-url', 'origin'], { encoding: 'utf8' }).trim();
    git('init', '-q'); if (process.env.GH_TOKEN) git('config', 'http.https://github.com/.extraheader', 'AUTHORIZATION: basic ' + Buffer.from('x-access-token:' + process.env.GH_TOKEN).toString('base64'));
    const ici = execFileSync('git', ['ls-remote', origine, 'refs/heads/publication'], { encoding: 'utf8' }).split('\t')[0]; if (ici) { git('fetch', '-q', '--depth', '1', origine, ici); git('checkout', '-q', 'FETCH_HEAD'); }
    ranger(d); ecrire(join(d, `${v.canal}.json`), JSON.stringify(v)); ecrire(join(d, 'LISEZMOI.md'), 'Fichiers des mises à jour automatiques. Branche fabriquée par `scripts/publier.mjs`, à ne pas modifier.\n');
    const utiles = new Set(['stable', 'essai'].flatMap(c => existsSync(join(d, c + '.json')) ? JSON.parse(lire(join(d, c + '.json'), 'utf8')).fichiers.map(f => f.h) : [])); for (const f of readdirSync(join(d, 'f'))) if (!utiles.has(f)) rmSync(join(d, 'f', f));
    git('add', '-A'); const c = git('-c', 'user.name=github-actions[bot]', '-c', 'user.email=41898282+github-actions[bot]@users.noreply.github.com', 'commit-tree', git('write-tree'), '-m', `Fichiers du jeu ${v.nom} (${v.canal})`);
    try { git('push', '-q', `--force-with-lease=refs/heads/publication:${ici}`, origine, `${c}:refs/heads/publication`); console.log(`publication ${v.nom} : ${utiles.size} fichiers`); break; } catch (e) { if (essai === 4) throw e; }   // une autre construction a publié entre-temps
  }
} else throw new Error('usage : fichiers | fiche app.apk | local dossier [app.apk]');
