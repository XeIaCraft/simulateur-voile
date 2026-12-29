// ===== Accastillage : chaque pièce à sa place réelle =====
const DECK = {                                                               // winch : [x depuis le bord, z] ; piano ; barres d'écoute par voile [distance sur la bôme, demi-largeur]
  deriveur: { tv: { gv: [1.32, .02] }, carz: -.3 },
  quillard: { win: [.14, .95, .8], tv: { gv: [2.62, .40] }, carz: -.35 },
  croiseur: { win: [.56, 3.02, 1.3], piano: [.62, 1.62, 1.05], tv: { gv: [2.35, .6] }, carz: .45 },
  ketch: { win: [.56, 2.95, 1.6], piano: [.5, .86, 1.25], tv: { gv: [2.95, .75], art: [2.3, .6] }, carz: -.95 },
  goelette: { win: [.56, 5.95, 1.6], piano: [.62, 3.15, 1.25], tv: { gv: [6.25, 1.0], mis: [4.05, .8] }, carz: -4.1 },
  catamaran: { win: [0, 1.05, 1.7], wx: 1.90, piano: [.85, -.12, 1.15], tv: { gv: [5.87, 1.85] }, carz: -.35, car: [2.18, 3.21] },
  imoca: { win: [0, 4.98, 1.9], wx: 1.30, piano: [.62, 4.02, 1.2], tv: { gv: [7.54, 1.95] }, carz: .35, car: [1.76, 1.495], renvoi: [1.70, 4.72] },
  trimaran: { win: [0, 5.72, 1.5], wx: 1.53, piano: [.50, 4.18, 1.2], tv: { gv: [9.35, 2.35] }, carz: .55, car: [.82, 1.663], renvoi: [1.25, 4.42] },
};
const mSteel = std('#e8edef', .13, 1), mBronze = std('#d3a35a', .2, 1), mBlack = std('#14191c', .5, .1), mGlass = std('#0c1a22', .06, .3);
const tubeOf = (pts, r, n = 40) => new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), n, r, 8), KV = .82;   // KV : taille du modèle pour un winch de force 1
// Winch self-tailing. depuis : d'où arrive le bout ; vers : où son extrémité est lovée. Tout tourne dans le sens horaire vu de dessus.
const vPres = V3();
// Le tour qui a mordu : il quitte le haut du tambour, plonge en travers des autres et ressort dessous.
function tourMordu(w, vu) { if (!w.sp) { if (!vu) return; const P = [], a0 = w.side < 0 ? .75 : Math.PI - .75; for (let i = 0; i <= 64; i++) { const u = i / 64, d = -2.6 + u * 6.6, k = smooth(-.62, .62, d), a = a0 + d, y = .0585 + .036 * k - .004 * smooth(2.5, 4, d), r = .0690 + .0125 * Math.exp(-d * d / .34) - .001 * k; P.push(V3(Math.cos(a) * r, y, Math.sin(a) * r)); } w.sp = mailleBout(P, .0062, w.m); w.g.add(w.sp); } w.sp.visible = vu; }
function mkWinch(id, x, y, z, force, b, side, depuis, vers) {
  const M = MOD.winch, k = force * KV, g = new THREE.Group(), piece = n => { const o = M[n].clone(); o.traverse(c => { if (c.material) c.material = metal(c.material, b.id === 'goelette', side > 0); }); return o; }; g.position.set(x, y, z); g.scale.setScalar(k); boat.add(g);
  const cote = side < 0 ? 'B' : 'T', d = piece('tambour'), bras = piece('bras'), h = piece('manivelle'), m = cordage(id[0] === 'g' ? '#c8281a' : '#e9e6dc', true), bouts = ['charge_', 'libre_'].map(n => { const o = M[n + cote].clone(); o.material = m; return o; }); g.add(piece('socle'), d, bras, h, ...bouts);
  const loin = piece('loin'), lb = M.loin_bout.clone(); lb.material = m; loin.castShadow = lb.castShadow = h.castShadow = true; h.traverse(o => o.castShadow = true); g.add(loin, lb); const pres = [g.children[0], d, bras];
  bras.rotation.y = loin.rotation.y = side < 0 ? 35 * RAD + .5 : -70 * RAD + .5; h.visible = false;
  const w = { id, g, d, h, pg: h.getObjectByName('poignee'), bouts, m, pres, loin, lb, lm: loin.material, side, p: V3(x, y, z), k: force, a: 0, a0: 0, t: 0, dr: 0, hr: 0, sens: 1 };
  const rv = depuis && DECK[b.id].renvoi, tir = depuis; if (rv) depuis = V3(side * rv[0], surfY(b, rv[0], rv[1]) + .045, rv[1]);
  if (depuis) {                                                                // l'écoute, du chariot au tambour, puis lovée dans le cockpit
    const vire = Math.atan2(depuis.x - x - .068 * k, depuis.z - z) + Math.PI, q = (v, o) => v.multiplyScalar(k).applyAxisAngle(UP, o.rotation.y).add(g.position); for (const o of bouts) o.rotation.y = wrap(vire);
    const e = q(V3(.0680, .0535, -.10), bouts[0]), P = tendu(b, depuis, e, .0062 * k); if (rv) P.unshift(...tendu(b, tir, depuis, .0062 * k).slice(0, -1)); P.push(q(V3(.0680, .0533, -.075), bouts[0]), q(V3(.0680, .0532, -.052), bouts[0])); const cd = mailleBout(P, .0062 * k, m); if (rv) cd.castShadow = false; g.parent.add(cd);   // couchée le long du pont, son ombre sort en pointillés
    for (const o of bouts) { const [bx, by, bz] = o.userData.bout, [sx, sy, sz] = o.userData.sens, p = q(V3(bx, bz, -by), o), dir = V3(sx, sz, -sy).applyAxisAngle(UP, o.rotation.y), t = mailleBout(vers.call ? vers(p, dir, .0062 * k) : lover(b, p, dir, vers, .0062 * k), .0062 * k, m); boat.add(t); o.userData.suite = t; }
  }
  return w;
}
// Ombre douce au ras des pièces posées sur le pont, trop fine pour l'ombre du soleil. [x, y, z, demi-largeur, demi-longueur, force]
const mOmbre = new THREE.MeshBasicMaterial({ map: canvasTex(64, 64, (c, w) => { const g = c.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, '#000'); g.addColorStop(.5, 'rgba(0,0,0,.95)'); g.addColorStop(.68, 'rgba(0,0,0,.42)'); g.addColorStop(.84, 'rgba(0,0,0,.12)'); g.addColorStop(1, 'rgba(0,0,0,0)'); c.clearRect(0, 0, w, w); c.fillStyle = g; c.fillRect(0, 0, w, w); }), color: '#0a1016', transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, vertexColors: true });
function ombres(b, L) {
  const P = [], uv = [], I = [], c = [], n = 6; for (const [x, , z, w, l, f] of L) { const o = P.length / 3; for (let j = 0; j <= n; j++) for (let i = 0; i <= n; i++) { const u = i / n, v = j / n, X = x + (u * 2 - 1) * w, Z = z + (v * 2 - 1) * l; P.push(X, surfY(b, X, Z) + .003, Z); uv.push(u, v); c.push(1, 1, 1, f); if (i < n && j < n) { const k = o + j * (n + 1) + i; I.push(k, k + n + 1, k + 1, k + 1, k + n + 1, k + n + 2); } } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setAttribute('color', new THREE.Float32BufferAttribute(c, 4)); g.setIndex(I); const m = new THREE.Mesh(g, mOmbre); m.renderOrder = 1; boat.add(m);
}
const mailleBout = (P, r, m) => { const o = new THREE.Mesh(boutGeo(P, r), m); o.castShadow = o.receiveShadow = true; return o; };
// Bout sous tension : une ligne droite qui ne plie que sur ce qui dépasse (enveloppe convexe du pont le long du trajet).
function tendu(b, a, e, r) {
  const n = 60, H = [], y = t => { const x = lerp(a.x, e.x, t), z = lerp(a.z, e.z, t); return Math.max(surfY(b, x - .012, z), surfY(b, x + .012, z)) + r; };
  for (let i = 0; i <= n; i++) { const t = i / n, q = [t, i === 0 ? a.y : i === n ? e.y : y(t)]; while (H.length > 1 && (H.at(-1)[1] - H.at(-2)[1]) * (q[0] - H.at(-2)[0]) <= (q[1] - H.at(-2)[1]) * (H.at(-1)[0] - H.at(-2)[0])) H.pop(); H.push(q); }
  const P = []; H.forEach(([t, h], i) => { const v = V3(lerp(a.x, e.x, t), h, lerp(a.z, e.z, t)); if (i) { const u = P.at(-1), L = u.distanceTo(v); if (L > .05) P.push(u.clone().lerp(v, .015 / L), v.clone().lerp(u, .015 / L)); } P.push(v); }); return P;
}
// Bout qui retombe du winch, passe l'hiloire et finit en glène à plat, jamais deux tours pareils.
function lover(b, p, dir, c, r) {
  // chute sous son poids : on laisse la ligne tomber sur ce qu'elle touche, puis on l'assouplit plusieurs fois
  const P = [p, p.clone().addScaledVector(dir, .02).add(V3(0, -.002, 0))], a = P[1].clone(), e = V3(c.x + Math.sign(a.x - c.x) * .1, c.y + r, c.z), n = 40, Q = [], sol = q => { let h = -9; for (const [i, j] of [[0, 0], [.012, 0], [-.012, 0], [0, .012], [0, -.012]]) h = Math.max(h, surfY(b, q.x + i, q.z + j)); return h + r * 1.05; };
  for (let i = 0; i <= n; i++) { const t = i / n, q = a.clone().lerp(e, t); q.addScaledVector(dir, .10 * Math.sin(Math.min(1, t * 1.25) * Math.PI) * (1 - t * .5)); q.y = lerp(a.y, e.y, 1 - (1 - t) ** 2.6); Q.push(q); }
  for (let k = 0; k < 60; k++) for (let i = 1; i < n; i++) { const q = Q[i], m = Q[i - 1].clone().add(Q[i + 1]).multiplyScalar(.5); q.lerp(m, .6); q.y = Math.max(sol(q), q.y - .0011); }
  for (let i = 2; i < n; i += 2) P.push(Q[i]);
  const a0 = Math.atan2(e.z - c.z, e.x - c.x); for (let i = 0; i <= 62; i++) { const u = i / 62 * 4.7, t = a0 + u * 2 * Math.PI, R0 = .098 + .012 * Math.sin(t * 1.37 + 1) + .009 * Math.sin(t * .61); P.push(V3(c.x + R0 * 1.2 * Math.cos(t), c.y + r * (1 + 1.55 * Math.floor(u)) + r * .5 * (1 + Math.sin(t * 2.3)), c.z + R0 * Math.sin(t))); } return P;
}
const cleat = (M, x, y, z, k = 1, ry = 0) => { M.add(box, '#cfd6d9', T(x, y + .02 * k, z, .05 * k, .04 * k, .1 * k, ry)); M.add(cyl, '#cfd6d9', new THREE.Matrix4().compose(V3(x, y + .055 * k, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(Math.PI / 2, 0, ry ? Math.PI / 2 : 0)), V3(.014 * k, .28 * k, .014 * k))); };
const scr = (w, h, pw, ph) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; const m = new THREE.Mesh(new THREE.PlaneGeometry(pw, ph), new THREE.MeshBasicMaterial({ map: t, toneMapped: false })); return { c, g: c.getContext('2d'), t, m }; };
// Piano du croiseur. Les mesures viennent de blender/rouf.py (propriétés du modèle), pour que leviers et bouts tombent juste.
const TEINTES = ['#e9e6dc', '#c23a22', '#2c6f9e', '#c9962a'];                   // drisse ou écoute de GV, ris 1, ris 2, le quatrième
function piano(b, D, dk, L) {
  const F = MOD.rouf, { piano: q, sac, ecrans } = F.rouf.userData, [px, yb, zb, rb, pas, xv, zv, pv, xm, zm, pm, hm] = q, [, pz, pk] = D.piano, sol = (x, z) => surfY(b, x, Math.min(z, 1.865)), r = .0058, my = b.masts[0].y, mz = b.masts[0].z, lev = [], { sorties } = uMat(b);
  const suit = (P, e, n) => { const a = P.at(-1); for (let k = 1; k <= n; k++) { const v = a.clone().lerp(e, k / n); if (k < n) v.y = Math.max(v.y, sol(v.x, v.z) + r + .001); P.push(v); } }, chute = (P, x) => { const h = sol(x, 1.865); for (const [y, z] of [[h + r, 1.862], [h - .004, 1.922], [h - .05, 1.930], [sac[1] + .06, 1.940], [sac[1] - .07, sac[2]]]) P.push(V3(x, y, z)); };
  for (const sd of [-1, 1]) {
    const wx = sd * px, place = i => { const d = (1.5 - i) * pas; return [wx + d, yb - d * sd * Math.tan(rb)]; };
    for (let i = 0; i < 4; i++) {
      const [x, y] = place(i), xs = sd * xm + (1.5 - i) * pm, xr = sd * xv + (1.5 - i) * pv + sd * .018, yc = sol(xs, zm) + hm, R = .016 + r, P = [V3(...sorties.slice((i + (sd > 0 ? 4 : 0)) * 3, (i + (sd > 0 ? 4 : 0)) * 3 + 3)), V3(xs * .97, yc + .12, zm - R - .003)];
      for (let k = 0; k <= 4; k++) { const a = k / 4 * 1.5; P.push(V3(xs, yc - R * Math.sin(a), zm - R * Math.cos(a))); } suit(P, V3(xr - sd * .003, sol(xr, zv) + .0155, zv - .012), 3); P.push(V3(xr, sol(xr, zv) + .0155, zv + .012)); suit(P, V3(x, y + .022, zb - .094), 6); L.push([P, r, TEINTES[i]]);
      if (i) { const c = -.112 - .014 * (i - 1), Q = [V3(x, y + .020, zb + .092), V3(x, y + .016, zb + .115)]; suit(Q, V3(wx + c, sol(wx + c, pz - .06) + r, pz - .06), 3); suit(Q, V3(wx + c, sol(wx + c, pz + .07) + r, pz + .07), 2); chute(Q, wx + (sd < 0 ? -.075 : -.03) - .026 * i); L.push([Q, r, TEINTES[i]]); }
      lev.push({ sd, i, x, y: yb + .043 - (x - wx) * sd * Math.tan(rb), z: zb - .060, a: -sd * rb, o: 0, vu: 9 });
    }
    for (const [i, d, h] of [[1, -.09, .05], [2, .05, .035], [3, .10, .055]]) { const x = sd * sac[0] + d, e = .034, y = sac[1]; L.push([[V3(x - e, y - .08, sac[2] - .008), V3(x - e * .95, y + h * .45, sac[2] - .004), V3(x - e * .5, y + h * .92, sac[2]), V3(x + e * .1, y + h, sac[2] + .004), V3(x + e * .7, y + h * .8, sac[2] + .006), V3(x + e, y + h * .3, sac[2] + .004), V3(x + e * .9, y - .08, sac[2])], r, TEINTES[i]]); }   // boucles qui dépassent du sac
    const [x, y] = place(0); dk.win[sd < 0 ? 'pB' : 'pT'] = mkWinch(sd < 0 ? 'pB' : 'pT', wx, sol(wx, pz) + .0065, pz, pk, b, sd, V3(x, y + .020, zb + .092), (p, dir, r) => { const P = [p, p.clone().addScaledVector(dir, .02)], x = wx + (sd < 0 ? -.045 : .02), z = pz + .15; suit(P, V3(x, sol(x, z) + r, z), 3); chute(P, x); return P; });
  }
  const bouts = cordages(L); boat.add(bouts); dk.lev = lev; dk.levM = leviers(lev);
  // trois écrans sur l'arceau, une seule image
  const [ye, ze, inc, ep, pe, le, he] = ecrans, s = troisCadrans(dk, [0, ye, ze], ep, pe, le, he, inc);
  K.pres.push(bouts, ...dk.levM, K.tv.gv.car, s.m); for (const o of [bouts, ...dk.levM, K.tv.gv.car, MOD.rouf.rouf]) o.userData.haut = true;   // rien de tout cela ne se voit d'en bas
  return [-1, 1].flatMap(sd => [[sd * px, 0, zb, .15, .165, .55], [sd * xv, 0, zv, .115, .05, .5], [sd * xm, 0, zm, .10, .05, .5]]);
}
const mLev = new THREE.Matrix4(), mLev2 = new THREE.Matrix4();
// Piano du ketch et de la goélette : même chemin, du pied de mât aux bloqueurs, puis chaque bout lové sur le rouf.
function pianoClassique(b, D, dk, L, q) {
  const F = MOD.rouf, [xm, zm, pm, xv, zv, pv, zq] = q, [px, pz, pk] = D.piano, r = .0058, { sorties } = uMat(b), lev = [], sol = (x, z) => surfY(b, x, z);
  const suit = (P, e, n) => { const a = P.at(-1); for (let k = 1; k <= n; k++) { const v = a.clone().lerp(e, k / n); if (k < n) v.y = Math.max(v.y, sol(v.x, v.z) + r + .001); P.push(v); } };
  for (const sd of [-1, 1]) {
    const glene = i => { const x = sd * (px + (i & 1 ? .57 : .30)), z = pz + (i < 2 ? .10 : -.17) - (b.twin ? .36 : b.multi ? .55 : 0); return V3(x, sol(x, z), z); };
    for (let i = 0; i < 4; i++) {
      const x = sd * (px - .085 + i * .055), y = sol(x, zq), xs = sd * (xm + (i - 1.5) * pm), xr = sd * (xv + (i - 1.5) * pv + .019), yc = sol(xs, zm) + .044, R = .022 + r, P = [V3().fromArray(sorties, ((sd < 0 ? 0 : 4) + i) * 3), V3(xs * .97, yc + .12, zm - R - .003)];
      for (let k = 0; k <= 4; k++) { const a = k / 4 * 1.5; P.push(V3(xs, yc - R * Math.sin(a), zm - R * Math.cos(a))); } suit(P, V3(xr, sol(xr, zv) + .016, zv - .012), 3); P.push(V3(xr, sol(xr, zv) + .016, zv + .012)); suit(P, V3(x, y + .022, zq - .094), 6); L.push([P, r, TEINTES[i]]);
      if (i) L.push([lover(b, V3(x, y + .020, zq + .092), V3(0, 0, 1), glene(i), r), r, TEINTES[i]]);
      lev.push({ sd, i, x, y: y + .043, z: zq - .060, a: Math.atan2(sol(x + .03, zq) - sol(x - .03, zq), .06), o: 0, vu: 9 });
    }
    const x = sd * (px - .085); dk.win[sd < 0 ? 'pB' : 'pT'] = mkWinch(sd < 0 ? 'pB' : 'pT', sd * px, sol(px, pz) + .0045, pz, pk, b, sd, V3(x, sol(x, zq) + .020, zq + .092), glene(0));
  }
  dk.lev = lev; dk.levM = leviers(lev); return [-1, 1].flatMap(sd => [[sd * px, 0, zq, .15, .165, .55], [sd * xv, 0, zv, .115, .05, .5], [sd * xm, 0, zm, .10, .05, .5]]);
}
// Les huit leviers des bloqueurs, en un seul objet par matière ; l'étiquette prend la couleur du bout.
const leviers = lev => {
  const F = MOD.rouf; F.levier.updateMatrix(); const Q = (F.levier.isMesh ? [F.levier] : F.levier.children).map(o => [o.geometry, o.material, o === F.levier ? o.matrix : (o.updateMatrix(), F.levier.matrix.clone().multiply(o.matrix))]);
  return Q.map(([g, mat, base]) => { const m = new THREE.InstancedMesh(g, mat, 8); m.userData.base = base; if (mat.name === 'etiquette') lev.forEach((l, i) => m.setColorAt(i, new THREE.Color(TEINTES[l.i]))); m.castShadow = m.receiveShadow = true; m.frustumCulled = false; boat.add(m); return m; });
};
// Trois écrans, une seule image. e : profondeur devant l'origine, pas, largeur, hauteur
function troisEcrans(dk, [x, y, z], e, pe, le, he, inc = 0) { const s = dk.inst = scr(960, 256, 1, 1), P = [], U = [], I = []; for (let i = 0; i < 3; i++) { for (const [u, v] of [[0, 0], [1, 0], [1, 1], [0, 1]]) { P.push((i - 1) * pe + (u - .5) * le, (v - .5) * he, e); U.push((i + u) / 3, v); } I.push(...[0, 1, 2, 0, 2, 3].map(k => k + i * 4)); } s.m.geometry = bg(P, U, I); s.m.position.set(x, y, z); s.m.rotation.x = -inc; boat.add(s.m); dk.scr.push(s); return s; }
function majLeviers(dk) {
  let bouge = false; dk.lev.forEach((l, i) => { if (Math.abs(l.o - l.vu) < .001) return; l.vu = l.o; bouge = true; mLev.makeRotationZ(l.a).setPosition(l.x, l.y, l.z).multiply(mLev2.makeRotationX(-l.o * 1.95)); for (const m of dk.levM) m.setMatrixAt(i, mLev2.multiplyMatrices(mLev, m.userData.base)); }); if (bouge) for (const m of dk.levM) m.instanceMatrix.needsUpdate = true;
}
function buildDeck(b) {
  const D = DECK[b.id], M = new Mesher(), S2 = new Mesher(), dk = K.deck = { win: {}, scr: [], fend: [] }, zt = t => b.zs - b.L * t, tz = z => (b.zs - z) / b.L, q = Math.max(1, b.L / 8); K.tv = {}; K.carZ = D.carz; const metal = b.id === 'goelette' ? '#c79a55' : '#cfd6d9';
  // barres d'écoute et leurs chariots
  const neuf = b.id === 'croiseur', fait = MOD[b.id]; let sombres = []; if (neuf) { const [y, z, h] = MOD.rouf.rouf.userData.rail, car = new THREE.Group(); car.add(MOD.rouf.chariot); boat.add(car); K.tv.gv = { e: D.tv.gv[0], w: D.tv.gv[1], y: y + h, z, h, car }; } else for (const [k, [e, w]] of Object.entries(D.tv)) { const s = b.sails.find(s => s.k === k), z = b.masts[s.m].z + e, y = b.dinghy ? .47 : fait[b.id].userData['rail_' + k]?.[0] ?? .483, car = new THREE.Group(); if (!b.dinghy) { car.add(fait.chariot.clone()); boat.add(car); } K.tv[k] = { e, w, y, z, car }; }
  // rails et chariots de foc
  if (b.dinghy) return buildStations(b, D);                                      // tout le reste est dans blender/deriveur.py
    // winchs d'écoute sur les hiloires
  const [wx, wz, wk] = D.win; for (const sd of [-1, 1]) { const x = sd * (D.wx ?? halfB(b, tz(wz)) - wx), y = surfY(b, x, wz) + .005; const cz = V3(x - sd * .4, 0, wz + .36); cz.y = surfY(b, cz.x, cz.z); dk.win[sd < 0 ? 'gB' : 'gT'] = mkWinch(sd < 0 ? 'gB' : 'gT', x, y, wz, wk, b, sd, pointF(b, sd, D.carz), cz); }
  // étrave : tambour d'enrouleur, davier, ancre, guindeau
  const [[j0, j1], [j2, j3]] = b.stay, by = surfY(b, 0, j1), filer = []; if (neuf) {
    const { bosse: q, tambour: t } = MOD.pont.pont.userData, f = new THREE.Group(), a = new THREE.Group(); f.position.set(...t); f.quaternion.setFromUnitVectors(UP, V3(0, j2 - j0, j3 - j1).normalize()); f.add(dk.furl = MOD.pont.tambour); a.add(dk.anchor = MOD.pont.ancre); boat.add(f, a); K.pres.push(f, a); f.userData.haut = a.userData.haut = true;
    const P = [V3(-.07, t[1] + .05, t[2] + .02)]; for (let i = 0; i < q.length; i += 3) P.push(V3(q[i], q[i + 1], q[i + 2])); filer.push([P.flatMap((p, i) => i ? [P[i - 1].clone().lerp(p, .02), P[i - 1].clone().lerp(p, .98), p] : [p]), .0045, '#2c6f9e']);
  } else if (b.L > 8) {                                                         // ketch et goélette : tambour du croiseur, un peu plus gros, et sa bosse qui file le long du bord
    const f = new THREE.Group(); f.position.set(0, j0 + .02, j1 + .01); f.scale.setScalar(1.25); f.quaternion.setFromUnitVectors(UP, V3(0, j2 - j0, j3 - j1).normalize()); f.add(dk.furl = MOD.pont.tambour); dk.anchor = fait.ancre || new THREE.Group(); boat.add(f, dk.anchor); if (!b.multi) for (const x of [-.02, .02]) M.bar(V3(x, by - .02, j1 + .03), V3(x * .6, j0 + .03, j1 + .01), .007, metal);
    if (b.race) {                                                                 // la bosse court sur le pont, longe le toit et arrive à l'hiloire
      const P = [V3(-.09, j0 + .08, j1 + .03)]; for (const [x, z, h] of b.multi ? [[-.50, -8.6, .03], [-.78, -5.6, .03], [-.92, -2.4, .03], [-.95, .3, .03], [-.96, 3.7, .03], [-1.12, 4.55, .05], [-1.24, 4.95, .05], [-1.24, 5.25, .02]] : [[-1.02, -6.0, .03], [-1.12, -3.2, .03], [-1.66, .6, .03], [-1.66, 4.3, .03], [-1.50, 4.55, .06], [-1.33, 4.72, .02]]) { const a = P.at(-1).clone(), p = V3(x, surfY(b, x, z) + h, z), n = Math.ceil(a.distanceTo(p) / .5); for (let i = 1; i <= n; i++) { const e = a.clone().lerp(p, i / n); e.y = Math.max(e.y, surfY(b, e.x, e.z) + .012); P.push(e); } if (h === .03) M.add(box, '#14191c', T(p.x, p.y - .012, p.z, .030, .040, .044)); }
      filer.push([P.concat(lover(b, P.at(-1), V3(-.4, 0, 1).normalize(), b.multi ? V3(-1.05, surfY(b, -1.05, 5.75), 5.75) : V3(-1.98, surfY(b, -1.98, 5.2), 5.2), .0062).slice(1)), .0062, '#2c6f9e']);
    } else if (b.multi) {                                                         // la bosse suit la poutre, le pied du rouf, puis monte au poste de barre
      const P = [V3(-.09, j0 + .08, j1 + .03)], c = '#2c6f9e', V = [[-1.98, 1.99, -6.18], [-2.42, 2.00, -5.2], [-2.52, 2.00, -3.3], [-2.80, 1.95, -2.2], [-2.80, 1.90, .90], [-2.775, 3.02, 1.30], [-2.60, 3.145, 1.40], [-2.02, 3.16, 1.52], [-1.90, 3.70, 1.56], [-1.72, 3.75, 1.58], [-1.54, 3.72, 1.62]].map(q => V3(...q));
      for (const p of V) { const a = P.at(-1).clone(); P.push(a.clone().lerp(p, .02), a.clone().lerp(p, .98), p); } for (const i of [0, 1, 2, 3, 4]) { const p = V[i]; M.add(box, '#14191c', T(p.x + .006, p.y - .012, p.z, .016, .044, .040)); }
      const x = -1.25; filer.push([P.concat(lover(b, P.at(-1), V3(1, -.5, .3).normalize(), V3(x, surfY(b, x, 1.95), 1.95), .0062).slice(1)), .0062, c]);
    } else { const go = b.id === 'goelette', P = [V3(-.09, j0 + .08, j1 + .03)], bord = t => { const x = halfB(b, t) - (go ? .125 : .068); return V3(-x, go ? surfY(b, x, zt(t)) + .11 : sheerB(b, t) + .108, zt(t)); }, t0 = tz(j1) - .035, t1 = tz(wz + .1); for (let i = 0; i <= 12; i++) { const p = bord(lerp(t0, t1, i / 12)); if (i && i < 12) P.push(P.at(-1).clone().lerp(p, .985)); P.push(p); if (!(i % 2)) { M.add(box, '#14191c', T(p.x + .010, p.y - .004, p.z, .012, .040, .030)); M.bar(V3(p.x + .012, p.y - (go ? .11 : .05), p.z), V3(p.x + .012, p.y, p.z), .006, metal); } }
    const x = -(halfB(b, tz(wz + .62)) - .24); filer.push([P.concat(lover(b, P.at(-1), V3(0, -.3, 1).normalize(), V3(x, surfY(b, x, wz + .62), wz + .62), .0062).slice(1)), .0062, '#2c6f9e']); } }
  if (fait?.moteur) { const m = dk.mot = fait.moteur; m.position.set(...fait[b.id].userData.chaise); boat.add(m); }   // hors-bord : relevé sous voile
  // piano : bloqueurs, winchs de rouf et bouts ramenés du pied de mât
  if (neuf) sombres = piano(b, D, dk, filer); else if (D.piano) { const { piano: p, ecrans: [x, y, z, pe, le, he] } = fait[b.id].userData; sombres = pianoClassique(b, D, dk, filer, p); boat.add(cordages(filer)); if (!K.pb?.nav) (b.race ? troisEcrans : troisCadrans)(dk, [x, y, z], .002, pe, le, he);
  } else if (b.motor) { M.add(box, '#23292d', T(0, 1.32, b.masts[0].z + .05, .33, .18, .04)); deuxCadrans(dk, 0, 1.32, b.masts[0].z + .075, .3, .15); }
  // poste de barre : compas, tableau du moteur, traceur (leçons seulement), manettes. Le plan vient de blender/barre.py.
  if (b.wheel) { const fl = b.co[2], pb = K.pb, au = q => V3(q[0], fl + q[1], b.wz + q[2]), wood = b.id === 'goelette'; const co = dk.comp = new THREE.Group(); co.position.copy(au(pb.comp)); boat.add(co); const ca = canvasTex(256, 256, (c, w) => { c.fillStyle = '#0c1216'; c.fillRect(0, 0, w, w); c.translate(w / 2, w / 2); for (let i = 0; i < 72; i++) { c.save(); c.rotate(i * 5 * RAD); c.fillStyle = '#f4f1e8'; c.fillRect(-1, -120, i % 6 ? 1.6 : 3, i % 6 ? 9 : 17); c.restore(); } c.fillStyle = '#f4f1e8'; c.font = '700 40px sans-serif'; c.textAlign = 'center';['N', 'E', 'S', 'O'].forEach((s, i) => { c.save(); c.rotate(i * Math.PI / 2); c.fillStyle = i ? '#f4f1e8' : '#ff6a4d'; c.fillText(s, 0, -66); c.restore(); }); }); const card = dk.card = add(new THREE.CircleGeometry(.088, 32), new THREE.MeshBasicMaterial({ map: ca }), co); card.rotation.x = -Math.PI / 2; card.position.y = .035; const lb = add(box, new THREE.MeshBasicMaterial({ color: '#ffd23c' }), co); lb.scale.set(.005, .02, .02); lb.position.set(0, .045, -.082); const dome = add(new THREE.SphereGeometry(.094, 24, 12, 0, 7, 0, 1.3), new THREE.MeshPhysicalMaterial({ color: '#ffffff', transparent: true, opacity: .16, roughness: .02, clearcoat: 1 }), co); dome.position.y = .02; dome.castShadow = false;
    cadransMoteur(dk, pb, au(pb.tab)); if (pb.nav) { const [pe, y, r] = pb.nav, [, , , t, e] = pb.tab, o = au(pb.tab); troisCadrans(dk, [0, o.y + y * Math.cos(t), o.z - y * Math.sin(t)], e + .003, pe, r * 2.06, r * 2.06, t, true); }
    const tr = dk.trac = new THREE.Group(), s2 = scr(512, 384, .270, .202); tr.position.copy(au(pb.ecran)); tr.rotation.set(-pb.ecran[3], pb.ecran[4], 0, 'YXZ'); s2.m.position.z = .0012; tr.add(MOD.barre.traceur, s2.m); boat.add(tr); dk.plot = s2; dk.scr.push(s2);
    [dk.thr, dk.thr2] = pb.thr.map((q, i) => { const g = new THREE.Group(); g.position.copy(au(q)); boat.add(g); const m = wood || i ? MOD.barre.levier.clone() : b.twin ? MOD.barre.levier : MOD.barre.manette; g.add(m); if (wood) { m.traverse(o => { if (o.isMesh) o.material = mBronze; }); link(add(cyl, mBronze, boat), au([q[0] - .11, q[1], q[2]]), au([q[0] + .03, q[1], q[2]]), .042); } return g; }); }
  // Bateaux de course, à la barre franche : la manette des gaz sort d'un petit boîtier de carbone posé sur l'hiloire, à portée du barreur.
  else if (b.race) { const [x, y, z] = { imoca: [1.19, 1.53, 4.62], trimaran: [1.47, 1.95, 6.24] }[b.id], g = dk.thr = new THREE.Group(), m = new THREE.Group().add(MOD.barre.manette.clone()); M.add(box, '#1b1f22', T(x, y + .055, z, .075, .12, .15)); M.add(box, '#2b3135', T(x, y + .004, z, .11, .012, .19)); m.scale.x = -1; g.add(m); g.position.set(x - .055, y + .075, z); boat.add(g); }
  // pare-battages, au port seulement
  if (b.L > 8) {
    for (const sd of [-1, 1]) for (const t of [.2, .4, .6]) { const m = add(new THREE.CapsuleGeometry(.11 * Math.sqrt(q), .42, 6, 14), std(b.id === 'goelette' ? '#e9dcb8' : '#2b4d6b', .5)); m.position.set(sd * (halfB(b, t) + .1), b.multi?.tri ? .62 : sheerB(b, t) - .45, zt(t)); dk.fend.push(m); } }
  ombres(b, Object.values(dk.win).map(w => [w.p.x, 0, w.p.z, .137 * w.k * KV, .137 * w.k * KV, .62]).concat(sombres));
  add(M.geo(), std('#ffffff', .36, .35, { vertexColors: true, side: THREE.DoubleSide })); add(S2.geo(), std('#ffffff', .85, 0, { vertexColors: true, side: THREE.DoubleSide })); buildStations(b, D);
}
// ----- écrans en direct -----
let scrT = 0; const LCD = '#0b1c22';
function drawInst(dk) {
  const { c, g, t } = dk.inst, w = c.width, h = c.height, n = dk.small ? 2 : 3, cw = w / n, f = cw / 256; g.fillStyle = LCD; g.fillRect(0, 0, w, h); const cell = (i, lab, val, u, col = '#e9fbff') => { const x = i * cw; g.fillStyle = 'rgba(160,220,235,.12)'; g.fillRect(x + 6, 6, cw - 12, h - 12); g.textAlign = 'left'; g.fillStyle = '#7fd0e4'; g.font = `600 ${32 * f}px "Barlow Condensed",sans-serif`; g.fillText(lab, x + 20, 46); g.textAlign = 'right'; g.fillText(u, x + cw - 20, h - 24); g.fillStyle = col; g.textAlign = 'center'; g.font = `700 ${124 * f}px "Barlow Condensed","Arial Narrow",sans-serif`; g.fillText(val, x + cw / 2, h * (.66 + .04 * f)); };
  cell(0, 'VITESSE', fr(Math.max(0, S.u * KN), 1), 'nds'); if (dk.small) cell(1, 'CAP', fr((S.psi / RAD + 360) % 360), '°'); else { cell(1, 'FOND', fr(Math.max(0, S.depth), S.depth < 20 ? 1 : 0), 'm', S.depth < B.draft + 1 ? '#ff7a5e' : undefined); const x = cw * 2.5, y = h * .53, r = h * .4; g.fillStyle = 'rgba(160,220,235,.12)'; g.fillRect(cw * 2 + 6, 6, cw - 12, h - 12); g.save(); g.translate(x, y); g.lineWidth = 9; for (const [a, b2, col] of [[-60, -20, '#ff5a40'], [20, 60, '#2fd191']]) { g.strokeStyle = col; g.beginPath(); g.arc(0, 0, r, (a - 90) * RAD, (b2 - 90) * RAD); g.stroke(); } g.lineWidth = 2; g.strokeStyle = '#7fd0e4'; g.beginPath(); g.arc(0, 0, r, 0, 7); g.stroke(); g.save(); g.rotate(S.awa); g.fillStyle = '#ffd23c'; g.beginPath(); g.moveTo(0, -r + 6); g.lineTo(12, -r + 42); g.lineTo(-12, -r + 42); g.fill(); g.restore(); g.fillStyle = '#e9fbff'; g.textAlign = 'center'; g.font = '700 66px "Barlow Condensed",sans-serif'; g.fillText(fr(S.aws * KN), 0, 18); g.font = '600 24px "Barlow Condensed",sans-serif'; g.fillStyle = '#7fd0e4'; g.fillText('nds app.', 0, 48); g.restore(); } t.needsUpdate = true;
}
function drawPlot(dk) {
  const { c, g, t } = dk.plot, w = c.width, h = c.height; if (sansGps()) { g.fillStyle = '#0a1d24'; g.fillRect(0, 0, w, h); g.fillStyle = '#ffb648'; police(g, w * .085); g.textAlign = 'center'; g.fillText('Pas de position GPS', w / 2, h / 2); return void (t.needsUpdate = true); }
  carteSur(g, w, h, { x: S.x, z: S.z, k: B.trk = -H(S.x, S.z) > (B.trk === .3 ? 24 : 34) ? .3 : .87 }, { bord: 1, e: w / 420, cy: h * .57 });
  g.fillStyle = 'rgba(8,36,45,.88)'; g.fillRect(0, 0, w, 58); g.fillStyle = '#fff'; g.font = '600 32px "Barlow Condensed",sans-serif'; g.textAlign = 'left'; g.fillText(`Fond ${fr(S.sog * KN, 1)} nds`, 14, 40); g.textAlign = 'right'; g.fillText(`Route ${fr((S.cog / RAD + 360) % 360)}°`, w - 14, 40); t.needsUpdate = true;
}
function updDeck(t) {
  const dk = K.deck; if (!dk || !dk.win) return; const fo = sail('foc'), lee = -S.side * (fo.back ? -1 : 1);
  for (const w of Object.values(dk.win)) {
    const g = w.id[0] === 'g', act = g && w.side === lee; if (g) { const v = fo.sheet; if (act && w.v != null) { w.a -= (v - w.v) * 34; if (!ST.id) w.sens = 1; } w.v = v; }
    // cliquet : le tambour et la manivelle n'avancent qu'en bordant ; en choquant, le bout glisse sur le tambour arrêté
    const da = w.a - w.a0; w.a0 = w.a; w.dr += da * .45; if (da < 0) { w.t += da * .45; w.hr += (ST.id ? da : Math.max(da, -.16)) * w.sens; } w.d.rotation.y = w.t; w.m.defiler(w.dr * 1.74);
    const here = ST.id && ST.w === w.id, charge = act ? areaOf(fo) > .3 : !g; w.h.visible = here || (act && !ST.id); w.h.rotation.y = w.hr + (here ? 0 : 1.2); w.pg.rotation.y = -w.hr;
    const pres = !CAB.ded && w.g.getWorldPosition(vPres).distanceTo(cam.position) < 2.7; for (const o of w.pres) o.visible = pres; w.loin.material = pres ? mFantome : w.lm; w.lb.visible = !pres; if (g) tourMordu(w, pres && !!BT['foc' + w.id[1]]?.sp);   // de loin, la version légère
    w.bouts.forEach((o, i) => { o.visible = pres && charge === !i; if (o.userData.suite) o.userData.suite.visible = charge === !i; });
  }
  if (dk.furl) dk.furl.rotation.y = fo.furl * 60; if (dk.anchor) dk.anchor.visible = BD.on ? BD.anc.L < 1.2 : S.lines[0]?.t !== 'ancre'; if (dk.card) { dk.card.rotation.z = S.psi; dk.comp.rotation.set(-pose.p * .7, 0, (S.phi + pose.r) * .75); } if (dk.thr) dk.thr.rotation.x = -clamp(S.gas - S.gd, -1, 1) * .85; if (dk.thr2) dk.thr2.rotation.x = -clamp(S.gas + S.gd, -1, 1) * .85; const fv = S.lines[0]?.t === 'amarre' || inPort(S.x, S.z) > .4; dk.fend.forEach((f, i) => { f.visible = BD.on ? !!BD.pb[i < dk.fend.length / 2 ? 0 : 1] : fv; }); if (dk.mot) { const o = (BD.on ? BD.mot[0].bas : S.on || fv) ? 0 : -.96; dk.mot.rotation.x += (o - dk.mot.rotation.x) * .04; }
  if (dk.lev) for (const l of dk.lev) { const k = l.sd < 0 ? ['dr', 'r1', 'r2', 'bo'][l.i] : ['gvs', 'hb', BD.on && 'drg', BD.on && 'bal'][l.i], op = k && BT[k] && !BT[k].f; l.o += ((op ? 1 : 0) - l.o) * .15; if (l.m) { l.m.rotation.x = l.o * 1.1; l.m.position.y = l.y + l.o * .055; l.m.position.z = l.z + l.o * .04; } }
  if (dk.levM) majLeviers(dk);
  if ((scrT -= 1 / 60) < 0) { scrT = .28; if (dk.inst && !dk.aig) drawInst(dk); if (dk.plot && !(BD.on && dk.trac)) drawPlot(dk); } if (dk.trac) dk.trac.visible = !BD.on; majAiguilles(dk, 1 / 60);
}
// ===== Postes de manœuvre =====
const ST = { id: null, w: null, rope: null, list: [], hold: 0, msg: '', mT: 0 };
const pianoAim = P => { if (P.id !== 'piano' || !K.deck.win[ST.w]) return [P.e, P.g]; const w = K.deck.win[ST.w].p, l = K.deck.lev?.find(q => q.sd === (ST.w === 'pB' ? -1 : 1) && q.i === ST.rope?.lev); return l ? [V3(l.x * .86, l.y + .78, l.z + .52), V3(l.x * .98, l.y + .06, l.z - .02)] : [V3(w.x * .42, P.e.y - .12, P.e.z), V3(w.x * .86, P.g.y, P.g.z + .1)]; };   // on regarde le levier du bout en main
const force = s => hyp(s.fx, s.fs), lvl = r => Math.sqrt(1 - .27 * r);
function gvState() { const s = sail('gv'); if (s.h == null) { s.r1 = s.reef >= .9 ? 1 : 0; s.r2 = s.reef >= 1.9 ? 1 : 0; s.h = lvl(s.reef) * s.up; } return s; }
function gvApply() { const s = sail('gv'); let rf = Math.max(s.h <= lvl(1) + .04 || s.reef >= 1 ? s.r1 : 0, s.r2 * 2 * (s.h <= lvl(2) + .04 || s.reef > 1.5 ? 1 : 0)) * 1; if (BD.on && BD.F.croc) rf = BD.croc === 2 ? 2 * s.r2 : BD.croc ? s.r1 : 0; s.reef = s.reefT = rf; s.up = s.upT = clamp(s.h / lvl(rf), 0, 1); }
const ROPES = {
  focB: { n: 'Écoute bâbord', side: -1 }, focT: { n: 'Écoute tribord', side: 1 },
  furl: { n: 'Bosse d’enrouleur', tenue: 'taquet', libre: () => clamp(force(sail('foc')) / 1400, .05, 1) * .5, get: () => 1 - sail('foc').furl, set(v) { const s = sail('foc'); s.furl = s.furlT = clamp(1 - v, 0, 1); }, load: () => 70 + force(sail('foc')) * (sail('foc').sheet > .3 ? .5 : .12), sp: .3, tr: .05, why: 'Trop de charge : choque d’abord l’écoute du génois, pour qu’il se vide.' },
  gvs: { n: 'Écoute de GV', tenue: 'bloqueur', lev: 0, w: 'pT', get: () => sail('gv').sheet, set(v) { const s = sail('gv'); s.man = true; s.sheet = v; }, load: () => force(sail('gv')) * .22 * (.4 + .6 * sail('gv').sheet), sp: .3, tr: .045, why: 'Trop de charge : prends la manivelle, ou lofe un instant.' },
  dr: { n: 'Drisse de GV', tenue: 'bloqueur', pal: 2, coince: 'La drisse est libre, mais la voile reste plaquée sur le gréement : choque l’écoute, ou lofe.', libre() { const s = sail('gv'), p = areaOf(s) * 8.5 + 60; return clamp(1.15 - .13 * force(s) / p, 0, 1) * .26; }, lev: 0, w: 'pB', get: () => gvState().h, set(v) { const s = gvState(); const m = hautMax(); if (v > m) { v = m; if (m < 1) note('Le ris retient la voile : la drisse est étarquée.'); } s.h = Math.max(0, v); gvApply(); }, load() { const s = gvState(), m = hautMax(); return 90 + B.SA * 1.2 + (s.sheet > .4 ? force(s) * .3 : force(s) * .04) + 1300 * smooth(m - .05, m, s.h) * (B.L / 10); }, sp: .16, tr: .03, why: 'Trop dur : la voile porte. Choque l’écoute de GV, ou mets-toi plus près du vent.' },
  r1: { n: 'Bosse de ris 1', tenue: 'bloqueur', pal: 2, lev: 1, w: 'pB', get: () => gvState().r1, set(v) { gvState().r1 = clamp(v, 0, 1); gvApply(); }, load() { const s = gvState(); return s.h > lvl(1) + .04 ? 1e6 : 110 + force(s) * (s.sheet > .4 ? .35 : .05) + 1200 * smooth(.8, 1, s.r1) * (B.L / 10); }, sp: .3, tr: .06, why: () => gvState().h > lvl(1) + .04 ? 'Mollis d’abord la drisse : la voile doit descendre jusqu’au ris.' : 'Trop de charge : choque l’écoute de GV.' },
  r2: { n: 'Bosse de ris 2', tenue: 'bloqueur', pal: 2, lev: 2, w: 'pB', get: () => gvState().r2, set(v) { gvState().r2 = clamp(v, 0, 1); gvApply(); }, load() { const s = gvState(); return s.h > lvl(2) + .04 ? 1e6 : 110 + force(s) * (s.sheet > .4 ? .35 : .05) + 1200 * smooth(.8, 1, s.r2) * (B.L / 10); }, sp: .3, tr: .06, why: () => gvState().h > lvl(2) + .04 ? 'Mollis d’abord la drisse : la voile doit descendre jusqu’au ris.' : 'Trop de charge : choque l’écoute de GV.' },
  bo: { n: 'Bordure', tenue: 'bloqueur', pal: 4, lev: 3, w: 'pB', zone: () => boIdeal(), get: () => sail('gv').bo ?? boIdeal(), set(v) { sail('gv').bo = clamp(v, 0, 1); }, load: () => 40 + force(sail('gv')) * (sail('gv').sheet > .35 ? .3 : .06) * (.3 + .7 * (sail('gv').bo ?? boIdeal())), sp: .5, tr: .08, why: 'Trop de charge : choque un peu l’écoute de GV pour aplatir la voile.' },
  hb: { n: 'Hale-bas', tenue: 'bloqueur', pal: 8, lev: 1, w: 'pT', zone: () => hbIdeal(), get: () => sail('gv').hb ?? hbIdeal(), set(v) { sail('gv').hb = clamp(v, 0, 1); }, load: () => 40 + force(sail('gv')) * .45 * (sail('gv').hb ?? hbIdeal()), sp: .5, tr: .08, why: 'Trop de charge : choque l’écoute de GV, la bôme descendra.' },
  chain: { n: 'Chaîne d’ancre', tenue: 'frein', libre: () => .05, get: () => S.lines[0]?.t === 'ancre' ? 1 - S.lines[0].L / 60 : 1, set(v) { const l = S.lines[0]; if (l?.t !== 'ancre') return note('Pas d’ancre au fond.'); l.L = clamp((1 - v) * 60, 4, 60); if (l.L < S.depth + 1.5 && v > .5) { S.lines = []; note('Ancre à poste.'); } }, load: () => 200, sp: .06, tr: .02, why: '' },
};
for (const k of ['focB', 'focT']) Object.assign(ROPES[k], { tenue: 'winch', get: () => sail('foc').sheet, set(v) { const s = sail('foc'); if (this.side !== leeW()) return note(s.back ? 'Le foc est à contre sur l’autre winch : largue-le là-bas.' : 'Écoute au vent : elle est molle. Le winch chargé est de l’autre côté.'); s.man = true; s.sheet = v; if (s.back && v < .55) freeJib(); }, load: () => force(sail('foc')) * .55 * (.35 + .65 * sail('foc').sheet), sp: .34, tr: .04, why: 'Trop dur à la main : tourne la manivelle.' });
const leeW = () => -S.side * (sail('foc').back ? -1 : 1), note = t => { ST.msg = constat(t); ST.mT = 3.2; }, freeJib = () => { const s = sail('foc'); s.back = false; s.stuck = 0; s.sheet = Math.min(s.sheet, .25); };
function buildStations(b, D) {
  const L = [{ id: 'barre', n: 'Barre' }], w = K.deck.win || {}; if (w.gB) for (const [id, n, r] of [['gB', 'Winch bâbord', ['focB']], ['gT', 'Winch tribord', ['focT']]]) { const p = w[id].p, s = w[id].side; L.push({ id, n, w: id, r: id === 'gB' && b.L > 8 ? [...r, 'furl'] : r, e: V3(p.x - s * .34, p.y + .66, p.z + .56), g: V3(p.x + s * .06, p.y + .12, p.z - .28) }); }
  if (w.pB) { const p = w.pB.p; L.push({ id: 'piano', n: 'Piano', w: 'pB', r: ['dr', 'r1', 'r2', 'bo', 'gvs', 'hb'], e: b.multi ? V3(-.06, p.y + 1.05, p.z + .42) : V3(-.06, p.y + .86, p.z + .3), g: V3(-.05, p.y + .02, p.z - .5) }); }
  if (b.L > 8 && !b.race) L.push({ id: 'etrave', n: 'Étrave', r: ['chain'], e: V3(-.38, surfY(b, 0, b.zb + b.L * .16) + 1.25, b.zb + b.L * .215), g: V3(.05, surfY(b, 0, b.zb + 1) + .25, b.zb + .5) }); if (b.L < 8) { const m = b.masts[0], y = b.dinghy ? .45 : m.y; L.push({ id: 'mat', n: 'Pied de mât', r: ['dr', 'r1', 'bo', 'hb'], e: V3(.40, y + 1.0, m.z + 1.05), g: V3(0, y + .28, m.z + .05) }); } ST.list = L; ST.id = null; ST.rope = null;
}
function goPost(id) {
  const p = ST.list.find(q => q.id === id); if (!p) return; ST.id = id === 'barre' ? null : id; C.az = -.62; C.el = .16; ST.post = p; if (ST.id) { ST.rope = pickRope(p); ST.w = p.id === 'mat' ? null : ST.rope.w || p.w; if (S.auto == null) { S.auto = S.psi; ST.pil = true; } if (id === 'piano' || id === 'mat') delete sail('gv').h; } else { ST.rope = null; ST.w = null; if (ST.pil) { S.auto = null; ST.pil = false; } } O.cam = 1; if (!ST.id) { ST.ce = ST.cg = null; C.init = false; } else if (!ST.ce) { ST.ce = V3(0, (B.wheel ? B.co[2] + 1.75 : B.sit[2] + .78), B.hz); ST.cg = ST.ce.clone().add(V3(0, -.1, -1)); } posts();
}
const pickRope = p => { const k = p.id === 'gB' && G.want === 'furl' ? 'furl' : p.r[0]; return Object.assign(ROPES[k], { k }); };
