// ===== Modèles faits dans Blender (ressources/) =====
// Dans la version en un seul fichier, les ressources sont dans la page (window.__ressources).
const RES = window.__ressources, enBlob = {}, gestion = new THREE.LoadingManager();
if (RES) gestion.setURLModifier(u => { const k = Object.keys(RES).find(k => u.endsWith(k)); return k ? enBlob[k] ||= URL.createObjectURL(new Blob([Uint8Array.from(atob(RES[k]), c => c.charCodeAt(0))])) : u; });
const ktx = new THREE.KTX2Loader(gestion).setTranscoderPath('basis/').detectSupport(R), glb = new THREE.GLTFLoader(gestion).setKTX2Loader(ktx).setMeshoptDecoder(THREE.MeshoptDecoder);
const MOD = {}, [cordC, cordN, teckC, teckN, skidN, cuirC, cuirN] = await Promise.all([...['cordage_couleur', 'cordage_relief', 'teck_couleur', 'teck_relief', 'antiderapant_relief', 'cuir_couleur', 'cuir_relief'].map(k => ktx.loadAsync(`ressources/${k}.ktx2`)), ...['winch', 'cockpit', 'barre'].map(async n => { MOD[n] = {}; (await glb.loadAsync(`ressources/${n}.glb`)).scene.traverse(o => { if (o.name) MOD[n][o.name] = o; if (o.isMesh) { o.receiveShadow = o.geometry.userData.garde = o.material.userData.garde = true; for (const t of [o.material.map, o.material.normalMap, o.material.roughnessMap]) if (t) t.anisotropy = 4; } }); })]);
cordC.colorSpace = teckC.colorSpace = cuirC.colorSpace = THREE.SRGBColorSpace; for (const t of [cordC, cordN, teckC, teckN, skidN, cuirC, cuirN]) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; }

const mFantome = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false });   // ne se voit pas, mais fait de l'ombre

// ----- matières du pont -----
// creux : le modèle porte l'ombre des creux dans la couleur de ses sommets. Elle éteint la lumière du ciel, pas celle du soleil, et retient un peu de sel.
const MAT = { gelcoat: { c: '#dedbd1', r: .24 }, antiderapant: { c: '#cfccc2', r: .58, n: skidN, f: .7 }, teck: { c: '#ffffff', r: .74, m: teckC, n: teckN }, noir: { c: '#17181a', r: .55 }, plexi: { c: '#0a0f12', r: .06 }, inox: { c: '#e4e6e8', r: .17, mt: 1 }, cuir: { c: '#ffffff', r: .5, m: cuirC, n: cuirN }, corde: { c: '#cfc8b4', r: .85 }, rouge: { c: '#b3261c', r: .3 } }, faites = {};
const creuser = m => { m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', 'float creux=vColor.r; diffuseColor.rgb*=mix(vec3(.74,.71,.66),vec3(1.),smoothstep(.05,.6,creux));').replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse*=creux; reflectedLight.indirectSpecular*=computeSpecularOcclusion(saturate(dot(geometryNormal,geometryViewDir)),creux,material.roughness);'); }; m.customProgramCacheKey = () => 'creux'; m.userData.creux = true; return m; };
function matiere(nom, creux) {
  const k = nom + !!creux; if (faites[k]) return faites[k]; const d = MAT[nom], m = faites[k] = std(d.c, d.r, d.mt || 0, { side: creux ? THREE.FrontSide : THREE.DoubleSide, vertexColors: !!creux }); if (d.m) m.map = d.m; if (d.n) { m.normalMap = d.n; m.normalScale.setScalar(d.f || 1); } m.userData.garde = true; m.name = nom;
  return creux ? creuser(m) : m;
}

// ----- cordages tressés -----
// Le canal alpha de la texture est le fil traceur, qui garde sa couleur claire. libre : texture à part, pour faire défiler le bout.
const TOUR = 2 * Math.PI * .0062, teintes = {};                               // une tuile = une circonférence du bout de 12 mm
function cordage(c, libre) {
  if (!libre && teintes[c]) return teintes[c]; const m = std('#ffffff', .82), u = { uTeinte: { value: new THREE.Color(c) }, uFil: { value: new THREE.Color('#e9e4d6') } }; m.map = libre ? cordC.clone() : cordC; m.normalMap = libre ? cordN.clone() : cordN; m.normalScale.set(1.1, 1.1);
  m.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uTeinte,uFil;').replace('#include <map_fragment>', '#include <map_fragment>\n diffuseColor=vec4(sampledDiffuseColor.rgb*mix(uTeinte,uFil,sampledDiffuseColor.a),1.);'); }; m.customProgramCacheKey = () => 'cordage'; m.defiler = x => { m.map.offset.x = m.normalMap.offset.x = x % 1; }; return libre ? m : teintes[c] = m;
}
function boutGeo(pts, r, K = 7, pas = .026) {                                   // tube le long des points, tressage à l'échelle
  const c = new THREE.CatmullRomCurve3(pts, false, 'centripetal'), L = c.getLength(), g = new THREE.TubeGeometry(c, Math.max(4, Math.min(260, Math.round(L / pas))), r, K), uv = g.attributes.uv, n = L / (2 * Math.PI * r); for (let i = 0; i < uv.count; i++) uv.setX(i, uv.getX(i) * n); return g;
}

// ----- reflets du bateau dans le métal -----
// Une photo à 360° prise au ras du winch (ciel, coque, pont, voiles) remplace le ciel seul. Elle tourne avec le bateau et se refait une face par image, sans à-coup.
const metaux = [], metal = (m, bronze, tribord) => { const k = m.uuid + bronze + tribord; let q = metaux.find(q => q.k === k); if (!q) { q = { k, tribord, m: m.clone() }; if (m.userData.creux) creuser(q.m); q.m.userData.garde = true; if (bronze) q.m.color.set('#e0a95a'); if (sonde.rt) q.m.envMap = sonde.rt.texture; metaux.push(q); } return q.m; };
const sonde = { cube: new THREE.WebGLCubeRenderTarget(128, { type: THREE.HalfFloatType }), rt: null, face: 0, due: true, q: new THREE.Quaternion(), q1: new THREE.Quaternion(), demi: new THREE.Quaternion(0, 1, 0, 0) }; sonde.cam = new THREE.CubeCamera(.03, 5000, sonde.cube); sonde.cam.coordinateSystem = R.coordinateSystem; sonde.cam.updateCoordinateSystem(); for (const c of sonde.cam.children) c.layers.set(2); sun.layers.enable(2);   // calque 2 : le bateau seul
function refleter() {
  const w = K.deck?.win?.gB, o = sonde, q = new THREE.Quaternion(); if (!w) return; if (!o.face && 2 * Math.acos(Math.min(1, Math.abs(o.q.dot(boat.quaternion)))) > .7) o.due = true;
  if (o.due) {
    if (!o.face) o.q1.copy(boat.quaternion); const u = skyM.uniforms, f = scene.fog, d = u.uDisk.value; do {                 // au tout début, les six faces d'un coup
      const c = o.cam.children[o.face], p = w.p.clone().add(V3(0, .16 * w.k, 0)).applyMatrix4(boat.matrixWorld); o.cam.position.copy(p); o.cam.updateMatrixWorld(true); envS.children[0].position.copy(p);
      u.uEnv.value = 1; u.uDisk.value = .06; scene.fog = null; R.setRenderTarget(o.cube, o.face); c.layers.enable(0); R.render(envS, c); c.layers.set(2); R.autoClear = false; R.render(scene, c); R.autoClear = true; R.setRenderTarget(null); u.uEnv.value = 0; u.uDisk.value = d; scene.fog = f;
    } while (++o.face < 6 && !o.rt); envS.children[0].position.set(0, 0, 0);
    if (o.face > 5) { o.rt?.dispose(); o.rt = pm.fromCubemap(o.cube.texture); o.q.copy(o.q1); o.face = 0; o.due = false; for (const { m } of metaux) m.envMap = o.rt.texture; }
  }
  if (o.rt) for (const { m, tribord } of metaux) { q.copy(o.q).invert(); if (tribord) q.premultiply(o.demi); m.envMapRotation.setFromQuaternion(q.premultiply(boat.quaternion)); }
}
for (const n of ['cockpit', 'barre']) for (const o of Object.values(MOD[n])) if (o.isMesh) { const m = matiere(o.material.name, true); o.material = m.metalness ? metal(m, false, false) : m; }
