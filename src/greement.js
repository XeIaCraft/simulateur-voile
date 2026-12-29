// ===== Le gréement vu de près =====
// Câbles à leur vraie grosseur, mât et bôme du croiseur (blender/mat.py), coulisseaux, points d'écoute, bosses de ris, lazy-bag et lazy-jacks.

// ----- câbles -----
// Un hauban de 8 mm fait moins d'un pixel à dix mètres : le shader ne le laisse jamais descendre sous cette largeur, et de près on voit les torons.
// aR : rayon vrai. La géométrie ne porte que l'axe et la direction du rayon.
const uPxC = { value: .002 }, uHC = { value: 4.6 }, uTexO = { value: .0115 };   // uTexO : côté d'un point de la carte d'ombre, en mètres
const mCable = std('#ffffff', .32, .8, { vertexColors: true }), mOmbreCable = new THREE.MeshDepthMaterial({ side: THREE.DoubleSide }); mCable.userData.garde = true;
mCable.onBeforeCompile = s => {
  s.uniforms.uPx = uPxC; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float aR; attribute vec2 aT; uniform float uPx; varying vec2 vT;').replace('#include <begin_vertex>', 'vec3 transformed=position; { float d=distance(cameraPosition,(modelMatrix*vec4(position,1.)).xyz); transformed+=normal*max(aR,d*uPx); vT=aT; }');
  s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vT;').replace('#include <color_fragment>', '#include <color_fragment>\n { float p=12.*(vT.x+vT.y/.09), w=fwidth(p); diffuseColor.rgb*=mix(.84,.45+.55*abs(sin(PI*p)),clamp(1.3-w*1.8,0.,1.)); }');
}; mCable.customProgramCacheKey = () => 'cable';
// Loin de ce qu'il ombre, un câble ne fait qu'un flou invisible : le soleil n'est pas un point. Seul son pied porte une ombre.
mOmbreCable.onBeforeCompile = s => { s.uniforms.uH = uHC; s.uniforms.uTexO = uTexO; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float aR; uniform float uTexO; varying float vHc;').replace('#include <begin_vertex>', 'vec3 transformed=position+normal*max(aR,uTexO*.74); vHc=position.y;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uH; varying float vHc;').replace('void main() {', 'void main() { if(vHc>uH) discard;'); };
// Même idée pour les écoutes : dans la carte d'ombre, un bout plus fin qu'un texel ferait des pointillés.
const mOmbreBout = new THREE.MeshDepthMaterial({ side: THREE.DoubleSide }); mOmbreBout.onBeforeCompile = s => { s.uniforms.uTexO = uTexO; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uTexO;').replace('#include <begin_vertex>', 'vec3 transformed=position+normal*max(0.,uTexO*.8-.0055);'); };
function monterCables(b, L) {
  const p = [], n = [], c = [], r = [], t = [], I = [], K = 7, k = new THREE.Color(), d = V3(), u = V3(), v = V3(), e = V3();
  for (const [a, z, ray, col] of L) {
    d.subVectors(z, a); const l = d.length(), N = Math.max(1, Math.ceil(l / 1.3)); d.divideScalar(l); u.set(Math.abs(d.x) < .8 ? 1 : 0, 0, Math.abs(d.x) < .8 ? 0 : 1); u.addScaledVector(d, -u.dot(d)).normalize(); v.crossVectors(d, u); k.set(col);
    for (let i = 0; i <= N; i++) for (let j = 0; j <= K; j++) { const q = j / K * 2 * Math.PI, o = p.length / 3; e.copy(u).multiplyScalar(Math.cos(q)).addScaledVector(v, Math.sin(q)); p.push(a.x + d.x * l * i / N, a.y + d.y * l * i / N, a.z + d.z * l * i / N); n.push(e.x, e.y, e.z); c.push(k.r, k.g, k.b); r.push(ray); t.push(j / K, l * i / N); if (i && j < K) I.push(o - K - 1, o - K, o, o, o - K, o + 1); }
  }
  const g = new THREE.BufferGeometry(); for (const [m, a, s] of [['position', p, 3], ['normal', n, 3], ['color', c, 3], ['aR', r, 1], ['aT', t, 2]]) g.setAttribute(m, new THREE.Float32BufferAttribute(a, s)); g.setIndex(I); const o = add(g, mCable); o.customDepthMaterial = mOmbreCable; uHC.value = sheerB(b, .5) + 3.4; return o;
}

// ----- mâts et bômes (blender/mat.py) -----
const uMat = b => MOD['mat_' + b.id].espar.userData, estEspar = o => /^(alu|vernis|carbone)$/.test(o.material.name);
// Le corps des espars se voit de partout, dans l'eau aussi ; les ferrures, seulement de près.
function monterMat(b) {
  const { espar, ferrures } = MOD['mat_' + b.id]; espar.userData.haut = ferrures.userData.haut = true; K.pres.push(ferrures);
  if (K.mat) for (const o of [espar, ferrures]) { const g = new THREE.Group(); g.position.z = -b.masts[0].z; g.add(o); K.mat.add(g); } else boat.add(espar, ferrures);   // le mât-aile emmène tout avec lui
  for (const o of [espar, ferrures, ...K.sails.filter(k => k.esp).map(k => k.esp)]) o.traverse(q => { if (!q.isMesh) return; const v = o !== ferrures && estEspar(q); q.layers.set(0); if (v) { q.layers.enable(1); q.layers.enable(2); } q.castShadow = v; });
  for (const { vb } of K.sails) if (vb) for (const o of [vb.c, vb.e, vb.v.m, vb.rab]) o.layers.set(0);
}
function bomeModele(b, d) { const g = new THREE.Group(), o = MOD['mat_' + b.id]['bome_' + d.k]; g.add(o); g.bas = o.userData.bas; g.u = o.userData; return g; }
function drissesPavillon(b, W) { const { taquet: q, aile: a } = uMat(b); if (q.length < 3) return; for (const s of [-1, 1]) for (const e of [0, 1]) W.push([V3(s * (q[0] + .004), q[1] + .03 - e * .05, q[2] + e * .012), V3(s * (a[0] * .74 + e * .022), a[1] - .012, a[2] - .03), .0016, '#e6e3d8']); }

// ----- ce qui tient une grand-voile -----
// Chaque bateau a sa manière (GRE.gv) : sac entre des lazy-jacks, ou voile ferlée sur la bôme, serrée par des rabans, sous un taud.
const NVX = 12, ZBAG = .13, RABANS = [.10, .30, .50, .70, .90], teinteToile = b => b.id === 'goelette' ? '#9c4a2e' : b.race ? '#2d3338' : '#28567f';
const gCoul = (() => { let g; return () => { if (g) return g; const M = new Mesher(), a = new THREE.TorusGeometry(.0105, .0036, 6, 14); a.rotateY(Math.PI / 2); M.add(box, '#15181a', T(0, 0, -.045, .0085, .046, .016)); M.add(box, '#15181a', T(0, 0, -.031, .005, .030, .016)); for (const x of [-.0030, .0030]) M.add(box, '#e6e4dc', T(x, 0, .000, .0016, .024, .058)); M.add(a, '#c9d0d3', T(0, 0, .024)); g = M.geo(); g.userData.garde = true; return g; }; })();
const gAnneau = (() => { let g; return () => { if (g) return g; const M = new Mesher(), a = new THREE.TorusGeometry(.021, .0062, 8, 20); a.rotateY(Math.PI / 2); M.add(a, '#cfd6d9', T(0, 0, 0)); g = M.geo(); g.userData.garde = true; return g; }; })();
const mFerr = std('#ffffff', .34, .3, { vertexColors: true }); mFerr.userData.garde = true;
function voileBord(b, k, bo) {
  const { d, esp: { u } } = k, F = GRE[b.id].gv, m = b.masts[d.m], lg = uMat(b).long[d.m], kc = clamp(lg / .095, .7, 1.5);
  const vb = { f: 0, o: -1, h: -1, r: -1, L: d.E * .942, ke: (d.E / 4.1) ** .75, sac: F === 'lazy', lj: F === 'lazy' || b.race, B: u.demi, jz: [.256, .524, .817].map(q => q * d.E), n: Math.round(clamp(d.P / .79, 9, 30)), ec: V3(kc, kc, (m.v - lg) / .05), pas: .041 * kc };
  const c = vb.c = new THREE.InstancedMesh(gCoul(), mFerr, vb.n); c.frustumCulled = false; c.castShadow = false; boat.add(c);
  const M = new Mesher(), an = new THREE.TorusGeometry(.020, .0062, 8, 18); an.rotateY(Math.PI / 2); M.add(an, '#cfd6d9', T(0, .045, -.05)); for (const x of [-.0045, .0045]) M.add(box, '#e6e4dc', T(x, .010, -.05, .0022, .074, .036)); M.add(box, '#e6e4dc', T(0, .066, -.05, .011, .0022, .036)); vb.e = add(M.geo(), mFerr); vb.e.castShadow = false;
  const g = new THREE.Group(); bo.add(g); vb.bag = nappeBord(26, 26, 0); vb.pli = nappeBord(30, 30, 1.4); vb.mb = add(vb.bag.g, sacTissu(b, vb), g); vb.mp = add(vb.pli.g, new THREE.MeshStandardMaterial({ color: b.c.sail, roughness: .7, side: THREE.DoubleSide }), g); vb.mb.frustumCulled = vb.mp.frustumCulled = false;
  vb.rab = add(rabansDe(vb), std(b.id === 'goelette' ? '#d9d2bd' : '#1f4f7c', .85), g); vb.rab.castShadow = false;
  vb.v = new Vifs(NVX); vb.v.m.castShadow = false; for (let i = 0; i < NVX; i++) vb.v.teinte(i, i < 2 ? TEINTES[1] : i < 4 ? TEINTES[2] : '#b9c0c4'); boat.add(vb.v.m); return vb;
}
// Toile acrylique : lés assemblés en couture rabattue, fourreau de latte en haut, passants des lazy-jacks, un peu passée par le soleil sur le dessus.
const sacTissu = (b, vb) => { const m = std('#ffffff', .9, 0, { side: THREE.DoubleSide, normalMap: toileN.clone(), vertexColors: true }); m.normalMap.repeat.set(vb.L / .11, 9 * vb.ke); m.normalMap.needsUpdate = true; m.normalScale.setScalar(.6);
  m.map = canvasTex(1024, 512, (c, w, h) => { c.fillStyle = teinteToile(b); c.fillRect(0, 0, w, h); for (let i = 0; i < 900; i++) { c.fillStyle = hsh(i, 3) > .5 ? 'rgba(255,255,255,.012)' : 'rgba(0,0,0,.018)'; const l = 20 + 120 * hsh(i, 4); c.fillRect(hsh(i, 1) * w, hsh(i, 2) * h, l, 3 + 14 * hsh(i, 5)); } const g = c.createLinearGradient(0, 0, 0, h); for (const [q, a] of [[0, 0], [.34, 0], [.47, .13], [.53, .13], [.66, 0], [1, 0]]) g.addColorStop(q, `rgba(214,226,236,${a})`); c.fillStyle = g; c.fillRect(0, 0, w, h);
    const n = Math.round(vb.L / .8); for (let i = 0; i < n; i++) { const x = (i + .35) / n * w; c.fillStyle = 'rgba(6,16,28,.20)'; c.fillRect(x, 0, 9, h); c.strokeStyle = 'rgba(190,206,220,.42)'; c.lineWidth = 1.2; c.setLineDash([5, 4]); for (const d of [1.5, 7.5]) { c.beginPath(); c.moveTo(x + d, 0); c.lineTo(x + d, h); c.stroke(); } } for (const y of [.434, .566]) { c.beginPath(); c.moveTo(0, h * y); c.lineTo(w, h * y); c.stroke(); } c.setLineDash([]); c.fillStyle = '#10161c'; c.fillRect(0, h * .4965, w, h * .007);
    if (vb.sac) for (const z of vb.jz) for (const y of [.405, .595]) { const x = (z - ZBAG) / vb.L * w; c.fillStyle = '#1a2733'; c.fillRect(x - 9, h * y - 22, 18, 44); c.fillStyle = '#8f9aa2'; c.fillRect(x - 5, h * (y < .5 ? y + .03 : y - .03) - 3, 10, 6); } }); m.map.anisotropy = 8; return m; };
function nappeBord(nz, nq, uvk) { const n = (nz + 1) * (nq + 1), p = new Float32Array(n * 3), c = new Float32Array(n * 3).fill(1), uv = [], g = new THREE.BufferGeometry(); for (let i = 0; i <= nz; i++) for (let j = 0; j <= nq; j++) uv.push(uvk ? i / nz * 3.9 * uvk : i / nz, j / nq * (uvk || 1)); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(gridIdx(nq, nz)); return { g, p, c, nz, nq }; }
// Bord haut du sac, à s (0 au mât, 1 au bout) : demi-écart et hauteur au-dessus de l'axe de la bôme. f : fermé, e : ce qu'il reste de voile dedans.
const hautSac = (s, f, e, k) => { const ho = lerp(.37, .235, s) - .014 * Math.sin(s * Math.PI * 3) ** 2, hf = lerp(.70, .25, s ** .75) * lerp(.55, 1, e); return [lerp(lerp(.135, .085, s) + .035 * e, .004, f) * k, lerp(ho, hf, f) * k]; };
function formerSac(vb, f, e) {
  const { p, c, nz, nq, g } = vb.bag, m = nq / 2, K_ = vb.ke; let o = 0;
  for (let i = 0; i <= nz; i++) {
    const s = i / nz, z = ZBAG + s * vb.L, [xh, yh] = hautSac(s, f, e, K_), bout = f * (i === 0 ? .55 : i === nz ? .62 : 1) + (1 - f), gros = lerp(.115, .068, s) * (.45 + .55 * e) * f * K_;
    for (let j = 0; j <= nq; j++) {
      const cote = j <= m ? -1 : 1, q = j <= m ? 1 - j / m : (j - m) / m, b = Math.min(1, q / .86), fr = (hsh(i, j + 3) - .5) * .010 * (1 - Math.abs(2 * b - 1)) + .006 * Math.sin(s * 41 + b * 5 * cote) * b * (1 - b) * 4;
      let x = lerp(vb.B[0], xh, lerp(b ** .8, smooth(.55, 1, b), f)) + gros * Math.sin(Math.PI * Math.min(1, b * .95 + .02)) ** .75 + (1 - f) * .016 * Math.sin(Math.PI * b) + fr, y = lerp(vb.sac ? -.012 : -vb.B[1] * .9, yh, lerp(b, b ** .92, f)) - (1 - f) * .02 * Math.sin(Math.PI * b);
      if (q > .86) { const w = (q - .86) / .14 * 5.2; x = lerp(xh + .009 - .009 * Math.cos(w) + .002, xh, f * .4); y = yh + .010 * Math.sin(w); }   // la latte cousue dans l'ourlet
      p[o] = cote * x * bout; p[o + 1] = y; p[o + 2] = z; const t = q > .86 ? .82 : lerp(.60, 1, smooth(0, .3, b)) * (f > .5 && b > .93 ? .55 : 1); c[o] = c[o + 1] = c[o + 2] = t; o += 3;
    }
  }
  for (const k of ['position', 'color']) g.attributes[k].needsUpdate = true; g.computeVertexNormals();
}
// La voile affalée : des plis à plat, un d'un bord, un de l'autre, plus hauts au mât où s'empilent les coulisseaux. serre : les rabans l'étranglent.
const taillePlis = (vb, s, e, serre) => { const q = serre * Math.max(...RABANS.map(r => Math.exp(-(((s - r) * vb.L / .13) ** 2)))); return [lerp(.52, .15, s ** .8) * e * vb.ke * (1 - .16 * serre - .20 * q), lerp(.088, .050, s) * (.6 + .4 * e) * vb.ke * (1 + .25 * serre - .55 * q), q]; };
function formerPlis(vb, e, serre) {
  const { p, nz, nq, g } = vb.pli, m = nq / 2; let o = 0;
  for (let i = 0; i <= nz; i++) {
    const s = i / nz, z = ZBAG - .06 + s * (vb.L + .02), [h, w, lie] = taillePlis(vb, s, e, serre);
    for (let j = 0; j <= nq; j++) {
      const cote = j <= m ? -1 : 1, q = j <= m ? j / m : (nq - j) / m, r = q * 6.5 + hsh(i, 5) * .5 + .8 * Math.sin(s * 9), d = Math.abs(((r % 1) + 1) % 1 - .5) * 2, x = w * (1 - q ** 4) ** .5 * (.70 + .42 * (1 - d * d)) * (1 + .22 * Math.sin(s * 23 + q * 9 * cote)) + .006 * hsh(i, j);
      p[o] = cote * lerp(x, w * (1 - q ** 4) ** .5 * .94, lie); p[o + 1] = vb.B[1] + h * q * (1 + .06 * Math.sin(s * 31 + cote) * (1 - lie)); p[o + 2] = z; o += 3;
    }
  }
  g.attributes.position.needsUpdate = true; g.computeVertexNormals();
}
// Cinq sangles autour de la voile et de la bôme, nouées sur le dessus.
function rabansDe(vb) {
  const p = [], I = [], la = .012, [bl, bh] = vb.B;
  for (const s of RABANS) { const [h, w] = taillePlis(vb, s, 1, 1), z = ZBAG - .06 + s * (vb.L + .02), o = p.length / 3, H_ = [[0, h + .006], [w * .5, h + .004]]; for (const f of [.97, .9, .75, .5, .25, .05]) H_.push([w * (1 - f ** 4) ** .5 + .005, h * f]); H_.push([bl * .99 + .004, -bh * .5], [bl + .005, -bh], [bl * .9, -bh * 1.65], [bl * .5, -bh * 1.98 - .003], [0, -bh * 2 - .004]); const tour = [...H_, ...H_.slice(1, -1).reverse().map(([x, y]) => [-x, y]), H_[0]], N = tour.length - 1; for (let i = 0; i <= N; i++) { const x = tour[i][0], y = bh + tour[i][1]; for (const e of [-la, la]) p.push(x, y, z + e); if (i < N) { const q = o + i * 2; I.push(q, q + 1, q + 2, q + 1, q + 3, q + 2); } } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(I); g.computeVertexNormals(); return g;
}
const mCo = new THREE.Matrix4(), qCo = new THREE.Quaternion(), vCo = V3();
// Point de la voile dans le repère du bateau. u : part de la corde, v : part de la hauteur dessinée.
const surVoile = (k, u, v) => { const i = u * k.nu, j = v * k.nv, i0 = Math.min(k.nu - 1, Math.floor(i)), j0 = Math.min(k.nv - 1, Math.floor(j)), a = i - i0, b = j - j0, n = k.nu + 1, q = [0, 0, 0]; for (let e = 0; e < 3; e++) q[e] = lerp(lerp(k.p[(j0 * n + i0) * 3 + e], k.p[(j0 * n + i0 + 1) * 3 + e], a), lerp(k.p[((j0 + 1) * n + i0) * 3 + e], k.p[((j0 + 1) * n + i0 + 1) * 3 + e], a), b); return V3(...q); };
function majVoileBord(b, k, st, vis, t, dx, dz) {                              // dx, dz : ce dont le mât-aile a déplacé le vit-de-mulet
  const { vb, d, sl: s } = k, m = b.masts[d.m], z0 = mastX(b, d.m) + dz, y0 = d.yb + d.yo, f1 = Math.sqrt(1 - .27 * s.reef), up = Math.max(0, st.up), bv = BD.on ? BD.v[d.k] : null;
  const ferme = bv ? bv.taud ? 1 : 0 : up < .03 && s.upT < .03 ? 1 : 0, serre = !vb.sac && up < .05 && (bv ? bv.rab : 1) ? 1 : 0; vb.f = vb.sac ? vb.f + clamp(ferme - vb.f, -.012, .012) : ferme; const e = clamp(1 - up, 0, 1) * (1 - .25 * vb.f) + .22 * smooth(.05, 1, s.reef) * (up > .5 ? 1 : 0);
  if (Math.abs(vb.f - vb.o) > .002 || Math.abs(e - vb.h) > .004 || serre !== vb.r) { vb.o = vb.f; vb.h = e; vb.r = serre; vb.mb.visible = vb.sac || vb.f > .5; if (vb.mb.visible) formerSac(vb, smooth(0, 1, vb.f), clamp(e, 0, 1)); vb.mp.visible = e > .04 && vb.f < .97; if (vb.mp.visible) formerPlis(vb, clamp(e, 0, 1), serre); vb.rab.visible = !!serre && vb.f < .5; }
  // coulisseaux : ceux qui n'ont pas encore quitté la bôme s'empilent
  for (let i = 0; i < vb.n; i++) { const v = (i + .35) / vb.n, y = Math.max(y0 + .03 + vb.pas * i * (up < .98 ? 1 : .0), y0 + (v - (1 - f1)) * d.P * up), a = -(st.ang + st.side * st.tw * v * .8) * smooth(.02, .3, up); vb.c.setMatrixAt(i, mCo.compose(vCo.set(dx, y, z0), qCo.setFromAxisAngle(UP, a), vb.ec)); } vb.c.instanceMatrix.needsUpdate = true;
  const V = vb.v, an = s.ang, pz = pivotB(m) + dz, bo = (X, Y, Z) => V3(dx + X * Math.cos(an) - Math.sin(an) * Z, d.yb + Y, pz + Math.cos(an) * Z + X * Math.sin(an)), D = k.esp.u, w0 = vb.B[0] * 1.07;
  vb.e.visible = vis && up > .3; if (vb.e.visible) { const n = k.nu * 3; vb.e.position.set(k.p[n], k.p[n + 1], k.p[n + 2]); vb.e.rotation.y = -an; }
  // bosses de ris : du bout de la bôme à l'œillet de chute, puis à l'estrope
  for (let r = 1; r <= 2; r++) { const q = (r - 1) * 2, vr = 1 - Math.sqrt(1 - .27 * r), v = (vr - (1 - f1)) / f1; if (!vis || up < .25 || v < .004 || r > d.reefs) { V.cache(q); V.cache(q + 1); continue; } const c = surVoile(k, .988, clamp(v, 0, 1)), sx = -S.side * .012, lac = up > .97 ? 9 : 3; V.pose(q, bo((r > 1 ? .5 : -.5) * vb.B[0], D.ris[1], D.ris[0]), c.clone().add(V3(sx, 0, 0)), .0048, lac, t, .02 * st.flap); V.pose(q + 1, c.clone().add(V3(-sx, 0, 0)), bo((r > 1 ? 1 : -1) * w0, .02, r > 1 ? D.avant : D.arriere), .0048, lac, t, .02 * st.flap); }
  // lazy-jacks : de la barre de flèche (ou du mât) à un anneau, puis à trois points du sac ou de la bôme. Sous le vent, ils s'appuient sur la voile.
  const { aile: al } = uMat(b), hr = 2.35 * vb.ke; for (const sd of [-1, 1]) { const q = sd < 0 ? 4 : 8; if (!vb.lj) { for (let i = 0; i < 4; i++) V.cache(q + i); continue; } const P0 = al.length > 2 ? V3(sd * al[0] * .44, al[1] - .03, al[2] - .04) : V3(dx + sd * .07, d.yb + .34 * d.P, m.z + dz), R_ = bo(sd * .20 * vb.ke, hr, .427 * d.E); if (vis && up > .5) { const c = surVoile(k, .42, clamp(hr / (d.P * f1 * up), 0, 1)); if ((c.x - R_.x) * sd > -.035) R_.x = c.x + sd * .035; } V.pose(q, P0, R_, .0026, 40, t); vb.jz.forEach((z, i) => { const w = (z - ZBAG) / vb.L, [xh, yh] = vb.sac ? hautSac(w, smooth(0, 1, vb.f), clamp(e, 0, 1), vb.ke) : [w0 - .008, 0]; V.pose(q + 1 + i, R_, bo(sd * (xh + .008), yh, z), .0026, 30, t); }); } V.fini();
}

// ----- œillets : un anneau pressé de chaque côté du tissu -----
const gOeil = (() => { let g; return () => { if (g) return g; const p = [[1.0, .10], [1.06, .24], [1.28, .34], [1.62, .30], [1.95, .10], [1.98, -.02]].map(([x, y]) => new THREE.Vector2(x, y)); const M = new Mesher(); M.add(new THREE.LatheGeometry(p.concat(p.slice().reverse().map(q => new THREE.Vector2(q.x, -q.y - .02))), 18), '#ffffff', mCo.identity()); for (const y of [.09, -.09]) M.add(new THREE.CylinderGeometry(1.03, 1.03, .001, 18), '#0b0d0f', mCo.makeTranslation(0, y, 0)); g = M.geo(); g.userData.garde = true; return g; }; })();
const mLaiton = std('#d9a85a', .3, .85, { vertexColors: true }), mOeil = std('#d5dadc', .26, .85, { vertexColors: true }), vO = [V3(), V3(), V3(), V3()]; for (const m of [mLaiton, mOeil]) { m.side = THREE.DoubleSide; m.userData.garde = true; }
function oeilletsDe(b, k) { const Y = k.m.material.userData.yeux; if (!Y?.length) return null; const m = new THREE.InstancedMesh(gOeil(), b.id === 'goelette' ? mLaiton : mOeil, Y.length); m.frustumCulled = m.castShadow = false; m.Y = Y; boat.add(m); return m; }
function majOeillets(k, f, e, vis) {                                           // f : part de la hauteur au-dessus de la bôme ; e : part de la voile déroulée
  const m = k.oe; m.visible = vis && O.cam === 1; if (!m.visible) return; const [a, b_, n, c] = vO, nu = k.nu + 1, q = (o, i, j) => o.fromArray(k.p, (Math.round(clamp(j, 0, k.nv)) * nu + Math.round(clamp(i, 0, k.nu))) * 3);
  m.Y.forEach(([u, v, r], i) => { u = (u - 1 + e) / e; v = (v - 1 + f) / f; if (u < 0 || v < -.004) { m.setMatrixAt(i, mCo.makeScale(0, 0, 0)); return; } v = Math.max(0, v); const I = Math.min(k.nu - 1, Math.floor(u * k.nu)), J = Math.min(k.nv - 1, Math.floor(v * k.nv)); q(a, I + 1, J).sub(q(c, I, J)); q(b_, I, J + 1).sub(c); n.crossVectors(a, b_).normalize(); qCo.setFromUnitVectors(UP, n); m.setMatrixAt(i, mCo.compose(surVoile(k, u, v), qCo, vCo.setScalar(r))); }); m.instanceMatrix.needsUpdate = true;
}

// ----- voile d'avant roulée -----
// Rayon 1, longueur 1, comme un cylindre. Le bord de chute remonte en hélice : à chaque tour, la chute, trois fois plus haute que la bordure n'est longue, a gagné près d'un mètre.
const HROUL = .105;
function rouleau(b, l, r) {
  const K = 26, N = 84, p = [], c = [], uv = [], I = [], bleu = new THREE.Color(teinteToile(b)), rouge = new THREE.Color('#8e2818'), ray = h => (.42 + .58 * smooth(0, .075, h)) * lerp(1.06, .50, h ** .85) * (h > .965 ? lerp(1, .45, (h - .965) / .035) : 1);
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
