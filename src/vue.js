// ===== La vue réelle : on est à bord, à la première personne. Rien n'est écrit sur l'image. On tourne la tête, on marche, on pose la main sur les choses =====
// Le geste d'un bout garde son sens : on tire, la main remonte sans rien lâcher, on tire encore. Repartir du haut vers le haut fait mollir.
// Un doigt sur une chose à portée la saisit : la roue, une manette, un bout, un winch. Ailleurs il tourne la tête, ou fait marcher s'il part du bas à gauche.
// Une touche brève fait le geste. Loin de la main, on y va d'abord. y, t : où l'on regarde, en angle depuis l'avant et depuis l'horizon.
const VU = { y: 0, t: -.12, pied: V3(), oeil: V3(), cam: V3(), pe: 0, pv: null, vers: null, regarde: null, libre: false, loupe: null, zoom: 1, zo: 1, q: null, marche: null, vit: 0, pas: 0, ph: 0, main: [null, null], appui: null, apres: null, choix: null, ordre: 0, pause: false, dit: '', cap: 0, surf: null };
const vraie = () => BD.on && O.cam === 1 && !VR.on, auPoste1 = () => BD.lieu === 'barre' && !ST.id && !BD.tr && !BD.mer, TAILLE = 1.62, PORTEE = 1.2;
const solV = (x, z) => CAB.ded ? SC : petit() ? B.co[2] : solVrai(B, x, z);
const versV = p => { const w = p.clone().applyMatrix4(boat.matrixWorld).sub(VU.cam); return [wrap(Math.atan2(w.x, -w.z) - S.psi), Math.asin(clamp(w.y / (w.length() || 1), -1, 1))]; };
const tourner = (p, k, dt) => { const [y, t] = versV(p), e = 1 - Math.exp(-k * dt); VU.y = wrap(VU.y + wrap(y - VU.y) * e); VU.t += (t - VU.t) * e; };

function entrerVue() {
  Object.assign(VU, { y: 0, t: -.12, pe: 0, pv: null, vers: null, regarde: null, libre: false, loupe: null, surf: null, zoom: 1, zo: 1, marche: null, vit: 0, apres: null, ordre: 0, pause: false, dit: '', appui: null, chute: null, chT: -99 }); DO.clear(); fermeChoix(); $('pause').hidden = true; AI.saut.clear(); Object.assign(AI, { st: null, L: [], re: [], t: 0, vise: null }); Object.assign(SOR, { p: null, j: null, q: null, t: 0, sec: 0, dit: '', but: null }); VU.q = { u: clamp(surQuai(BD.qp, S.x, S.z).u - .4, -BD.qp.m + .4, BD.qp.m - .4), d: -1.5 };
  const [e, g] = oeilDe('ponton'); VU.oeil.copy(e); VU.pied.set(e.x, 0, e.z); VU.cam.copy(e).applyMatrix4(boat.matrixWorld); [VU.y, VU.t] = versV(g); try { if (!history.state?.bord) history.pushState({ bord: 1 }, ''); } catch (x) {}
}

// ----- la tête, image par image -----
function vueReelle(dt) {
  VU.dt = dt; const por = cam.aspect < .8, M = boat.matrixWorld, poste = auPoste1(); let e, vif = 11;
  if (BD.mer) { oeilMer(dt); e = VU.oeil.clone(); vif = 1e3; VU.vit = 0; }
  else if (BD.mat) { e = oeilMat(dt).clone(); vif = 1e3; VU.vit = 0; }
  else if (BD.tr) { const [p, g] = regardBord(dt); e = p.clone(); if (!VU.libre) tourner(g, 3.2, dt); VU.pied.set(p.x, 0, p.z); VU.vit = 1.4; vif = 30; if (!BD.tr) arrivee(); }
  else if (poste) { e = (oeil() || BD.L.barre.e).clone(); VU.pied.set(e.x, 0, e.z); VU.vit = 0; vif = 18; }
  else { marcher(dt); e = hautV(); }
  if (!CAB.ded && BD.lieu !== 'ponton' && !petit() && !BD.mer && !BD.mat) sousBome(e); e = chuteV(e, dt);
  if (VU.surf && PRS[VU.surf].e) { e = V3(...PRS[VU.surf].e); vif = 5; }
  VU.pe = am(VU.pe, VU.vers ? 1 : 0, VU.vers ? 4.5 : 3.5, dt); if (VU.vers) VU.pv = VU.vers.clone(); if (VU.pe > .004 && VU.pv) e.lerp(pencheV(e, VU.pv, poste), VU.pe);
  if (dt > .4 || BD.lieu === 'ponton' && !BD.tr) VU.oeil.copy(e); else amV(VU.oeil, e, vif, dt); const p = VU.oeil.clone(); VU.pas += dt * VU.vit * 4.4; { const h = Math.min(dt, .05); MOUIL.vy += (-210 * MOUIL.y - 15 * MOUIL.vy) * h; MOUIL.y = clamp(MOUIL.y + MOUIL.vy * h, -.07, .05); } p.y += Math.abs(Math.sin(VU.pas)) * .032 * Math.min(1, VU.vit) + MOUIL.y; { const n = Math.floor(VU.pas / Math.PI); if (n !== VU.np) { VU.np = n; if (VU.vit > .3) { const k = BD.lieu === 'ponton' && VU.q?.k; k === 'passerelle' ? bruit(185 + Math.random() * 40, .06) : k === 'sol' || k === 'jetee' ? bruit(96 + Math.random() * 30, .03) : bruit(58 + Math.random() * 18, .05); } } }
  // la tête pivote sur le cou
  { const t = trembler(dt); p.x += t[0]; p.y += t[1]; } p.applyMatrix4(M); { const n = Math.max(0, -VU.t), a = S.psi + VU.y; p.x += Math.sin(a) * .11 * Math.sin(n); p.z -= Math.cos(a) * .11 * Math.sin(n); p.y -= .06 * (1 - Math.cos(n)); } if (VU.chute) p.y = Math.max(p.y, seaY(p.x, p.z, calmK(p.x, p.z)) + .16); VU.cam.copy(p); const but = VU.loupe?.() || VU.regarde; if (but && !VU.libre && !BD.tr) tourner(but, 5, dt);
  VU.t = clamp(VU.t, -1.45, 1.35); VU.r = am(VU.r || 0, BD.mer ? .07 * Math.sin(E.t * .9) : (S.phi + pose.r) * .4 + (VU.chute?.k > 1 ? -.35 * VU.chute.s * VU.chute.u : 0), 4, dt); const a = S.psi + VU.y, c = Math.cos(VU.t), l = V3(Math.sin(a) * c, Math.sin(VU.t), -Math.cos(a) * c); const f = por ? 78 : 62; VU.zo = am(VU.zo, VU.zoom * (VU.surf ? zoomSurf(f, cam.aspect) : VU.loupe ? 2.6 : 1), 7, dt);
  const up = V3(Math.sin(VU.r) * Math.cos(S.psi), 1, Math.sin(VU.r) * Math.sin(S.psi)); if (Math.abs(VU.t) > 1.2) up.addScaledVector(V3(Math.sin(a), 0, -Math.cos(a)), -Math.sign(VU.t) * (Math.abs(VU.t) - 1.2)); return [p, l.multiplyScalar(5).add(p), up, 2 * Math.atan(Math.tan(f * RAD / 2) / VU.zo) / RAD];
}
// Au pied du mât, on se met au vent ; la bôme qui vient, on passe dessous en baissant la tête, et on ne traverse pas la toile.
function sousBome(e) {
  const l = BD.L.mat; if (l && l.e.x && BD.lieu !== 'mat' && !BD.tr) { const s = sail('gv'); if (s && s.up > .1 && Math.abs(s.ang) > .1) l.e.x = Math.abs(l.e.x) * S.side; }
  for (const k of K.sails) { if (k.d.t !== 'boom') continue; const m = B.masts[k.d.m], a = k.sl.ang, ux = -Math.sin(a), uz = Math.cos(a), x = e.x, z = e.z - m.z, r = x * ux + z * uz; if (r < .15 || r > k.d.E + .35) continue; const s = x * uz - z * ux, d = Math.abs(s), bas = k.d.yb - .30;
    if (e.y > k.d.yb + .22 && k.sl.up > .3) { if (d < .36 && e.y < k.d.yb + k.d.P * k.sl.up) { const q = (.36 - d) * (Math.sign(s) || 1); e.x += uz * q; e.z -= ux * q; } } else if (e.y > bas) e.y = lerp(e.y, bas, smooth(.62, .34, d)); }
}
const hautV = () => { if (BD.lieu === 'ponton') { const q = quaiLocal(VU.q.u, VU.q.d, piedQuai(VU.dt || .03) + TAILLE); VU.pied.set(q.x, 0, q.z); return q.clone(); } if (petit()) { const e = BD.L[BD.lieu].e; VU.pied.set(e.x, 0, e.z); return e.clone(); } if (CAB.ded) return oeilC(VU.pied.x, VU.pied.z, BD.L[BD.lieu]?.h); return V3(VU.pied.x, solV(VU.pied.x, VU.pied.z) + TAILLE, VU.pied.z); };
// Se pencher sur ce qu'on touche, plier les genoux si c'est bas ; à la barre, on garde les pieds où ils sont.
function pencheV(e, p, poste) { const h = V3(e.x - p.x, 0, e.z - p.z), d = h.length() || 1, q = V3(p.x, 0, p.z).addScaledVector(h.divideScalar(d), Math.min(d, .46)), v = V3(q.x - e.x, 0, q.z - e.z).clampLength(0, poste ? .40 : .95); return V3(e.x + v.x, clamp(p.y + .52, e.y - (poste ? .32 : petit() ? .5 : .95), e.y), e.z + v.z); }

// ----- marcher -----
// On marche partout où l'on tient debout. Une marche trop haute, le vide, le mât et la roue arrêtent.
function passe(x, z, dx, dz) {
  if (CAB.ded) return passeC(x, z);
  const y0 = solV(VU.pied.x, VU.pied.z), y = solVrai(B, x, z), l = Math.hypot(dx, dz) || 1, y1 = solVrai(B, x + dx / l * .2, z + dz / l * .2); if (y < -3 || y1 < -3 || z > B.zs - .2 || z < B.zb + .5 || y1 - y0 > .62 || y0 - y1 > .75) return false;
  if (!B.multi && Math.abs(x) > halfB(B, clamp((B.zs - z) / B.L, 0, 1)) - .20) return false; const loin = (px, pz, r) => Math.hypot(x - px, z - pz) > r || Math.hypot(x - px, z - pz) > Math.hypot(VU.pied.x - px, VU.pied.z - pz);
  for (const m of B.masts) if (!loin(0, m.z, .30)) return false; return !B.wheel || !(Math.abs(x) < K.wr + .04 && Math.abs(z - B.wz + .1) < .30) || !(Math.abs(VU.pied.x) >= K.wr + .04 || Math.abs(VU.pied.z - B.wz + .1) >= .30);
}
function marcher(dt) {
  if (VU.ret) { if (VU.marche || BD.lieu !== 'ponton' || !MR) VU.ret = null; else return suivreFil(dt); }
  const m = VU.marche, quai = BD.lieu === 'ponton', k = m && (quai || !petit()) ? Math.min(1, Math.hypot(m.x, m.y)) : 0; const cours = quai && MR && m && Math.hypot(m.x, m.y) > 1.12 ? 2.1 : 1; VU.vit = am(VU.vit, k * 1.45 * cours * (1 - .5 * Math.min(1, Math.abs(S.phi) * 1.6)), 8, dt); if (k < .08) { if (VU.qb != null && quai) { const e = VU.qb - VU.q.u; VU.q.u += Math.sign(e) * Math.min(Math.abs(e), 1.45 * dt); VU.vit = Math.abs(e) > .05 ? 1.4 : 0; if (Math.abs(e) <= .05) { VU.qb = null; arrivee(); } } return; }
  VU.qb = null; VU.vers = null; VU.regarde = null; const f = -m.y / (k || 1) * VU.vit * dt, d = m.x / (k || 1) * VU.vit * dt, a = VU.y + (quai ? S.psi : 0), dx = Math.sin(a) * f + Math.cos(a) * d, dz = -Math.cos(a) * f + Math.sin(a) * d;
  if (quai && MR) return pasPied(dx, dz);
  if (quai) { const q = BD.qp; VU.q.u = clamp(VU.q.u + dx * q.dx + dz * q.dz, -q.m + .4, q.m - .4); VU.q.d = clamp(VU.q.d + dx * q.nx + dz * q.nz, -2.1, -.35); return; }
  const { x, z } = VU.pied; if (BD.L[BD.lieu]?.h && k > .5) return vaA('cuisine'); if (B.id === 'croiseur' && !BD.t && (CAB.ded ? z > 1.15 && dz > .3 * VU.vit * dt : BD.lieu === 'descente' && Math.abs(x) < .4 && z < 2.75 && dz < -.6 * VU.vit * dt)) { VU.marche = null; return ouverte() ? vaA(CAB.ded ? 'descente' : 'cuisine') : vois(fermeeDit()); }
  if (passe(x + dx, z + dz, dx, dz)) { VU.pied.x += dx; VU.pied.z += dz; } else if (Math.abs(dx) > 1e-4 && passe(x + dx, z, dx, 0)) VU.pied.x += dx; else if (Math.abs(dz) > 1e-4 && passe(x, z + dz, 0, dz)) VU.pied.z += dz; else VU.vit = 0;
  let b = 1e9, id = BD.lieu; for (const l of Object.values(BD.L)) { if (l.id === 'ponton' || l.id === 'barre' || !!l.ded !== CAB.ded || l.h) continue; const q = Math.hypot(l.e.x - VU.pied.x, l.e.z - VU.pied.z) + (l.id === BD.lieu ? -.25 : 0); if (q < b) { b = q; id = l.id; } } if (id !== BD.lieu) { BD.lieu = id; ST.id = id; ST.post = BD.L[id]; } lacherBout();
}
const lacherBout = () => { if (ST.rope && ST.w && K.deck.win[ST.w].p.distanceTo(VU.oeil) > 2.1) { ST.rope = null; ST.w = null; } };
function vaA(id, apres = null) {                                               // y aller à pied, puis faire ce qu'on voulait y faire
  if (BD.lieu === 'ponton' && id !== 'ponton' && loinBord() > 3) return rentrer(() => vaA(id, apres)); fermeChoix(); VU.vers = VU.regarde = VU.loupe = VU.surf = null; VU.libre = false; VU.zoom = 1; VU.apres = apres; if (id === BD.lieu && !(id === 'barre' && ST.id)) return arrivee();
  if (ST.id) ST.ce = VU.oeil.clone(); if (id === 'barre' && BD.lieu === 'barre') { BD.lieu = 'descente'; } allerA(id); if (!BD.tr) VU.apres = null;
}
function arrivee() {
  if (BD.lieu === 'ponton') { if (!VU.q || VU.qp !== BD.qp) VU.q = null; VU.qp = BD.qp; const s = surQuai(BD.qp, ...mondeB(VU.pied.x, VU.pied.z)); VU.q ||= { u: s.u, d: -1.5 }; }
  if (BD.lieu === 'barre' && !VU.libre) { VU.y = wrap(VU.y); VU.regarde = V3(0, B.co[2] + (B.wheel ? .62 : .9), B.hz - 4); VU.tR = 1.1; }
  const w = K.deck.win?.[BD.lieu]; if (w && !VU.apres && !VU.libre) { VU.regarde = w.p.clone(); VU.tR = 1.2; }
  if (BD.lieu === 'barre' && BD.barre === 'eq') ecarter(); const a = VU.apres; VU.apres = null; a?.();
}
// L'équipier barre et je suis là : je me tiens à côté de lui.
const ecarter = () => { ST.id = 'barre'; ST.post = BD.L.barre; const x = B.wheel ? (BD.cote || 1) * (K.wr + .42) : .4; VU.pied.set(x, 0, B.hz - .1); };

// ----- ce qu'il y a sous le doigt -----
const ecranV = p => { const q = p.clone().applyMatrix4(boat.matrixWorld).project(cam); return q.z < 1 ? [(q.x * .5 + .5) * W, (-q.y * .5 + .5) * Hh] : null; };
const loinV = p => BD.lieu === 'ponton' ? Math.hypot(p.x - VU.oeil.x, p.z - VU.oeil.z) - .5 : Math.hypot(p.x - VU.oeil.x, p.z - VU.oeil.z);
function tousV() {                                                              // les objets de toutes les places, chacun une fois : la place où je suis passe d'abord
  if (BD.mer) return objetsMer(); if (BD.mat) return objetsMat(); const vus = new Set(), L = []; for (const id of [BD.lieu, ...Object.keys(BD.L).filter(k => k !== BD.lieu)]) if (!!BD.L[id].ded === CAB.ded) for (const o of objetsDe(id)) { const k = o.id + (id === 'ponton' ? 'q' : ''); if (vus.has(o.id) && !(id === 'ponton') || !o.p) continue; vus.add(o.id); o.l = id; o.k = k; L.push(o); } if (!CAB.ded) for (const o of dessusV()) L.push(o); return L;
}
// Ce que le reste du jeu ne connaît pas comme un objet : les winchs, et sur les petits bateaux les écoutes qu'on tient dans la main.
function dessusV() {
  const L = [], w = K.deck.win || {}; for (const k in w) if (BD.L[k]) L.push(_ob('w_' + k, 'Winch', () => etat('foc' + k[1]).sp && k[0] === 'g' ? 'un tour a mordu sur les autres' : ST.w === k && ST.rope ? `${ST.rope.nb || ST.rope.n} trois tours dessus` : 'nu', w[k].p.clone().add(V3(0, .10, 0)), null, { winch: k, l: k }));
  if (petit()) for (const s of S.sl) { if (s.up < .05) continue; const p = s.k === 'gv' ? (K.tv.gv.car.position.clone().add(V3(0, .10, 0))) : pointF(B, leeW(), K.carZ); L.push(_ob('ec' + s.k, `Écoute ${s.k === 'gv' ? 'de grand-voile' : deLa(s.k === 'foc' ? nomAv() : s.d.n)}`, () => `${s.co ? 'coincée au taquet' : 'en main'}, ${tension1(chargeEc(s))}`, p, null, { ec: s, l: 'barre' })); }
  return L;
}
// Un cordage se prend sur toute sa longueur, pas seulement à son nœud. Rend [écart en points d'écran, l'endroit touché].
function surTrace(T, x, y) { let b = 1e9, r = null, a = null; for (const p of T) { const q = ecranV(p); if (a && q) { const dx = q[0] - a[0], dy = q[1] - a[1], u = clamp(((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy || 1), 0, 1), d = Math.hypot(x - a[0] - dx * u, y - a[1] - dy * u); if (d < b) { b = d; r = p; } } a = q; } return [b, r]; }
// La coque ou le rouf passe-t-il devant ? On remonte le regard, de l'œil à la chose.
function cacheV(p) { if (CAB.ded) return false; const o = VU.oeil; for (let i = 1; i < 14; i++) { const k = i / 15, x = lerp(o.x, p.x, k), z = lerp(o.z, p.z, k); if (z > B.zs || z < B.zb) continue; const y = solVrai(B, x, z); if (y > -3 && y > lerp(o.y, p.y, k) + .05) return true; } return false; }
// Tout ce qui est près du doigt, du plus sûr au moins sûr : { o, s : la note, e : l'écart en points d'écran }.
function ciblesV(x, y, filtre, r0 = 44) {
  const L = []; for (const o of tousV()) {
    if (filtre && !filtre(o)) continue; const D = VU.oeil.distanceTo(o.p), q = ecranV(o.p); if (o.winch && D < 2.4 && q) { const w = winchV(x, y, K.deck.win[o.winch]); if (w && w[1] < 1.7) { L.push({ o, s: w[1] / 2.2, e: Math.hypot(q[0] - x, q[1] - y) }); continue; } }
    let e = q ? Math.hypot(q[0] - x, q[1] - y) : 1e9, ray = D < 2 ? r0 : Math.max(r0 * .6, r0 * 2 / D), p = o.p, c = D; if (o.trace) { const [d, a] = surTrace(o.trace, x, y); if (a && d / (r0 * .7) < e / ray) { e = d; ray = r0 * .7; p = a; c = VU.oeil.distanceTo(a); } }
    let s = e / ray + c * .012; if (s < 1 && c > 2.2 && cacheV(p)) s += .45; if (s < 1) L.push({ o, s, e });
  } return L.sort((a, b) => a.s - b.s);
}
const sousDoigt = (x, y, filtre, r0) => ciblesV(x, y, filtre, r0)[0]?.o || null;
// La roue vue en perspective : où est le doigt sur son disque. Rend [angle, distance au moyeu en rayons].
function surRoue(x, y, c, u, v) { const a = ecranV(c), p = ecranV(c.clone().add(u)), q = ecranV(c.clone().add(v)); if (!a || !p || !q) return null; const ux = p[0] - a[0], uy = p[1] - a[1], vx = q[0] - a[0], vy = q[1] - a[1], D = ux * vy - uy * vx; if (Math.abs(D) < 300) return null; const dx = x - a[0], dy = y - a[1], i = (dx * vy - dy * vx) / D, j = (ux * dy - uy * dx) / D; return [Math.atan2(i, j), Math.hypot(i, j)]; }
const roueV = (x, y) => B.wheel ? surRoue(x, y, K.wheel.position, V3(K.wr, 0, 0), V3(0, K.wr, 0)) : null, winchV = (x, y, w) => surRoue(x, y, w.p.clone().add(V3(0, .10, 0)), V3(.16, 0, 0), V3(0, 0, -.16));
const manettes = () => auPoste1() || BD.lieu === 'barre' ? [K.deck.thr, K.deck.thr2].map((g, i) => g && { i, g, p: posB(g).add(V3(0, .11, 0).applyAxisAngle(V3(1, 0, 0), g.rotation.x)) }).filter(Boolean) : [];
const gazHB = () => BD.F.mot?.t === 'hb' && auPoste1() ? (() => { const c = MOD[B.id][B.id].userData.chaise; return V3(c[0], c[1] + .30, c[2] - .28); })() : null;

// ----- les doigts -----
const DO = new Map(); let pinV = 0;
function poserDoigt(e) {
  if (VU.pause || BD.pan || !$('aidem').hidden) return; const x = e.clientX, y = e.clientY, d = { x0: x, y0: y, x, y, t: performance.now(), r: 'regard', tap: true }; DO.set(e.pointerId, d); try { cv.setPointerCapture(e.pointerId); } catch (q) {} if (BD.tr) return; if (BD.mer || BD.mat || VU.chute) { if (x < W * .42 && y > Hh * .34) d.r = 'marche'; return; } const poste = auPoste1();
  for (const m of manettes()) { const q = ecranV(m.p); if (q && Math.hypot(q[0] - x, q[1] - y) < 42) { d.r = 'gaz'; (d.m ||= []).push(m.i); } } { const q = gazHB(), s = q && ecranV(q); if (s && Math.hypot(s[0] - x, s[1] - y) < 40) { d.r = 'gaz'; d.m = [0]; d.p = q; } }
  if (d.r === 'gaz') { const l = [S.gasT - S.gdT, S.gasT + S.gdT]; d.a = d.m.map(i => { const g = K.deck.thr2 ? l[i] : S.gasT; return Math.abs(g) < .01 ? 0 : Math.sign(g) * .14 + g * .86; }); return; }
  if (poste) { const q = roueV(x, y); if (q && q[1] < 1.32 && q[1] > .25) { d.r = 'roue'; d.a = q[0]; d.cr = q[1] > .5; return tenirBarre(d); } if (!B.wheel) { const h = K.crew[0].hand && ecranV(K.crew[0].hand); if (h && Math.hypot(h[0] - x, h[1] - y) < 60) { d.r = 'roue'; return tenirBarre(d); } } }
  const o = sousDoigt(x, y, o => (o.bout || o.winch || o.ec) && loinV(o.p) < PORTEE + .35, 40); if (o) { d.r = 'prise'; d.o = o; return; }
  if (poste && y > Hh * .80) { d.r = 'roue'; return tenirBarre(d); }
  if (!poste && x < W * .42 && y > Hh * .34 && ![...DO.values()].some(q => q !== d && q.r === 'marche')) d.r = 'marche';
}
function tenirBarre() { if (BD.barre === 'eq') return; held = true; if (BD.barre !== 'moi') { BD.barre = 'moi'; S.auto = null; if (BD.eq) BD.eq.vent = false; } if (S.lock) vois('La roue ne tourne pas : son frein est serré.', '', 2.5); }
function bougerDoigt(e) {
  const d = DO.get(e.pointerId); if (!d) return; const x = e.clientX, y = e.clientY, dx = x - d.x, dy = y - d.y; if (d.tap && Math.hypot(x - d.x0, y - d.y0) > 9) { d.tap = false; if (d.r === 'prise') prendre(d); } if (d.tap && d.r !== 'roue') return; d.x = x; d.y = y;
  if (d.r === 'regard') { const L = [...DO.values()].filter(q => q.r === 'regard'); if (L.length > 1) { const [a, b] = L, r = Math.hypot(a.x - b.x, a.y - b.y); if (pinV) VU.zoom = clamp(VU.zoom * r / pinV, 1, 3.4); pinV = r; return; } const k = .0052 / VU.zo * clamp(700 / Math.max(W, Hh), .7, 1.3) * (O.sensI ? -1 : 1); VU.y = wrap(VU.y + dx * k); VU.t -= dy * k; VU.libre = true; VU.loupe = VU.surf = null; if (Math.hypot(x - d.x0, y - d.y0) > 40) fermeChoix(); }
  else if (d.r === 'marche') { if (VU.chute) return; const r = Math.min(72, W * .12); VU.marche = V3((x - d.x0) / r, (y - d.y0) / r, 0).clampLength(0, 1.6); fermeChoix(); if (BD.t) { BD.t = null; } }
  else if (d.r === 'roue') { if (S.lock || BD.barre === 'eq') return; let c; const q = d.cr && roueV(x, y); if (q && q[1] > .3) { c = wrap(q[0] - d.a) / 2.6; d.a = q[0]; if (Math.abs(c) > .5) c = 0; } else c = dx * (B.wheel ? 1 : dirS()) / (B.wheel ? 230 : 150); S.cmd = clamp(S.cmd + c, -1, 1); }
  else if (d.r === 'gaz') { d.a = d.a.map(a => clamp(a - dy / 125, -1, 1)); const g = d.a.map(a => Math.abs(a) < .14 ? 0 : (a - Math.sign(a) * .14) / .86), l = K.deck.thr2 ? [S.gasT - S.gdT, S.gasT + S.gdT] : [S.gasT]; d.m.forEach((i, k) => { if ((l[i] === 0) !== (g[k] === 0)) clac(1); l[i] = g[k]; }); if (l.length > 1) { S.gasT = (l[0] + l[1]) / 2; S.gdT = (l[1] - l[0]) / 2; } else S.gasT = l[0]; }
  else if (d.r === 'bout') { d.sens ||= Math.sign(dy); if (dy * d.sens <= 0) { d.sens ||= 0; return; } const v = dy / (dy > 0 ? 430 : 180); VU.ph += Math.max(0, v) * 1.6; if (d.o.ec) { const s = d.o.ec; s.man = true; if (s.co) s.co = false; if (v > 0 && chargeEc(s) > (B.dinghy ? 420 : 900)) return vois('Trop dur à la main.', '', 1.6); s.sheet = clamp(s.sheet + dy / (dy > 0 ? 330 : 200), 0, 1); return; } if (v > 0) haul(v, 'main'); else if (v < 0) haul(-v, 'mollir'); }
  else if (d.r === 'winch') { const q = winchV(x, y, K.deck.win[d.w]); if (!q || q[1] < .25) { d.a = null; return; } if (d.a != null) { const a = wrap(q[0] - d.a); if (Math.abs(a) < 1.6) { ST.wa = (ST.wa || 0) + a; haul(0, 'winch', a / (2 * Math.PI)); } } d.a = q[0]; }
}
function prendre(d) {                                                           // le doigt glisse sur un bout : on tire. Sur un winch : on tourne la manivelle
  const o = d.o; VU.regarde = null; VU.libre = true; VU.vers = o.p.clone(); if (o.winch) { d.w = o.winch; if (!ST.rope || ST.w !== o.winch) { const k = boutDuWinch(o.winch); if (!k) { d.r = 'mort'; return vois('Rien sur ce winch.', '', 2); } selRope(k); ST.w = o.winch; } d.r = 'winch'; d.a = null; return; }
  if (o.bout && ST.rope?.k !== o.bout) selRope(o.bout); d.r = 'bout';
}
const boutDuWinch = w => { if (w[0] === 'p') return null; const k = 'foc' + w[1]; return BD.av.voile != null && BD.av.ec && ROPES[k].side === leeW() ? k : BD.spi.et > 3 && ROPES['spi' + w[1]].side === -S.side && sail('spi').up > .05 ? 'spi' + w[1] : w === 'gB' && BD.F.av === 'enr' ? 'furl' : BD.av.ec ? k : null; };
function leverDoigt(e) {
  const d = DO.get(e.pointerId); if (!d) return; DO.delete(e.pointerId); pinV = 0; if (d.r === 'marche') VU.marche = null; if (d.r === 'roue') held = [...DO.values()].some(q => q.r === 'roue'); if (d.r === 'regard' && VU.zoom < 1.12) VU.zoom = 1;
  if (d.r === 'bout' || d.r === 'winch') { VU.vers = null; VU.fin = E.t; } if (d.tap && performance.now() - d.t < 450 && e.type === 'pointerup') { VU.marche = null; toucherV(d.x0, d.y0, d); }
}
cv.addEventListener('pointerdown', e => { if (vraie()) poserDoigt(e); }); cv.addEventListener('pointermove', e => { if (vraie()) bougerDoigt(e); }); for (const n of ['pointerup', 'pointercancel']) cv.addEventListener(n, e => { if (vraie()) leverDoigt(e); else DO.clear(); });
cv.addEventListener('wheel', e => { if (vraie()) VU.zoom = clamp(VU.zoom * (1 - e.deltaY * .001), 1, 3.4); }, { passive: true });

// ----- une touche -----
const equipierV = (x, y) => { const c = K.crew[1]; if (!BD.eq || !c?.g.visible || !c.P.tete) return false; const a = ecranV(c.P.tete), b = ecranV(c.P.bassin); if (!a || !b) return false; const D = VU.oeil.distanceTo(c.P.tete), l = Math.hypot(a[0] - b[0], a[1] - b[1]) || 1, u = clamp(((x - a[0]) * (b[0] - a[0]) + (y - a[1]) * (b[1] - a[1])) / l / l, 0, 1); return Math.hypot(x - lerp(a[0], b[0], u), y - lerp(a[1], b[1], u)) < Math.max(24, l * .5) && D > .4; };
function toucherV(x, y, d = {}) {
  if (BD.tr || VU.chute) return; const ouvert = !!VU.choix; fermeChoix(); if (BD.mer || BD.mat) { const o = sousDoigt(x, y, null, 80); return o && faireV(o); } if (d.r === 'gaz') return; if (CAB.vu && !(VU.ordre > 0) && toucheCab(x, y)) return; if (VU.loupe) { VU.loupe = VU.surf = null; return; } if (BD.lieu === 'ponton' && loinBord() > 5) { const b = ecranV(V3(0, 1, 0)); if (VU.ret) VU.ret = null; else if (b && Math.hypot(b[0] - x, b[1] - y) < Math.max(70, 900 * B.L * .5 / Math.max(1, VU.oeil.length()))) rentrer(); return; } if (VU.ordre > 0) return ordonner(x, y); const L = ciblesV(x, y, null, d.r0), c = L[0], o = c?.o; if (o && loinV(o.p) < PORTEE) return faireV(o); if (equipierV(x, y) && !(o && VU.oeil.distanceTo(o.p) < VU.oeil.distanceTo(K.crew[1].P.tete))) return parler();
  // On ne va jamais à la barre par hasard : il faut toucher la roue elle-même. Si autre chose passe devant, on demande.
  const va = o => BD.lieu === 'ponton' && o.l === 'ponton' ? longer(o) : vaA(o.l, () => faireV(revoir(o), true)), barre = () => BD.barre === 'eq' ? parler() : vaA('barre'), deux = (a, b) => choisirV(a[2], 'Laquelle ?', [a, b].map(q => [q[0], q[1]])), q = !auPoste1() && !petit() && roueV(x, y);
  if (q && q[1] < 1.15) return !o || o.l === 'barre' || c.e > 26 ? barre() : ouvert ? null : deux([o.n, () => va(o), o.p], ['La barre', barre]);
  if (o) { if (ouvert) return; const r = L.find(q => q.o.l !== o.l && q.o.id !== o.id && q.e - c.e < 12 && q.s - c.s < .4)?.o; return r ? deux([o.n, () => va(o), o.p], [r.n, () => va(r)]) : va(o); }
  if (d.r === 'roue' || ouvert) return; let b = Math.min(130, W * .3), id = null;
  for (const l of Object.values(BD.L)) { if (l.id === BD.lieu && !(l.id === 'barre' && ST.id) || !!l.ded !== CAB.ded && l.id !== 'descente' && l.id !== 'cuisine') continue; const p = piedLieu(l), e = p && ecranV(p); if (!e) continue; const r = Math.hypot(e[0] - x, e[1] - y); if (r < b && (l.id !== 'barre' || r < 60)) { b = r; id = l.id; } }
  const n = ciblesV(x, y, null, 95)[0]; if (n && (n.e < 40 || !id || n.e < b && n.o.l !== id)) return loinV(n.o.p) < PORTEE ? faireV(n.o) : va(n.o); if (id) vaA(id);
}
// Où poser le pied pour aller à une place : c'est là qu'on la touche, et là que les aides mettent son nom.
const piedLieu = l => { if (!!l.ded !== CAB.ded) return l.id === 'descente' || l.id === 'cuisine' ? V3(0, 1.15, 1.85) : null; const e = oeilDe(l.id)[0]; return l.id === 'ponton' ? e.setY(e.y - 1.5) : V3(e.x, solV(e.x, e.z) + .4, e.z); };
const revoir = o => tousV().find(q => q.id === o.id && q.l === o.l) || o, longer = o => { VU.libre = false; VU.regarde = o.p.clone(); VU.apres = () => faireV(revoir(o), true); VU.qb = clamp(surQuai(BD.qp, ...mondeB(o.p.x, o.p.z)).u, -BD.qp.m + .4, BD.qp.m - .4); };
function faireV(o, arrive) {
  if (!o) return; const montre = () => { VU.vers = o.p.clone(); if (arrive || !dansVue(o.p)) { VU.libre = false; VU.regarde = o.p.clone(); } }; if (o.surf) return voirSurf(o.surf); if (o.pan) { appui(o); return ouvrePan(o.pan); } if (o.loupe) { VU.loupe = o.loupe; VU.libre = false; return; }
  if (o.ec) { appui(o); o.ec.co = !o.ec.co; o.ec.man = true; return clac(o.ec.co); }
  if (o.winch?.[0] === 'g' && etat('foc' + o.winch[1]).sp) o = objetMordu('foc' + o.winch[1], o.p);
  if (o.winch) { montre(); const k = ST.w === o.winch && ST.rope ? ST.rope.k : boutDuWinch(o.winch); return k && tenue(ROPES[k]) === 'winch' ? choisirV(o.p, ROPES[k].nb || ROPES[k].n, [[MOTS.winch[etat(k).f ? 0 : 1], () => basculer(k)]]) : lacheV(1.2); }
  if (o.bout) { montre(); const m = tenue(ROPES[o.bout]); if (arrive) return lacheV(2.2); if (m === 'winch') { selRope(o.bout); return choisirV(o.p, o.n, [[MOTS.winch[etat(o.bout).f ? 0 : 1], () => basculer(o.bout)]]); } if (ST.rope?.k !== o.bout) selRope(o.bout); appui(o); basculer(o.bout); return lacheV(1.6); }
  if (BD.t) return; const A = o.ac(); montre(); if (!A.length) { dire(o); return lacheV(2); } if (A.length === 1 && !arrive) return executer(o, 0); choisirV(o.p, `${o.n}, ${o.et()}`, A.map((a, i) => [a[0], () => executer(o, i)]));
}
const dansVue = p => { const q = ecranV(p); return q && q[0] > W * .2 && q[0] < W * .8 && q[1] > Hh * .18 && q[1] < Hh * .82; }, dire = o => vois(`${o.n} : ${o.et()}.`, '', 2.6), lacheV = s => { VU.fin = E.t + s; }, appui = o => { VU.appui = { p: o.p.clone(), t: .55 }; };
function executer(o, i) { BD.qui = 'moi'; agir(o, i); if (BD.t) { VU.fait = { id: o.id, l: o.l, p: o.p.clone(), t: BD.t }; VU.vers = o.p.clone(); } else { appui(o); lacheV(.8); if (G.msgT <= 0) { const q = revoir(o); if (q.pan === undefined && q.id !== 'pil') dire(q); } } }

// ----- les choix : quelques mots près de la chose, le temps de choisir -----
function choisirV(p, titre, L) { const z = $('choix'); VU.choix = { p: p.clone(), L, t: 9 }; z.innerHTML = `<p>${titre}</p>` + L.map((q, i) => `<button data-i="${i}">${q[0]}</button>`).join(''); z.hidden = false; placerChoix(); }
function fermeChoix() { if (!VU.choix) return; VU.choix = null; $('choix').hidden = true; if (!BD.t) { VU.vers = null; VU.regarde = null; } }
function placerChoix() { const z = $('choix'), c = VU.choix; if (!c) return; const q = ecranV(c.p) || [W / 2, Hh / 2], w = z.offsetWidth, h = z.offsetHeight, x = clamp(q[0] + 34 + w > W - 10 ? q[0] - 34 - w : q[0] + 34, 10, Math.max(10, W - w - 10)), y = clamp(q[1] - h * .4, 14, Math.max(14, Hh - h - 60)); z.style.transform = `translate(${x.toFixed(0)}px,${y.toFixed(0)}px)`; }
$('choix').onclick = e => { const b = e.target.closest('button'), c = VU.choix; if (!b || !c) return; const f = c.L[+b.dataset.i][1]; clac(1); VU.choix = null; $('choix').hidden = true; lacheV(.6); f(); };

// ----- parler à l'équipier : on le touche, puis on lui montre quelque chose -----
function parler() {
  const e = BD.eq, L = ORDRES()[0].ac().filter(a => a[0] !== 'Je reprends la barre').map(([n, , f, si]) => [n, () => { const r = si?.(); r ? vois(r) : (f(), VU.ordre = 0, BD.barre === 'eq' && auPoste1() && ecarter()); }]); if (e.bout) L.unshift(['Tiens bon', () => { stopBout(); VU.ordre = 0; }]); if (e.t) L.unshift(['Laisse', () => { e.t = null; VU.ordre = 0; }]); if (BD.barre === 'eq') L.push(['Je reprends la barre', () => { VU.ordre = 0; BD.barre = null; S.auto = null; e.vent = false; vaA('barre'); }]); else if (e.lieu !== 'barre') L.push(['Reviens dans le cockpit', () => { VU.ordre = 0; envoyer('barre'); }]);
  VU.ordre = 14; e.regarde = 5; vois(e.t || e.bout ? '« Je finis ça. »' : '« Oui ? »', '', 2); choisirV(K.crew[1].P.tete, BD.barre === 'eq' ? 'À la barre' : 'Ou montre-lui quelque chose', L);
}
function ordonner(x, y) {
  if (equipierV(x, y)) { VU.ordre = 0; return; } const e = BD.eq; if (BD.barre === 'eq') { VU.ordre = 0; return vois('« Je suis à la barre ! »', '', 2.5); } BD.qui = 'eq'; const o = sousDoigt(x, y, q => !q.pan && !q.loupe && !q.winch && !q.ec && !q.surf, 48); BD.qui = 'moi';
  if (!o) { let b = 110, id = null; for (const l of Object.values(BD.L)) { const q = ecranV(l.id === 'ponton' ? oeilDe('ponton')[0] : V3(l.e.x, solV(l.e.x, l.e.z) + .5, l.e.z)), r = q ? Math.hypot(q[0] - x, q[1] - y) : 1e9; if (r < b) { b = r; id = l.id; } } VU.ordre = 0; if (id && id !== e.lieu) { envoyer(id); if (e.tr > 0) vois('« J’y vais. »', '', 2); } return; }
  const faire = f => { VU.ordre = 0; if (e.t || e.bout) return vois('« Je finis ça d’abord. »', '', 2.5); if (e.lieu !== o.l) { envoyer(o.l); if (e.lieu !== o.l) return; vois('« J’y vais. »', '', 2); } e.apres = f; };
  if (o.bout) return choisirV(o.p, o.n, ordreBout(o).map(([n, s]) => [n, () => faire(() => { e.bout = { k: o.bout, s }; e.p = o.p.clone(); })])); BD.qui = 'eq'; const A = o.ac(); BD.qui = 'moi'; if (!A.length) { VU.ordre = 0; return vois('« Il n’y a rien à faire là. »', '', 2.5); }
  choisirV(o.p, o.n, A.map(a => [a[0], () => faire(() => { BD.qui = 'eq'; const l = objetsDe(e.lieu).find(q => q.id === o.id), i = l ? l.ac().findIndex(q => q[0] === a[0]) : -1; if (i >= 0) { agir(l, i, 'eq'); e.p = l.p.clone(); } else vois('« C’est déjà fait. »', '', 2.5); BD.qui = 'moi'; })]));
}

// ----- à chaque image -----
function majVue(dt) {
  if (VU.choix) { if ((VU.choix.t -= dt) < 0) fermeChoix(); else placerChoix(); } if (VU.ordre > 0) VU.ordre -= dt; if (VU.tR > 0 && (VU.tR -= dt) <= 0 && !VU.vers) VU.regarde = null; if (VU.appui && (VU.appui.t -= dt) < 0) VU.appui = null;
  if (VU.fait && BD.t !== VU.fait.t) { const q = tousV().find(o => o.id === VU.fait.id && o.l === VU.fait.l); if (q && G.msgT <= 0) dire(q); VU.fait = null; lacheV(.5); } if (VU.fin != null && E.t > VU.fin && !BD.t && !VU.choix && ![...DO.values()].some(d => d.r === 'bout' || d.r === 'winch')) { VU.fin = null; VU.vers = null; VU.regarde = null; }
  if (ST.mT > 2.9 && ST.msg && (ST.msg !== VU.dit || E.t - VU.tD > 4)) { VU.dit = ST.msg; VU.tD = E.t; vois(ST.msg, '', 3); } for (const d of DO.values()) if (d.r === 'bout' && ST.rope) etat(ST.rope.k).t = .15; const e = BD.eq; if (e) { if (e.regarde > 0) e.regarde -= dt; if (e.apres && !(e.tr > 0)) { const f = e.apres; e.apres = null; f(); } }
}

// ----- mes mains, et celles de l'équipier -----
// q : { p, bout, winch, une } ce qu'on tient ; oe : l'œil ; ph : où en est la brassée. Rend une prise pour chaque main, dans le repère du bateau.
function prisesV(q, oe, ph, T) {
  const p = q.p, av = V3(p.x - oe.x, 0, p.z - oe.z); if (av.lengthSq() < 1e-4) av.set(0, 0, -1); av.normalize(); const dr = V3(-av.z, 0, av.x), po = oe.clone().add(V3(0, -.46, 0)).addScaledVector(av, .10), u = po.clone().sub(p).normalize(), w = q.winch && K.deck.win[q.winch];
  if (w) { const kM = 1, bras = posB(w.pg).add(V3(0, .055 * w.k, 0)); return [0, 1].map(k => { const e = k * 2 - 1, pole = V3(0, -1, 0).addScaledVector(dr, e * .8); return k === kM ? { g: bras, a: V3(0, 1, 0), d: bras.clone().sub(po).normalize().add(V3(0, -.25, 0)), pole } : { g: w.p.clone().add(V3(0, .04, 0)).addScaledVector(dr, -.10).addScaledVector(av, -.26), a: av.clone(), d: av.clone().addScaledVector(dr, .5).add(V3(0, -.3, 0)), pole }; }); }
  if (q.une) { const k = dr.dot(V3(p.x - oe.x, 0, p.z - oe.z)) + (q.cote || 0) >= -.02 ? 1 : 0, r = [null, null]; r[k] = { g: p.clone().addScaledVector(av, -.02), a: dr.clone().multiplyScalar(k ? -1 : 1).add(V3(0, .15, 0)), d: p.clone().sub(po).normalize(), pole: V3(0, -1, 0).addScaledVector(dr, k ? .7 : -.7) }; return r; }
  return [0, 1].map(k => { const e = k * 2 - 1, pole = V3(0, -1, 0).addScaledVector(dr, e * .8).addScaledVector(av, -.3); if (q.bout) { const f = (ph + k * .5) % 1, s = f < .62 ? f / .62 : 1 - smooth(0, 1, (f - .62) / .38), l = f > .62 ? Math.sin((f - .62) / .38 * Math.PI) : 0, L = po.distanceTo(p); return { g: p.clone().addScaledVector(u, .06 + Math.min(.34, L * .55) * s + k * .03).add(V3(0, .02 + .03 * l, 0)), a: u.clone().negate(), d: dr.clone().multiplyScalar(-e * .8).addScaledVector(av, .4).add(V3(0, -.35, 0)), pole, lache: l }; }
    return { g: p.clone().addScaledVector(dr, e * (.055 + .012 * Math.sin(T * 5.3 + e))).addScaledVector(av, -.03 + .012 * Math.sin(T * 7.1 + e * 2)).add(V3(0, .045 + .014 * Math.sin(T * 6 + e * 1.4), 0)), a: dr.clone().multiplyScalar(-e).addScaledVector(av, .35), d: p.clone().sub(po).normalize().add(V3(0, -.2, 0)), pole, lache: .35 + .3 * Math.sin(T * 4.4 + e) }; });
}
function mainsV(T) {
  const D = [...DO.values()].find(d => d.r === 'bout' || d.r === 'winch' || d.r === 'gaz'), oe = VU.oeil; if (D?.r === 'gaz') { const p = D.p || manettes().find(m => m.i === D.m[0])?.p; return p ? prisesV({ p, une: 1 }, oe, 0, T) : null; } if (D?.r === 'winch') return prisesV({ p: K.deck.win[D.w].p, winch: D.w }, oe, 0, T); if (D) return prisesV({ p: D.o.p, bout: 1 }, oe, VU.ph, T); if (BD.t && VU.fait) return prisesV({ p: VU.fait.p }, oe, 0, T); return VU.appui ? prisesV({ p: VU.appui.p, une: 1 }, oe, 0, T) : null;
}
// Où est l'équipier : sur son chemin, ou à sa place, un pas à côté de la mienne pour ne pas me marcher dessus.
function equipierDebout(dt, T) {
  const e = BD.eq, t = e.tj; let x, z, cap, vit = 0, but = null; if (e.tr > 0 && t) { const s = t.l * clamp(1 - e.tr / t.T, 0, 1); let i = 1; while (i < t.P.length - 1 && t.cum[i] < s) i++; const u = clamp((s - t.cum[i - 1]) / Math.max(.01, t.cum[i] - t.cum[i - 1]), 0, 1), a = t.P[i - 1], b = t.P[i]; x = lerp(a.x, b.x, u); z = lerp(a.z, b.z, u); cap = Math.atan2(-(b.x - a.x), -(b.z - a.z)); vit = t.l / t.T; }
  else { const l = BD.L[e.lieu], [q, g] = e.lieu === 'ponton' ? [quaiLocal(clamp(surQuai(BD.qp, S.x, S.z).u + 1.2, -BD.qp.m + .4, BD.qp.m - .4), -1.3, 0), V3(0, sheerB(B, .5), 0)] : [l.e, e.p || l.g]; x = q.x; z = q.z; if (BD.lieu === e.lieu && e.lieu !== 'ponton') { const s = [[0, .62], [0, -.62], [-Math.sign(x || 1) * .6, 0]].find(([i, j]) => { const y = solVrai(B, x + i, z + j); return y > -3 && Math.abs(y - solVrai(B, x, z)) < .5; }) || [0, .4]; x += s[0]; z += s[1]; } cap = Math.atan2(-(g.x - x), -(g.z - z)); but = e.regarde > 0 ? VU.oeil : e.t || e.bout ? g : null; }
  const sol = e.lieu === 'ponton' && !(e.tr > 0) ? quaiLocal(0, -1.3, BD.qp.y).y : Math.max(solVrai(B, x, z), petit() ? B.co[2] : -9), p = (e.t || e.bout) && !(e.tr > 0) && e.p; if (e.bout) e.ph = (e.ph || 0) + dt * .9; let oe = V3(x, sol + TAILLE, z); if (p) oe = pencheV(oe, p, false); return { x, z, sol, oeil: oe, cap, vit, but, mains: p ? prisesV({ p, bout: e.bout ? 1 : 0, winch: e.t?.w }, oe, e.ph || 0, T) : null };
}

// ----- arrêter le jeu : le bouton retour du téléphone, ou une touche dans le coin en haut à droite. C'est le seul endroit où il y a des boutons -----
function ouvrePause() {
  if (!BD.on || VU.pause) return; VU.pause = true; DO.clear(); held = false; VU.marche = null; fermeChoix(); const t = tenueBarre(); $('pause').innerHTML = `<div><h2>${B.n}, ${heureBord()}</h2><button data-p="fin" class="go">Reprendre</button>${t ? `<h3>Laisser filer le temps</h3>${seg('tps', [['1', 'Réel'], ['2', '×2'], ['4', '×4'], ['8', '×8']], String(TPS.k))}` : ''}${MA.on ? `<h3>Ta manette</h3><ul><li>Vise une chose avec le stick droit, ✕ pour t’en servir ou pour y aller. R1 et L1 passent d’une chose à l’autre.</li><li>R2 tire un bout ou tourne le winch, L2 le mollit.</li><li>△ montre ou cache les aides. Maintenu, il tourne ta tête vers la prochaine chose à faire.</li><li>▢ maintenu montre ce qui retient le bateau.</li></ul>` : `<h3>Tes gestes</h3><ul><li>Fais glisser un doigt pour tourner la tête, deux doigts pour regarder de plus près.</li><li>Pose le pouce en bas à gauche et pousse pour marcher. Touche un endroit pour y aller. Dans la chaise de mât, le même pouce te fait monter et descendre.</li><li>Prends la roue, la manette ou un bout avec le doigt et bouge-le. Tire un bout vers toi pour l’embraquer, repousse-le pour mollir. Tourne autour d’un winch pour le manœuvrer.</li><li>Touche une chose pour t’en servir.${BD.eq ? ' Touche l’équipier pour lui parler, puis montre-lui quelque chose.' : ''}</li><li>Le bouton retour du téléphone, ou le coin en haut à droite, ouvre cette page.</li></ul>`}<h3>Aides</h3>${sw('aide', 'Montrer ce qu’on peut toucher, la prochaine chose à faire et ce qui retient le bateau', O.aide)}${sw('aideB', 'Garder le « ? » à l’écran pour les montrer ou les cacher', O.aideB)}<button data-p="gestes" class="lien2">Revoir les premiers gestes</button> <button data-p="manette" class="lien2">Les commandes de la manette</button><h3>Réglages</h3>${sw('gyro', 'Regarder en bougeant le téléphone', VR.gyro)}${sw('sensI', 'Inverser le sens du regard', O.sensI)}${sw('sound', 'Son', O.sound)}<button data-p="sortir" class="go b">Quitter le bateau</button></div>`; $('pause').hidden = false;
}
function fermePause() { if (BD.perdu && BD.on) return; VU.pause = false; $('pause').hidden = true; try { if (BD.on && !history.state?.bord) history.pushState({ bord: 1 }, ''); } catch (x) {} }
$('pause').onclick = async e => { const b = e.target.closest('button'); if (!b) return e.target.id === 'pause' ? fermePause() : null; const { p, s, v, w } = b.dataset; if (p === 'fin') return fermePause(); if (p === 'gestes') { fermePause(); return refaireGestes(); } if (p === 'manette') return ouvreAideM(); if (p === 'sortir') { fermePause(); home(); return fermePause(); } if (s === 'tps') { const g = guetter(); if (+v > 1 && g) { fermePause(); return vois(g === 'x' ? 'Pas maintenant.' : g); } TPS.k = +v; TPS.ws = E.ws; return fermePause(); } if (w === 'gyro') { if (VR.gyro) { VR.gyro = false; } else { b.disabled = true; VR.gyro = VR.has || await askMotion(); VR.yaw0 = null; if (!VR.gyro) vois('Aucun capteur d’orientation trouvé.'); } VU.pause = false; return ouvrePause(); } O[w] = !O[w]; if (w === 'sound') audio(); if (w === 'aide' || w === 'aideB') garderAides(); VU.pause = false; ouvrePause(); };
$('coin').onclick = () => ouvrePause();
const retourV = () => { if (!BD.on) return false; if (!$('aidem').hidden) fermeAideM(); else if (BD.pan) fermePan(); else if (!$('map').hidden) toggle(''); else if (VU.surf) quitterSurf(); else if (VU.pause) fermePause(); else ouvrePause(); return true; };
window.__retour = () => retourV(); addEventListener('popstate', () => { if (retourV()) try { history.pushState({ bord: 1 }, ''); } catch (x) {} }); document.addEventListener('visibilitychange', () => { if (!BD.on) return; if (document.hidden) { garderVoyage(); garderBord(); VU.parti = Date.now(); return ouvrePause(); } if (MR && VU.parti && Date.now() - VU.parti > 3e5) reprendre(); });
$('pan').addEventListener('click', e => { if (BD.on && (e.target.id === 'pan' || e.target.id === 'pd')) fermePan(); });
