// ===== Au large : le monde se recentre sur le bateau, le temps se calcule sans réseau, et la route continue quand l'application est fermée =====
const zerosEn = (la, lo) => { const mar = MARE.b ? mareeEn(la, lo) : null, A = mar?.A, pv = A ? A[0] + A[1] + (A[4] + A[5]) * .6 : 1.4, zm = mar?.zm ?? 2.5; return { mar, tz: mar?.tz || '', zm, hm: zm + Math.max(.35, pv) }; };
// Le téléphone calcule la géométrie en nombres courts : à 100 km de l'origine, tout tremblerait. Tous les 9 km, l'origine revient donc sous le bateau.
function decaler(dx, dz) {                                                     // tout ce qui a une position dans le repère du jeu
  const p = q => { if (q) { q.x -= dx; q.z -= dz; } }; p(S); p(cam.position); p(C.look); p(VU.cam); p(BD.qp); if (BD.qc !== BD.qp) p(BD.qc); SOR.p?.forEach(p); p(SOR); p(SOR.q); SOR.j = null; p(G.dep); trail.forEach(p); fp.forEach(p); VU.fil?.forEach(p); for (const s of spr) p(s.p); p(goalF); p(mobF); p(BD.mer); p(BD.hm); p(BD.fer); p(BD.hel); p(BD.hel?.l); PCH.alg.forEach(p); for (const c of PCH.L) { p(c); c.bx -= dx; c.bz -= dz; } PCH.cl = '';
  for (const a of AIS) { p(a); if (a.wp) a.wp = a.wp.map(([x, z]) => [x - dx, z - dz]); } waves.forEach(w => { w.ph -= w.k * (w.x * dx + w.z * dz); }); E.gx += Math.sin(E.twd) * dx - Math.cos(E.twd) * dz; RM.ab = { x: RM.ab.x - dx, z: RM.ab.z - dz }; if (SFL.f) { SFL.f.cx -= dx; SFL.f.cz -= dz; SFL.n = 0; } PIE.c = null; uPied.uPc.value.w = 0; PIE.murs = [];
}
async function recentrer() {
  const m = MR, o0 = m?.o; if (!m || RM.rec || RM.enc.some(Boolean) || RM.enA) return false; RM.rec = RM.enA = true; RM.enc.fill(true); const x0 = S.x, z0 = S.z, [la, lo] = versLL(x0, z0), q = zerosEn(la, lo), o = { X: mercX(lo), Y: mercY(la), k: TERRE * Math.cos(la * RAD), la, lo, zm: q.zm, hm: q.hm };
  try {
    await atelier('origine', o); const L = await Promise.all([0, 1, 2, 3, 4, 5, 6, 7].map(i => atelier('niveau', { i, cx: 0, cz: 0 }))), A = await atelier('abords', { cx: 0, cz: 0, la, lo }); if (MR !== m) return false;
    const pts = [...RT.p, ...PT, ...REL], ll = pts.map(p => versLL(p.x, p.z)); m.o = o; Object.assign(m, { zm: q.zm, hm: q.hm, mar: q.mar }); roche(L[1].geo); RM.u.uHm.value = o.hm; L.forEach((n, i) => { RM.tH.image.data.set(n.h, i * RN * RN); RM.tC.image.data.set(n.c, i * RC * RC * 4); RM.tH.addLayerUpdate(i); RM.tC.addLayerUpdate(i); RM.u.uNv.value[i].set(0, 0, RCOTE * 2 ** i, 1); n.h = n.c = null; RM.niv[i] = n; }); RM.tH.needsUpdate = RM.tC.needsUpdate = true;
    pts.forEach((p, i) => { [p.x, p.z] = versXZ(...ll[i]); }); decaler(x0, z0); poserAbords(A); E.mar = hauteurEau(BD.h / 3600); majTerres(true); m.rec = (m.rec || 0) + 1; return true;
  } catch (e) { RM.err = String(e); RM.recT = Date.now() + 6e4; if (MR === m) await atelier('revenir', o0).catch(() => {}); return false; } finally { RM.rec = RM.enA = false; RM.enc.fill(false); }
}

// ----- le temps sans réseau : celui du climat de cette latitude, le même pour une même date et un même endroit -----
const ondes = (t, g) => (Math.sin(t * .0831 + g) + Math.sin(t * .0517 + g * 1.7 + 1.3) + Math.sin(t * .1423 + g * .6 + 4.1) * .6 + Math.sin(t * .0197 + g * 2.3) * .8) / 3.4;   // t en heures, entre -1 et 1
function climat(la, lo, ms) {                                                  // [vent en nœuds, direction d'où il vient, pression, nuages, brume, pluie, rafales]
  const h = ms / 36e5 % 87660, a = Math.abs(la), N = la >= 0 ? 1 : -1, po = smooth(8, 2, a), al = smooth(31, 22, a) * (1 - po), ou = 1 - al - po, g = lo * .11, n1 = ondes(h - lo * .9, g), n2 = ondes(h * 1.13 + 400, g + 2), n3 = ondes(h * .9 + 900, g + 5), jour = ((ms / 36e5 + lo / 15) % 24 + 24) % 24, saison = Math.cos((ms / 864e5 - 20) / 365.25 * 2 * Math.PI) * N;
  const ph = (h / 98 - lo / 60) * 2 * Math.PI, depr = Math.sin(ph) * (.7 + .3 * n2), w = al * (15.5 + 4.5 * n1) + po * (6 + 5 * n1) + ou * Math.max(1.5, (12.5 + 4 * saison) * smooth(22, 48, a) + 5 + 7.5 * n1 + 6 * Math.max(0, depr) + 2.2 * Math.sin((jour - 9) / 24 * 2 * Math.PI)), av = 215 + 95 * smooth(-1, 1, Math.sin(ph + 1.25)) + 25 * n2, S_ = [[al, 68 + 16 * n2], [po, 90 + 70 * n2], [ou, av]], dir = Math.atan2(S_.reduce((s, [k, d]) => s + k * Math.sin(d * RAD), 0), S_.reduce((s, [k, d]) => s + k * Math.cos(d * RAD), 0)) / RAD;
  const pl = clamp(ou * smooth(.35, .95, depr + n3 * .4) * .8 + po * smooth(.2, .8, n3) + al * smooth(.55, .9, n3) * .4, 0, 1); return [Math.max(1, w), ((N > 0 ? dir : 180 - dir) + 360) % 360, 1014 - ou * 13 * depr + al * 2 - po * 3 + n2 * 2, clamp(.38 + .42 * depr * ou + .3 * n3, .02, 1), clamp(ou * smooth(.55, 1, n2) * smooth(9, 5, w) * .7, 0, .7), pl, clamp(.14 + .12 * Math.max(0, depr) * ou + .14 * pl, .1, .5)];
}
function poserClimat() { if (!MR) return false; const [la, lo] = MR.ici(), h0 = Math.floor(BD.h / 3600) - 1; MET.K = Array.from({ length: 100 }, (_, i) => { const [w, d, p, n, b, pl, r] = climat(la, lo, MR.ms((h0 + i) * 3600)); return [h0 + i, w, d, p, n, b, pl, r]; }); let d0 = null; for (const k of MET.K) { if (d0 != null) k[2] = d0 + wrap((k[2] - d0) * RAD) / RAD; d0 = k[2]; } MET.h0 = 0; MET.w = 1; MET.d = 0; MET.sit = 'climat'; MET.kh = etatMeteo(BD.h / 3600)[1]; TPR.t = Date.now(); TPR.la = la; TPR.lo = lo; return true; }
SITU.climat = { n: 'Le temps habituel de cette région, faute de prévision reçue', K: [] };
const ventA = (la, lo, ms) => { const d = TPR.d, s = ms / 1000; if (d) { const i = d.time.findIndex(q => q > s); if (i > 0) { const u = (s - d.time[i - 1]) / (d.time[i] - d.time[i - 1]), a = d.wind_direction_10m[i - 1]; return [lerp(d.wind_speed_10m[i - 1], d.wind_speed_10m[i], u), a + wrap((d.wind_direction_10m[i] - a) * RAD) / RAD * u]; } } return climat(la, lo, ms); };

// ----- l'estime : pendant l'absence, le bateau a continué. Dix minutes par dix minutes, avec le vent qu'il a fait -----
const PLAFOND = { imoca: 24, trimaran: 30, catamaran: 13 };
async function estime(V, ms1, dit = () => {}) {
  const b = BOATS[V.b], F = GRE[V.b], H_ = 1 / 6, vh = PLAFOND[V.b] || 2.43 * Math.sqrt(b.W) * 1.06, bat = F.bat?.[0] || 0, R = { la: V.la, lo: V.lo, cap: V.auto ?? V.psi, nm: 0, h: 0, L: [], fin: '', qui: V.barre === 'pil' ? 'pil' : V.solo ? null : 'eq', mot: !!V.mot?.some(Boolean), gaz: V.bd2?.gaz ?? 0, ah: (V.bd2?.cS ?? .8) * bat, kn: 0 };
  const cap0 = R.cap, kn0 = V.kn || 0, w0 = Math.max(2, V.tws || 10), t0 = Math.max(35, Math.abs(wrap((V.twd ?? 0) - V.psi)) / RAD), toile = kn0 > .4 && !V.mot?.some(Boolean) || V.toile, ref = Math.max(.5, pol(t0, w0, vh)); let ms = V.ms, i = 0, avant = null; const jusque = Math.min(ms1, V.ms + 21 * 864e5);
  while (ms < jusque) {
    const P = [], E0 = []; for (let k = 0; k < 6 && ms < jusque; k++) {
      const dt = Math.min(H_, (jusque - ms) / 36e5), [w, d] = ventA(R.la, R.lo, ms), da = d * RAD; let v, c = R.cap, ev = '';
      if (R.mot) { R.gaz -= F.mot.conso * .5 * dt; R.ah = Math.min(bat, R.ah + 40 * dt); if (R.gaz <= 0) { R.mot = false; R.gaz = 0; ev = 'Moteur arrêté : le réservoir est vide'; } }
      const nuit = soleilEn(R.la, R.lo, ms) < -3, A_ = (R.qui === 'pil' ? 3.9 : 0) + (V.bd2?.dj?.inst ? 1.2 : 0) + (V.bd2?.dj?.vhf ? .7 : 0) + (nuit && V.bd2?.dj?.feux ? 4.8 : 0); if (bat) R.ah = Math.max(0, R.ah - A_ * dt);
      if (bat && R.ah < bat * .15 && !R.mot) { if (!V.solo && R.gaz > 6) { R.gaz -= F.mot.conso * .3; R.ah += 45; ev = 'Moteur une heure, pour les batteries'; } else if (R.qui === 'pil') { R.qui = V.solo ? null : 'eq'; ev = 'Batteries à plat : le pilote a lâché'; } }
      if (R.mot) v = Math.max(1, kn0 || vh * .7); else if (!toile || !R.qui) { v = toile ? 1.3 : .5 + w * .025; c = da + Math.PI + .5; } else {
        const tr = Math.sign(wrap(da - c)) || 1; if (R.qui === 'eq') { const a0 = Math.abs(wrap(da - cap0)); c = a0 < 46 * RAD ? da - (Math.sign(wrap(da - R.cap)) || tr) * 48 * RAD : cap0; } const a = Math.abs(wrap(da - c)) / RAD, fort = w > 30 ? .92 : 1;
        v = a < 33 ? .5 : clamp(Math.max(kn0, 1) * pol(a, Math.min(w, 34), vh) / ref * fort, .3, vh); if (a < 33 && avant !== 'fas') { ev = 'Le vent a tourné dans le nez : les voiles battent, le bateau n’avance plus'; avant = 'fas'; } else if (a >= 38) avant = null; if (R.qui === 'eq' && Math.abs(wrap(c - R.cap)) > .2) ev ||= `Le vent a tourné, nouveau cap ${cap3(c)}`; }
      R.cap = c; R.kn = v; const n = v * dt; R.la += n * Math.cos(c) / 60; R.lo += n * Math.sin(c) / 60 / Math.cos(R.la * RAD); R.lo = (R.lo + 540) % 360 - 180; R.nm += n; ms += dt * 36e5; const K_ = Math.cos(R.la * RAD); P.push([R.la, R.lo], ...[.5, 1.1].map(q => [R.la + q * Math.cos(c) / 60, R.lo + q * Math.sin(c) / 60 / K_])); E0.push({ ...R, ms, w, d, ev });
    }
    const fd = await atelier('fonds', { P }); let stop = -1; for (let k = 0; k < E0.length && stop < 0; k++) if (fd.slice(k * 3, k * 3 + 3).some(h => h > -4)) stop = k; for (const [k, e] of E0.entries()) { if (stop >= 0 && k > stop) break; if (e.ev || (i + k) % 24 === 0) R.L.push([e.ms, e.la, e.lo, e.cap, e.kn, e.w, e.d, e.ev]); } i += E0.length;
    if (stop >= 0) { const e = E0[Math.max(0, stop - 1)]; Object.assign(R, { la: e.la, lo: e.lo, cap: e.cap, kn: e.kn, nm: e.nm, gaz: e.gaz, ah: e.ah }); R.fin = 'cote'; if (!stop && !i) { R.la = V.la; R.lo = V.lo; R.nm = 0; } ms = e.ms; break; } dit((ms - V.ms) / (jusque - V.ms));
  }
  R.h = (ms - V.ms) / 36e5; R.ms = ms; return R;
}
const soleilEn = (la, lo, ms) => { const a = astres(ms), [ar, d] = _eq(eclipt(a) * RAD, 0); return _az(la * RAD, (a.T + a.h + lo) * RAD - ar, d).el; };

// ----- qui croise-t-on ? Beaucoup de monde devant un port, presque personne au milieu de l'océan, et des cargos -----
const LG = { t: 0, n: 5, cote: 0, tc: 40 };
function coteR() { for (const d of [1200, 2500, 5e3, 1e4, 2e4, 4e4, 8e4]) for (let i = 0; i < 16; i++) { const a = i * Math.PI / 8; if (H(S.x + Math.sin(a) * d, S.z - Math.cos(a) * d) > MR.hm) return d; } return 16e4; }   // mètres jusqu'à la terre la plus proche
function placerCargo(a) {
  const pr = (x, z) => terre(x, z) < -11; for (let k = 0; k < 40; k++) { const b = Math.random() * 6.283, d = 7500 + Math.random() * 2500, x = S.x + Math.sin(b) * d, z = S.z - Math.cos(b) * d, e = (Math.random() < .5 ? -1 : 1) * (350 + Math.random() * 2600), r = b + Math.PI + Math.asin(clamp(e / d, -1, 1)); let ok = true; for (let t = 0; ok && t < 17e3; t += 500) ok = pr(x + Math.sin(r) * t, z - Math.cos(r) * t); if (!ok) continue; Object.assign(a, { x, z, y: 0, psi: r, u: a.vm, abs: 0, wp: [[x + Math.sin(r) * 9e4, z - Math.cos(r) * 9e4]], i: 0 }); return true; }
  a.abs = 1; a.wp = null; a.u = 0; a.x = S.x + 15e3; a.z = S.z; return false;
}
function vieLarge(dt) {                                                        // une fois par seconde
  majSouffle(dt); if (!MR || !BD.on || (LG.t -= dt) > 0) return; LG.t = 1; if (!((MR.sv || 0) % 20)) { LG.cote = coteR(); LG.n = LG.cote < 3e3 ? 5 : LG.cote < 8e3 ? 3 : LG.cote < 2e4 ? 2 : LG.cote < 6e4 ? 1 : 0; if (E.ws * KN > 26) LG.n = Math.min(LG.n, 1); }
  if (Math.hypot(S.x, S.z) > 9000 && !S.lines.length && Date.now() > (RM.recT || 0)) recentrer(); const c = AIS.find(a => a.kind === 'cargo'); if (c) { const d = Math.hypot(c.x - S.x, c.z - S.z); if (c.abs || d > 13e3) { if (!c.abs) { c.abs = 1; c.u = 0; c.wp = null; LG.tc = 200 + Math.random() * 1500; } c.x = S.x + 15e3; c.z = S.z; if ((LG.tc -= 1) < 0) { placerCargo(c); LG.tc = 120; } } }
}
