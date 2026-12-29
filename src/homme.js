// ===== Rester à bord : ligne de vie, longe, homme à la mer =====
// BD.longe : ma longe est crochée. BD.eq.longe : celle de l'équipier. BD.mer : je suis à l'eau. BD.hm : l'équipier est à l'eau. BD.fer : la bouée lancée.
// Une vague ne prend que celui qui est exposé, debout, occupé, et dehors. La longe retient toujours.
const EXPO_ = { barre: .06, arriere: .12, descente: .04, gB: .12, gT: .12, pB: .14, pT: .14, pass: .55, mat: .6, mat2: .5, etrave: 1 };
const LDV = { id: null, P: null, m: null, z0: 0 }, LGV = { v: null, m: null, a: V3(), e: V3() };

// ----- la sangle sur le pont, de la descente à la plage avant -----
function ligneVie() {
  if (LDV.id === B.id && (!LDV.m || LDV.m.parent === boat)) return LDV.P; LDV.id = B.id; LDV.P = LDV.m = null; if (B.dinghy) return null; const z0 = LDV.z0 = (BD.L.descente || BD.L.barre).e.z - .25, z1 = B.zb + B.L * (B.multi && !B.multi.tri ? .30 : .11), n = 44;
  const p = [], id = []; LDV.P = [-1, 1].map(s => { const L = []; for (let i = 0; i <= n; i++) { const z = lerp(z0, z1, i / n), t = clamp((B.zs - z) / B.L, 0, 1), x = s * (B.multi && !B.multi.tri ? B.multi.x - .30 : B.multi ? coqueB(B, t) * .55 : B.race ? halfB(B, t) * .60 : Math.max(.10, halfB(B, t) - (B.L > 8 ? .44 : .24))), y = solVrai(B, x, z); if (y > -3) L.push(V3(x, y + .009, z)); } return L; });
  for (const L of LDV.P) for (let i = 0; i < L.length; i++) { const a = L[Math.max(0, i - 1)], c = L[Math.min(L.length - 1, i + 1)], w = V3(a.z - c.z, 0, c.x - a.x).normalize().multiplyScalar(.013), o = p.length / 3; for (const e of [-1, 1]) p.push(L[i].x + w.x * e, L[i].y, L[i].z + w.z * e); if (i) id.push(o - 2, o - 1, o, o - 1, o + 1, o); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(id); g.computeVertexNormals(); const m = LDV.m = new THREE.Mesh(g, std(B.race ? '#c9d0d3' : '#d9a01e', .85, 0, { side: THREE.DoubleSide })); m.receiveShadow = true; m.layers.set(0); boat.add(m); return LDV.P;
}
// Où le mousqueton est pris : sur la sangle du bord où l'on est ; dans le cockpit, sur le piton du fond.
function pointLigne(x, z, o = V3()) {
  const P = ligneVie(); if (!P) return null; if (z > LDV.z0 - .1) { const zz = Math.min(z, LDV.z0 + .5); return o.set(clamp(x, -.22, .22), solVrai(B, clamp(x, -.22, .22), zz) + .02, zz); }
  const L = P[(Math.abs(x) > .15 ? x : -S.side) < 0 ? 0 : 1]; let b = L[0], d = 1e9; for (const q of L) { const e = Math.abs(q.z - z + .25); if (e < d) { d = e; b = q; } } return o.copy(b);
}
const ceinture = o => o.set(VU.oeil.x + Math.sin(VU.y) * .17, VU.oeil.y - .50, VU.oeil.z - Math.cos(VU.y) * .17), exposable = () => BD.on && !B.dinghy && BD.lieu !== 'ponton' && !CAB.ded && !BD.mat;
const giletOb = p => _ob('gilet', 'Gilet et harnais', () => BD.gilet ? 'portés, bien serrés' : 'dans le sac', p, () => [BD.gilet ? ['Les enlever', 3, () => { BD.gilet = false; BD.longe = 0; }] : ['Les enfiler et serrer les sangles', 9, () => { BD.gilet = true; }]]);
function objetsLonge(L, id) {
  if (!exposable() || id !== BD.lieu) return; if (id === (BD.L.descente ? 'descente' : 'arriere') && !BD.gilet) { const z = BD.L.descente ? LDV.z0 + .75 : B.zs - 1; L.push(giletOb(V3(-.35, solVrai(B, -.35, z) + .12, z))); } const act = () => [[BD.longe ? 'Décrocher la longe' : 'Crocher la longe sur la ligne de vie', 1.3, () => { BD.longe = BD.longe ? 0 : 1; clac(BD.longe); }]], et = () => BD.longe ? 'crochée, la sangle suit' : 'pend au gilet, mousqueton en l’air';
  if (BD.gilet) L.push(_ob('longe', 'Longe', et, ceinture(V3()), act)); if (!BD.longe) { const p = pointLigne(VU.pied.x, VU.pied.z); if (p) L.push(_ob('ldv', 'Ligne de vie', () => BD.gilet ? 'une sangle tendue sur le pont' : 'une sangle tendue sur le pont, mais tu n’as pas de harnais', p, () => BD.gilet ? act() : [])); }
  if ((id === 'arriere' || id === 'barre' && !BD.L.arriere) && !BD.fer) L.push(_ob('fer', 'Bouée fer à cheval', () => 'sur son support, le feu à retournement attaché', poseFer(), () => [['La lancer', 1.1, () => lancerFer(BD.hm)]]));
  if (BD.hm) { const p = boat.worldToLocal(V3(BD.hm.x, seaY(BD.hm.x, BD.hm.z, 1) + .15, BD.hm.z)), d = bordA(BD.hm); if (d < 14) L.push(_ob('hm', 'Ton équipier', () => d > 6 ? 'il nage, trop loin pour un bout' : 'il tend le bras', p, () => [['Lui lancer un bout et l’amener à l’échelle', 20, repecher, () => bordA(BD.hm) > 6 ? 'Le bout tombe à l’eau, trop court.' : S.sog > 1.3 ? 'Il attrape le bout et le lâche : le bateau va trop vite.' : '']])); }
}
// distance entre un point de la mer et la coque
function bordA(q) { const X = q.x - S.x, Z = q.z - S.z, sn = Math.sin(S.psi), cs = Math.cos(S.psi), p = _gp.set(X * cs + Z * sn, 0, Z * cs - X * sn), t = clamp((B.zs - p.z) / B.L, 0, 1); return Math.hypot(Math.max(0, Math.abs(p.x) - halfB(B, t)), p.z - (B.zs - t * B.L)); }
// La coque repousse ce qui flotte : on glisse le long du bord, on ne passe pas au travers.
function horsCoque(q, r = .42) { bordA(q); const t = (B.zs - _gp.z) / B.L; if (t < -.01 || t > 1) return; const h = halfB(B, clamp(t, 0, 1)) + r; if (Math.abs(_gp.x) >= h) return; const [x, z] = t * B.L < h - Math.abs(_gp.x) ? mondeB(_gp.x, B.zs + r) : mondeB((Math.sign(_gp.x) || 1) * h, _gp.z); q.x = x; q.z = z; }
const enMer = (x, z) => { const [a, b] = mondeB(x, z); return { x: a, z: b, t: 0 }; };

// ----- l'échelle de bain : télescopique, repliée debout au passage du balcon ; elle bascule par-dessus le tableau puis s'étire sous l'eau -----
const ECB = { id: null, g: null, y: [], x: 0, z: 0, h: 0, a: 0, main: .16 }, ECX = { croiseur: -.53, ketch: .62, quillard: .44 };
function echelleBain(vue, dt) {
  if (B.dinghy) return; if (ECB.id !== B.id || ECB.g && ECB.g.parent !== boat) {
    const cata = B.multi && !B.multi.tri, h = ECB.h = cata ? .34 : sheerB(B, 0), n = Math.max(3, Math.ceil((h + .62) / .27)), T = new Mesher(), M = new Mesher(), T4 = (x, y, z) => new THREE.Matrix4().makeTranslation(x, y, z); ECB.id = B.id; ECB.a = 0; ECB.x = cata ? B.multi.x : ECX[B.id] || 0; ECB.z = B.zs + .10; ECB.main = B.id === 'croiseur' ? .27 : .16; ECB.y = Array.from({ length: n }, (_, i) => h - .12 - i * .27);
    // une seule géométrie, dont on déplace les points quand elle bouge : tubes à l'échelle, marches une à une
    for (const s of [-1, 1]) T.add(new THREE.CylinderGeometry(.0135, .0105, 1, 12, 1, true), '#cfd6d9', T4(s * .155, -.5, 0)); const nt = T.p.length / 3;
    M.add(new THREE.BoxGeometry(.29, .020, .062, 1, 1, 1), '#8a6038'); M.add(new THREE.BoxGeometry(.29, .010, .050), '#b9bfc2', T4(0, -.015, 0)); for (const s of [-1, 1]) M.add(new THREE.CylinderGeometry(.0215, .0215, .036, 12, 1), '#17191b', T4(s * .155, -.004, 0));
    const np = M.p.length / 3; for (let i = 0; i < n; i++) { T.p.push(...M.p); T.n.push(...M.n); T.c.push(...M.c); for (const k of M.i) T.i.push(k + nt + i * np); }
    const g = ECB.g = solid(T, mFerr); g.layers.set(0); g.castShadow = true; g.frustumCulled = false; g.geometry.attributes.position.setUsage(THREE.DynamicDrawUsage); g.position.set(ECB.x, h + .03, ECB.z - .02); boat.add(g); ECB.p = -1; ECB.r = [nt, np, Float32Array.from({ length: nt + n * np }, (_, i) => T.p[i * 3 + 1])]; }
  ECB.a = clamp(ECB.a + (vue ? dt : -dt) / 1.1, 0, 2); if (ECB.p !== ECB.a) { ECB.p = ECB.a; const n = ECB.y.length, b = smooth(0, 1, ECB.a), e = smooth(1, 2, ECB.a), y = i => lerp(-.09 - i * .056, ECB.y[i] - ECB.h - .03, e), l = -y(n - 1) + .05, q = ECB.g.geometry.attributes.position, [nt, np, y0] = ECB.r; ECB.g.rotation.x = -Math.PI * (1 - b); for (let i = 0; i < y0.length; i++) q.setY(i, i < nt ? y0[i] * l : y0[i] + y(Math.floor((i - nt) / np))); q.needsUpdate = true; }
  ECB.g.visible = !B.race || ECB.a > 0;
}
// La marche à portée de mains, et où en est la montée.
const barreauH = y => ECB.y.reduce((a, q) => Math.abs(q - y) < Math.abs(a - y) ? q : a, ECB.y[0]), monteeH = () => BD.mer?.lie && BD.t?.n === 'Monter' ? clamp(BD.t.t / BD.t.d, 0, 1) : 0;
// L'œil de celui qui monte (mo de 0 à 1) : une marche après l'autre, puis par-dessus le tableau. py : sa hauteur dans l'eau.
const surEchelle = (py, mo, o) => { const u = mo * 9, f = Math.floor(u), k = (f + smooth(.25, .95, u - f)) / 9; return o.lerp(V3(ECB.x + .03 * Math.sin(u * Math.PI), 0, 0), smooth(0, .06, mo)).setY(lerp(py, ECB.h + 1.35, k)).setZ(ECB.z + lerp(.58, -.35, smooth(.70, 1, mo))); };
// Une main sur l'échelle : elles se relaient de marche en marche, puis se tiennent au balcon, ou au bord du pont.
const mainEchelle = (p, u, e, pole) => { const y = barreauH(p.y + (u ? .02 : .14)) + (u && Math.floor(u * 9) % 2 === (e > 0 ? 1 : 0) ? .27 : 0), haut = y > ECB.y[0] + .1; return { g: haut ? V3(ECB.x + e * ECB.main, Math.min(y, ECB.h + (ECB.main > .2 ? .40 : .05)), ECB.z - (ECB.main > .2 ? .09 : .16)) : V3(ECB.x + e * .10, y, ECB.z), a: haut && ECB.main > .2 ? V3(0, 1, 0) : V3(-e, 0, 0), d: haut && ECB.main > .2 ? V3(-e * .4, 0, -1) : V3(0, .25, -1), pole }; };
// Se faire haler au bout : le long du bord, puis on contourne le tableau jusqu'à l'échelle. Rend la distance qui reste.
function haler(m, dt, vit) { if (!m.l) { bordA(m); m.l = [_gp.x, _gp.z]; } const l = m.l, cote = Math.sign(l[0]) || 1, long = l[1] < B.zs + .25, h = halfB(B, clamp((B.zs - l[1]) / B.L, 0, 1)) + .45, tx = long ? cote * h : ECB.x, tz = long ? B.zs + .4 : B.zs + .8, d = Math.hypot(tx - l[0], tz - l[1]) || 1e-3, v = Math.min(d, vit * dt); l[0] += (tx - l[0]) / d * v; l[1] += (tz - l[1]) / d * v; if (long && Math.abs(l[0]) < h) l[0] = cote * Math.min(h, Math.abs(l[0]) + 1.6 * dt); [m.x, m.z] = mondeB(l[0], l[1]); return long ? 9 : d; }

// ----- la bouée et le gilet gonflé : le même boudin en fer à cheval -----
const FERM = { g: null, b: null, j: null };
function ferACheval() {
  if (FERM.g) return FERM.g; const P = []; for (let i = 0; i <= 5; i++) P.push(V3(-.15 - .004 * i, 0, .24 - i * .048)); for (let i = 1; i < 12; i++) { const a = Math.PI * i / 12; P.push(V3(-.17 * Math.cos(a), 0, -.17 * Math.sin(a))); } for (let i = 5; i >= 0; i--) P.push(V3(.15 + .004 * i, 0, .24 - i * .048));
  const g = FERM.g = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(P), 72, .062, 14), q = g.attributes.position, c = [], bt = i => { const e = Math.min(i, 72 - i); return e > 3 ? 1 : [.02, .66, .87, .97][e]; }; for (let i = 0; i < q.count; i++) { const n = Math.floor(i / 15), k = n / 72, b = [.12, .36, .64, .88].some(e => Math.abs(k - e) < .035); const [r, v, u] = b ? [.75, .77, .76] : [.80, .50, .012]; c.push(r, v, u); const f = bt(n); if (f < 1) { const o = g.parameters.path.getPointAt(k); q.setXYZ(i, o.x + (q.getX(i) - o.x) * f, o.y + (q.getY(i) - o.y) * f, o.z + (q.getZ(i) - o.z) * f + (f < .1 ? -.004 : f < .7 ? .006 : f < .9 ? .002 : 0)); } } g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); g.computeVertexNormals(); g.userData.garde = true; return g;
}
// La bouée à son support : modelée sur le croiseur, le ketch et la goélette ; ailleurs, le même boudin sanglé au balcon ou posé sur la plage arrière.
const FERS = { quillard: [.46, .09, -.34, 0], catamaran: [2.36, .40, -.12, Math.PI / 2], imoca: [2.28, .36, -.10, Math.PI / 2], trimaran: [.42, .36, -.10, Math.PI / 2] };
function ferModele() { const j = FERM.l ||= []; if (FERM.id !== B.id || j.length && !j[0].parent) { FERM.id = B.id; j.length = 0; FERM.p = null; if (!FERS[B.id] && !B.dinghy) { boat.updateMatrixWorld(true); const b = new THREE.Box3(), i = boat.matrixWorld.clone().invert(); boat.traverse(o => { if (!o.isMesh || !/^bouee/.test(o.material.name || '')) return; j.push(o); o.geometry.boundingBox || o.geometry.computeBoundingBox(); b.union(o.geometry.boundingBox.clone().applyMatrix4(o.matrixWorld).applyMatrix4(i)); }); if (j.length) FERM.p = b.getCenter(V3()); } } return j; }
const poseFer = () => { ferModele(); const f = FERS[B.id]; return f ? V3(f[0], sheerB(B, .02) + f[1], B.zs + f[2]) : FERM.p || V3(.8, sheerB(B, .02) + .5, B.zs); };
const boudin = () => { const m = new THREE.Mesh(ferACheval(), std('#ffffff', .62, 0, { vertexColors: true })); m.castShadow = true; m.frustumCulled = true; scene.add(m); m.visible = false; return m; };
function lancerFer(cible) {
  const q = enMer(0, B.zs + .4), p = cible || q, d = Math.hypot(p.x - q.x, p.z - q.z), k = Math.min(1, 9 / Math.max(1, d)); BD.fer = { x: lerp(q.x, p.x, k) + hasard(-1, 1), z: lerp(q.z, p.z, k) + hasard(-1, 1), t: 0 }; gerbeE(.18); journal('Bouée fer à cheval à l’eau'); if (cible && d < 16) { cible.fer = 1; cible === BD.mer ? cible.t > 3 && vois('La bouée claque sur l’eau, à portée de bras.', '', 3) : vois('La bouée tombe près de lui, il l’attrape.', 'ok'); }
}
const gerbeE = v => souffleE(900, 300, .8, .5, v, 0);

// ----- le pont se dérobe -----
// Au fond d'un cockpit, il faut un coup énorme (f > 4,2) pour passer par-dessus bord.
function secousse(f) {
  if (!BD.on || S.cap || BD.am.some(Boolean) || TPS.k > 1 || BD.dort || BD.anc.l || BD.cof || f < 2.6 || E.t - (VU.chT ?? -99) < 20) return; const R = Math.random, g = .035 * Math.min(1.15, (f - 2.6) / 3), couche = Math.abs(S.phi) > .45 ? .2 : 0;
  if (!BD.mer && !VU.chute && exposable()) {
    const x = EXPO_[BD.lieu] ?? .3, ag = BD.tr || VU.vit > .3 ? 1.4 : BD.t || ST.rope ? 1 : .4, p = g * x * ag * (1 + .5 * BD.cp.f + .4 * BD.cp.b);
    if (R() < p) { VU.chT = E.t; const dehors = (x > .2 || f > 4.2) && R() < clamp((f - 3.2) * .08 + couche, 0, .5) * x; if (!dehors) chuter(1); else if (BD.longe) chuter(2); else tomber(); }
  }
  const e = BD.eq; if (e && !e.longe && !B.quille && !(e.tr <= 0 && BD.L[e.lieu]?.ded)) { const x = EXPO_[BD.barre === 'eq' ? 'barre' : e.lieu] ?? .3, ag = e.t || e.bout || e.tr > 0 ? 1 : .4; if (R() < g * x * ag * (.1 + couche)) equipierTombe(); }
}
function chuter(k) {
  BD.t = null; ST.rope = null; VU.marche = null; VU.vers = VU.regarde = null; VU.chute = { k, t: 0, d: k > 1 ? 8.5 : 3.4, s: leeW() }; MOUIL.m = Math.max(MOUIL.m, k > 1 ? 1 : .5); navigator.vibrate?.(k > 1 ? [90, 60, 220] : 70); bruit(70, .35); effort(k > 1 ? 1 : .3);
  if (k > 1) { BD.cp.f = Math.min(1, BD.cp.f + .06); gerbeE(.4); vois('La mer t’arrache au pont. La longe se tend d’un coup et te retient contre les chandeliers.', 'bad', 6); journal('Tombé contre les filières, retenu par la longe'); } else vois('Le pont se dérobe, tu tombes à genoux.', '', 3.5);
}
// l'œil pendant la chute : vite en bas, lentement debout
function chuteV(e, dt) {
  const c = VU.chute; if (!c) return e; if ((c.t += dt) > c.d) { if (c.k > 1) vois('Tu te hisses à bord, trempé.', '', 3); VU.chute = null; return e; }
  const u = c.u = smooth(0, .32, c.t) * (1 - smooth(c.d - (c.k > 1 ? 2.6 : 1.5), c.d, c.t)); if (c.k < 2) { e.y -= .98 * u; e.z -= .22 * u * Math.cos(VU.y); return e; }
  const t = clamp((B.zs - VU.pied.z) / B.L, .03, .95), q = V3(c.s * (halfB(B, t) - .10), sheerB(B, t) + .34 + .05 * Math.sin(c.t * 4), VU.pied.z); return e.lerp(q, u);
}

// ----- à l'eau -----
function tomber() {
  const s = leeW(), t = clamp((B.zs - VU.pied.z) / B.L, .02, .97); BD.mer = { ...enMer(s * (halfB(B, t) + .7), VU.pied.z), psi: S.psi, y: null, vy: 0, sous: 1.5, dit: 0 }; BD.t = null; BD.tr = null; VU.chute = null; VU.marche = null; VU.vers = VU.regarde = VU.loupe = VU.surf = null; VU.libre = true; VU.zoom = 1; held = false; ST.rope = null; ST.w = null; fermeChoix(); if (BD.pan) fermePan(); if (BD.barre === 'moi') { BD.barre = null; } S.auto = BD.barre === 'pil' ? S.auto : null;
  VU.t = -.1; navigator.vibrate?.([40, 40, 300]); gerbeE(.7); MOUIL.m = 1; effort(.7); journal('Passé par-dessus bord'); vois(BD.gilet ? 'L’eau se referme. Puis la cartouche claque et le gilet te remonte.' : 'L’eau se referme. Tes vêtements pèsent, tu remontes en battant des pieds.', 'bad', 5);
}
function equipierTombe() {
  const e = BD.eq, p = K.crew[1]?.P.bassin || V3(leeW(), 0, 0), t = clamp((B.zs - p.z) / B.L, .02, .97); BD.hm = { e, ...enMer(leeW() * (halfB(B, t) + .6), p.z), y: null, vy: 0 }; e.t = e.bout = null; e.tr = 0; BD.eq = null; if (BD.barre === 'eq') { BD.barre = null; S.auto = null; } BD.dort && reveil('Un cri. Puis plus rien.'); gerbeE(.4); navigator.vibrate?.([80, 60, 80]); vois('Un cri, un plouf : l’équipier est passé par-dessus bord !', 'bad', 6); journal('Équipier à la mer');
}
function deriver(q, dt, vent) { const [cx, cz] = flowAt(q.x, q.z); q.x += (cx - Math.sin(E.twd) * E.ws * vent) * dt; q.z += (cz + Math.cos(E.twd) * E.ws * vent) * dt; q.t += dt; }
function repecher() {
  if (!BD.hm) return; if (S.sog > 1.7 || bordA(BD.hm) > 9) return vois('Le bateau file, le bout se raidit et lui échappe.', 'bad', 5); const { e } = BD.hm; BD.hm = null; BD.eq = e; e.lieu = BD.L.arriere ? 'arriere' : 'barre'; e.tr = 0; e.froid = 420; BD.fer = null; effort(.8); vois('« Merci… » Il claque des dents. Il est à bord.', 'ok', 6); journal('Équipier récupéré'); posts();
}
function remonter() {
  const vol = BD.mer?.vol; BD.mer = null; BD.fer = null; const id = BD.L.arriere && !BD.eq ? 'arriere' : 'barre'; BD.lieu = id; const [e] = oeilDe(id); VU.oeil.copy(e); VU.pied.set(e.x, 0, e.z); VU.vit = 0; if (id === 'barre') { ST.id = null; ST.ce = ST.cg = null; } else { ST.id = id; ST.post = BD.L[id]; ST.ce = e.clone(); ST.cg = V3(0, e.y - .4, 0); } VU.y = 0; VU.t = -.25; BD.cp.f = Math.min(1, BD.cp.f + .22); effort(1); MOUIL.m = 1; vois(vol ? 'Tu te hisses à bord, tu poses le couteau et le masque. Tu trembles.' : 'Tu roules sur le pont. Tu trembles de partout, mais tu es à bord.', 'ok', 7); journal('Remonté à bord'); posts();
  if (BD.eq) { BD.barre = 'eq'; S.auto = S.psi; BD.eq.vent = false; ecarter(); }
}
const objetsMer = () => { const L = [], m = BD.mer, d = bordA(m), p = VU.oeil; if (m.vol) L.push(...objetsPlonge()); if (m.ap) return L; if (!m.lie && (d < 2.6 || m.bout && d < 10)) L.push(_ob('ech', 'Bout', () => 'il flotte à portée de main', m.bout ? V3(p.x * .8, p.y - .12, p.z + (B.zs - p.z) * .2 - .3) : V3(0, sheerB(B, 0) - .5, B.zs), () => [['L’attraper', .8, () => { m.lie = 1; gerbeE(.15); vois('Tu tiens le bord.', 'ok', 3); }, () => S.sog > 1.7 ? 'Il te brûle les mains et file : le bateau va trop vite.' : '']])); if (m.lie && d < 1.7 && VU.oeil.z > B.zs) L.push(_ob('ech', 'Échelle de bain', () => 'dépliée, le premier barreau est sous l’eau', V3(ECB.x, Math.max(.35, ECB.h - .3), ECB.z), () => [['Monter', 9, remonter, () => S.sog > 1.7 ? 'L’eau t’arrache aux barreaux.' : '']])); return L; };
// L'équipier, seul à bord : il crie, lance la bouée, roule le génois, démarre, passe sous le vent, revient face au vent et s'arrête à côté. Sans moteur, il revient à la voile.
function manoeuvreEq(dt) {
  const m = BD.mer, e = BD.eq, d = Math.hypot(m.x - S.x, m.z - S.z); if (m.t < 1.3 || m.vol && m.lie) return; if (!m.vu) { m.vu = 1; e.t = e.bout = null; e.tr = 0; e.lieu = 'barre'; e.vent = false; e.longe = 1; BD.barre = 'eq'; S.auto = null; S.lock = false; G.as = G.ph = G.tack = 0; BD.gou = true; vois('« Un homme à la mer ! Je te vois ! Je reviens ! »', '', 5); } if (m.t > 2.4 && !BD.fer) lancerFer(m);
  if (m.lie) { for (const s of S.sl) { s.sheet = Math.max(0, s.sheet - dt * .6); s.upT = 0; } S.gasT = S.on ? clamp(-S.u * .9, -.5, .4) : 0; steerTo(E.twd); return; } const mot = BD.mot.length && BD.gaz > .3;
  if (!mot) { approach(dt, m.x, m.z); if (d < B.L + 4 && S.sog < 1.2) m.bout = 1; return; }
  for (const s of S.sl) { if (s.d.t === 'boom') { s.sheet = Math.max(0, s.sheet - dt * .5); if (m.t > (B.race ? 14 : 110)) s.upT = 0; } else if (m.t > 5) { if (s.k === 'foc' && BD.F.av === 'enr') s.furlT = Math.max(0, (s.furlT ?? 1) - dt / 16); else s.upT = 0; } } if (BD.spi.haut && m.t > 5) BD.spi.haut = 0;
  if (m.t < 11) return steerTo(wrap(E.twd + Math.sign(S.twa || 1) * -.5)); if (!S.on) { for (const q of BD.mot) if (!q.on) Object.assign(q, { on: true, cle: 1, ve: true, vg: true }); BD.pilM = 0; }
  const sn = Math.sin(E.twd), cs = Math.cos(E.twd), rx = S.x - m.x, rz = S.z - m.z, a = rx * sn - rz * cs, c = rx * cs + rz * sn, R0 = clamp(4 * B.L, 26, 64), sd = m.cote ||= Math.sign(c) || 1, vers = (u, w) => [m.x + sn * u + cs * w, m.z - cs * u + sn * w];   // a : au vent de lui ; c : sur le côté
  if (!m.ph) { const [x, z] = vers(-R0, a > -R0 * .55 ? sd * Math.max(15, 1.5 * B.L) : 0); motorTo(x, z, a > -R0 * .55 ? 2.7 : 2.1); if (a < -R0 * .55 && Math.abs(c) < Math.max(7, -a * .32) && Math.abs(wrap(S.psi - E.twd)) < 2.2 || a < -R0 * .9) m.ph = 1; return; }
  const f = -a - B.L * .22, [x, z] = vers(Math.max(6, a + 14), sd * (B.b + 1.5)); motorTo(x, z, f > 0 ? clamp(.75 + f * .11, .75, 2.2) : 0); if (d < B.L * .75 + 4 && S.sog < 1.5 && f < 3) { if (!m.bout) { m.bout = 1; vois('« Attrape le bout ! »', '', 4); } } else if (d > B.L * 1.6) m.bout = 0; if (a > B.L * 1.1 || d > R0 * 1.7) { m.ph = 0; m.cote = 0; m.bout = 0; }
}
function vieHomme(dt) {
  if (BD.fer) deriver(BD.fer, dt, .025); const h = BD.hm; if (h) { const T = BD.t?.f === repecher ? BD.t : null; if (T) { h.t += dt; if (S.sog > 1.9) { BD.t = null; vois('Le bateau file, le bout se raidit et lui échappe.', 'bad', 5); } else if (haler(h, dt, .8) > .3) T.t = Math.min(T.t, T.d * .55); h.mo = clamp((T.t / T.d - .6) / .4, 0, 1); } else { h.l = null; h.mo = 0; deriver(h, dt, h.fer ? .02 : .012); horsCoque(h); } if (h.t > 2700 && !h.dit) { h.dit = 1; BD.hm = null; const v = BD.dj.vhf && sousV(); vois(v ? '« Voilier, ici CROSS. Votre équipier est à bord de la vedette de sauvetage, sain et sauf. »' : 'Une vedette orange passe au loin et s’arrête là où il est tombé.', '', 9); journal('Équipier récupéré par la vedette de sauvetage'); } }
  if (BD.eq?.froid > 0) BD.eq.froid -= dt; const m = BD.mer; if (!m) return; if (TPS.k > 1) { TPS.k = 1; } deriver(m, dt, .012); BD.cp.f = Math.min(1, BD.cp.f + dt / (BD.gilet ? 3000 : 900)); if (!BD.gilet) BD.cp.b = Math.max(BD.cp.b, .35 + .5 * BD.cp.f); m.sous = Math.max(0, m.sous - dt);
  const n = VU.marche, k = n && !m.lie ? Math.min(1, Math.hypot(n.x, n.y)) : 0; if (k > .1) { const a = S.psi + VU.y, v = .55 * k * (1 - .5 * BD.cp.f) * dt / (Math.hypot(n.x, n.y) || 1); m.x += (Math.sin(a) * -n.y + Math.cos(a) * n.x) * v; m.z += (-Math.cos(a) * -n.y + Math.sin(a) * n.x) * v; BD.cp.b = Math.min(1, BD.cp.b + dt * .04 * k); }
  // pendu au bout, on suit le bateau : on se tire le long du bord, puis on contourne le tableau arrière
  if (m.lie) { haler(m, dt, 1.05); if (S.sog > 3.2) { m.lie = 0; m.l = null; vois('L’eau tire trop fort, le bout te file entre les doigts.', 'bad', 5); } } else { m.l = null; horsCoque(m); }
  const d = Math.hypot(m.x - S.x, m.z - S.z); if (BD.eq) manoeuvreEq(dt); else { if (m.t > 12 && !m.dit) { m.dit = 1; vois(BD.barre === 'pil' ? 'Le pilote tient son cap. Le bateau s’en va sans toi.' : 'Personne à la barre. Le bateau continue.', 'bad', 7); } if (d > 260) m.loin = (m.loin || 0) + dt; }
  if ((m.loin || 0) > 40 || BD.cp.f >= 1) finMer(BD.eq ? 'Le froid a gagné. Quand l’équipier t’a enfin croché, tu ne bougeais plus : la vedette de sauvetage t’a pris en charge.' : 'La voile est devenue un point, puis plus rien. Un bateau de pêche t’a repêché, bien plus tard. Ton voilier, lui, court toujours.', BD.gilet ? 'La longe n’était pas crochée.' : 'Ni gilet, ni longe.');
}
function finMer(t, u) { if (BD.perdu) return; BD.perdu = 1; try { localStorage.removeItem(VKEY); } catch (e) {} journal('Fin de la navigation'); VU.pause = true; DO.clear(); $('pause').innerHTML = `<div><h2>${B.n}, ${heureBord()}</h2><p>${t}</p><p>${u}</p><button data-p="sortir" class="go">Rentrer à terre</button></div>`; $('pause').hidden = false; }

// ----- ce qu'on en voit -----
function flotte(m, q, dt, h, tour) { const y = seaY(q.x, q.z, calmK(q.x, q.z)), e = .5, n = V3(seaY(q.x - e, q.z, 1) - seaY(q.x + e, q.z, 1), 2 * e, seaY(q.x, q.z - e, 1) - seaY(q.x, q.z + e, 1)).normalize(); m.visible = true; m.position.set(q.x, y + h, q.z); m.quaternion.setFromUnitVectors(UP, n).multiply(rY(tour)); }
// Un corps suit la houle, pas le clapot : la mer moyennée sur un mètre. Rend aussi la hauteur juste ici, qui peut passer par-dessus la tête.
const merLissee = (x, z) => { const k = calmK(x, z), a = seaY(x, z, k); return [(a * 2 + seaY(x - .6, z, k) + seaY(x + .6, z, k) + seaY(x, z - .6, k) + seaY(x, z + .6, k)) / 6, a]; };
// L'œil du nageur : il monte et descend avec la houle, avec un peu de retard, et boit la tasse sur les crêtes.
function oeilMer(dt) {
  if (BD.mer.ap) { const w = wrap(S.psi - BD.mer.psi); BD.mer.psi = S.psi; VU.y = wrap(VU.y - w); oeilPlonge(VU.oeil); VU.pied.set(VU.oeil.x, 0, VU.oeil.z); return boat.localToWorld(VU.oeil.clone()); }
  const m = BD.mer, [ys, y] = merLissee(m.x, m.z), but = ys + (m.sous > 0 ? -.75 * smooth(0, .9, m.sous) : .23 - .07 * BD.cp.f); if (m.y == null) { m.y = y - .6; m.vy = -.6; } const h = Math.min(dt, .05), mo = m.mo = monteeH(); const vs = m.ys == null || dt <= 0 ? 0 : clamp((ys - m.ys) / dt, -6, 6); m.ys = ys; m.vy += ((but - m.y) * 60 - (m.vy - vs) * 12) * h; m.y += m.vy * h; const da = wrap(S.psi - m.psi); m.psi = S.psi; VU.y = wrap(VU.y - da);
  m.v = am(m.v || 0, !mo && m.y < y + .03 ? 1 : 0, m.y < y + .03 ? 16 : 2.6, dt); if (m.v > .5 && !(m.g > 0)) { m.g = 2.2; gerbeE(.25); } m.g = (m.g || 0) - dt; const p = V3(m.x, m.y, m.z); VU.oeil.copy(boat.worldToLocal(p.clone())); if (mo) surEchelle(p.y, mo, VU.oeil); VU.pied.set(VU.oeil.x, 0, VU.oeil.z); return p;
}
// Mes bras dans l'eau : ils godillent pour tenir la tête haute, tirent quand je nage, et agrippent le bout.
function nageurMoi(T) {
  const m = BD.mer, a = VU.y, av = V3(Math.sin(a), 0, -Math.cos(a)), dr = V3(Math.cos(a), 0, Math.sin(a)), p = VU.oeil, k = VU.marche && !m.lie ? Math.min(1, Math.hypot(VU.marche.x, VU.marche.y)) : 0; m.br = am(m.br || 0, k, 4, 1 / 40); const bar = m.lie && ECB.y.length;
  if (m.ap) return { x: p.x, z: p.z, sol: p.y - TAILLE, oeil: p, cap: -a, tan: VU.t, vit: 0, moi: 1, mains: mainsPlonge(p, av, dr) };
  return { x: p.x, z: p.z, sol: p.y - TAILLE, oeil: p, cap: -a, tan: VU.t, vit: 0, moi: 1, mains: [-1, 1].map(e => { const pole = V3(0, -.5, 0).addScaledVector(dr, e); if (bar && Math.hypot(ECB.x - p.x, ECB.z - p.z) < .95) return mainEchelle(p, monteeH(), e, pole); const w = T * lerp(1.9, 3.1, m.br), s = Math.sin(w), c = Math.cos(w); return { g: p.clone().addScaledVector(av, lerp(.34, .36 + .18 * c, m.br)).addScaledVector(dr, e * lerp(.36 + .07 * s, .20 + .20 * Math.max(0, -s), m.br)).add(V3(0, lerp(-.21 + .03 * c, -.17 - .10 * Math.max(0, s), m.br), 0)), a: av.clone().multiplyScalar(.5).addScaledVector(dr, -e * .6), d: V3(0, -1, 0).addScaledVector(dr, e * .4 * s), pole, repos: .15 }; }) };
}
// L'équipier à l'eau, dans le repère du bateau : la tête hors de l'eau, un bras qui fait signe.
function nageur(dt, T) {
  const h = BD.hm, y = merLissee(h.x, h.z)[0]; if (h.y == null) h.y = y; const e = Math.min(dt, .05); const vs = h.ys == null || dt <= 0 ? 0 : clamp((y - h.ys) / dt, -6, 6); h.ys = y; h.vy += ((y + .22 - h.y) * 60 - (h.vy - vs) * 12) * e; h.y += h.vy * e; const p = h.o = boat.worldToLocal(V3(h.x, h.y, h.z)); if (h.l && Math.hypot(ECB.x - p.x, ECB.z - p.z) < .95) { if (h.mo) surEchelle(p.y, h.mo, p); return { x: p.x, z: p.z, sol: p.y - TAILLE, oeil: p, cap: 0, vit: 0, but: V3(p.x, p.y + .1, p.z - 3), mains: [-1, 1].map(e => mainEchelle(p, h.mo, e, V3(e, -.5, 0))) }; } const cap = Math.atan2(p.x, p.z), av = V3(-Math.sin(cap), 0, -Math.cos(cap)), dr = V3(Math.cos(cap), 0, -Math.sin(cap)), w = Math.sin(T * 5.4) * (Math.sin(T * .7) > -.3 ? 1 : 0), dos = V3(0, -.35, 0);
  return { x: p.x, z: p.z, sol: p.y - TAILLE, oeil: p, cap, vit: 0, but: V3(0, 2, 0), mains: [{ g: p.clone().addScaledVector(dr, -.30).addScaledVector(av, .16).add(V3(0, -.24, 0)), a: av.clone(), d: V3(0, -1, 0), pole: dos.clone().addScaledVector(dr, -.4), repos: .3 }, { g: p.clone().addScaledVector(dr, .30 + .16 * w).addScaledVector(av, .10).add(V3(0, .34, 0)), a: V3(0, 1, 0).addScaledVector(dr, .3 * w).normalize(), d: av.clone(), pole: dos.clone().addScaledVector(dr, .5), repos: .2 }] };
}
function montrerHomme(dt) {
  const e = $('eau'); if (!BD.on) { for (const m of [FERM.b, FERM.j, LGV.m]) if (m) m.visible = false; if (LGV.v) LGV.v.m.visible = false; if (LDV.m) LDV.m.visible = false; if (!e.hidden) e.hidden = true; return echelleBain(false, dt); } ligneVie(); if (LDV.m) LDV.m.visible = !CAB.ded || true;
  const M = BD.mer, sj = !CAB.ded && !M?.ap && (M || VU.chute) ? seaY(cam.position.x, cam.position.z, calmK(cam.position.x, cam.position.z)) - cam.position.y : -1, v = !M?.ap && (M || VU.chute) ? sj > -.02 || M?.sous > .25 ? 1 : (M?.v || 0) * .55 : 0; if (e.hidden !== v < .02) e.hidden = v < .02; if (v >= .02) e.style.opacity = v.toFixed(2);
  if (BD.fer || BD.hm || M || FERS[B.id]) { FERM.b ||= boudin(); FERM.j ||= boudin(); } if (FERM.b) { if (BD.fer) { flotte(FERM.b, BD.fer, dt, .03, BD.fer.x); FERM.b.scale.setScalar(1.15); } else if (FERM.b.visible = !!FERS[B.id]) { const p = poseFer(); FERM.b.position.copy(p).applyMatrix4(boat.matrixWorld); FERM.b.quaternion.copy(boat.quaternion).multiply(rX(FERS[B.id][3])); FERM.b.scale.setScalar(1); } } if (FERM.j) { const q = BD.hm || !M?.vol && M; if (q) { const monte = BD.hm?.mo && BD.hm.o, p = monte ? boat.localToWorld(monte.clone()) : BD.hm ? V3(q.x, q.y ?? 0, q.z) : V3(M.x, M.y ?? 0, M.z), a = monte ? S.psi : BD.hm ? Math.atan2(S.x - q.x, -(S.z - q.z)) : S.psi + VU.y, t = monte ? .035 : BD.hm ? .02 : .10; FERM.j.visible = !(M && M.sous > .6); FERM.j.position.copy(p).add(V3(Math.sin(a) * t, monte ? -.27 : BD.hm ? -.20 : -.25, -Math.cos(a) * t)); FERM.j.rotation.set(0, 0, 0); FERM.j.quaternion.copy(rY(-a + Math.PI)).multiply(rX(monte ? 1.0 : -.28)); FERM.j.scale.set(.78, 1, .82); } else FERM.j.visible = false; }
  { const j = ferModele(), u = !BD.fer; if (FERM.v !== u) { FERM.v = u; for (const o of j) o.visible = u; } }
  // les sangles : la mienne, celle de l'équipier
  if (B.dinghy) { if (LGV.v) LGV.v.m.visible = false; return; } if (!LGV.v || LGV.v.m.parent !== boat) { LGV.v = new Vifs(3); LGV.v.teinte(2, '#e9e4d2'); LGV.v.teinte(0, '#ff6a1c'); LGV.v.teinte(1, '#ff6a1c'); LGV.v.m.castShadow = false; LGV.v.m.layers.set(0); boat.add(LGV.v.m); const t = new THREE.Mesh(new THREE.TorusGeometry(.024, .0045, 6, 16), mFerr); t.scale.set(.75, 1.5, 1); t.layers.set(0); boat.add(LGV.m = t); }
  const an = K.crew[0] && anneauH(K.crew[0], LGV.e), moi = BD.gilet && !M && !CAB.ded && BD.lieu !== 'ponton', V = LGV.v, sangle = (q, a, c) => { const d = a.distanceTo(c), f = clamp(Math.sqrt(.375 * d * Math.max(0, 1.9 - d)), .02, .5), n = (a.x - c.x) || .01; V.suivre(q, i => { const u = i / VN, k = 4 * u * (1 - u), x = lerp(a.x, c.x, u) + .10 * k * f * Math.sign(n), z = lerp(a.z, c.z, u) + .22 * k * f; return [x, Math.max(lerp(a.y, c.y, u) - f * k, solVrai(B, x, z) + .012), z]; }, .0075); }; V.m.visible = moi || !!BD.eq?.longe || !!M || !!BD.hm; LGV.m.visible = moi; const c = moi ? an || ceinture(LGV.e) : null;
  if (moi && BD.longe) { const p = pointLigne(VU.pied.x, VU.pied.z, _apQ); if (LGV.a.distanceTo(p) > 3) LGV.a.copy(p); amV(LGV.a, p, 5, dt); sangle(0, c, LGV.a); LGV.m.position.copy(LGV.a).add(V3(0, .02, 0)); } else if (moi) { const sx = Math.cos(VU.y) * .16, sz = Math.sin(VU.y) * .16, w = .03 * Math.sin(E.t * 2.3 + VU.pas); V.suivre(0, i => { const u = i / VN, k = 4 * u * (1 - u); return [c.x + sx * u + w * k, c.y - .40 * k - .03 * u, c.z + sz * u + w * k]; }, .0075); LGV.m.position.set(c.x + sx, c.y - .05, c.z + sz); } else V.cache(0);
  const q = K.crew[1] && anneauH(K.crew[1]); if (BD.eq?.longe && q && !BD.L[BD.eq.lieu]?.ded) { const p = pointLigne(q.x, q.z); if (p) { sangle(1, q, p); } } else V.cache(1);
  // le bout lancé : du balcon arrière, il traîne sur l'eau jusqu'à la main
  echelleBain(!!(M?.lie || BD.hm && bordA(BD.hm) < 8), dt); const na = M ? M.bout && !M.mo && VU.oeil : BD.hm && BD.t?.f === repecher && !BD.hm.mo && BD.hm.o; if (na && bordA(M || BD.hm) < 12) { const x = (na.x < 0 ? -1 : 1) * halfB(B, .03) * .62, y = sheerB(B, .02) + .5, z0 = B.zs - .15, ey = na.y - .19, ex = na.x - Math.sin(VU.y) * -.1, L = Math.hypot(ex - x, na.z - z0); V.suivre(2, i => { const u = i / VN, k = 4 * u * (1 - u), w = u > .3 ? .05 * Math.sin(u * 19 + E.t * .7) * Math.min(1, L * .3) : 0; return [lerp(x, ex, u) + w, Math.max(ey - .02, lerp(y, ey, Math.min(1, u * 1.5)) - .25 * k), lerp(z0, na.z, u) + w]; }, .006); } else V.cache(2); V.fini();
}
const _apQ = V3(), anneauH = (c, o = V3()) => c.P.torse ? o.subVectors(ANNEAU['AB'[c.n]], c.r.torse).applyQuaternion(c.Q.torse).add(c.P.torse) : null;
// Qui porte le gilet replié : tout le monde, sauf moi en simulation tant que je ne l'ai pas enfilé. Gonflé, il change de forme.
function porterGilet() { for (const c of K.crew) c.o.userData.sansGilet = BD.on && (c.n ? !!BD.hm : !BD.gilet || !!BD.mer); }
