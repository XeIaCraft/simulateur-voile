// ===== Modèles faits dans Blender (ressources/) =====
// Dans la version en un seul fichier, les ressources sont dans la page (window.__ressources).
const RES = window.__ressources, enBlob = {}, gestion = new THREE.LoadingManager();
if (RES) gestion.setURLModifier(u => { const k = Object.keys(RES).find(k => u.endsWith(k)); return k ? enBlob[k] ||= URL.createObjectURL(new Blob([Uint8Array.from(atob(RES[k]), c => c.charCodeAt(0))])) : u; });
const gestion_lire = async u => (await fetch(gestion.resolveURL(u))).arrayBuffer();
const ktx = new THREE.KTX2Loader(gestion).setTranscoderPath('basis/').detectSupport(R), glb = new THREE.GLTFLoader(gestion).setKTX2Loader(ktx).setMeshoptDecoder(THREE.MeshoptDecoder);
const MOD = {}, [cordC, cordN, teckC, teckN, skidN, cuirC, cuirN, toileN, equiC, equiM, skipC, skipM, cheC, merV, merE, boisC, solC, cabL, cabR] = await Promise.all([...['cordage_couleur', 'cordage_relief', 'teck_couleur', 'teck_relief', 'antiderapant_relief', 'cuir_couleur', 'cuir_relief', 'toile_relief', 'equipiere_couleur', 'equipiere_matiere', 'skipper_couleur', 'skipper_matiere', 'cheveux_couleur', 'mer_vagues', 'mer_ecume', 'bois_couleur', 'plancher_couleur', 'cabine_lumiere', 'cabine_reflet'].map(k => ktx.loadAsync(`ressources/${k}.ktx2`)), ...['winch', 'cockpit', 'cabine', 'ombre', 'moteur', 'barre', 'rouf', 'pont', 'mat_deriveur', 'mat_quillard', 'mat_croiseur', 'mat_ketch', 'mat_goelette', 'mat_catamaran', 'mat_imoca', 'mat_trimaran', 'loin', 'equipage', 'cheveux', 'deriveur', 'quillard', 'ketch', 'goelette', 'catamaran', 'imoca', 'trimaran', 'navires'].map(async n => { MOD[n] = {}; (await glb.loadAsync(`ressources/${n}.glb`)).scene.traverse(o => { if (o.name) MOD[n][o.name] = o; if (o.isMesh) { o.receiveShadow = o.geometry.userData.garde = o.material.userData.garde = true; for (const t of [o.material.map, o.material.normalMap, o.material.roughnessMap]) if (t) t.anisotropy = 4; } }); })]);
cordC.colorSpace = teckC.colorSpace = cuirC.colorSpace = equiC.colorSpace = skipC.colorSpace = cheC.colorSpace = boisC.colorSpace = solC.colorSpace = THREE.SRGBColorSpace; for (const t of [boisC, solC, cordC, cordN, teckC, teckN, skidN, cuirC, cuirN, toileN, equiC, equiM, skipC, skipM, merV, merE]) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; }

merV.anisotropy = 4; wu.uVg.value = merV; wu.uEc.value = merE;
const mFantome = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false });   // ne se voit pas, mais fait de l'ombre

// ----- matières du pont -----
// Filet des trampolines : mailles nouées, à jour entre les fils.
const [filetTex, mailleTex] = [9, 17].map(gros => canvasTex(128, 128, (c, w) => { c.clearRect(0, 0, w, w); c.strokeStyle = gros > 9 ? '#2a2c30' : '#1b1c1f'; c.lineWidth = gros; c.lineCap = 'round'; for (const [a, b] of [[0, 32], [0, 96], [1, 32], [1, 96]]) { c.beginPath(); for (let i = -8; i <= 136; i += 4) { const k = b + 2.5 * Math.sin(i / 32 * Math.PI); a ? c.lineTo(k, i) : c.lineTo(i, k); } c.stroke(); } c.fillStyle = '#2b2c30'; for (const x of [32, 96]) for (const y of [32, 96]) { c.beginPath(); c.arc(x, y, gros * .95, 0, 7); c.fill(); } })); for (const t of [filetTex, mailleTex]) t.wrapS = t.wrapT = THREE.RepeatWrapping;
// creux : le modèle porte l'ombre des creux dans la couleur de ses sommets. Elle éteint la lumière du ciel, pas celle du soleil, et retient un peu de sel.
const MAT = { gelcoat: { c: '#dedbd1', r: .24 }, antiderapant: { c: '#cfccc2', r: .58, n: skidN, f: .7 }, teck: { c: '#ffffff', r: .74, m: teckC, n: teckN }, noir: { c: '#17181a', r: .55 }, plexi: { c: '#0a0f12', r: .06 }, inox: { c: '#e4e6e8', r: .17, mt: 1 }, cuir: { c: '#ffffff', r: .5, m: cuirC, n: cuirN }, corde: { c: '#cfc8b4', r: .85 }, rouge: { c: '#b3261c', r: .3 }, toile: { c: '#1b466b', r: .92, n: toileN, f: .9 }, alu: { c: '#b4b9bc', r: .36, mt: 1 }, etiquette: { c: '#ffffff', r: .5 }, bosse: { c: '#2c6f9e', r: .85 }, bouee: { c: '#f0bf1c', r: .62 }, bouee_b: { c: '#cfd4d4', r: .4 }, vernis: { c: '#e39a5c', r: .2, m: teckC }, boudin: { c: '#7d8488', r: .55 }, filet: { c: '#ffffff', r: .9, tr: 1, m: filetTex }, maille: { c: '#ffffff', r: .9, tr: 1, m: mailleTex }, fume: { c: '#0b1418', r: .05, tr: 1, op: .58 }, carbone: { c: '#1b1e21', r: .36 }, sac: { c: '#a9abaa', r: .85 } }, faites = {};
// uMouil : eau sur le pont, 0 sec, 1 ruisselant. Elle fonce ce qui boit (teck, toile), fait briller ce qui est lisse, et coule vers l'arrière.
const uMouil = { value: 0 }, uMouT = { value: 0 }, BOIT = { teck: .46, antiderapant: .16, gelcoat: .05, toile: .5, corde: .42, sac: .4, cuir: .3, boudin: .2, vernis: .06 }, LISSE = { toile: .5, corde: .6, sac: .5, cuir: .3, teck: .30, antiderapant: .20, boudin: .3 };   // BOIT : assombri par l'eau ; LISSE : rugosité une fois mouillé
function eauSur(s, nom) {
  s.uniforms.uMouil = uMouil; s.uniforms.uMouT = uMouT; s.uniforms.uEau = { value: merV }; s.uniforms.uInvB = wu.uInv; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform mat4 uInvB;varying vec3 vSurB;').replace('#include <begin_vertex>', '#include <begin_vertex>\n vSurB=(uInvB*modelMatrix*vec4(position,1.)).xyz;');
  s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 vSurB;uniform float uMouil,uMouT;uniform sampler2D uEau;float mou=0.;').replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
   if(uMouil>.003){ vec4 e1=texture2D(uEau,vSurB.xz*.55); mou=smoothstep(.0,.35,uMouil*1.35-e1.x*.36-e1.z*.30+.02); roughnessFactor=mix(roughnessFactor,min(roughnessFactor,${(LISSE[nom] ?? .09).toFixed(2)}),mou*.88); diffuseColor.rgb*=1.-${(BOIT[nom] ?? .04).toFixed(2)}*mou; }`).replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
   if(mou>.01){ vec2 e2=texture2D(uEau,vec2(vSurB.x*2.6+vSurB.y*1.3,vSurB.z*1.7-uMouT*.16)).xy+texture2D(uEau,vec2(vSurB.x*6.1,vSurB.z*4.3+vSurB.y*3.-uMouT*.31)).zw-1.; normal=normalize(mix(normal,nonPerturbedNormal,mou*.55)+(viewMatrix*vec4(e2.x,0.,e2.y,0.)).xyz*mou*.13); }`);
}
const creuser = m => { const nom = m.name; m.onBeforeCompile = s => { eauSur(s, nom); s.fragmentShader = s.fragmentShader.replace('#include <color_fragment>', 'float creux=vColor.r; diffuseColor.rgb*=mix(vec3(.74,.71,.66),vec3(1.),smoothstep(.05,.6,creux));').replace('#include <aomap_fragment>', 'reflectedLight.indirectDiffuse*=creux; reflectedLight.indirectSpecular*=computeSpecularOcclusion(saturate(dot(geometryNormal,geometryViewDir)),creux,material.roughness);'); }; m.customProgramCacheKey = () => 'creux' + (BOIT[nom] ?? 0); m.userData.creux = true; return m; };
function matiere(nom, creux) {
  const k = nom + !!creux; if (faites[k]) return faites[k]; const d = MAT[nom], m = faites[k] = std(d.c, d.r, d.mt || 0, { side: creux ? THREE.FrontSide : THREE.DoubleSide, vertexColors: !!creux }); if (d.m) m.map = d.m; if (d.n) { m.normalMap = d.n; m.normalScale.setScalar(d.f || 1); } m.userData.garde = true; m.name = nom; if (d.tr) { m.transparent = true; m.opacity = d.op ?? 1; m.depthWrite = false; m.side = THREE.DoubleSide; }
  if (creux) return creuser(m); if (!d.tr && nom !== 'etiquette') { m.onBeforeCompile = s => eauSur(s, nom); m.customProgramCacheKey = () => 'mouille' + (BOIT[nom] ?? 0); } return m;
}

// ----- cordages tressés -----
// Le canal alpha de la texture est le fil traceur, qui garde sa couleur claire. libre : texture à part, pour faire défiler le bout.
// Couleur 'sommets' : chaque bout porte la sienne dans ses sommets, et tous se dessinent en un seul appel.
const TOUR = 2 * Math.PI * .0062, teintes = {};                               // une tuile = une circonférence du bout de 12 mm
function cordage(c, libre) {
  if (!libre && teintes[c]) return teintes[c]; const S = c === 'sommets', m = std('#ffffff', .82, 0, { vertexColors: S }), u = { uTeinte: { value: new THREE.Color(S ? '#ffffff' : c) }, uFil: { value: new THREE.Color('#e9e4d6') } }; m.map = libre ? cordC.clone() : cordC; m.normalMap = libre ? cordN.clone() : cordN; m.normalScale.set(1.1, 1.1);
  m.onBeforeCompile = s => { Object.assign(s.uniforms, u); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uTeinte,uFil;').replace('#include <map_fragment>', '#include <map_fragment>\n diffuseColor=vec4(sampledDiffuseColor.rgb*mix(' + (S ? 'vColor.rgb' : 'uTeinte') + ',uFil,sampledDiffuseColor.a),1.);').replace('#include <color_fragment>', ''); }; m.customProgramCacheKey = () => 'cordage' + S; m.userData.garde = !libre; m.defiler = x => { m.map.offset.x = m.normalMap.offset.x = x % 1; }; return libre ? m : teintes[c] = m;
}
function boutGeo(pts, r, K = 7, tour = .24) {                                    // tube le long des points, tressage à l'échelle. Les sections se resserrent dans les virages, une droite n'en a que deux.
  const c = new THREE.CatmullRomCurve3(pts, false, 'centripetal'), N = Math.min(900, Math.max(12, Math.round(c.getLength() / .008))), F = c.getPoints(N), p = [], no = [], uv = [], I = [], t = V3(), t0 = V3(), n = V3(), b = V3(), v = V3(); let L = 0, l0 = -9, k = 0;
  for (let i = 0; i <= N; i++) {
    if (i) L += F[i].distanceTo(F[i - 1]); t.subVectors(F[Math.min(N, i + 1)], F[Math.max(0, i - 1)]).normalize(); if (i && i < N && t.angleTo(t0) < tour && L - l0 < .7) continue;
    if (!i) n.set(Math.abs(t.x) < .8 ? 1 : 0, Math.abs(t.x) < .8 ? 0 : 1, 0); n.addScaledVector(t, -n.dot(t)).normalize(); b.crossVectors(t, n);
    for (let j = 0; j <= K; j++) { const a = j / K * 2 * Math.PI; v.set(0, 0, 0).addScaledVector(n, -Math.cos(a)).addScaledVector(b, Math.sin(a)); no.push(v.x, v.y, v.z); p.push(F[i].x + v.x * r, F[i].y + v.y * r, F[i].z + v.z * r); uv.push(L / (2 * Math.PI * r), j / K); if (k && j < K) { const q = (K + 1) * k + j; I.push(q - K - 1, q, q - K, q, q + 1, q - K); } }
    t0.copy(t); l0 = L; k++;
  }
  const g = new THREE.BufferGeometry(); for (const [m, d, e] of [['position', p, 3], ['normal', no, 3], ['uv', uv, 2]]) g.setAttribute(m, new THREE.Float32BufferAttribute(d, e)); g.setIndex(I); return g;
}
const cordages = L => {                                                         // [[points, rayon, couleur]] -> tous les bouts en un seul objet
  const p = [], n = [], u = [], c = [], I = [], k = new THREE.Color(); for (const [P, r, col] of L) { const g = boutGeo(P, r, 6), o = p.length / 3, a = g.attributes; p.push(...a.position.array); n.push(...a.normal.array); u.push(...a.uv.array); k.set(col); for (let i = 0; i < a.position.count; i++) c.push(k.r, k.g, k.b); for (const i of g.index.array) I.push(o + i); g.dispose(); }
  const g = new THREE.BufferGeometry(); for (const [m, v, t] of [['position', p, 3], ['normal', n, 3], ['uv', u, 2], ['color', c, 3]]) g.setAttribute(m, new THREE.Float32BufferAttribute(v, t)); g.setIndex(I); const o = new THREE.Mesh(g, cordage('sommets')); o.castShadow = o.receiveShadow = true; return o;
};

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
for (const n of ['cockpit', 'barre', 'rouf', 'pont', 'mat_deriveur', 'mat_quillard', 'mat_croiseur', 'mat_ketch', 'mat_goelette', 'mat_catamaran', 'mat_imoca', 'mat_trimaran', 'deriveur', 'quillard', 'ketch', 'goelette', 'catamaran', 'imoca', 'trimaran']) for (const o of Object.values(MOD[n])) if (o.isMesh) { const m = matiere(o.material.name, o.material.name !== 'etiquette'); o.material = m.metalness ? metal(m, n.endsWith('goelette') && m.name === 'inox', false) : m; }
// De loin, le cockpit et le rouf du croiseur sont une seule pièce légère (blender/loin.py) : un appel au lieu de vingt.
MOD.loin.loin.traverse(o => { if (o.isMesh) { o.material = std('#ffffff', .4, 0, { vertexColors: true, side: THREE.DoubleSide }); o.material.userData.garde = o.castShadow = true; } });
