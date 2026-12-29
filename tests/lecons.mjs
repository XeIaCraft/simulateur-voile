// Le pilote automatique joue les 43 leçons sur chaque bateau. Usage : node tests/lecons.mjs [croiseur,ketch] [0,14,20]
import { ouvrir } from './navigateur.mjs';
const bateaux = (process.argv[2] || 'deriveur,quillard,croiseur,ketch,goelette,catamaran,imoca,trimaran').split(','), choix = process.argv[3]?.split(',').map(Number) || null; const { nav, page, erreurs } = await ouvrir(); let rates = 0;
for (const b of bateaux) {
  const res = await page.evaluate(([bt, les]) => { const v = window.voile, out = [], el = document.getElementById('coach');
    for (let l = 0; l < v.NL; l++) { if (les && !les.includes(l)) continue; v.home(); v.setPlayer(bt); v.start(l, true); let t = 0, n = 0, msg = ''; while (t < 600 && !v.G.won) { const t0 = v.G.t; v.tick(1 / 30); t += 1 / 30; if (v.G.t < t0) { n++; msg = el.textContent; if (n > 1) break; v.G.demo = true; } } out.push({ ok: v.G.won > 0 && n === 0, l, nom: v.LES[l].n, t: Math.round(t), b: v.B.id, msg }); } return out; }, [b, choix]);
  console.log(`\n${b}`); for (const r of res) { if (!r.ok) rates++; console.log(`  ${r.ok ? 'OK   ' : 'ÉCHEC'} ${String(r.l).padStart(2)} ${r.nom.padEnd(34)} ${String(r.t).padStart(3)} s  ${r.b} ${r.msg}`); }
}
await nav.close(); if (erreurs.length) console.log('\nErreurs de page :\n' + [...new Set(erreurs)].slice(0, 5).join('\n')); console.log(`\n${rates ? rates + ' échec(s)' : 'Toutes les leçons passent'}`); process.exit(rates || erreurs.length ? 1 : 0);
