// ===== Ombres et reflets allégés =====
// L'ombre d'un taquet ou le reflet d'un visage dans les vagues n'ont pas besoin de tous leurs triangles. Chaque pièce lourde du bateau et de l'équipage reçoit une seconde liste de triangles, quatre fois plus courte, posée sur les mêmes points. Elle sert dans la carte d'ombre et dans le miroir de l'eau ; l'œil, lui, voit toujours la pièce entière.
const LEG = { vu: new WeakSet(), file: [], pret: false, n: 0 }; THREE.MeshoptSimplifier.ready.then(() => { LEG.pret = true; }, () => {});
function allegeUne(g) {
  if (g.userData.leg !== undefined) return; g.userData.leg = null; const P = g.attributes.position, I = g.index, n = P.count, q = new Float32Array(n * 3); for (let i = 0; i < n; i++) { q[i * 3] = P.getX(i); q[i * 3 + 1] = P.getY(i); q[i * 3 + 2] = P.getZ(i); }
  const s = Math.max(1e-6, g.userData.ech || 1), [r] = THREE.MeshoptSimplifier.simplify(new Uint32Array(I.array), q, 3, Math.floor(I.count * .22 / 3) * 3, .02 / s, ['ErrorAbsolute', 'Prune', 'Permissive']); if (r.length > I.count * .8 || r.length < 3) return; g.userData.leg = new THREE.BufferAttribute(n < 65536 ? new Uint16Array(r) : r, 1);
}
const legOn = g => { const l = g.userData.leg; if (l && g.index !== l) { g.userData.entier = g.index; g.index = l; } }, legOff = g => { if (g.userData.entier) { g.index = g.userData.entier; g.userData.entier = null; } };
function allege(racine) {                                                      // à appeler de temps en temps : prend en charge les pièces nouvelles
  racine.traverse(o => { if (!o.isMesh || o.isInstancedMesh || o.isSkinnedMesh || LEG.vu.has(o)) return; LEG.vu.add(o); const g = o.geometry; if (!g.index || g.index.count < 1500 || g.groups.length > 1 || g.attributes.position.version > 2 || g.drawRange.count !== Infinity) return; g.userData.ech = new THREE.Vector3().setFromMatrixScale(o.matrixWorld).x; LEG.file.push(g);
    o.onBeforeShadow = () => legOn(g); o.onAfterShadow = () => legOff(g); const a = o.onBeforeRender, b = o.onAfterRender; o.onBeforeRender = function (r, s, c, ...x) { if (c === vc || LEG.loin) legOn(g); a.call(this, r, s, c, ...x); }; o.onAfterRender = function (r, s, c, ...x) { legOff(g); b.call(this, r, s, c, ...x); }; });
}
function allegeSuite() { if (!LEG.pret) return; LEG.loin = !VR.on && cam.position.distanceTo(boat.position) * cam.fov / 50 > 17 + B.L * .4;   // vu de loin, le bateau lui-même s'allège
  const t = performance.now(); while (LEG.file.length && performance.now() - t < 5) allegeUne(LEG.file.shift()); if (LEG.n++ % 90 === 20) allege(boat); }

