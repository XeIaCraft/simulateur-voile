// ===== Équipage =====
// Deux personnes faites dans blender/equipage.py. Le modèle est au repos, bras écartés ; à chaque image, poseCrew dit où vont le bassin, les pieds et
// les mains, et placer() en déduit l'angle de chaque articulation. Tout est dans le repère du bateau.
const OSN = MOD.equipage.equipage.userData.noms, COTES = ['G', 'D'], REPOS = {}, corpsE = {}; for (const q of 'AB') { REPOS[q] = {}; for (const [k, v] of Object.entries(MOD.equipage.equipage.userData.os[q])) REPOS[q][k] = V3(...v); }
// Teinte et rugosité par zone : peau, veste, pantalon, chemise, casquette, gilet, lunettes, souliers, sangle, boucle.
const TENUES = { A: ['#f6dfcd', '#b3231a', '#1c2836', '#dfe6ec', '#c2ad86', '#20262b', '#08090b', '#c9b7a6', '#16191c', '#8f959a'], B: ['#fbe6da', '#e2a512', '#39424a', '#9db4c6', '#e9e6dd', '#20262b', '#0b0a09', '#a99a8c', '#16191c', '#8f959a'] }, RUG = [.5, .6, .86, .85, .9, .62, .08, .5, .75, .3];
const mEquipage = std('#ffffff', .7, 0, { vertexColors: true, map: equiC, normalMap: equiN }); mEquipage.userData.garde = true; mEquipage.normalScale.set(1.25, 1.25);
mEquipage.onBeforeCompile = s => {
  s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float rug; varying float vRug;').replace('#include <uv_vertex>', '#include <uv_vertex>\nvRug=rug;');
  s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vRug;').replace('#include <color_fragment>', 'float creux=vColor.a; diffuseColor.rgb*=vColor.rgb*mix(vec3(.62,.55,.52),vec3(1.),smoothstep(.1,.8,creux));').replace('#include <roughnessmap_fragment>', 'float roughnessFactor=vRug;').replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse*=creux; reflectedLight.indirectSpecular*=computeSpecularOcclusion(saturate(dot(geometryNormal,geometryViewDir)),creux,material.roughness);');
};
function corps(q) {                                                               // tête, tronc, membres, puis la version légère : un seul objet, dont on ne dessine qu'une tranche
  const p = [], n = [], u = [], j = [], w = [], c = [], r = [], I = [], v = V3(), k = new THREE.Color(), T = {}; for (const m of ['tete', 'tronc', 'membres', 'ombre']) {
    const o = MOD.equipage[q + '_' + m], a = o.geometry.attributes, b = p.length / 3, i0 = I.length; o.updateWorldMatrix(true, false);
    for (let i = 0; i < a.position.count; i++) { v.fromBufferAttribute(a.position, i).applyMatrix4(o.matrixWorld); p.push(v.x, v.y, v.z); v.fromBufferAttribute(a.normal, i).normalize(); n.push(v.x, v.y, v.z); u.push(a.uv.getX(i), a.uv.getY(i)); for (const g of ['getX', 'getY', 'getZ', 'getW']) { j.push(a.skinIndex[g](i)); w.push(a.skinWeight[g](i)); } const z = Math.round(a.color.getY(i) * 255 / 16); k.set(TENUES[q][z]); c.push(k.r, k.g, k.b, a.color.getX(i)); r.push(RUG[z]); }
    for (const i of o.geometry.index.array) I.push(b + i); T[m] = [i0, I.length - i0];
  }
  const g = new THREE.BufferGeometry(); for (const [nom, t, e] of [['position', p, 3], ['normal', n, 3], ['uv', u, 2], ['skinWeight', w, 4], ['color', c, 4], ['rug', r, 1]]) g.setAttribute(nom, new THREE.Float32BufferAttribute(t, e)); g.setAttribute('skinIndex', new THREE.Uint8BufferAttribute(j, 4)); g.setIndex(I); g.userData.garde = true;
  const os = OSN.map(() => { const b = new THREE.Bone(); b.matrixAutoUpdate = b.matrixWorldAutoUpdate = false; return b; }), o = new THREE.SkinnedMesh(g, mEquipage); o.bindMode = 'detached'; o.bind(new THREE.Skeleton(os, OSN.map(k => { const t = REPOS[q][k]; return new THREE.Matrix4().makeTranslation(-t.x, -t.y, -t.z); })), new THREE.Matrix4());
  o.frustumCulled = false; o.boundingSphere = new THREE.Sphere(V3(0, 1, 0), 3); o.castShadow = o.receiveShadow = true; const fin = T.membres[0] + T.membres[1], tranche = (a, b) => g.setDrawRange(a, b), leger = () => tranche(...T.ombre);
  o.onBeforeRender = (_, __, cm) => { if (cm !== cam && !VR.on || o.userData.loin) leger(); else { const a = o.userData.sansTete ? T.tronc[0] : 0; tranche(a, fin - a); } }; o.onBeforeShadow = leger;   // l'ombre et le reflet n'ont pas besoin des boutons
  return corpsE[q] = o;
}
for (const q of 'AB') corps(q);
function buildCrew() { K.crew = [B.hz, ...B.cz].slice(0, 2).map((z, n) => { const q = 'AB'[n], o = corpsE[q], g = new THREE.Group(); g.add(o); boat.add(g); o.layers.set(0); o.layers.enable(1); return { g, z, n, o, r: REPOS[q], P: {}, Q: {}, s: -1, t: n * 7 }; }); }
// ----- squelette -----
const _m4 = new THREE.Matrix4(), UN = V3(1, 1, 1), qd = (d, n) => { const y = d.clone().normalize(), z = n.clone().addScaledVector(y, -n.dot(y)).normalize(), x = V3().crossVectors(y, z); return new THREE.Quaternion().setFromRotationMatrix(_m4.makeBasis(x, y, z)); };
const de = (d, n, d1, n1) => qd(d1, n1).multiply(qd(d, n).invert()), melQ = (a, b, t) => a.clone().slerp(b, t), sub = (a, b) => V3().subVectors(a, b), balance = (q, d, d1) => { const e = d.clone().applyQuaternion(q).normalize(); return new THREE.Quaternion().setFromUnitVectors(e, d1.clone().normalize()).multiply(q); };
function plier(a, b, l1, l2, pole) {                                             // deux segments de a vers b : où se place l'articulation du milieu
  const v = sub(b, a), D = v.length(), d = Math.min(D, (l1 + l2) * .998); v.divideScalar(D || 1); const f = a.clone().addScaledVector(v, d), x = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - x * x)), n = pole.clone().addScaledVector(v, -pole.dot(v)).normalize(); return [a.clone().addScaledVector(v, x).addScaledVector(n, h), f, n];
}
// po : { p, qB, qT, qH } du bassin, du torse et de la tête ; mains[k] = { g : centre de la prise, a : axe du bout côté index, d : du poignet vers les doigts, pole } ; pieds[k] = { p : cheville, q, pole }
function placer(c, po) {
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
  OSN.forEach((k, i) => c.o.skeleton.bones[i].matrixWorld.compose(P[k], Q[k], UN));
}
// ----- poses -----
const rY = a => new THREE.Quaternion().setFromAxisAngle(UP, a), rX = a => new THREE.Quaternion().setFromAxisAngle(V3(1, 0, 0), a), rZ = a => new THREE.Quaternion().setFromAxisAngle(V3(0, 0, 1), a);
const oeil = () => { const c = K.crew[0]; return c.P.tete && c.P.tete.clone().add(sub(c.r.oeil, c.r.tete).applyQuaternion(c.Q.torse)).add(V3(0, .03, B.wheel ? .13 : .06)); };   // d'où voit le barreur : un peu en retrait, pour garder ses mains dans l'image
function majCrew() { const loin = O.cam !== 1 && cam.position.distanceTo(boat.position) > 13; for (const c of K.crew) c.o.userData.loin = loin; }
function poseCrew(grab, pull, t) {
  const [sx, hx, sy, ft] = B.sit, ph = clamp(S.phi, -.5, .5); for (const c of K.crew) {
    const tgt = Math.abs(S.crew) < .12 ? Math.sign(c.s) * .8 : clamp(S.crew * 2.2, -1, 1); c.s += (tgt - c.s) * .07; const s = c.s, a = Math.abs(s), sg = Math.sign(s) || 1, z = c.z, r = c.r, cap = S.cap === 1 || S.cap === 2 && S.capT < 5; c.g.visible = !cap && c.show !== false; if (cap) continue;
    const T = t + c.t, vie = .012 * Math.sin(T * 1.5), va = .5 * Math.sin(T * .31) + .5 * Math.sin(T * .127 + 2), chv = r.piedG.y + .008, os = r.bassin.y - r.cuisse1G.y, jambe = r.cuisse1G.distanceTo(r.jambeG) + r.jambeG.distanceTo(r.piedG), po = { mains: [], pieds: [] };   // la poitrine respire, le regard se promène
    if (B.wheel && !c.n) {                                                        // à la roue, debout : les pieds restent, le corps cherche la verticale
      const w = K.wheel.position, y0 = B.co[2], x = s * .15, zp = z + .13; po.p = V3(x - Math.tan(ph) * .34, y0 + chv + jambe * .972 + os, zp); po.qB = rZ(ph * .5); po.qT = rZ(ph * .85).multiply(rX(-.07 + vie)); po.qH = rZ(ph * .9).multiply(rY(sg * .1 + va * .35)).multiply(rX(.04 + .05 * Math.sin(T * .4)));
      for (const e of [-1, 1]) {
        const an = e * .8 + s * .2 - S.helm * .5 - ph * .5, R = K.wr; po.mains.push({ g: V3(w.x + Math.sin(an) * R, w.y + Math.cos(an) * R, w.z), a: V3(-e * Math.cos(an), e * Math.sin(an), 0), d: V3(-e * .15, -.25, -1), pole: V3(e * .55, -1, .3) });
        po.pieds.push({ p: V3(x + e * .125, y0 + chv, zp + .05 - e * .05), q: rY(-e * .12), pole: V3(e * .06, 0, -1) });
      }
    } else {                                                                      // assis, face à l'intérieur ; en passant d'un bord à l'autre, on se lève un peu
      const gros = B.wheel, hk = gros ? 0 : clamp(Math.abs(S.crew) * 1.15 - .1, 0, 1) * a, x = gros ? s * (sx - .27) : s * (sx + hx * hk), sol = B.co[2] + (gros ? 0 : (ft - B.co[2]) * hk), siege = gros ? B.co[3] : sy - .17, q = clamp(s * 1.6, -1, 1) * Math.PI / 2, lev = 1 - smooth(.25, .7, a), av = V3(0, 0, -1).applyAxisAngle(UP, q), dr = V3(1, 0, 0).applyAxisAngle(UP, q), dos = (gros ? .13 : .1) + .6 * hk + .5 * clamp(-ph * sg, -.2, .5) * a + vie;
      po.p = V3(x, siege + .1 + os + lev * .22, z); po.qB = rY(q).multiply(rX(dos * .7)); po.qT = rY(q * .82).multiply(rX(dos - (gros ? .08 : 0))); po.qH = rY(q * .3 + va * .4).multiply(rX(.1 + .06 * Math.sin(T * .37)));
      const cui = r.cuisse1G.distanceTo(r.jambeG), at = (d, h, l) => po.p.clone().addScaledVector(av, d).addScaledVector(dr, l).add(V3(0, h - os, 0)), sh = at(-Math.sin(dos) * .45, .45, 0), arr = sg > 0 ? 0 : 1;   // arr : la main du côté de l'arrière
      [-1, 1].forEach((e, k) => {
        po.pieds.push({ p: gros ? V3(0, sol + chv, 0).add(at(cui * .93, 0, e * .15).setY(0)) : V3(sg * (sx - .47), sol + chv + .05 * hk, z).addScaledVector(dr, e * .13), q: rY(q - e * .15).multiply(rX(.35 * hk)), pole: V3(0, 1, 0).addScaledVector(av, .6).addScaledVector(dr, e * .18) });
        const pole = V3(0, -1, 0).addScaledVector(dr, e * .8).addScaledVector(av, -.3); let g = at(.33, .135, e * .15), A = dr.clone().multiplyScalar(-e).addScaledVector(av, .35), d = av.clone().addScaledVector(V3(0, -1, 0), .25);      // au repos : le poing sur la cuisse
        const tenir = (p, b) => { g = p; A = b; d = sub(p, sh).normalize().addScaledVector(av, .5); };
        if (!c.n && k === arr) tenir(grab.clone(), sub(grab, V3(grab.x - s * .4, grab.y - .12, grab.z + .08)).negate()); else if (!gros && k !== arr) { const p = c.n ? at(.36, .24, e * .1) : pull.clone().lerp(sh, .55); tenir(p, sub(c.n ? V3(sg * .2, ft + .2, z - .4) : pull, p)); }
        po.mains.push({ g, a: A, d, pole });
      });
    }
    placer(c, po); if (!c.n) c.hand = po.mains[s > 0 ? 0 : 1].prise;
  }
}
