// Les vraies côtes : une falaise reste à pic, sa roche est celle du pays, les arbres ne poussent que là où l'image du ciel en montre, et l'image tient dans le budget.
import { readFileSync } from 'node:fs'; import { ouvrir } from './navigateur.mjs'; import { brancher, LIEU } from './carte_fictive.mjs';
let rates = 0; const ok = (n, c, d = '') => { if (!c) rates++; console.log(`  ${c ? 'OK   ' : 'RATÉ '} ${n}${d !== '' ? ' : ' + d : ''}`); };
const src = readFileSync(new URL('../src/atelier.js', import.meta.url), 'utf8'), globe = readFileSync(new URL('../src/globe.js', import.meta.url), 'utf8');
{ // la roche de chaque région, puis la conversion de la carte vers la latitude et la longitude
  const { geologie, TEINTES, GEO, demer } = new Function(`${src.match(/const GEO = [\s\S]*?\]\];/)[0]}\n${src.match(/const geologie = .*/)[0]}\n${src.match(/const TEINTES = .*/)[0]}\n${src.match(/const demer = .*/)[0]}\nreturn { geologie, TEINTES, GEO, demer };`)(), FALAISES = new Function(`${globe.match(/const FALAISES = \{.*?\}/)[0]}; return FALAISES;`)();
  const L = [['Étretat', 49.709, .2, 'craie'], ['Douvres', 51.13, 1.33, 'craie'], ['Cap Canaille', 43.2, 5.55, 'ocre'], ['Sugiton', 43.21, 5.455, 'calcaire'], ['Bonifacio', 41.386, 9.16, 'calcaire'], ['Scandola', 42.37, 8.56, 'rouge'], ['Esterel', 43.45, 6.92, 'rouge'], ['Ploumanac’h', 48.836, -3.49, 'rose'], ['Port-Coton', 47.31, -3.24, 'schiste'], ['Crozon', 48.2, -4.56, 'gres'], ['Santorin', 36.42, 25.4, 'volcan'], ['Sydney', -33.85, 151.28, 'gris']];
  const faux = L.filter(([, la, lo, r]) => geologie(la, lo) !== r); ok('la roche est celle du pays', !faux.length, faux.length ? faux.map(q => `${q[0]} donne ${geologie(q[1], q[2])}`).join(', ') : L.map(q => q[0]).join(', '));
  const T = new Set([...GEO.map(g => g[4]), 'gris']); ok('chaque roche a sa teinte et son relief', [...T].every(t => TEINTES[t] && FALAISES[t]), [...T].join(', '));
  const lieux = [[49.7, .2], [-33.85, 151.28], [21.3, -157.9], [64.1, -21.9]], ec = Math.max(...lieux.map(([la, lo]) => { const s = Math.sin(la * Math.PI / 180), r = demer((lo + 180) / 360, .5 - Math.log((1 + s) / (1 - s)) / 4 / Math.PI); return Math.hypot(r[0] - la, r[1] - lo); })); ok('la carte retrouve la latitude et la longitude', ec < 1e-6, ec.toExponential(1) + '°');
}
async function voir(quoi) {
  const { nav, page, erreurs } = await ouvrir({ largeur: 800, hauteur: 380 }), R = await brancher(page, quoi); await page.clock.setFixedTime(new Date('2026-06-15T10:00:00Z'));
  const r = await page.evaluate(async L => {
    const v = window.voile; localStorage.clear(); v.setPlayer('croiseur'); v.home(); v.BR.quand = 'midi'; await v.partir({ ...L }, { evo: 'fixe', reel: false, ws: 10, twd: 270 }); v.O.traffic = false; v.BD.am.fill(null); v.lignes();
    // profils du nord au sud à travers la côte, à 300 m à l'est : la plus forte montée sur dix mètres
    const prof = x => { let h = 0, p = 0, z0 = 0; for (let z = -420; z < 0; z += 2) { const a = v.solR(x, z), b = v.solR(x, z + 10); h = Math.max(h, a); if (a - b > p) { p = a - b; z0 = z; } } return { h, p, z: z0 }; }, P = [240, 300, 360, 420].map(prof);
    const A = v.RM.info.arbres, est = [], ouest = []; let raide = 0, bord = 0; for (let i = 0; i < A.length; i += 5) { const x = A[i], z = A[i + 2]; (x > 30 ? est : x < -30 ? ouest : []).push(i); const pe = Math.hypot(v.solR(x + 5, z) - v.solR(x - 5, z), v.solR(x, z + 5) - v.solR(x, z - 5)) / 10; if (pe > 1.4) raide++; if (A[i + 4] >= 0 && A[i + 3] > .9 && v.solR(x, z) - v.solR(x, z + 45) > 25) bord++; }
    // à la barre, face à la falaise, une fois le budget réglé
    v.put(300, 160, 0, 1); v.majTerres(true); v.BD.lieu = 'barre'; v.O.cam = 1; v.vaA('barre'); for (let i = 0; i < 300 && v.BD.tr; i++) v.frame(1 / 30); v.VU.libre = true; const I = v.R.info.render, m = [0, 0]; for (let i = 0; i < 130; i++) { v.VU.y = 0; v.VU.t = 0; v.frame(1 / 30); v.draw(); if (i > 124) { m[0] = Math.max(m[0], I.triangles + v.BUD.r); m[1] = Math.max(m[1], I.calls); } }
    return { P, geo: v.RM.niv[0].geo, roche: v.RM.roche, est: est.length, ouest: ouest.length, raide, bord, m, k: v.BUD.k, err: v.RM.err || '' };
  }, LIEU); const px = await page.screenshot({ path: `/tmp/cotes-${quoi}.png` }); await nav.close(); return { ...r, R, erreurs, px: px.length };
}
const mn = (r, k) => Math.min(...r.P.map(p => p[k])), dit = r => `${Math.round(mn(r, 'p'))} m de montée sur 10 m, plateau à ${Math.round(mn(r, 'h'))} m`;
const fin = await voir('fin'); ok('mesures fines : la falaise est à pic', mn(fin, 'p') > 38 && mn(fin, 'h') > 48, dit(fin)); ok('le monde sait où il est', fin.geo === 'granit' && fin.roche === 'granit', fin.geo); ok('les mesures fines viennent bien du service', fin.R.fin > 8, fin.R.fin + ' tuiles');
ok('des arbres là où l’image en montre, aucun sur la roche nue', fin.ouest > 60 && fin.est === 0, `${fin.ouest} à l’ouest, ${fin.est} à l’est`); ok('aucun arbre dans la paroi, ni grand arbre au bord du vide', !fin.raide && !fin.bord, `${fin.raide} et ${fin.bord}`);
ok('la falaise vue de la barre tient dans le budget', fin.m[0] < 4e5 && fin.m[1] < 200, `${fin.m[0]} triangles, ${fin.m[1]} appels`);
const gros = await voir('gros'); ok('service coupé : le relevé à 30 m, redressé le long de la falaise de la carte', mn(gros, 'p') > 20 && mn(gros, 'h') > 48, dit(gros));
const vide = await voir('vide'); ok('service sans rien ici : l’ancien relief prend le relais', mn(vide, 'p') > 20 && mn(vide, 'h') > 48 && vide.R.n > 0, dit(vide));
for (const r of [fin, gros, vide]) if ((r.erreurs = r.erreurs.filter(e => !/Failed to load resource/.test(e))).length) ok('aucune erreur', false, r.erreurs.join(' | ').slice(0, 300)); console.log(rates ? `${rates} raté(s)` : 'Tout est bon'); process.exit(rates ? 1 : 0);
