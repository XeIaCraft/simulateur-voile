// Écran de mise à jour, avec une fausse partie Android. La vraie est testée par DepotTest.java et tests/telephone.sh.
import { mkdirSync } from 'node:fs'; import { ouvrir } from './navigateur.mjs';
const image = process.argv.includes('--images'); if (image) mkdirSync('captures', { recursive: true });
const { nav, page, erreurs } = await ouvrir({ dpr: image ? 2 : 1, avant: () => {
  const e = window.__e = { version: 12, nomActuel: '0.1.12', notesActuelles: 'Winch refait.', canal: 'essai', application: '0.1.10', refus: 0, phase: 'recherche', nom: '', notes: '', message: '', fait: 0, total: 0 }, a = window.__a = [];
  const m = (n, f = () => {}) => async o => { a.push(n); return f(o); };
  localStorage.setItem('voile-version', '0.1.12'); window.Capacitor = { Plugins: { Maj: { etat: async () => ({ ...e }), pret: m('pret'), appliquer: m('appliquer', () => { e.phase = 'a-jour'; }), chercher: m('chercher'), installer: m('installer'), echec: m('echec'), canal: m('canal', o => { e.canal = o.canal; }) } } };
} });
let rates = 0; const clic = s => page.evaluate(s => document.querySelector(s).click(), s); const pause = ms => new Promise(r => setTimeout(r, ms)), lit = async t => { await page.waitForFunction(t => document.getElementById('mj').textContent.includes(t), t, { timeout: 5000 }).catch(() => {}); return mj(); }, regle = o => page.evaluate(o => Object.assign(window.__e, o), o), actes = () => page.evaluate(() => window.__a.splice(0)), mj = () => page.evaluate(() => document.getElementById('mj').textContent);
const veut = (nom, ok, vu = '') => { if (!ok) rates++; console.log(`  ${ok ? 'OK   ' : 'ÉCHEC'} ${nom}${ok ? '' : ' : ' + JSON.stringify(vu)}`); }, photo = async n => { if (image) { await page.evaluate(() => { voile.frame(1 / 30); voile.draw(); }); await page.screenshot({ path: `captures/maj-${n}.jpg`, type: 'jpeg', quality: 88 }); } };
if (!image) await page.evaluate(() => { window.voile.R.setPixelRatio(.1); }); page.setDefaultTimeout(30000);   // image minuscule : seul l'écran compte
console.log('\nÉcran de mise à jour');
await pause(300); veut('pas déclaré prêt tant que rien ne s’affiche', !(await actes()).includes('pret'));
await page.evaluate(() => { for (let i = 0; i < 25; i++) voile.draw(); }); await pause(400); veut('déclaré prêt après 20 images', (await actes()).includes('pret'));
await regle({ phase: 'a-jour' }); veut('à jour', (await lit('0.1.12 · à jour')).includes('0.1.12 · à jour'), await mj()); await photo('a-jour');
await regle({ phase: 'hors-ligne' }); veut('pas de réseau', (await lit('pas de réseau')).includes('pas de réseau'), await mj());
await regle({ phase: 'bloquee' }); veut('dépôt privé annoncé', (await lit('encore privé')).includes('encore privé'), await mj());
await regle({ phase: 'telechargement', nom: '0.1.13', fait: 1400000, total: 3200000 }); veut('progression', (await lit('1,3 sur 3,1 Mo')).includes('1,3 sur 3,1 Mo'), await mj()); await photo('telechargement');
await page.evaluate(() => voile.free(false)); await regle({ phase: 'prete' }); await actes(); await pause(1500); veut('ne coupe pas la navigation', !(await actes()).includes('appliquer'));
await page.evaluate(() => voile.home()); await pause(1500); veut('appliquée au retour à l’accueil', (await actes()).includes('appliquer'));
await regle({ phase: 'apk-prete', nom: '0.1.14', notes: 'Vibreur au winch.' }); veut('application à installer', (await lit('0.1.14')) === 'Installer la version 0.1.14', await mj()); await photo('installer');
await clic('#mj'); await pause(200); await photo('page'); await clic('#mji'); veut('ouvre l’installateur', (await actes()).includes('installer'));
await clic('[data-s=canal][data-v=stable]'); await pause(200); veut('change de canal', await page.evaluate(() => document.querySelector('[data-v=stable]').getAttribute('aria-pressed') === 'true')); await clic('#mjb');
await regle({ phase: 'a-jour', refus: 13 }); veut('annonce un retour en arrière', (await lit('la 0.1.13 ne démarrait pas')).includes('la 0.1.13 ne démarrait pas'), await mj()); await photo('refus');
await nav.close(); const nu = await ouvrir(); veut('invisible hors de l’application', await nu.page.evaluate(() => document.getElementById('mj').hidden)); await nu.nav.close();
erreurs.push(...nu.erreurs); if (erreurs.length) console.log('Erreurs de page :\n' + erreurs.slice(0, 5).join('\n')); process.exit(rates || erreurs.length ? 1 : 0);
