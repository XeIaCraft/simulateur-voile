// ===== Terres : tout le monde de 20 km sur 24, sans jamais tout calculer =====
// Près du bateau, des carreaux de 375 m fixes dans le monde. Au loin, un panorama en secteurs, plus fin là où l'œil compte : en largeur. Tout se fabrique par petits bouts, image après image.
const paint = (M, h, k, n) => { const c = paint.c ??= { sand: new THREE.Color('#cbb78f'), rock: new THREE.Color('#8d8171'), gr: new THREE.Color('#5c7440'), dk: new THREE.Color('#33502c'), o: new THREE.Color() }; c.o.copy(h < 1.7 + n ? c.sand : c.rock).lerp(k > .5 ? c.dk : c.gr, smooth(2.2, 6, h - (k - .5) * 6)); M.push(c.o.r, c.o.g, c.o.b); };
const matLand = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, side: THREE.DoubleSide, envMapIntensity: .5 });
const solid = (M, mat = matRough) => { const m = new THREE.Mesh(M.geo(), mat); m.layers.enable(1); scene.add(m); return m; };
// Sous un quai et sa plateforme, le terrain s'efface : les blocs du port le remplacent.
const solVu = (x, z) => { for (const o of HAVRES) { if (Math.abs(x - o.x) > 190 || Math.abs(z - o.z) > 190) continue; const [u, v] = local(o, x, z); if (u > o.hx - 14 && u < o.hx + 12 && Math.abs(v) < o.hz + 8) return -5; } return Math.max(-9, H(x, z)); };
const CAR = { l: 375, n: 32, r: 950, m: new Map(), f: [], e: null, t: 0 }, PANO = { na: 896, nr: 34, r0: 760, r1: 17500, ns: 16, c: null, j: null };
const _n = (g, P, i, a, b, c, d, w, h) => { const nx = (P[a * 3 + 1] - P[b * 3 + 1]) / w, nz = (P[c * 3 + 1] - P[d * 3 + 1]) / h, l = Math.hypot(nx, 1, nz); g[i * 3] = nx / l; g[i * 3 + 1] = 1 / l; g[i * 3 + 2] = nz / l; };
function* dalle(i, j) {                                                      // un carreau et sa jupe, qui cache les joints
  const { l, n } = CAR, x0 = MONDE.x0 + i * l, z0 = MONDE.z0 + j * l, w = l / n, N = n + 3, h = new Float32Array(N * N); let mx = -9, k = 0; for (let b = -1; b <= n + 1; b++) for (let a = -1; a <= n + 1; a++) { const q = h[(b + 1) * N + a + 1] = solVu(x0 + a * w, z0 + b * w); if (q > mx) mx = q; CAR.t++; if (++k % 160 === 0) yield; }
  if (mx < -2.2) return null; const nv = (n + 1) ** 2, P = new Float32Array(nv * 3), Q = new Float32Array(nv * 3), col = [], id = []; k = 0;
  for (let b = 0; b <= n; b++) for (let a = 0; a <= n; a++) { const o = b * (n + 1) + a, s = (b + 1) * N + a + 1, x = x0 + a * w, z = z0 + b * w; P[o * 3] = x; P[o * 3 + 1] = h[s]; P[o * 3 + 2] = z; const nx = (h[s - 1] - h[s + 1]) / w / 2, nz = (h[s - N] - h[s + N]) / w / 2, m = Math.hypot(nx, 1, nz); Q[o * 3] = nx / m; Q[o * 3 + 1] = 1 / m; Q[o * 3 + 2] = nz / m; paint(col, h[s], fbm(x * .035, z * .035), vnoise(x * .2, z * .2)); if (a < n && b < n) { const e = o + n + 1; if (Math.max(P[o * 3 + 1], h[s + 1], h[s + N], h[s + N + 1]) > -2.4) id.push(o, e, o + 1, o + 1, e, e + 1); } CAR.t++; if (++k % 200 === 0) yield; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(Q, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(id); const m = new THREE.Mesh(g, matLand); m.layers.enable(1); scene.add(m); return m;
}
function* panorama(cx, cz) {                                                   // couronnes de plus en plus larges, jusqu'à l'horizon
  const { na, nr, r0, r1, ns } = PANO, h = new Float32Array((na + 1) * (nr + 1)), R_ = Array.from({ length: nr + 1 }, (_, j) => r0 * (r1 / r0) ** (j / nr)), G_ = []; let k = 0;
  for (let j = 0; j <= nr; j++) for (let i = 0; i < na; i++) { const a = i / na * 2 * Math.PI, r = R_[j]; h[j * (na + 1) + i] = Math.max(-9, terre(cx + Math.cos(a) * r, cz + Math.sin(a) * r)) - 14 * (1 - smooth(r0 * 1.02, r0 * 1.22, r)); CAR.t++; if (++k % 240 === 0) yield; }
  for (let j = 0; j <= nr; j++) h[j * (na + 1) + na] = h[j * (na + 1)]; const w = na / ns;
  for (let s = 0; s < ns; s++) {
    const P = new Float32Array((w + 1) * (nr + 1) * 3), Q = new Float32Array(P.length), col = [], id = []; for (let j = 0; j <= nr; j++) for (let t = 0; t <= w; t++) { const i = s * w + t, a = i / na * 2 * Math.PI, r = R_[j], o = j * (w + 1) + t, y = h[j * (na + 1) + i], x = cx + Math.cos(a) * r, z = cz + Math.sin(a) * r; P[o * 3] = x; P[o * 3 + 1] = y; P[o * 3 + 2] = z;
      const l = h[j * (na + 1) + (i + na - 1) % na], d = h[j * (na + 1) + (i + 1) % na], b = h[Math.max(0, j - 1) * (na + 1) + i], f = h[Math.min(nr, j + 1) * (na + 1) + i], st = r * 2 * Math.PI / na * 2, sr = R_[Math.min(nr, j + 1)] - R_[Math.max(0, j - 1)], gt = (d - l) / st, gr = (f - b) / sr, nx = -(gr * Math.cos(a) - gt * Math.sin(a)), nz = -(gr * Math.sin(a) + gt * Math.cos(a)), m = Math.hypot(nx, 1, nz); Q[o * 3] = nx / m; Q[o * 3 + 1] = 1 / m; Q[o * 3 + 2] = nz / m; paint(col, y, fbm(x * .009, z * .009), 0);
      if (j < nr && t < w) { const e = o + w + 1; if (Math.max(y, h[j * (na + 1) + i + 1], h[(j + 1) * (na + 1) + i], h[(j + 1) * (na + 1) + i + 1]) > -.6) id.push(o, o + 1, e, o + 1, e + 1, e); } CAR.t++; if (++k % 200 === 0) yield; }
    if (!id.length) continue; const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(Q, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setIndex(id); g.computeBoundingSphere(); G_.push(g);
  }
  return G_;
}
let panoM = [];
function poserPano(cx, cz, G_) { for (const m of panoM) { scene.remove(m); m.geometry.dispose(); } panoM = G_.map(g => { const m = new THREE.Mesh(g, matLand); scene.add(m); return m; }); PANO.c = [cx, cz]; }
// Fonds et abri des ports autour du bateau, pour la couleur de l'eau, l'écume du rivage et la houle.
function* fonds(x0, z0) { const d = new Uint8Array(TS * TS * 4); let k = 0; for (let j = 0, o = 0; j < TS; j++) for (let i = 0; i < TS; i++, o += 4) { const x = x0 + (i + .5) / TS * DM.s, z = z0 + (j + .5) / TS * DM.s; d[o] = clamp((4 - H(x, z)) / 20 * 255, 0, 255); d[o + 1] = 255 * inPort(x, z); d[o + 3] = 255; CAR.t++; if (++k % 420 === 0) yield; } return d; }
const toutDeSuite = g => { let r; do r = g.next(); while (!r.done); return r.value; };
const FIXES = [];                                                                // ce qui tient au sol : la marée le fait monter et descendre par rapport à l'eau
function majMer() { const y = -E.mar; for (const m of FIXES) m.position.y = y; for (const m of panoM) m.position.y = y; for (const m of CAR.m.values()) if (m) m.position.y = y; wu.uMar.value = E.mar; }
const TER = { fo: null, fx: 0, fz: 0, m: null, de: null };                       // de : le monde (réel ou inventé) de la carte des fonds en service
// Le fond autour du bateau, lu par la mer. Rend vrai tant qu'un nouveau relevé est en cours.
function fondsMer(x, z, vite) {
  const cx = DM.x + DM.s / 2, cz = DM.z + DM.s / 2, d = Math.max(Math.abs(x - cx), Math.abs(z - cz)), autre = TER.de !== MR; if ((d > 620 || autre) && !TER.fo) { TER.m = MR; TER.fx = Math.round((x + Math.sin(S.cog) * S.sog * 60 - DM.s / 2) / 50) * 50; TER.fz = Math.round((z - Math.cos(S.cog) * S.sog * 60 - DM.s / 2) / 50) * 50; TER.fo = fonds(TER.fx, TER.fz); }
  if (TER.fo) { let q, n = vite ? 1e6 : autre ? 40 : d > 900 ? 5 : d > 760 ? 2 : 1; do q = TER.fo.next(); while (!q.done && --n > 0); if (q.done) { DM.x = TER.fx; DM.z = TER.fz; TER.de = TER.m; texDepth.image.data.set(q.value); texDepth.needsUpdate = true; wu.uDm.value.set(DM.x, DM.z, DM.s); TER.fo = null; } }
}
function majTerres(vite) {                                                     // une tranche de travail par image, tout d'un coup au chargement ou quand on change de port
  if (MR) return MR.maj(vite);
  CAR.t = 0; const x = S.x, z = S.z, { l, r, m: M } = CAR, i0 = Math.floor((x - r - MONDE.x0) / l), i1 = Math.floor((x + r - MONDE.x0) / l), j0 = Math.floor((z - r - MONDE.z0) / l), j1 = Math.floor((z + r - MONDE.z0) / l), ec = (i, j) => Math.hypot(Math.max(0, Math.abs(MONDE.x0 + (i + .5) * l - x) - l / 2), Math.max(0, Math.abs(MONDE.z0 + (j + .5) * l - z) - l / 2));
  const loin = !PANO.c || Math.hypot(x - PANO.c[0], z - PANO.c[1]) > 900; vite ||= loin; const Mq = []; for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const d = ec(i, j), k = i + ',' + j; if (d < r && !M.has(k)) Mq.push([d, i, j, k]); }
  if (vite) { for (const [, i, j, k] of Mq) M.set(k, toutDeSuite(dalle(i, j))); CAR.e = null; if (loin) { PANO.j = null; poserPano(x, z, toutDeSuite(panorama(x, z))); } }
  else if (CAR.e) { const q = CAR.e.g.next(); if (q.done) { M.set(CAR.e.k, q.value); CAR.e = null; } } else if (Mq.length) { const [, i, j, k] = Mq.sort((a, b) => a[0] - b[0])[0]; CAR.e = { k, g: dalle(i, j) }; }
  else if (PANO.j) { const q = PANO.j.g.next(); if (q.done) { poserPano(PANO.j.x, PANO.j.z, q.value); PANO.j = null; } } else if (Math.hypot(x - PANO.c[0], z - PANO.c[1]) > 130) PANO.j = { x, z, g: panorama(x, z) };
  else if (ATT.length && ATT[0].g.next().done) ATT.shift();
  if (M.size > 70) for (const [k, m] of M) { const [i, j] = k.split(',').map(Number); if (ec(i, j) > r * 1.5) { if (m) { scene.remove(m); m.geometry.dispose(); } M.delete(k); } }
  fondsMer(x, z, vite);
  for (const h of decors) { const q = Math.hypot(x - h.x, z - h.z); h.m.visible = q < 7000; if (h.r) { h.r.visible = q < 1400; h.f.visible = q < 2600; } }
  majMer();
}
const decors = [];                                                             // ports et phares : { x, z, m (de loin), r (rochers, de près) }
