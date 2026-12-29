// ===== Le gréement vu de près =====
// Câbles à leur vraie grosseur, mât et bôme du croiseur (blender/mat.py), coulisseaux, points d'écoute, bosses de ris, lazy-bag et lazy-jacks.

// ----- câbles -----
// Un hauban de 8 mm fait moins d'un pixel à dix mètres : le shader ne le laisse jamais descendre sous cette largeur, et de près on voit les torons.
// aR : rayon vrai. La géométrie ne porte que l'axe et la direction du rayon.
const uPxC = { value: .002 }, uHC = { value: 4.6 };
const mCable = std('#ffffff', .32, .8, { vertexColors: true }), mOmbreCable = new THREE.MeshDepthMaterial({ side: THREE.DoubleSide }); mCable.userData.garde = true;
mCable.onBeforeCompile = s => {
  s.uniforms.uPx = uPxC; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float aR; attribute vec2 aT; uniform float uPx; varying vec2 vT;').replace('#include <begin_vertex>', 'vec3 transformed=position; { float d=distance(cameraPosition,(modelMatrix*vec4(position,1.)).xyz); transformed+=normal*max(aR,d*uPx); vT=aT; }');
  s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vT;').replace('#include <color_fragment>', '#include <color_fragment>\n { float p=12.*(vT.x+vT.y/.09), w=fwidth(p); diffuseColor.rgb*=mix(.84,.45+.55*abs(sin(PI*p)),clamp(1.3-w*1.8,0.,1.)); }');
}; mCable.customProgramCacheKey = () => 'cable';
// Loin de ce qu'il ombre, un câble ne fait qu'un flou invisible : le soleil n'est pas un point. Seul son pied porte une ombre.
mOmbreCable.onBeforeCompile = s => { s.uniforms.uH = uHC; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float aR; varying float vHc;').replace('#include <begin_vertex>', 'vec3 transformed=position+normal*max(aR,.0085); vHc=position.y;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uH; varying float vHc;').replace('void main() {', 'void main() { if(vHc>uH) discard;'); };
// Même idée pour les écoutes : dans la carte d'ombre, un bout plus fin qu'un texel ferait des pointillés.
const mOmbreBout = new THREE.MeshDepthMaterial({ side: THREE.DoubleSide }); mOmbreBout.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <begin_vertex>', 'vec3 transformed=position+normal*.0035;'); };
function monterCables(b, L) {
  const p = [], n = [], c = [], r = [], t = [], I = [], K = 7, k = new THREE.Color(), d = V3(), u = V3(), v = V3(), e = V3();
  for (const [a, z, ray, col] of L) {
    d.subVectors(z, a); const l = d.length(), N = Math.max(1, Math.ceil(l / 1.3)); d.divideScalar(l); u.set(Math.abs(d.x) < .8 ? 1 : 0, 0, Math.abs(d.x) < .8 ? 0 : 1); u.addScaledVector(d, -u.dot(d)).normalize(); v.crossVectors(d, u); k.set(col);
    for (let i = 0; i <= N; i++) for (let j = 0; j <= K; j++) { const q = j / K * 2 * Math.PI, o = p.length / 3; e.copy(u).multiplyScalar(Math.cos(q)).addScaledVector(v, Math.sin(q)); p.push(a.x + d.x * l * i / N, a.y + d.y * l * i / N, a.z + d.z * l * i / N); n.push(e.x, e.y, e.z); c.push(k.r, k.g, k.b); r.push(ray); t.push(j / K, l * i / N); if (i && j < K) I.push(o - K - 1, o - K, o, o, o - K, o + 1); }
  }
  const g = new THREE.BufferGeometry(); for (const [m, a, s] of [['position', p, 3], ['normal', n, 3], ['color', c, 3], ['aR', r, 1], ['aT', t, 2]]) g.setAttribute(m, new THREE.Float32BufferAttribute(a, s)); g.setIndex(I); const o = add(g, mCable); o.customDepthMaterial = mOmbreCable; uHC.value = sheerB(b, .5) + 3.4; return o;
}

// ----- mât et bôme du croiseur -----
const couches = (o, ...l) => o.traverse(q => { q.layers.set(0); for (const n of l) q.layers.enable(n); });
function monterMat() { const { espar, ferrures } = MOD.mat; boat.add(espar, ferrures); K.ferr = ferrures; ferrures.userData.haut = espar.userData.haut = true; espar.traverse(o => { if (o.isMesh) o.castShadow = o.material.name === 'alu'; }); ferrures.traverse(o => { if (o.isMesh) o.castShadow = false; }); }
function bomeCroiseur() { const g = new THREE.Group(), o = MOD.mat.bome; g.add(o); g.bas = o.userData.bas; o.traverse(q => { if (q.isMesh) q.castShadow = q.material.name === 'alu'; }); return g; }

// ----- ce qui tient la grand-voile du croiseur -----
const NCO = 16, NVX = 12, LBAG = 3.86, ZBAG = .13;
const gCoul = (() => { let g; return () => { if (g) return g; const M = new Mesher(), a = new THREE.TorusGeometry(.0105, .0036, 6, 14); a.rotateY(Math.PI / 2); M.add(box, '#15181a', T(0, 0, -.045, .0085, .046, .016)); M.add(box, '#15181a', T(0, 0, -.031, .005, .030, .016)); for (const x of [-.0030, .0030]) M.add(box, '#e6e4dc', T(x, 0, .000, .0016, .024, .058)); M.add(a, '#c9d0d3', T(0, 0, .024)); g = M.geo(); g.userData.garde = true; return g; }; })();
const gAnneau = (() => { let g; return () => { if (g) return g; const M = new Mesher(), a = new THREE.TorusGeometry(.021, .0062, 8, 20); a.rotateY(Math.PI / 2); M.add(a, '#cfd6d9', T(0, 0, 0)); g = M.geo(); g.userData.garde = true; return g; }; })();
const mFerr = std('#ffffff', .34, .3, { vertexColors: true }); mFerr.userData.garde = true;
function voileBord(k, bo) {
  const c = new THREE.InstancedMesh(gCoul(), mFerr, NCO); c.frustumCulled = false; c.castShadow = false; boat.add(c);
  const M = new Mesher(), an = new THREE.TorusGeometry(.020, .0062, 8, 18); an.rotateY(Math.PI / 2); M.add(an, '#cfd6d9', T(0, .045, -.05)); for (const x of [-.0045, .0045]) M.add(box, '#e6e4dc', T(x, .010, -.05, .0022, .074, .036)); M.add(box, '#e6e4dc', T(0, .066, -.05, .011, .0022, .036)); const e = add(M.geo(), mFerr); e.castShadow = false;
  const sac = new THREE.Group(); bo.add(sac); const vb = { c, e, sac, f: 0, o: -1, h: -1, bag: nappeBord(26, 26, 0), pli: nappeBord(24, 30, 1.4), up: -1, ry: -1, a: 0 };
  vb.mb = add(vb.bag.g, sacTissu(k.d), sac); vb.mp = add(vb.pli.g, new THREE.MeshStandardMaterial({ color: B.c.sail, roughness: .7, side: THREE.DoubleSide }), sac); vb.mb.frustumCulled = vb.mp.frustumCulled = false; vb.v = new Vifs(NVX); vb.v.m.castShadow = false; for (let i = 0; i < NVX; i++) vb.v.teinte(i, i < 2 ? TEINTES[1] : i < 4 ? TEINTES[2] : '#b9c0c4'); boat.add(vb.v.m); return vb;
}
// Toile acrylique : lés assemblés en couture rabattue, fourreau de latte en haut, passants des lazy-jacks, un peu passée par le soleil sur le dessus.
const sacTissu = () => { const m = std('#ffffff', .9, 0, { side: THREE.DoubleSide, normalMap: toileN.clone(), vertexColors: true }); m.normalMap.repeat.set(9, 9); m.normalMap.needsUpdate = true; m.normalScale.setScalar(.8);
  m.map = canvasTex(1024, 512, (c, w, h) => { c.fillStyle = '#28567f'; c.fillRect(0, 0, w, h); for (let i = 0; i < 900; i++) { c.fillStyle = hsh(i, 3) > .5 ? 'rgba(255,255,255,.012)' : 'rgba(0,0,0,.018)'; const l = 20 + 120 * hsh(i, 4); c.fillRect(hsh(i, 1) * w, hsh(i, 2) * h, l, 3 + 14 * hsh(i, 5)); } const g = c.createLinearGradient(0, 0, 0, h); for (const [q, a] of [[0, 0], [.34, 0], [.47, .13], [.53, .13], [.66, 0], [1, 0]]) g.addColorStop(q, `rgba(214,226,236,${a})`); c.fillStyle = g; c.fillRect(0, 0, w, h);
    for (let i = 0; i < 5; i++) { const x = (i + .35) / 5 * w; c.fillStyle = 'rgba(6,16,28,.20)'; c.fillRect(x, 0, 9, h); c.strokeStyle = 'rgba(190,206,220,.42)'; c.lineWidth = 1.2; c.setLineDash([5, 4]); for (const d of [1.5, 7.5]) { c.beginPath(); c.moveTo(x + d, 0); c.lineTo(x + d, h); c.stroke(); } } for (const y of [.434, .566]) { c.beginPath(); c.moveTo(0, h * y); c.lineTo(w, h * y); c.stroke(); } c.setLineDash([]); c.fillStyle = '#10161c'; c.fillRect(0, h * .4965, w, h * .007);
    for (const z of [1.05, 2.15, 3.35]) for (const y of [.405, .595]) { const x = (z - ZBAG) / LBAG * w; c.fillStyle = '#1a2733'; c.fillRect(x - 9, h * y - 22, 18, 44); c.fillStyle = '#8f9aa2'; c.fillRect(x - 5, h * (y < .5 ? y + .03 : y - .03) - 3, 10, 6); } }); m.map.anisotropy = 8; return m; };
function nappeBord(nz, nq, uvk) { const n = (nz + 1) * (nq + 1), p = new Float32Array(n * 3), c = new Float32Array(n * 3).fill(1), uv = [], g = new THREE.BufferGeometry(); for (let i = 0; i <= nz; i++) for (let j = 0; j <= nq; j++) uv.push(uvk ? i / nz * 3.9 * uvk : i / nz, j / nq * (uvk || 1)); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(gridIdx(nq, nz)); return { g, p, c, nz, nq }; }
// Bord haut du sac, à s (0 au mât, 1 au bout) : demi-écart et hauteur au-dessus de l'axe de la bôme. f : fermé, e : ce qu'il reste de voile dedans.
const hautSac = (s, f, e) => { const ho = lerp(.37, .235, s) - .014 * Math.sin(s * Math.PI * 3) ** 2, hf = lerp(.70, .25, s ** .75) * lerp(.55, 1, e); return [lerp(lerp(.135, .085, s) + .035 * e, .004, f), lerp(ho, hf, f)]; };
function formerSac(vb, f, e) {
  const { p, c, nz, nq, g } = vb.bag, m = nq / 2; let o = 0;
  for (let i = 0; i <= nz; i++) {
    const s = i / nz, z = ZBAG + s * LBAG, [xh, yh] = hautSac(s, f, e), bout = f * (i === 0 ? .55 : i === nz ? .62 : 1) + (1 - f), gros = lerp(.115, .068, s) * (.45 + .55 * e) * f;
    for (let j = 0; j <= nq; j++) {
      const cote = j <= m ? -1 : 1, q = j <= m ? 1 - j / m : (j - m) / m, b = Math.min(1, q / .86), fr = (hsh(i, j + 3) - .5) * .010 * (1 - Math.abs(2 * b - 1)) + .006 * Math.sin(s * 41 + b * 5 * cote) * b * (1 - b) * 4;
      let x = lerp(.050, xh, lerp(b ** .8, smooth(.55, 1, b), f)) + gros * Math.sin(Math.PI * Math.min(1, b * .95 + .02)) ** .75 + (1 - f) * .016 * Math.sin(Math.PI * b) + fr, y = lerp(-.012, yh, lerp(b, b ** .92, f)) - (1 - f) * .02 * Math.sin(Math.PI * b);
      if (q > .86) { const w = (q - .86) / .14 * 5.2; x = lerp(xh + .009 - .009 * Math.cos(w) + .002, xh, f * .4); y = yh + .010 * Math.sin(w); }   // la latte cousue dans l'ourlet
      p[o] = cote * x * bout; p[o + 1] = y; p[o + 2] = z; const t = q > .86 ? .82 : lerp(.60, 1, smooth(0, .3, b)) * (f > .5 && b > .93 ? .55 : 1); c[o] = c[o + 1] = c[o + 2] = t; o += 3;
    }
  }
  for (const k of ['position', 'color']) g.attributes[k].needsUpdate = true; g.computeVertexNormals();
}
// La voile affalée : des plis à plat, un d'un bord, un de l'autre, plus hauts au mât où s'empilent les coulisseaux.
function formerPlis(vb, e) {
  const { p, c, nz, nq, g } = vb.pli, m = nq / 2; let o = 0;
  for (let i = 0; i <= nz; i++) {
    const s = i / nz, z = ZBAG - .06 + s * (LBAG + .02), h = lerp(.52, .15, s ** .8) * e, w = lerp(.088, .050, s) * (.6 + .4 * e);
    for (let j = 0; j <= nq; j++) {
      const cote = j <= m ? -1 : 1, q = j <= m ? j / m : (nq - j) / m, r = q * 6.5 + hsh(i, 5) * .5 + .8 * Math.sin(s * 9), d = Math.abs(((r % 1) + 1) % 1 - .5) * 2, x = w * (1 - q ** 4) ** .5 * (.70 + .42 * (1 - d * d)) * (1 + .22 * Math.sin(s * 23 + q * 9 * cote)) + .006 * hsh(i, j);
      p[o] = cote * x; p[o + 1] = .078 + h * q * (1 + .06 * Math.sin(s * 31 + cote)); p[o + 2] = z; c[o] = c[o + 1] = c[o + 2] = 1; o += 3;
    }
  }
  g.attributes.position.needsUpdate = true; g.computeVertexNormals();
}
const mCo = new THREE.Matrix4(), qCo = new THREE.Quaternion(), vCo = V3(), unC = V3(1, 1, 1);
// Point de la voile dans le repère du bateau. u : part de la corde, v : part de la hauteur dessinée.
const surVoile = (k, u, v) => { const i = u * k.nu, j = v * k.nv, i0 = Math.min(k.nu - 1, Math.floor(i)), j0 = Math.min(k.nv - 1, Math.floor(j)), a = i - i0, b = j - j0, n = k.nu + 1, q = [0, 0, 0]; for (let e = 0; e < 3; e++) q[e] = lerp(lerp(k.p[(j0 * n + i0) * 3 + e], k.p[(j0 * n + i0 + 1) * 3 + e], a), lerp(k.p[((j0 + 1) * n + i0) * 3 + e], k.p[((j0 + 1) * n + i0 + 1) * 3 + e], a), b); return V3(...q); };
function majVoileBord(k, st, vis, t) {
  const { vb, d, sl: s } = k, m = B.masts[d.m], z0 = mastX(B, d.m), y0 = d.yb + d.yo, f1 = Math.sqrt(1 - .27 * s.reef), up = Math.max(0, st.up);
  const ferme = BD.on ? BD.v.gv?.taud ? 1 : 0 : up < .03 && s.upT < .03 ? 1 : 0; vb.f += clamp(ferme - vb.f, -.012, .012); const e = clamp(1 - up, 0, 1) * (1 - .25 * vb.f) + .22 * smooth(.05, 1, s.reef) * (up > .5 ? 1 : 0);
  if (Math.abs(vb.f - vb.o) > .002 || Math.abs(e - vb.h) > .004) { vb.o = vb.f; vb.h = e; formerSac(vb, smooth(0, 1, vb.f), clamp(e, 0, 1)); vb.mp.visible = e > .04 && vb.f < .97; if (vb.mp.visible) formerPlis(vb, clamp(e, 0, 1)); }
  // coulisseaux : ceux qui n'ont pas encore quitté la bôme s'empilent
  for (let i = 0; i < NCO; i++) { const v = (i + .35) / NCO, y = Math.max(y0 + .03 + .041 * i * (up < .98 ? 1 : .0), y0 + (v - (1 - f1)) * d.P * up), a = -(st.ang + st.side * st.tw * v * .8) * smooth(.02, .3, up); vb.c.setMatrixAt(i, mCo.compose(vCo.set(0, y, z0), qCo.setFromAxisAngle(UP, a), unC)); } vb.c.instanceMatrix.needsUpdate = true;
  const V = vb.v, x = 0, an = s.ang, pz = pivotB(m), bo = (X, Y, Z) => V3(X * Math.cos(an) - Math.sin(an) * Z, d.yb + Y, pz + Math.cos(an) * Z + X * Math.sin(an)), D = MOD.mat.bome.userData;
  vb.e.visible = vis && up > .3; if (vb.e.visible) { const n = k.nu * 3; vb.e.position.set(k.p[n], k.p[n + 1], k.p[n + 2]); vb.e.rotation.y = -an; }
  // bosses de ris : du bout de la bôme à l'œillet de chute, puis à l'estrope
  for (let r = 1; r <= 2; r++) { const q = x + (r - 1) * 2, vr = 1 - Math.sqrt(1 - .27 * r), v = (vr - (1 - f1)) / f1; if (!vis || up < .25 || v < .004) { V.cache(q); V.cache(q + 1); continue; } const c = surVoile(k, .988, clamp(v, 0, 1)), sx = -S.side * .012, lac = up > .97 ? 9 : 3; V.pose(q, bo(r > 1 ? .026 : -.026, D.ris[1], D.ris[0]), c.clone().add(V3(sx, 0, 0)), .0048, lac, t, .02 * st.flap); V.pose(q + 1, c.clone().add(V3(-sx, 0, 0)), bo((r > 1 ? 1 : -1) * .054, .02, r > 1 ? D.avant : D.arriere), .0048, lac, t, .02 * st.flap); }
  // lazy-jacks : de la barre de flèche à un anneau, puis à trois points du sac. Sous le vent, ils s'appuient sur la voile.
  const jz = [1.05, 2.15, 3.35]; for (const sd of [-1, 1]) { const q = x + (sd < 0 ? 4 : 8), P0 = V3(sd * .40, 7.30, m.z + .06), R_ = bo(sd * .20, 2.35, 1.75); if (vis && up > .5) { const c = surVoile(k, .42, clamp(2.35 / (d.P * f1 * up), 0, 1)); if ((c.x - R_.x) * sd > -.035) R_.x = c.x + sd * .035; } V.pose(q, P0, R_, .0026, 40, t); jz.forEach((z, i) => { const w = (z - ZBAG) / LBAG, [xh, yh] = hautSac(w, smooth(0, 1, vb.f), clamp(e, 0, 1)); V.pose(q + 1 + i, R_, bo(sd * (xh + .008), yh, z), .0026, 30, t); }); } V.fini();
}

// ----- voile d'avant roulée -----
// Rayon 1, longueur 1, comme un cylindre. Le bord de chute remonte en hélice : à chaque tour, la chute, trois fois plus haute que la bordure n'est longue, a gagné près d'un mètre.
const HROUL = .105;
function rouleau(b, l, r) {
  const K = 26, N = 84, p = [], c = [], uv = [], I = [], bleu = new THREE.Color(b.id === 'goelette' ? '#9c4a2e' : b.race ? '#2d3338' : '#28567f'), rouge = new THREE.Color('#8e2818'), ray = h => (.42 + .58 * smooth(0, .075, h)) * lerp(1.06, .50, h ** .85) * (h > .965 ? lerp(1, .45, (h - .965) / .035) : 1);
  for (let i = 0; i <= N; i++) for (let j = 0; j <= K; j++) { const h = i / N, a = j / K, f = ((a + h * l / .95) % 1 + 1) % 1, u = Math.min(1, (1 - f) * 9), q = ray(h) * (1 + .13 * (f - .5) - .07 * (1 - u) + .020 * Math.sin(h * 71 + a * 12.6) * Math.sin(a * 6.283 + h * 30) + .012 * (hsh(i, j % K) - .5)), t = a * 2 * Math.PI; p.push(Math.cos(t) * q, h - .5, Math.sin(t) * q); uv.push(a * 4, h * l * 2); const s = f > .93 ? .50 : f < .09 ? .78 : 1; c.push(bleu.r * s, bleu.g * s, bleu.b * s); if (i < N && j < K) { const o = i * (K + 1) + j, n = o + K + 1; I.push(o, n, o + 1, n, n + 1, o + 1); } }
  const M = 60, G = 6, tr = 2.6, o0 = p.length / 3, rn = .0068, R0 = ray(HROUL) * 1.05 + rn / r; for (let i = 0; i <= M; i++) for (let j = 0; j <= G; j++) { const t = i / M * tr * 2 * Math.PI, w = j / G * 2 * Math.PI, q = R0 + Math.cos(w) * rn / r; p.push(Math.cos(t) * q, HROUL - .5 + (i / M * tr * .021 + Math.sin(w) * rn) / l, Math.sin(t) * q); uv.push(j / G, i / 6); c.push(rouge.r, rouge.g, rouge.b); if (i < M && j < G) { const o = o0 + i * (G + 1) + j, n = o + G + 1; I.push(o, o + 1, n, n, o + 1, n + 1); } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(I); g.computeVertexNormals(); const m = std('#ffffff', .82, 0, { vertexColors: true, normalMap: toileN, side: THREE.DoubleSide }); m.normalScale.setScalar(.6); return add(g, m);
}

// ----- point d'écoute du génois : un anneau pressé et deux nœuds de chaise -----
let gNoeud = null;
function noeud() {
  if (gNoeud) return gNoeud; const r = .0062, P = []; const A = (x, y, z) => P.push(V3(x, y, z)); A(0, 0, .26); A(0, 0, .20); A(.002, .002, .155); A(-.012, .010, .120); A(-.016, .013, .080); A(-.010, .008, .035); A(-.003, .000, .006); A(.004, -.010, .004); A(.015, -.012, .045); A(.017, -.008, .090); A(.012, .002, .125); A(.000, .013, .136); A(-.013, .004, .141); A(-.006, -.013, .148); A(.010, -.010, .153); A(.014, .004, .158); A(.004, .015, .163); A(-.010, .010, .167); A(-.012, -.006, .172); A(-.004, -.018, .195); A(-.010, -.030, .235);
  gNoeud = boutGeo(P, r, 7, .2); gNoeud.userData.garde = true; return gNoeud;
}
function pointEcoute(k, cl, an, vers, vis) {
  if (B.dinghy) return; if (!k.pe) { const g = k.pe = new THREE.Group(), a = add(gAnneau(), mFerr, g); a.castShadow = false; g.n = [0, 1].map(() => { const o = add(noeud(), cordage('#c23a22'), g); o.castShadow = false; return o; }); g.a = a; boat.add(g); g.traverse(o => o.layers.set(0)); }
  const g = k.pe; g.visible = vis; const q = surVoile(k, 1 - .045 / Math.max(.4, k.d.foot * Math.max(.02, k.sl.furl)), .006); g.a.position.copy(q); g.a.rotation.y = -an; g.n.forEach((o, i) => { o.position.copy(q); o.up.set(0, 1, 0); vCo.copy(vers[i]).sub(q).normalize(); o.quaternion.setFromUnitVectors(V3(0, 0, 1), vCo); o.position.x += (i ? 1 : -1) * .004; });
}
