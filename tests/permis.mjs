// Le mode permis : banque de questions, dessins, correction, examen blanc, puis les cas concrets joués par le pilote automatique.
// Usage : node tests/permis.mjs [questions|cas|fautes] [tribord,brume]
import { ouvrir } from './navigateur.mjs';
const quoi = process.argv[2] || 'tout', choix = process.argv[3]?.split(',') || null, { nav, page, erreurs } = await ouvrir(); let rates = 0;
const dit = (ok, t, d = '') => { if (!ok) rates++; console.log(`  ${ok ? 'OK   ' : 'ÉCHEC'} ${t}${d ? ' : ' + d : ''}`); };
if (quoi === 'tout' || quoi === 'questions') {
  const b = await page.evaluate(() => { const v = window.voile, m = []; for (const x of v.BQ) { if (x.n < 1 || x.n > 2 || x.r.length <= x.n || new Set(x.r).size !== x.r.length || !x.x || !x.s) m.push(x.e); if (x.f) { const s = v.fig(x.f); if (!s || /undefined|NaN/.test(s)) m.push(x.f); } } const n = t => v.BQ.filter(x => x.t === t).length; return { n: v.BQ.length, m, ids: new Set(v.BQ.map(x => x.id)).size, ex: Object.values(v.EXAM).reduce((a, c) => a + c), manque: Object.keys(v.THEMES).filter(t => !(n(t) >= v.EXAM[t])) }; });
  dit(!b.m.length && b.ids === b.n, `${b.n} questions bien formées, dessins compris`, b.m.join(' | ')); dit(b.ex === 40 && !b.manque.length, 'un examen compte 40 questions, chaque thème en a assez', b.manque.join());
  const bon = async () => page.evaluate(() => { const v = window.voile, e = document.querySelector('.qe').textContent, r = [...document.querySelectorAll('#permis .qr button')], L = v.BQ.filter(x => x.e === e && x.r.length === r.length && r.every(q => q.textContent === x.r[+q.dataset.r])); return { n: L[0].n }; });
  const clic = (s, f = false) => page.evaluate(([s, f]) => { const e = document.querySelector(s); if (!e) throw new Error('absent : ' + s); if (!f && !e.offsetParent && getComputedStyle(e).position !== 'fixed') throw new Error('caché : ' + s); e.click(); }, [s, f]);
  await clic('#bpm'); await clic('#permis [data-t=bal]');
  { await clic('#permis [data-r="1"]'); if ((await bon()).n > 1) await clic('#permis [data-r="2"]'); const t = await page.textContent('#permis .qx'); dit(/^Non/.test(t), 'mauvaise réponse corrigée et expliquée', t.slice(0, 50)); await clic('#permis [data-ok]'); }
  for (let i = 0; i < 9; i++) { const { n } = await bon(); for (let k = 0; k < n; k++) await clic(`#permis [data-r="${k}"]`); await clic('#permis [data-ok]'); }
  dit(/9 sur 10/.test(await page.textContent('#permis h2')), 'bilan d’une série de 10', await page.textContent('#permis h2')); await clic('#permis [data-v=menu]');
  for (const [err, mot] of [[5, 'Reçu'], [6, 'Pas encore']]) {
    await clic('#permis [data-a=exam]'); for (let i = 0; i < 40; i++) { const { n } = await bon(); if (i < err) await clic('#permis [data-r="2"]'); else for (let k = 0; k < n; k++) await clic(`#permis [data-r="${k}"]`); if (await page.locator('#permis .qx').textContent()) throw new Error('l’examen ne doit pas corriger'); await clic('#permis [data-ok]'); }
    const t = await page.textContent('#permis h2'), d = await page.locator('#permis details').count(); dit(t.startsWith(mot) && d === err, `examen avec ${err} erreurs`, `${t}, ${d} à revoir`); await clic('#permis [data-v=menu]');
  }
  const g = await page.evaluate(() => JSON.parse(localStorage.getItem('voile-permis'))); dit(g.ex.length === 2 && Object.keys(g.q).length > 20, 'progression gardée sur le téléphone', `${Object.keys(g.q).length} questions vues`);
  const x = await page.evaluate(() => { const v = window.voile; document.querySelector('#permis [data-a=exa]').click(); let n = 0, t = 0; const vues = []; while (t < 400) { v.tick(1 / 30); t += 1 / 30; if (v.G.q) { n++; vues.push(document.querySelector('#qz .qe').textContent); const x0 = v.S.x; for (let i = 0; i < 30; i++) v.tick(1 / 30); if (v.S.x !== x0) throw new Error('le bateau avance pendant la question'); v.G.q.c.repondre(); v.G.q.c.suite(); } } const p = v.P.exa; v.home(); return { n, vues: [...new Set(vues)], p, exa: v.O.exa }; });
  dit(x.n >= 5 && x.p[0] === x.n && !x.exa, 'examinateur à bord', `${x.n} questions en 400 s : ${x.vues.slice(0, 3).join(' / ')}`);
}
if (quoi === 'tout' || quoi === 'cas') {
  const L = await page.evaluate(() => window.voile.CAS.map(c => c.k)); console.log('');
  for (const k of L) { if (choix && !choix.includes(k)) continue;
    const r = await page.evaluate(k => { const v = window.voile, l = v.LES.findIndex(c => c.k === k), amb = v.O.amb, el = document.getElementById('coach'); v.home(); v.start(l, true); let t = 0, rate = 0, msg = '', dm = 0, q = 0, qv = 0; while (t < 400 && !v.G.won) { const t0 = v.G.t; v.tick(1 / 30); t += 1 / 30; if (v.G.q && !qv) q++; qv = !!v.G.q; if (v.G.t < t0) { rate = 1; msg = el.textContent; break; } dm = v.G.dm; } const ok = v.G.won > 0 && !rate; v.home(); return { ok, t: Math.round(t), msg: msg || (ok ? '' : el.textContent), dm: dm < 1e8 ? Math.round(dm) : 0, q, amb: v.O.amb === amb, nom: v.LES[l].n }; }, k);
    dit(r.ok && r.q > 0 && r.amb, `cas « ${r.nom} »`, `${r.t} s${r.dm ? `, au plus près ${r.dm} m` : ''} ${r.msg}${r.amb ? '' : ' ambiance non remise'}`); }
}
if (quoi === 'tout' || quoi === 'fautes') { { // les fautes doivent être vues : ne rien faire, ou répondre faux
    const f = await page.evaluate(() => { const v = window.voile, el = document.getElementById('coach'), out = {}; for (const k of ['tribord', 'face', 'rattrape', 'chenal', 'cardinale', 'bande300', 'plongeurs', 'brume', 'nuit']) { v.home(); v.start(v.LES.findIndex(c => c.k === k)); let t = 0, n = 0; while (t < 160 && !v.G.won && !n) { const t0 = v.G.t; v.S.auto = v.S.auto ?? v.S.psi; v.tick(1 / 30); t += 1 / 30; if (v.G.q) { v.G.q.c.repondre(); v.G.q.c.suite(); } if (v.G.t < t0) n = 1; } out[k] = n ? el.textContent : ''; } v.home(); return out; });
    for (const [k, m] of Object.entries(f)) dit(!!m, `sans manœuvre, « ${k} » est refusé`, m);
    const w = await page.evaluate(() => { const v = window.voile; v.P.cas = {}; v.home(); v.start(v.LES.findIndex(c => c.k === 'babord')); let t = 0; while (t < 160 && !v.G.won) { v.S.auto = v.S.psi; v.tick(1 / 30); t += 1 / 30; if (v.G.q) { document.querySelector('#qz [data-r="1"]').click(); v.G.q.c.suite(); } } const m = document.getElementById('coach').textContent, c = { ...v.P.cas }; v.home(); return { m, c }; });
    dit(!w.c.babord && /fausse/.test(w.m), 'bonne manœuvre mais mauvaise réponse : cas non validé', w.m); } }
await nav.close(); if (erreurs.length) console.log('\nErreurs de page :\n' + [...new Set(erreurs)].slice(0, 5).join('\n')); console.log(`\n${rates ? rates + ' échec(s)' : 'Le permis fonctionne'}`); process.exit(rates || erreurs.length ? 1 : 0);
