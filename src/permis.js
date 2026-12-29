// ===== Permis bateau : entraînement par thème, examen blanc, examinateur à bord =====
const P = { q: {}, ex: [], cas: {}, exa: [0, 0], ser: {} }; try { Object.assign(P, JSON.parse(localStorage.getItem('voile-permis') || '{}')); } catch (e) {}
const garder = () => { try { localStorage.setItem('voile-permis', JSON.stringify(P)); } catch (e) {} }, melange = a => { a = [...a]; for (let i = a.length; i > 1;) { const j = Math.random() * i-- | 0; [a[i], a[j]] = [a[j], a[i]]; } return a; };
const noter = (x, ok) => { if (!x.id) return; const s = P.q[x.id] || [0, 0]; P.q[x.id] = [s[0] + 1, ok ? s[1] + 1 : 0]; garder(); }, sue = x => (P.q[x.id]?.[1] || 0) > 0;
// D'abord les questions ratées, puis les nouvelles, puis les plus anciennes réussites.
const choisir = (L, n) => melange(L).map(x => [P.q[x.id] ? P.q[x.id][1] ? 2 + P.q[x.id][1] : 0 : 1, x]).sort((a, b) => a[0] - b[0]).slice(0, n).map(a => a[1]);
const juste = (x, rep) => rep.length === x.n && rep.every(i => i < x.n);

// Affiche une question dans el. o.exam : pas de correction. o.fin(ok, réponses) est appelé une fois la suite demandée.
function question(el, x, o = {}) {
  const ordre = melange(x.r.map((_, i) => i)); let rep = [], fait = false; const n = x.n || 1;
  el.classList.add('qq'); el.innerHTML = `${o.t ? `<div class="qt"><span>${o.t}</span><span>${o.d || ''}</span></div>` : ''}${x.f ? `<div class="qf">${fig(x.f)}</div>` : ''}<h3 class="qe">${insec(x.e)}</h3>${o.exam ? '<p class="qn">Une ou deux bonnes réponses.</p>' : n > 1 ? '<p class="qn">Deux bonnes réponses.</p>' : ''}<div class="qr">${ordre.map(i => `<button data-r="${i}" aria-pressed="false">${insec(x.r[i])}</button>`).join('')}</div><div class="qx" role="status"></div><div class="stick" hidden><button class="go vi" data-vi="1" hidden>Vivre la situation</button><button class="go" data-ok="1"></button></div>`;
  const B1 = i => el.querySelector(`[data-r="${i}"]`), st = el.querySelector('.stick'), ok = el.querySelector('[data-ok]'), montre = t => { st.hidden = false; ok.textContent = t; };
  const valider = () => {
    fait = true; const bon = juste(x, rep); if (o.exam) return o.fin(bon, rep);
    x.r.forEach((_, i) => { const b = B1(i); b.disabled = true; b.className = i < n ? 'v' : rep.includes(i) ? 'f' : 'n'; }); el.querySelector('.qx').innerHTML = `<b class="${bon ? 'v' : 'f'}">${bon ? 'Exact.' : n > 1 && rep.some(i => i < n) ? 'Presque.' : 'Non.'}</b> ${insec(x.x)}${x.s ? `<small>${x.s}</small>` : ''}`; noter(x, bon); o.vu?.(bon); if (o.vivre) el.querySelector('[data-vi]').hidden = false; montre(o.suite || 'Question suivante'); el.scrollTop = el.scrollHeight;                                          // l'explication doit être visible, pas cachée sous le bouton
  };
  const toucher = i => { if (fait) return; rep = rep.includes(i) ? rep.filter(k => k !== i) : n === 1 && !o.exam ? [i] : [...rep, i].slice(-2); x.r.forEach((_, k) => B1(k).setAttribute('aria-pressed', rep.includes(k))); if (o.exam) { st.hidden = !rep.length; ok.textContent = o.suite || 'Question suivante'; } else if (rep.length === n) valider(); };
  el.onclick = e => { const s = e.target.closest('[data-son]'); if (s) return corne(s.dataset.son); const b = e.target.closest('button'); if (!b || b.disabled) return; if (b.dataset.a) return o.stop(); if (b.dataset.vi) return o.vivre(); if (b.dataset.r) toucher(+b.dataset.r); else if (b.dataset.ok) { if (o.exam) valider(); else if (fait) o.fin(juste(x, rep), rep); } };
  el.scrollTop = 0; return { repondre: () => { for (let i = 0; i < n && !fait; i++) toucher(i); if (o.exam) valider(); }, suite: () => ok.click(), get fait() { return fait; } };
}

// ----- écran du permis -----
const EP = $('permis'), barre = (v, c = '') => `<i class="${c}"><u style="width:${(v * 100).toFixed(0)}%"></u></i>`, pluriel = (n, m) => `${n} ${m}${n > 1 ? 's' : ''}`;
function permis() { $('home').hidden = true; EP.hidden = false; VUE.menu(); EP.scrollTop = 0; }
const quitterPermis = () => { EP.hidden = true; $('home').hidden = false; list(); }, retour = (t = 'Retour') => `<button class="go b" data-v="menu">${t}</button>`;
const aller = f => { EP.classList.remove('qq'); EP.onclick = e => { const s = e.target.closest('[data-son]'); if (s) return corne(s.dataset.son); const b = e.target.closest('button'); if (b) f(b.dataset, b); }; };
const corrige = L => L.map(({ x, rep }) => `<details><summary>${x.e}</summary>${x.f ? `<div class="qf">${fig(x.f)}</div>` : ''}<p>${rep.length ? `Ta réponse : ${rep.map(i => x.r[i]).join(' ; ')}<br>` : ''}<b>Bonne réponse : ${x.r.slice(0, x.n).join(' ; ')}</b></p><p>${x.x} <small>${x.s}</small></p></details>`).join('');
const VUE = {
  menu() {
    const su = BQ.filter(sue).length, der = P.ex[P.ex.length - 1]; EP.innerHTML = `<h2>Permis bateau</h2><p>Option côtière. À l’examen : 40 questions, 5 erreurs au plus.</p><div class="ps"><b>${su}</b><span>questions sues sur ${BQ.length}</span>${barre(su / BQ.length)}</div>
      <button class="go" data-a="exam">Examen blanc : 40 questions</button>${der ? `<p>Dernier essai : ${pluriel(der[1], 'erreur')}, ${der[1] <= 5 ? 'reçu' : 'pas encore reçu'}.</p>` : ''}
      <h3>Les neuf séries</h3><p>${SERQ.length} questions du permis côtier et de la radio, dans l’ordre, toutes corrigées. ${SERQ.filter(x => x.m).length} se vivent aussi en mer.</p><div class="pt">${SERIES.map(s => { const v = s.L.filter(sue).length; return `<button data-s="${s.k}"><b>${s.n}</b><span>${v} sur ${s.L.length}</span>${barre(v / s.L.length)}</button>`; }).join('')}</div>
      <h3>S’entraîner par thème</h3><div class="pt">${Object.entries(THEMES).map(([k, n]) => { const L = BQ.filter(x => x.t === k), v = L.filter(sue).length; return `<button data-t="${k}"><b>${n}</b><span>${v} sur ${L.length}</span>${barre(v / L.length)}</button>`; }).join('')}</div>
      <h3>Cas concrets en mer</h3><p>Tu es à la barre du croiseur, au moteur. Réponds, puis fais la manœuvre.</p><ul>${CAS.map((c, i) => (c.c ? `<li class="h">${c.c}</li>` : '') + `<li><button data-c="${i}"><b>${c.n}</b><span>${c.g}</span><em>${P.cas[c.k] ? 'Réussi' : ''}</em></button></li>`).join('')}</ul>
      <h3>Naviguer avec un examinateur</h3><p>Tu navigues librement. Il t’interroge sur ce que tu croises : balises, bateaux, vitesse, météo, radio.</p><button class="go b" data-a="exa">Embarquer l’examinateur</button>${P.exa[1] ? `<p>Jusqu’ici : ${P.exa[0]} bonnes réponses sur ${P.exa[1]}.</p>` : ''}
      <p class="pn">Questions écrites pour ce jeu d’après les textes officiels : RIPAM et Signalisation maritime (Shom), division 240 de mai 2026, guide des loisirs nautiques, fiche VHF. Elles t’entraînent, elles ne remplacent ni les cours du bateau-école ni l’examen.</p><div class="stick"><button class="go o" data-a="fin">Accueil</button></div>`;
    aller(d => { if (d.t) serie(d.t); else if (d.s) uneSerie(d.s); else if (d.c) { EP.hidden = true; start(LES.indexOf(CAS[+d.c])); } else if (d.a === 'exam') VUE.exam(); else if (d.a === 'exa') { EP.hidden = true; O.exa = true; free(false); say('Je monte à bord. Navigue comme tu veux, je te pose des questions en route.', '', 6); } else if (d.a === 'fin') quitterPermis(); });
  },
  exam() {
    const F0 = new Set(), neuve = x => !x.f || /^v:/.test(x.f) || !F0.has(x.f) && F0.add(x.f), L = melange(Object.entries(EXAM).flatMap(([t, n]) => { const T0 = melange(BQ.filter(x => x.t === t)), a = T0.filter(neuve).slice(0, n); return [...a, ...T0.filter(x => !a.includes(x))].slice(0, n); })), R = []; let i = 0;                              // jamais deux fois le même dessin
    const suite = () => question(EP, L[i], { exam: true, t: `Question ${i + 1} sur ${L.length}`, d: '<button data-a="stop">Arrêter</button>', stop: permis, suite: i === L.length - 1 ? 'Terminer' : 'Question suivante', fin(ok, rep) { R.push({ x: L[i], ok, rep }); noter(L[i], ok); if (++i < L.length) suite(); else bilan(R); } }); suite();
  } };
function bilan(R) {
  const F = R.filter(r => !r.ok), ok = F.length <= 5; P.ex = [...P.ex, [Date.now(), F.length]].slice(-20); garder();
  EP.innerHTML = `<h2>${ok ? 'Reçu !' : 'Pas encore'}</h2><p>${pluriel(F.length, 'erreur')} sur 40. Il en faut 5 au plus.</p><div class="pt pb">${Object.entries(THEMES).map(([k, n]) => { const L = R.filter(r => r.x.t === k), v = L.filter(r => r.ok).length; return `<button data-t="${k}"><b>${n}</b><span>${v} sur ${L.length}</span>${barre(v / L.length, v < L.length ? 'f' : '')}</button>`; }).join('')}</div>${F.length ? `<h3>Tes erreurs</h3>${corrige(F)}` : ''}<div class="stick"><button class="go" data-a="exam">Nouvel examen</button>${retour()}</div>`;
  EP.scrollTop = 0; aller(d => d.t ? serie(d.t) : d.a === 'exam' ? VUE.exam() : d.v && permis());
}
// ----- les neuf séries : une page par série, puis les questions dans l'ordre. « Vivre la situation » ramène à la question suivante. -----
const SERQ = SERIES.flatMap(s => s.L);
function uneSerie(k) {
  const s = SERIES.find(s => s.k === k), i = P.ser[k] || 0, F = s.L.filter(x => P.q[x.id] && !sue(x)), vu = s.L.filter(x => P.q[x.id]).length, tout = vu === s.L.length;
  EP.innerHTML = `<h2>${s.n}</h2><p>${s.d}. ${s.L.length} questions, dont ${s.L.filter(x => x.m).length || 'aucune'} à vivre en mer.</p><button class="go" data-i="${i}">${i ? `Reprendre à la question ${i + 1}` : vu ? 'Recommencer au début' : 'Commencer'}</button>${F.length ? `<button class="go b" data-f="1">Refaire mes ${F.length > 1 ? F.length + ' erreurs' : 'erreurs'}</button>` : ''}
    <div class="pg">${s.L.map((x, j) => `<button data-i="${j}" class="${P.q[x.id] ? sue(x) ? 'v' : 'f' : ''}" aria-label="Question ${j + 1}${P.q[x.id] ? sue(x) ? ', sue' : ', à revoir' : ''}">${j + 1}${x.m ? '<i></i>' : ''}</button>`).join('')}</div><p class="pn">Vert : sue. Rouge : à revoir. Un trait : elle se vit en mer.${tout ? ' Tu as vu toute la série.' : ''}</p><div class="stick">${retour()}</div>`;
  EP.scrollTop = 0; aller(d => { if (d.i) jouer(s, s.L, +d.i, true); else if (d.f) jouer(s, F, 0); else if (d.v) permis(); });
}
function jouer(s, L, i, suivi = false) {
  EP.hidden = false; $('home').hidden = true; if (i >= L.length) { if (suivi) { P.ser[s.k] = 0; garder(); } return uneSerie(s.k); } const x = L[i], garde = () => { if (suivi) { P.ser[s.k] = (i + 1) % L.length; garder(); } }; if (suivi) { P.ser[s.k] = i; garder(); }
  question(EP, x, { t: suivi ? `${s.n}, ${x.no} sur ${L.length}` : `${s.n}, erreur ${i + 1} sur ${L.length}`, d: '<button data-a="stop">Arrêter</button>', stop: () => uneSerie(s.k), suite: i === L.length - 1 ? 'Voir le bilan' : 'Question suivante', vu: garde, fin: () => jouer(s, L, i + 1, suivi), vivre: x.m ? () => { EP.hidden = true; situation(x, () => jouer(s, L, i + 1, suivi)); } : null });
}
function serie(t) {
  const L = choisir(BQ.filter(x => x.t === t), 10), R = []; let i = 0;
  const suite = () => question(EP, L[i], { t: `${THEMES[t]}, ${i + 1} sur ${L.length}`, d: '<button data-a="stop">Arrêter</button>', stop: permis, suite: i === L.length - 1 ? 'Voir le bilan' : 'Question suivante', fin(ok, rep) { R.push({ x: L[i], ok, rep }); if (++i < L.length) return suite(); const F = R.filter(r => !r.ok); EP.innerHTML = `<h2>${THEMES[t]} : ${L.length - F.length} sur ${L.length}</h2>${F.length ? `<h3>À revoir</h3>${corrige(F)}` : '<p>Tout juste, bravo.</p>'}<div class="stick"><button class="go" data-t="${t}">Encore 10 questions</button>${retour()}</div>`; EP.scrollTop = 0; aller(d => d.t ? serie(d.t) : d.v && permis()); } });
  suite();
}

// ----- question posée en mer : la mer bouge encore, les bateaux attendent -----
function poser(x, fin, t = 'Examinateur') { const z = $('qz'); z.hidden = false; $('hud').classList.add('attend'); G.q = { t: 0, c: question(z, x, { t, suite: 'Continuer', fin(ok) { fermer(); fin(ok); } }) }; }
const fermer = () => { G.q = null; $('qz').hidden = true; $('hud').classList.remove('attend'); };
function pauseQ(dt) { E.t += dt; const q = G.q; q.t += dt; if (!G.demo || q.libre) return; if (!q.c.fait && q.t > 3) q.c.repondre(); else if (q.c.fait && q.t > 8) q.c.suite(); }
const EXA = { t: 0, vu: {} };
function examinateur(dt) {
  if (!O.exa || G.q || VR.on || S.lines.length) return; if ((EXA.t += dt) < 14) return; const go = (k, x, v) => { if ((EXA.vu[k] || -999) > G.t - 240) return false; EXA.vu[k] = G.t; EXA.t = 0; if (v) G.vise = () => v; poser(x, ok => { G.vise = null; P.exa = [P.exa[0] + (ok ? 1 : 0), P.exa[1] + 1]; garder(); say(`Examinateur : ${P.exa[0]} sur ${P.exa[1]}.`, ok ? 'ok' : '', 3); }); return true; };
  const r = AIS.filter(q => q.risk && q.cpa.d < 150).sort((p, q) => p.cpa.d - q.cpa.d)[0]; if (r && go('ab' + AIS.indexOf(r), { e: 'Route de collision avec ce bateau. Qui s’écarte ?', r: r.rule[0] ? ['Moi', 'Lui'] : ['Lui', 'Moi'], n: 1, x: r.rule[1], s: 'RIPAM, règles 12 à 18' }, r)) return;
  for (const [t, x, z] of MARKS) { const d = hyp(x - S.x, z - S.z), a = Math.abs(wrap(Math.atan2(x - S.x, -(z - S.z)) - S.psi)); if (d < 95 && a < 45 * RAD) { const L = BQ.filter(q => q.f === (O.amb === 'nuit' ? 'n:' : 'b:') + MK[t]); if (L.length && go('m' + t, L[Math.random() * L.length | 0], { x, z })) return; } }
  const dc = coastX(S.z) - S.x; if (dc < 300 && !inPort(S.x, S.z) && go('300', BQ.find(q => q.f === 'g:300'))) return; if (inPort(S.x, S.z) > .5 && go('port', BQ.find(q => q.t === 'reg' && q.e.startsWith('Dans un port')))) return;
  if (O.amb === 'brume' && go('br', choisir(BQ.filter(q => q.t === 'sig' && q.e.startsWith('Dans la brume')), 1)[0])) return; if (S.depth < 6 && go('fond', BQ.find(q => q.f === 'd:2,3'))) return;
  if (EXA.t > 55) { const T0 = O.amb === 'nuit' ? ['feu', 'vhf', 'sec'] : ['vhf', 'sec', 'met', 'sig', 'reg', 'env']; const x = choisir(BQ.filter(q => T0.includes(q.t)), 1)[0]; EXA.vu.x = -999; go('x', x); }
}
