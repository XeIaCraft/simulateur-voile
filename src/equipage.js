// ===== Équipage =====
// Deux personnes assemblées dans blender/marins.py. Le modèle est au repos, bras écartés ; à chaque image, poseCrew dit où vont le bassin, les pieds et
// les mains, placer() en déduit l'angle de chaque articulation, et vivre() s'occupe du regard, des paupières, de la bouche et des doigts. Tout est dans le repère du bateau.
const OSN = MOD.equipage.equipage.userData.noms, AXES = MOD.equipage.equipage.userData.axes, SERRE = MOD.equipage.equipage.userData.serre, COTES = ['G', 'D'], REPOS = {}, corpsE = {};
for (const q of 'AB') { REPOS[q] = {}; for (const [k, v] of Object.entries(MOD.equipage.equipage.userData.os[q])) REPOS[q][k] = V3(...v); for (const [k, v] of Object.entries(AXES[q])) AXES[q][k] = V3(...v); }
// La peau laisse passer un peu de lumière : l'ombre y est plus douce, et rougit au bord.
const PEAU = THREE.ShaderChunk.lights_physical_pars_fragment.replace('vec3 irradiance = dotNL * directLight.color;', `vec3 irradiance = dotNL * directLight.color; vec3 fuite=vec3(.34,.13,.08)*peauF; vec3 irrP=directLight.color*pow(saturate((dot(geometryNormal,directLight.direction)+fuite)/(1.+fuite)),1.+fuite);`).replace('reflectedLight.directDiffuse += irradiance * BRDF_Lambert( material.diffuseColor );', 'reflectedLight.directDiffuse += irrP * BRDF_Lambert( material.diffuseColor );');
function matiereE(couleur, relief) {                                              // relief : pente dans rouge et vert, rugosité dans bleu
  const m = std('#ffffff', .7, 0, { map: couleur, normalMap: relief }); m.userData.garde = true; m.onBeforeCompile = s => {
    Object.assign(s.uniforms, uMou);
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
attribute float creux; attribute float genre; attribute vec2 mou; varying float vCreux, vPeau; uniform vec3 uVent, uQueue; uniform float uTe;`).replace('#include <skinnormal_vertex>', `#include <skinnormal_vertex>
  float fre=uTe*15.+position.y*31.+position.x*23.+position.z*17., bat=mou.y*length(uVent); objectNormal=normalize(objectNormal+vec3(.6,1.,.5)*cos(fre)*bat*.35);`).replace('#include <skinning_vertex>', `#include <skinning_vertex>
  transformed+=normalize(objectNormal)*(sin(fre)*.5+.6*sin(fre*.43+1.))*bat*.009; transformed+=mou.x*mou.x*uQueue*(1.+.22*sin(uTe*11.-position.y*24.)*min(1.,length(uVent)));`).replace('#include <uv_vertex>', '#include <uv_vertex>\nvCreux=creux; vPeau=genre<.5?1.:0.;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vCreux, vPeau; float peauF;').replace('#include <lights_physical_pars_fragment>', PEAU).replace('#include <color_fragment>', 'peauF=vPeau; vec3 lu=texture2D(normalMap,vNormalMapUv).xyz; diffuseColor.rgb*=mix(mix(vec3(.72),vec3(.80,.66,.60),peauF),vec3(1.),smoothstep(.1,.8,vCreux));').replace('#include <roughnessmap_fragment>', 'float roughnessFactor=clamp(lu.z,.08,1.);')
      .replace('#include <normal_fragment_maps>', 'vec2 pe=(lu.xy*2.-1.)*normalScale; normal=normalize(tbn*vec3(pe,sqrt(max(.05,1.-dot(pe,pe)))));').replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse*=vCreux; reflectedLight.indirectSpecular*=computeSpecularOcclusion(saturate(dot(geometryNormal,geometryViewDir)),vCreux,material.roughness);');
  }; return m;
}
const mEquipage = { A: matiereE(skipC, skipM), B: matiereE(equiC, equiM) };
// Mèches et cils : des bandes à bords transparents. La queue de cheval suit le vent.
const mCheveux = std('#ffffff', .85, 0, { map: cheC, side: THREE.DoubleSide, alphaTest: .4, alphaToCoverage: true }); mCheveux.userData.garde = true; mCheveux.envMapIntensity = .35;
mCheveux.onBeforeCompile = s => {
  Object.assign(s.uniforms, uMou); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 mou; uniform vec3 uVent,uQueue; uniform float uTe;').replace('#include <skinning_vertex>', `#include <skinning_vertex>
  transformed+=mou.x*mou.x*uQueue*(1.+.22*sin(uTe*11.-position.y*24.)*min(1.,length(uVent)))+normalize(objectNormal)*sin(uTe*13.+position.x*60.+position.y*45.)*mou.x*length(uVent)*.003;`);
  s.fragmentShader = s.fragmentShader.replace('#include <normal_fragment_begin>', '#include <normal_fragment_begin>\n normal*=faceDirection; nonPerturbedNormal=normal;');
};
function assembler(noms, source) {                                                // plusieurs morceaux en un seul objet ; rend aussi où commence chacun
  const L = { position: [], normal: [], uv: [], skinIndex: [], skinWeight: [], creux: [], genre: [], mou: [] }, I = [], T = {}, v = V3();
  for (const nom of noms) {
    const o = source[nom], a = o.geometry.attributes, b = L.creux.length, i0 = I.length; o.updateWorldMatrix(true, false);
    for (let i = 0; i < a.position.count; i++) { v.fromBufferAttribute(a.position, i).applyMatrix4(o.matrixWorld); L.position.push(v.x, v.y, v.z); v.fromBufferAttribute(a.normal, i).normalize(); L.normal.push(v.x, v.y, v.z); L.uv.push(a.uv.getX(i), a.uv.getY(i)); for (const g of ['getX', 'getY', 'getZ', 'getW']) { L.skinIndex.push(a.skinIndex[g](i)); L.skinWeight.push(a.skinWeight[g](i)); } L.creux.push(a.color.getX(i)); L.genre.push(Math.round(a.color.getY(i) * 255 / 16)); L.mou.push(a.color.getZ(i), a.color.getW(i)); }
    for (const i of o.geometry.index.array) I.push(b + i); T[nom.slice(2)] = [i0, I.length - i0];
  }
  const g = new THREE.BufferGeometry(); for (const [nom, e] of [['position', 3], ['normal', 3], ['uv', 2], ['skinWeight', 4], ['creux', 1], ['genre', 1], ['mou', 2]]) g.setAttribute(nom, new THREE.Float32BufferAttribute(L[nom], e)); g.setAttribute('skinIndex', new THREE.Uint8BufferAttribute(L.skinIndex, 4)); g.setIndex(I); g.userData.garde = true; return [g, T];
}
const peauE = (g, m, sk) => { const o = new THREE.SkinnedMesh(g, m); o.bindMode = 'detached'; o.bind(sk, new THREE.Matrix4()); o.frustumCulled = false; o.boundingSphere = new THREE.Sphere(V3(0, 1, 0), 3); o.receiveShadow = true; return o; };
// Le gilet (matière 3) est rangé à la fin de la tranche : sans lui, on dessine moins loin. ANNEAU : sa boucle, où se croche la longe.
const ANNEAU = {};
function trierGilet(q, g, a, z) {
  const I = g.index.array, ge = g.attributes.genre, p = g.attributes.position, C = [], G = []; for (let i = a; i < z; i += 3) (ge.getX(I[i]) === 3 ? G : C).push(I[i], I[i + 1], I[i + 2]); I.set(C, a); I.set(G, a + C.length);
  const b = V3(0, 0, 9); for (const i of G) if (Math.abs(p.getX(i)) < .03 && p.getZ(i) < b.z) b.fromBufferAttribute(p, i); ANNEAU[q] = b.setX(0); return a + C.length;
}
function corps(q) {                                                               // tête, tronc, membres, puis la version légère : un seul objet, dont on ne dessine qu'une tranche
  const [g, T] = assembler(['tete', 'tronc', 'membres', 'ombre'].map(m => q + '_' + m), MOD.equipage), os = OSN.map(() => { const b = new THREE.Bone(); b.matrixAutoUpdate = b.matrixWorldAutoUpdate = false; return b; });
  const sk = new THREE.Skeleton(os, OSN.map(k => { const t = REPOS[q][k]; return new THREE.Matrix4().makeTranslation(-t.x, -t.y, -t.z); })), o = peauE(g, mEquipage[q], sk); o.castShadow = true; const fin = T.membres[0] + T.membres[1], nu = trierGilet(q, g, T.tronc[0], fin), tranche = (a, b) => g.setDrawRange(a, b), leger = () => tranche(...T.ombre);
  o.onBeforeRender = (_, __, cm) => { if (cm !== cam && !VR.on || o.userData.loin) leger(); else { const a = o.userData.sansTete ? T.tronc[0] : 0; tranche(a, (o.userData.sansGilet ? nu : fin) - a); } }; o.onBeforeShadow = leger;   // l'ombre et le reflet n'ont pas besoin des boutons
  o.userData.cheveux = peauE(assembler([q + '_cheveux'], MOD.cheveux)[0], mCheveux, sk); return corpsE[q] = o;
}
for (const q of 'AB') corps(q);
function buildCrew() { K.crew = [B.hz, ...B.cz].slice(0, 2).map((z, n) => { const q = 'AB'[n], o = corpsE[q], g = new THREE.Group(); g.add(o, o.userData.cheveux); boat.add(g); o.userData.cheveux.layers.set(0); o.layers.set(0); o.layers.enable(1); return { g, z, n, o, r: REPOS[q], P: {}, Q: {}, s: -1, t: n * 7, main: [0, 1].map(() => ({ g: V3(), a: V3(0, 0, 1), d: V3(0, 0, -1), h: 0 })), pied: [0, 1].map(() => ({ p: V3(), q: new THREE.Quaternion(), k: 1 })) }; }); }
// ----- squelette -----
const _m4 = new THREE.Matrix4(), UN = V3(1, 1, 1), qd = (d, n) => { const y = d.clone().normalize(), z = n.clone().addScaledVector(y, -n.dot(y)).normalize(), x = V3().crossVectors(y, z); return new THREE.Quaternion().setFromRotationMatrix(_m4.makeBasis(x, y, z)); };
const de = (d, n, d1, n1) => qd(d1, n1).multiply(qd(d, n).invert()), melQ = (a, b, t) => a.clone().slerp(b, t), sub = (a, b) => V3().subVectors(a, b), balance = (q, d, d1) => { const e = d.clone().applyQuaternion(q).normalize(); return new THREE.Quaternion().setFromUnitVectors(e, d1.clone().normalize()).multiply(q); };
function plier(a, b, l1, l2, pole) {                                             // deux segments de a vers b : où se place l'articulation du milieu
  const v = sub(b, a), D = v.length(), d = Math.min(D, (l1 + l2) * .998); v.divideScalar(D || 1); const f = a.clone().addScaledVector(v, d), x = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)), n = pole.clone().addScaledVector(v, -pole.dot(v)).normalize(); return [a.clone().addScaledVector(v, x).addScaledVector(n, h), f, n];
}
// po : { p, qB, qT, qH } du bassin, du torse et de la tête ; mains[k] = { g : centre de la prise, a : axe du bout côté index, d : du poignet vers les doigts, pole } ; pieds[k] = { p : cheville, q, pole }
function placer(c, po, dt) {
  const r = c.r, P = c.P, Q = c.Q, pt = (o, k) => sub(r[k], r[o]).applyQuaternion(Q[o]).add(P[o]), met = (k, p, q) => { P[k] = p; Q[k] = q; };
  met('bassin', po.p, po.qB); met('rein', pt('bassin', 'rein'), melQ(po.qB, po.qT, .5)); met('torse', pt('rein', 'torse'), po.qT); met('cou', pt('torse', 'cou'), melQ(po.qT, po.qH, .45)); met('tete', pt('cou', 'tete'), po.qH);
  COTES.forEach((s, k) => {
    const m = po.mains[k], b1 = 'bras1' + s, a1 = 'avant1' + s, mn = 'main' + s, hB = sub(r[a1], r[b1]), fB = sub(r[mn], r[a1]), nB = V3().crossVectors(hB, fB), qM = de(r['doigts' + s], r['axe' + s], m.d, m.a), pr = sub(r['prise' + s], r[mn]).applyQuaternion(qM); let w = m.g.clone().sub(pr);
    met('epaule' + s, pt('torse', 'epaule' + s), po.qT); const e0 = pt('epaule' + s, b1), av = sub(w, e0).normalize(); Q['epaule' + s] = melQ(po.qT, balance(po.qT, sub(r[b1], r['epaule' + s]), sub(e0, P['epaule' + s]).normalize().addScaledVector(av, .45)), .55); const e = pt('epaule' + s, b1);   // l'épaule suit un peu le bras
    const [el, f] = plier(e, w, hB.length(), fB.length(), m.pole); w = f; const h = sub(el, e), fo = sub(w, el), n = V3().crossVectors(h, fo), q2 = de(hB, nB, h, n), qA = de(fB, nB, fo, n);
    met(b1, e, melQ(balance(Q['epaule' + s], hB, h), q2, .4)); met('bras2' + s, sub(r['bras2' + s], r[b1]).applyQuaternion(q2).add(e), q2); met(a1, el, qA); met('avant2' + s, sub(r['avant2' + s], r[a1]).applyQuaternion(qA).add(el), melQ(qA, balance(qM, fB, fo), .65)); met(mn, w, qM); m.prise = w.clone().add(pr);
    const p = po.pieds[k], c1 = 'cuisse1' + s, jb = 'jambe' + s, tB = sub(r[jb], r[c1]), jB = sub(r['pied' + s], r[jb]), av0 = V3(0, 0, -1), hp = pt('bassin', c1), [kn, an, np] = plier(hp, p.p, tB.length(), jB.length(), p.pole), qc = de(tB, av0, sub(kn, hp), np), qj = de(jB, av0, sub(an, kn), np);
    met(c1, hp, melQ(balance(po.qB, tB, sub(kn, hp)), qc, .5)); met('cuisse2' + s, sub(r['cuisse2' + s], r[c1]).applyQuaternion(qc).add(hp), qc); met(jb, kn, qj); met('pied' + s, an, p.q);
  });
  vivre(c, po, dt); OSN.forEach((k, i) => c.o.skeleton.bones[i].matrixWorld.compose(P[k], Q[k], UN));
}
// Ce qui rend vivant : les yeux vont à la cible avant la tête, tressaillent, clignent ; il plisse les yeux au soleil, parle, sourit ; les doigts se ferment sur ce qu'ils tiennent.
const _qA = new THREE.Quaternion(), DEGR = Math.PI / 180;
function vivre(c, po, dt) {
  const { r, P, Q } = c, qh = Q.tete, pt = (o, k) => sub(r[k], r[o]).applyQuaternion(Q[o]).add(P[o]), cause = causeT < 0, parle = cause && (causeT % 1.7 + 1.7) % 1.7 < .85 === !c.n; c.vt = (c.vt || c.n * 3) + dt;
  if ((c.saT = (c.saT || 0) - dt) < 0) { c.saT = hasard(.35, 1.9); c.sa = [hasard(-.05, .05), hasard(-.03, .03)]; }
  const v = c.but ? sub(c.but, P.tete).applyQuaternion(_qA.copy(qh).invert()).normalize() : V3(0, 0, -1), ey = clamp(Math.atan2(-v.x, -v.z) + c.sa[0], -.5, .5), ex = clamp(Math.asin(clamp(v.y, -1, 1)) + c.sa[1], -.32, .24); if (Math.abs(ey - (c.ey || 0)) > .34 && !(c.cl < .2)) c.cl = 0; c.ey = am(c.ey || 0, ey, 26, dt); c.ex = am(c.ex || 0, ex, 26, dt);
  if ((c.clT = (c.clT ?? 2) - dt) < 0) { c.clT = Math.random() < .15 ? .28 : hasard(1.8, 6.5); c.cl = 0; } c.cl = (c.cl ?? 1) + dt; const f = c.cl < .07 ? c.cl / .07 : c.cl < .1 ? 1 : Math.max(0, 1 - (c.cl - .1) / .13), pl = .16 + .10 * (c.so || 0);
  c.so = am(c.so || 0, cause ? .55 : .22, 3, dt); c.bou = am(c.bou || 0, parle ? .012 + .042 * Math.max(0, Math.sin(c.vt * 13) * .6 + Math.sin(c.vt * 21.7) * .5) : .004, 24, dt);
  P.machoire = pt('tete', 'machoire'); Q.machoire = qh.clone().multiply(rX(-c.bou));
  COTES.forEach((s, k) => {
    const e = k * 2 - 1, haut = lerp(pl * .30 - c.ex * .75, .57, f), bas = lerp(pl * .14 + c.so * .05, .10, f); for (const n of ['oeil', 'paup', 'bas']) P[n + s] = pt('tete', n + s); Q['oeil' + s] = qh.clone().multiply(rY(c.ey)).multiply(rX(c.ex)); Q['paup' + s] = qh.clone().multiply(rX(-haut)); Q['bas' + s] = qh.clone().multiply(rX(bas));
    P['sourc' + s] = pt('tete', 'sourc' + s).add(V3(0, -.0016 * pl * 4 + (parle ? .002 * Math.sin(c.vt * 2.3) : 0) - f * .0008, 0).applyQuaternion(qh)); Q['sourc' + s] = qh; P['coin' + s] = pt('tete', 'coin' + s).add(V3(e * .0035, .0042, .0015).multiplyScalar(c.so).applyQuaternion(qh)); Q['coin' + s] = qh;
    const sr = po.mains[k].serre ?? 1; for (let i = 0; i < 5; i++) { let o = 'main' + s; const w = clamp(sr + (1 - sr) * .07 * Math.sin(c.vt * .7 + i * 1.3 + k), 0, 1.1); for (let j = 0; j < 3; j++) { const n = `d${i}${j}${s}`; P[n] = pt(o, n); Q[n] = Q[o].clone().multiply(_qA.setFromAxisAngle(AXES['AB'[c.n]][n], SERRE[i][j] * DEGR * w)); o = n; } }
  });
}
// ----- poses -----
const rY = a => new THREE.Quaternion().setFromAxisAngle(UP, a), rX = a => new THREE.Quaternion().setFromAxisAngle(V3(1, 0, 0), a), rZ = a => new THREE.Quaternion().setFromAxisAngle(V3(0, 0, 1), a);
const oeil = () => { const c = K.crew[0]; return c.P.tete && c.P.tete.clone().add(sub(c.r.oeil, c.r.tete).applyQuaternion(c.Q.torse)).add(V3(0, .03, B.wheel ? .13 : .06)); };   // d'où voit le barreur : un peu en retrait, pour garder ses mains dans l'image
function majCrew() { const loin = O.cam !== 1 && cam.position.distanceTo(boat.position) > 13; for (const c of K.crew) { c.o.userData.loin = loin; c.o.userData.cheveux.visible = !loin && !c.o.userData.sansTete; } porterGilet(); }
// Tout ce qui bouge suit une cible avec un peu de retard : am(valeur, cible, vivacité, dt).
const am = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), amV = (a, b, k, dt) => a.lerp(b, 1 - Math.exp(-k * dt)), penche = (h, f) => new THREE.Quaternion().setFromUnitVectors(UP, UP.clone().lerp(h, f).normalize()), hasard = (a, b) => a + Math.random() * (b - a);
let causeT = 12;                                                                 // de temps en temps ils se parlent : chacun regarde l'autre
// Où il regarde : le génois, l'horizon, les cadrans, le vent qui arrive, l'autre… La tête tourne d'un coup, puis s'arrête, comme en vrai.
function viser(c, qT, dt, force) {
  const w = -S.side, L = B.L, autre = K.crew[1 - c.n]; if ((c.rT = (c.rT || 0) - dt) < 0) {
    const choix = c.n || !B.wheel ? [[4, V3(w * L * .05, L * .5, -L * .35)], [3, V3(-w * 60, 1, -90)], [3, V3(w * 50, 0, -80)], [1.4, V3(w * L * .1, L * .9, -L * .05)], [1, V3(-w * 90, 2, 20)], [1, V3(w * 1.2, B.co[2], -1)]] : [[4, V3(w * L * .06, L * .42, -L * .42)], [4, V3(0, 1, -90)], [1.6, V3(w * L * .12, L * .85, -1)], [1.6, V3(0, B.co[2] + 1.05, B.wz - .3)], [2, V3(-w * 70, 0, -60)], [1.2, V3(w * 70, 1, -70)]];
    let q = Math.random() * choix.reduce((a, x) => a + x[0], 0); c.vise = choix.find(x => (q -= x[0]) < 0)?.[1] || choix[0][1]; c.rT = hasard(1.2, 4.6);
  }
  const cause = causeT < 0 && autre?.P.tete && autre.g.visible, o = c.P.tete || V3(0, 2, 0), v = sub(c.but = force || (cause ? autre.P.tete : c.vise), o).normalize().applyQuaternion(qT.clone().invert()), y = clamp(Math.atan2(-v.x, -v.z), -1.2, 1.2), p = clamp(Math.asin(clamp(v.y, -1, 1)) * .85, -.75, .30);
  c.lac = am(c.lac || 0, y, 7.5, dt); c.tan = am(c.tan || 0, p + (cause ? .07 * Math.max(0, Math.sin(causeT * 7 + c.n * 2)) : 0), 7.5, dt); return qT.clone().multiply(rY(c.lac)).multiply(rX(c.tan));
}
// Un pied posé ne glisse pas : quand il est trop loin de sa place, il fait un pas.
function pas(c, k, p, q, dt) {
  const f = c.pied[k], o = c.pied[1 - k]; if (dt > 5) { f.p.copy(p); f.q.copy(q); f.k = 1; }
  if (f.k >= 1 && o.k >= .75 && (f.p.distanceTo(p) > .09 || f.q.angleTo(q) > .5)) { f.k = 0; f.p0 = f.p.clone(); f.q0 = f.q.clone(); }
  if (f.k < 1) { f.k = Math.min(1, f.k + dt / .34); const e = smooth(0, 1, f.k); f.p.copy(f.p0).lerp(p, e); f.p.y += Math.sin(f.k * Math.PI) * (.03 + .16 * Math.min(.5, f.p0.distanceTo(p))); f.q.copy(f.q0).slerp(q, e); } return f;
}
// La main va vers sa prise, puis y reste collée (tient) tant que le geste dure.
function saisir(c, k, m, tient, dt) { const h = c.main[k]; h.h = clamp(h.h + (tient ? dt / .3 : -dt / .18), 0, 1); amV(h.g, m.g, 6.5, dt); amV(h.a, m.a, 8, dt).normalize(); amV(h.d, m.d, 8, dt).normalize(); const e = smooth(0, 1, h.h); if (h.h >= 1) h.g.copy(m.g); return { g: h.g.clone().lerp(m.g, e), a: h.a.clone().lerp(m.a, e).normalize(), d: h.d.clone(), pole: m.pole, serre: lerp(m.repos ?? .3, 1, e) * (1 - .55 * (m.lache || 0)) }; }
const posB = o => boat.worldToLocal(o.getWorldPosition(V3()));
function poseCrew(grab, pull, t) {
  const [sx, hx, sy, ft] = B.sit, ph = clamp(S.phi, -.5, .5), haut = V3(0, 1, 0).applyQuaternion(boat.quaternion.clone().invert()), fo = sail('foc'), gv = sail('gv'), sauve = S.cap === 1 || S.cap === 2 && S.capT < 5;
  const dt0 = t - (K.crewT ?? -99), saut = dt0 < 0 || dt0 > .5, dt = saut ? 10 : dt0; K.crewT = t; if ((causeT -= saut ? 0 : dt) < -3.4) causeT = hasard(16, 38);
  const da = saut ? 0 : wrap(S.awa - K.crewA) / Math.max(dt, .004); K.crewA = S.awa; K.crewR = saut ? 0 : am(K.crewR || 0, da, 5, dt); const vy = saut ? 0 : (pose.y - K.crewY) / Math.max(dt, .004), ay = saut ? 0 : (vy - (K.crewV || 0)) / Math.max(dt, .004); K.crewY = pose.y; K.crewV = vy; vMou(dt);
  for (const c of K.crew) {
    const tgt = Math.abs(S.crew) < .12 ? Math.sign(c.s) * .8 : clamp(S.crew * 2.2, -1, 1); c.s = am(c.s, tgt, c.n ? 3 : 2.5, dt); const s = c.s, a = Math.abs(s), sg = Math.sign(s) || 1, r = c.r; c.g.visible = !sauve && c.show !== false; if (sauve) { c.h = null; continue; }
    // l'équilibre : le corps cherche la verticale avec un temps de retard, et les genoux encaissent les vagues
    if (!c.h || saut) { c.h = haut.clone(); c.hv = V3(); } else { const n = Math.ceil(dt / .02), e = dt / n; for (let i = 0; i < n; i++) { c.hv.addScaledVector(sub(haut, c.h), 46 * e).multiplyScalar(Math.exp(-8.5 * e)); c.h.addScaledVector(c.hv, e); } } c.fl = am(c.fl || 0, clamp(ay * .014, -.02, .07), 6, dt); if ((c.aT = (c.aT || 0) - dt) < 0) { c.app = c.app > 0 ? -1 : 1; c.aT = hasard(6, 17); } c.ap = am(c.ap || 0, c.app, 1.6, dt);
    const T = t + c.t, vie = .012 * Math.sin(T * 1.5), chv = r.piedG.y + .008, os = r.bassin.y - r.cuisse1G.y, cui = r.cuisse1G.distanceTo(r.jambeG), jambe = cui + r.jambeG.distanceTo(r.piedG), po = { mains: [], pieds: [] }, vue1 = O.cam === 1 && !c.n;
    const role = !BD.on ? c.n ? 'assis' : 'barre' : c.n ? BD.hm ? 'debout' : BD.barre === 'eq' ? 'barre' : BD.eq && (BD.eq.lieu !== 'barre' || BD.eq.tr > 0) ? 'debout' : 'assis' : auPoste1() ? 'barre' : 'debout', bar = role === 'barre'; if (c.role !== role) { c.role = role; if (c.pos) c.pos.copy(c.P.bassin ? V3(c.P.bassin.x, 0, c.P.bassin.z) : c.pos); }
    if (role === 'debout') debout(c, po, c.n ? BD.hm ? nageur(dt, T) : equipierDebout(dt, T) : BD.mer ? nageurMoi(T) : BD.mat ? grimpeur(T) : { x: VU.pied.x, z: VU.pied.z, sol: BD.lieu === 'ponton' ? VU.oeil.y - TAILLE : solV(VU.pied.x, VU.pied.z), oeil: VU.oeil, cap: -VU.y, tan: VU.t, vit: VU.vit, moi: 1, mains: mainsV(T) }, { dt, T, chv, os, jambe, vie });
    else if (B.wheel && bar) barrer(c, po, { s, sg, dt, T, vie, chv, os, jambe, vue1, gv, fo, X: BD.on && !c.n ? mainsV(T) : null });
    else {
      const gros = B.wheel, mou = c.n && !bar && K.mou, X = BD.on && !c.n ? mainsV(T) : null, hk = gros || B.race ? 0 : clamp(Math.abs(S.crew) * 1.15 - .1, 0, 1) * a, sol = B.co[2] + (gros ? 0 : (ft - B.co[2]) * hk), siege = gros ? B.co[3] : sy - .17; let x = mou ? 0 : gros ? sg * (sx - .27) : s * (sx + hx * hk), z = mou ? mou.z + .50 : bar ? B.hz : c.z, cap = mou ? 0 : clamp(s * 1.6, -1, 1) * Math.PI / 2, lev = gros || mou ? 0 : 1 - smooth(.25, .7, a), w = null, puits = 0;
      if (gros) {                                                                 // l'équipière manœuvre le génois : elle va au winch quand l'écoute travaille ou que le bateau vire
        const lee = -S.side * (fo.back ? -1 : 1), vire = Math.abs(S.awa) < .8 && K.crewR * S.awa < 0 && Math.abs(S.awa / K.crewR) < 2.4; w = K.deck.win?.[lee < 0 ? 'gB' : 'gT']; const v = w && c.w === w && !saut ? Math.abs(w.a - c.wa) / Math.max(dt, .004) : 0; c.w = w; c.wa = w?.a; c.act = am(c.act || 0, v, 5, dt); c.agi = saut ? 0 : c.bord !== S.side && c.bord ? 5.5 : c.act > (c.agi > 0 ? 1.2 : 3) || vire ? Math.max(c.agi || 0, 2.2) : (c.agi || 0) - dt; c.bord = S.side; const va = w && c.agi > 0 && !ST.id && fo.up > .5; if (!va) w = null;
        if (w) { puits = B.multi ? 1.53 : deckProf(B, (B.zs - w.p.z) / B.L)[6][0]; x = w.side * Math.min(Math.abs(w.p.x) - (B.multi ? .60 : .42), puits + .01); z = w.p.z - .04; cap = -w.side * Math.PI / 2; }
        c.pos ||= V3(x, 0, z); if (saut) c.pos.set(x, 0, z); const but = V3(x, 0, z); if (c.pos.x * x < 0 || Math.abs(c.pos.x) < .28 && Math.abs(x) > .4) but.z = Math.min(z, c.z - .1); const e = sub(but, c.pos), D = e.length(), D1 = Math.hypot(x - c.pos.x, z - c.pos.z); c.pos.addScaledVector(e, D > 1e-4 ? Math.min(1, dt * Math.min(1.55, .15 + D * 3.6) / D) : 0); c.deb = am(c.deb || 0, w || D1 > .16 ? 1 : 0, w || D1 > .16 ? 6 : 3.2, dt); c.tr = smooth(.1, .4, D1); x = c.pos.x; z = c.pos.z;
      } else { c.deb = mou ? 1 : 0; c.tr = 0; if (mou) c.act = am(c.act || 0, mou.v > .004 ? 1 : 0, 3.5, dt); }      // trimaran : l'équipière se tient au moulin
      c.cap = c.cap == null || saut ? cap : am(c.cap, cap, gros ? 5 : 30, dt); const q = c.cap, av = V3(0, 0, -1).applyAxisAngle(UP, q), dr = V3(1, 0, 0).applyAxisAngle(UP, q), D = c.deb;
      if ((c.vT = (c.vT || 0) - dt) < 0) { c.var = gros ? Math.random() * 3 | 0 : 0; c.vT = hasard(9, 22); } const acc = !gros ? 0 : c.var === 1 ? -.42 : c.var === 2 ? .14 : 0; c.acc = am(c.acc || 0, acc, 1.8, dt);        // assise droite, coudes sur les genoux, ou adossée
      const charge = w && c.act > .5 ? .07 * Math.sin(-w.hr) : 0, dos = lerp((gros ? .13 : .1) + (B.id === 'deriveur' ? .62 : .26) * hk + .5 * clamp(-ph * sg, -.2, .5) * a + c.acc, w ? -.68 : mou ? -.30 - .34 * c.act + .05 * c.act * Math.sin(mou.a * 2) : -.34, D) + vie + charge;
      po.p = V3(x, lerp(siege + .1 + os + lev * .22, B.co[2] + chv + jambe * (w ? .945 : .86) + os - c.fl, D), z).addScaledVector(av, (w ? 0 : -.08) * D); const eq = penche(c.h, lerp(gros ? .25 : .12, .75, D)); po.qB = eq.clone().multiply(rY(q)).multiply(rX(dos * lerp(.7 + .4 * hk, .5, D))); po.qT = eq.clone().multiply(rY(q * (w ? 1 : .86) + (c.lac || 0) * .16)).multiply(rX(dos * (1 - .3 * hk) - (gros ? .08 * (1 - D) : 0)));
      po.qH = viser(c, po.qT, dt, w && c.act > .4 ? w.p : null);
      const at = (d, h, l) => po.p.clone().addScaledVector(av, d).addScaledVector(dr, l).add(V3(0, h - os, 0)), sh = at(-Math.sin(dos) * .45, .45, 0), arr = sg > 0 ? 0 : 1;   // arr : la main du côté de l'arrière
      const ec = c.n ? fo : gv, ve = saut ? 0 : (ec.sheet - (c.ec ?? ec.sheet)) / Math.max(dt, .004); c.ec = ec.sheet; c.bo = am(c.bo || 0, clamp(ve * 4, 0, 1), 4, dt); c.ph = (c.ph || 0) + dt * 7 * c.bo;       // on borde par brassées
      [-1, 1].forEach((e, k) => {
        const genou = w && !B.multi && c.tr < .6 && k === (w.side > 0 ? 0 : 1);                                                // au winch : un genou sur le banc, l'autre pied au fond du cockpit
        const pd = gros ? lerp(cui * .93, .12, D) : 0, p = genou ? po.p.clone().addScaledVector(av, -.33).addScaledVector(dr, e * .13).setY(siege + .075) : w && c.tr < .6 ? V3(w.side * (puits - .27), sol + chv, z).addScaledVector(dr, e * .16) : gros || mou ? V3(0, sol + chv, 0).add(at(pd + (D > .5 ? e * .06 : (c.var === 2 ? .10 * e : 0)), 0, e * lerp(.15, .17, D)).setY(0)) : V3(sg * (sx - .47), sol + chv + .05 * hk, z).addScaledVector(dr, e * .13), f = pas(c, k, p, rY(q - e * .15).multiply(rX(genou ? -1.25 : .35 * hk)), dt);
        po.pieds.push({ p: f.p.clone(), q: f.q.clone(), pole: V3(0, genou ? -.8 : 1 - D * .8, 0).addScaledVector(av, .6 + D).addScaledVector(dr, e * .18) });
        const pole = V3(0, -1, 0).addScaledVector(dr, e * .8).addScaledVector(av, -.3); let tient = false, g = c.var === 1 && gros ? at(.44, .20, e * .10) : at(.33, .135, e * .15), A = dr.clone().multiplyScalar(-e).addScaledVector(av, .35), d = av.clone().addScaledVector(V3(0, -1, 0), .25);      // au repos : le poing sur la cuisse
        const tenir = (p, b, t = true) => { tient = t; g = p; A = b; d = sub(p, sh).normalize().addScaledVector(av, .5); };
        if (gros && c.var === 2 && !w && e * sg < 0 === false) { g = at(-.02, .30, e * .42); A = av.clone(); d = dr.clone().multiplyScalar(e).add(V3(0, -.4, 0)); }                            // un bras posé sur l'hiloire
        if (gros && c.tr > .3) { g = at(.34, .34 + .05 * Math.sin(T * 6 + e), e * .27); A = dr.clone().multiplyScalar(-e).add(V3(0, .45, 0)).addScaledVector(av, .2); d = av.clone().add(V3(0, -.25, 0)); }
        if (w && c.tr < .5) { if (k === (w.side > 0 ? 1 : 0)) tenir(posB(w.pg).add(V3(0, .055 * w.k, 0)), V3(0, 1, 0), c.tr < .2); else tenir(V3(w.p.x - w.side * .05, w.p.y + .035, w.p.z + (w.side > 0 ? -1 : 1) * (w.side > 0 ? .34 : .34)), av.clone().addScaledVector(dr, -e * .4), c.tr < .2); d.add(V3(0, -.25, 0)); }
        if (mou) { const h = -mou.a + (e > 0 ? 0 : Math.PI); tenir(V3(e * .30, mou.y + .21 * Math.cos(h), mou.z + .21 * Math.sin(h)), dr.clone().multiplyScalar(-e)); d.add(V3(0, -.25, 0)); } else if (X?.[k]) { tient = true; g = X[k].g; A = X[k].a; d = X[k].d; } else if (bar && k === arr) tenir(grab.clone(), sub(grab, V3(grab.x - s * .4, grab.y - .12, grab.z + .08)).negate()); else if (!gros && k !== arr) { const tire = .16 * Math.sin(c.ph + c.n) * c.bo, p = c.n ? at(.36 - tire, .24 + tire * .8, e * .1) : pull.clone().lerp(sh, .55 + tire); if (!c.n && !B.race || c.bo > .08) tenir(p, sub(c.n ? V3(sg * .2, ft + .2, z - .4) : pull, p)); }
        const m = saisir(c, k, { g, a: A, d, pole }, tient, dt); po.mains.push(m);
      });
    }
    placer(c, po, dt); if (bar) K.crew[0].hand = po.mains[s > 0 ? 0 : 1].prise;
  }
}
// À la roue, debout. Chaque main garde sa prise sur la jante qui tourne ; quand elle part trop loin, elle lâche et reprend plus haut, l'une après l'autre.
function barrer(c, po, { s, sg, dt, T, vie, chv, os, jambe, vue1, gv, fo, X }) {
  const w = K.wheel.position, y0 = B.co[2], x = s * .15, zp = B.hz + .13, h = c.h, R = K.wr, tour = S.helm * 2.6, app = vue1 ? 0 : c.ap; po.p = V3(x + h.x / h.y * .34 + .032 * app, y0 + chv + jambe * (.968 - .006 * Math.abs(app)) + os - c.fl, zp + h.z / h.y * .2); po.qB = penche(h, .5).multiply(rZ(-.035 * app)); po.qT = penche(h, .88).multiply(rY(vue1 ? 0 : (c.lac || 0) * .2)).multiply(rZ(.03 * app)).multiply(rX(-.07 + vie - c.fl * .8)); po.qH = viser(c, po.qT, dt);
  if (!c.geste && (c.gT = (c.gT ?? 9) - dt) < 0) { c.gT = hasard(15, 34); if (!vue1 && Math.abs(S.r) < .06) c.geste = { k: Math.random() * 2 | 0, t: 0 }; } if (c.geste && (c.geste.t += dt) > 2.1) c.geste = null;                                          // il se frotte la barbe
  [-1, 1].forEach((e, k) => {
    if (X?.[k]) { po.mains.push(saisir(c, k, X[k], true, dt)); c.main[k].k = 1; c.main[k].b = e * .82 + s * .15 - tour; const f = pas(c, k, V3(x + e * .135, y0 + chv, zp + .05 - e * .05), rY(-e * .14), dt); po.pieds.push({ p: f.p.clone(), q: f.q.clone(), pole: V3(e * .06, 0, -1) }); return; }
    const m = c.main[k], repos = e * .82 + s * .15, borne = v => clamp(v, repos - .62, repos + .62); m.b ??= repos - tour; if (dt > 5) { m.b = repos - tour; m.k = 1; } let an = m.b + tour; const o = c.main[1 - k];
    if ((m.k ?? 1) >= 1 && (o.k ?? 1) >= .8 && Math.abs(an - repos) > .78) { m.k = 0; m.b0 = m.b; m.b1 = repos - Math.sign(an - repos) * .5 - tour; } if ((m.k ?? 1) < 1) { m.k = Math.min(1, m.k + dt / .36); m.b = lerp(m.b0, m.b1, smooth(0, 1, m.k)); an = m.b + tour; } else an = borne(an) * .15 + an * .85;
    const l = Math.sin(Math.PI * (m.k ?? 1)), RR = R - .05 * l; let g = V3(w.x + Math.sin(an) * RR, w.y + Math.cos(an) * RR, w.z + .075 * l), A = V3(-e * Math.cos(an), e * Math.sin(an), 0).multiplyScalar(Math.sign(Math.cos(an)) || 1), d = V3(-e * .15, -.25, -1), tient = true;
    if (c.geste?.k === k && c.P.tete) { const q = c.Q.tete, f = c.geste.t; if (f > .15 && f < 1.75) { g = V3(e * .025, -.012 + .014 * Math.sin(f * 8), -.150).applyQuaternion(q).add(c.P.tete); A = V3(-e, .2, 0).applyQuaternion(q); d = V3(-e * .35, .6, -.5).applyQuaternion(q); tient = false; } }
    po.mains.push(saisir(c, k, { g, a: A, d, pole: V3(e * .55, -1, .3), lache: l }, tient, dt)); const f = pas(c, k, V3(x + e * .135, y0 + chv, zp + .05 - e * .05), rY(-e * .14), dt); po.pieds.push({ p: f.p.clone(), q: f.q.clone(), pole: V3(e * .06, 0, -1) });
  });
}
// Debout n'importe où à bord : la tête est donnée, le reste du corps la suit. d : pieds (x, z, sol), oeil, cap, vit (vitesse de marche), mains : une prise par main, ou rien.
function debout(c, po, d, { dt, T, chv, os, jambe, vie }) {
  const r = c.r, hb = r.oeil.y - r.bassin.y, H0 = chv + jambe * .985 + os + hb, v = d.vit || 0; c.cap = c.cap == null || dt > 5 ? d.corps ?? d.cap : c.cap + wrap((d.corps ?? d.cap) - c.cap) * (1 - Math.exp(-(d.moi || v > .3 || d.mains ? 10 : 4) * dt)); const q = c.cap, av = V3(0, 0, -1).applyAxisAngle(UP, q), dr = V3(1, 0, 0).applyAxisAngle(UP, q), de = V3(d.oeil.x - d.x, 0, d.oeil.z - d.z), bas = d.assis ? 0 : Math.max(0, H0 + d.sol - d.oeil.y), th = c.th = am(c.th || 0, d.assis ? -.24 : clamp(Math.max(Math.asin(clamp((de.dot(av) + .03) / hb, -.2, .92)), Math.min(.85, bas * .85)), -.12, 1.15), 9, dt);
  const eq = penche(c.h, .45), pi = eq.clone().multiply(rY(q)); po.qB = pi.clone().multiply(rX(-th * .5)); po.qT = pi.clone().multiply(rY(.05 * Math.sin((c.ma || 0)) * Math.min(1, v))).multiply(rX(-th - .03 * Math.min(1, v) + vie)); po.qH = d.moi ? eq.clone().multiply(rY(d.cap)).multiply(rX(clamp(d.tan, -.9, .5))) : viser(c, po.qT, dt, d.but);
  const h = sub(r.rein, r.bassin).applyQuaternion(po.qB).add(sub(r.torse, r.rein).applyQuaternion(melQ(po.qB, po.qT, .5))).add(sub(r.cou, r.torse).applyQuaternion(po.qT)).add(sub(r.tete, r.cou).applyQuaternion(melQ(po.qT, po.qH, .45))).add(sub(r.oeil, r.tete).applyQuaternion(po.qH)); po.p = d.oeil.clone().sub(h).addScaledVector(av, d.moi ? -.085 : 0); if (!d.assis) po.p.y = Math.min(po.p.y, d.sol + chv + jambe * .985 + os) - c.fl * .5; c.ma = (c.ma || 0) + dt * v * 4.4;
  const base = V3(po.p.x, 0, po.p.z).lerp(V3(d.x, 0, d.z), .45); [-1, 1].forEach((e, k) => {
    const X = d.mains?.[k], sw = Math.sin(c.ma) * e * Math.min(1, v), f = pas(c, k, base.clone().addScaledVector(dr, e * .115).addScaledVector(av, .04 + v * .20 - (th > .5 ? e * .10 : 0)).setY(d.sol + chv), rY(q - e * .16), dt); po.pieds.push(d.pieds ? d.pieds[k] : { p: f.p.clone(), q: f.q.clone(), pole: V3(0, 0, 0).addScaledVector(av, 1).addScaledVector(dr, e * .14) });
    const rep = { g: po.p.clone().addScaledVector(dr, e * (.255 + .05 * th)).addScaledVector(av, .05 + .20 * th - .20 * sw).add(V3(0, -.10 + .05 * Math.abs(sw), 0)), a: av.clone().add(V3(0, .15, 0)), d: V3(0, -1, 0).addScaledVector(av, .25 - .3 * sw), pole: V3(0, -.35, 0).addScaledVector(dr, e * .35).addScaledVector(av, -1) }; po.mains.push(saisir(c, k, X || rep, !!X, dt));
  });
}
// Le vent dans les cheveux et les vêtements : décalage calculé dans le shader.
const uMou = { uVent: { value: V3() }, uQueue: { value: V3() }, uTe: { value: 0 } }, queue = { v: V3(), p: null };
function vMou(dt) {
  const f = Math.min(dt, .1), V = uMou.uVent.value.set(-Math.sin(S.awa), 0, Math.cos(S.awa)).multiplyScalar(clamp(S.aws / 14, 0, 1.3)); uMou.uTe.value = (uMou.uTe.value + f) % 1000; const c = K.crew[1], t = c?.P.tete; if (!t) return; const q = uMou.uQueue.value, dp = queue.p ? sub(t, queue.p) : V3(); queue.p = t.clone(); if (dt > 1) return q.set(0, 0, 0);
  const n = Math.ceil(f / .02) || 1, e = f / n, but = V.clone().multiplyScalar(.10).add(V3(0, .02 * V.length(), 0)); q.sub(dp.clampLength(0, .08)); for (let i = 0; i < n; i++) { queue.v.addScaledVector(sub(but, q), 60 * e).multiplyScalar(Math.exp(-5 * e)); q.addScaledVector(queue.v, e); } q.clampLength(0, .16);
}
