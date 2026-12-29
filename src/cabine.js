// ===== La cabine du croiseur : on pousse le capot, on descend l'échelle, on s'assied à la table à cartes =====
// Tout est dans blender/cabine.py. L'image cabine_lumiere porte trois éclairages cuits : rouge, le jour qui entre ; vert, les plafonniers ; bleu, la lampe de la table à cartes.
// Le soleil, lui, est vrai : il passe par les hublots et la descente, et ses taches glissent sur le bois quand le bateau roule.
const SC = -.35, CAB = { g: null, vu: false, ded: false, cap: 0, t: 0, nuit: 1, ro: 0, pl: 0, son: 0, page: 'livre', plan: JSON.parse(MOD.cabine.cabine.userData.plan), S: {} };
const cabU = { uJo: { value: V3() }, uPl: { value: V3() }, uRo: { value: V3() }, uLe: { value: .8 }, uVe: { value: V3(0, 0, 1) } }; cabL.channel = 1; cabL.minFilter = cabR.minFilter = THREE.LinearFilter;
// Les métaux reflètent la cabine, pas la mer : une vue de tout le tour, faite du milieu du carré, par un jour blanc.
const cabE = (() => { const s = new THREE.Scene(), g = new THREE.SphereGeometry(5, 48, 24), m = new THREE.ShaderMaterial({ side: THREE.BackSide, uniforms: { t: { value: cabR } }, vertexShader: 'varying vec3 d;void main(){d=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec3 d;uniform sampler2D t;void main(){vec3 n=normalize(d),c=texture2D(t,vec2(atan(n.z,n.x)/6.2831853+.5,.5-asin(clamp(n.y,-1.,1.))/3.1415927)).rgb;gl_FragColor=vec4(c*c,1.);}' }); s.add(new THREE.Mesh(g, m)); const r = pm.fromScene(s).texture; g.dispose(); m.dispose(); cabR.dispose(); return r; })(), matsC = [];
function matCab(nom, o = {}) {
  const { led, ...p } = o, uni = nom === 'uni', m = std('#ffffff', .5, 0, { vertexColors: uni, ...p }); m.lightMap = cabL; m.envMap = cabE; matsC.push(m); m.name = nom; m.userData.garde = true;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, cabU); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vRm;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvRm=vec2(uv.x,1.-uv.y);');
    let f = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vRm; uniform vec3 uJo,uPl,uRo; uniform float uLe;').replace('#include <lights_fragment_maps>', `vec3 cl=texture2D(lightMap,vLightMapUv).rgb; cl*=cl; cl.r=pow(cl.r,.75)*.8; irradiance=(cl.r*uJo+cl.g*uPl+cl.b*uRo)*PI;
      vec3 re=getIBLRadiance(geometryViewDir,geometryNormal,material.roughness); radiance=re*uJo+min(re,vec3(.07))*(uPl*3.+uRo*.6)+(cl.g*uPl+cl.b*uRo)*.15;`);
    if (uni) f = f.replace('#include <roughnessmap_fragment>', 'float roughnessFactor=vRm.x;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=vRm.y>.6?0.:vRm.y*2.;').replace('#include <emissivemap_fragment>', 'if(vRm.y>.95)totalEmissiveRadiance+=uPl*6.; else if(vRm.y>.8)totalEmissiveRadiance+=uRo*8.;');
    if (led) f = f.replace('#include <emissivemap_fragment>', 'float sat=max(diffuseColor.r,max(diffuseColor.g,diffuseColor.b))-min(diffuseColor.r,min(diffuseColor.g,diffuseColor.b)); totalEmissiveRadiance+=diffuseColor.rgb*smoothstep(.42,.60,sat)*uLe;');
    s.fragmentShader = f;
  }; m.customProgramCacheKey = () => `cabine${+uni}${+!!led}`; return m;
}
// Le moteur est dans une boîte noire : la lumière ne lui vient que de la cabine, par devant.
function matMot(o = {}) {
  const m = std('#ffffff', .5, 0, { vertexColors: true, ...o }); m.envMap = cabE; matsC.push(m); m.name = 'moteur'; m.userData.garde = true;
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, cabU); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vRm;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvRm=vec2(uv.x,1.-uv.y);');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vRm; uniform vec3 uJo,uPl,uRo,uVe;').replace('#include <roughnessmap_fragment>', 'float roughnessFactor=vRm.x;').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=vRm.y*2.;').replace('#include <lights_fragment_maps>', `float kV=.30+.70*max(0.,dot(geometryNormal,uVe)); irradiance=(uJo*.13+uPl*.42+uRo*.012)*kV*PI;
      vec3 re=getIBLRadiance(geometryViewDir,geometryNormal,material.roughness); radiance=re*uJo*.55+min(re,vec3(.07))*uPl*3.+(uPl*.05+uJo*.01)*kV;`).replace('#include <aomap_fragment>', 'reflectedLight.directDiffuse*=0.; reflectedLight.directSpecular*=0.;');
  }; m.customProgramCacheKey = () => 'moteur'; return m;
}
const toile_ = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.flipY = false; t.anisotropy = 8; return { c, g: c.getContext('2d'), t, k: null }; };

// ----- montage : une fois pour toutes, puis raccroché au bateau -----
function monterCabine() {
  const M = MOD.cabine, Q = MOD.cockpit; CAB.g ||= (() => {
    const g = new THREE.Group(), mat = { uni: matCab('uni'), bois: matCab('bois', { map: boisC, roughness: .27 }), plancher: matCab('plancher', { map: solC, roughness: .33 }), coussin: matCab('coussin', { color: new THREE.Color(.05, .08, .13), roughness: .93, normalMap: toileN, normalScale: new THREE.Vector2(.8, .8) }) };
    const E_ = CAB.ech = new THREE.Group(); g.add(E_); for (const n of ['cabine', 'echelle']) { (n === 'echelle' ? E_ : g).add(M[n]); M[n].traverse(o => { if (o.isMesh) { o.castShadow = o.material.name !== 'uni'; o.material = mat[o.material.name]; } }); }
    const Mo = MOD.moteur, G_ = CAB.mo = new THREE.Group(), mm = matMot(), mv = matMot({ transparent: true, opacity: .22, depthWrite: false }); CAB.pm = JSON.parse(Mo.moteur.userData.plan); CAB.pi = {}; G_.visible = false; g.add(G_); for (const n of ['moteur', 'verres']) { Mo[n].material = n === 'verres' ? mv : mm; G_.add(Mo[n]); } for (const [k, p] of Object.entries(CAB.pm)) { const q = CAB.pi[k] = new THREE.Group(); Mo[k].material = mm; q.add(Mo[k]); q.position.set(...p); G_.add(q); } CAB.pi.jauge.add(CAB.pi.huile);
    const bas = CAB.bas = new THREE.Mesh(new THREE.BoxGeometry(.58, .07, .01), new THREE.MeshBasicMaterial({ color: '#060504' })); bas.material.userData.garde = true; bas.position.set(0, -.335, 1.612); g.add(bas);   // sous l'échelle fermée, le noir du compartiment
    const om = MOD.ombre.ombre; om.material = new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, side: THREE.DoubleSide }); om.material.userData.garde = om.castShadow = true; g.add(om);
    CAB.S.elec = toile_(624, 768); CAB.S.carte = toile_(1024, 990); CAB.S.livre = toile_(1024, 728); const P = CAB.P = toile_(1024, 256);
    for (const k of ['elec', 'carte', 'livre']) { const o = M['s_' + k]; o.material = matCab('surface', { map: CAB.S[k].t, roughness: k === 'elec' ? .42 : .9, led: k === 'elec' }); o.userData.surf = k; o.castShadow = false; g.add(o); }
    // les petites faces partagent une image : [où, largeur, hauteur]
    const pm = matCab('petits', { map: P.t, roughness: .3, led: true }); for (const [k, x, y, w, h] of [['horloge', 0, 0, 256, 256], ['baro', 256, 0, 256, 256], ['vhf', 512, 0, 256, 141], ['gps', 768, 0, 201, 256]]) { const o = M['s_' + k], u = o.geometry.attributes.uv, a = new Float32Array(u.count * 2); for (let i = 0; i < u.count; i++) { a[i * 2] = (x + u.getX(i) * w) / 1024; a[i * 2 + 1] = (y + u.getY(i) * h) / 256; } o.geometry.setAttribute('uv', new THREE.BufferAttribute(a, 2)); o.material = pm; o.userData.surf = k; o.castShadow = false; g.add(o); }
    // rupteurs et coupe-batteries : de vraies pièces, posées sur le tableau et éclairées comme lui
    const u1 = M.s_elec.geometry.attributes.uv1; let u = 0, v = 0; for (let i = 0; i < u1.count; i++) { u += u1.getX(i) / u1.count; v += u1.getY(i) / u1.count; }
    for (const [k, n] of [['rupteur', Object.keys(NDJ).length], ['coupe', 3]]) { const s = M[k], q = s.geometry.clone().applyMatrix4((s.updateMatrix(), s.matrix)); q.userData.garde = true; const a = new Float32Array(q.attributes.position.count * 2); for (let i = 0; i < a.length; i += 2) { a[i] = u; a[i + 1] = v; } q.setAttribute('uv1', new THREE.BufferAttribute(a, 2)); const o = CAB[k] = new THREE.InstancedMesh(q, mat.uni, n); o.frustumCulled = false; g.add(o); } return g;
  })(); boat.add(Q.interieur, Q.capot, Q.panneaux, CAB.g); for (const o of [Q.interieur, Q.capot, Q.panneaux, CAB.g]) o.traverse(q => q.layers.set(0)); for (const o of [Q.capot, Q.panneaux]) o.traverse(q => { if (q.isMesh) q.castShadow = q.material.name !== 'plexi'; }); CAB.cap = 0; majCabine(9);
}

// ----- les places du bord, en bas -----
const lieuxCab = () => { const L = {}, add = (id, n, e, g, h) => { L[id] = { id, n, zone: 2, e: V3(...e), g: V3(...g), r: [], ded: 1, h }; }; add('cuisine', 'Cuisine', [-.10, SC + TAILLE, .60], [-.75, .45, .95]); add('carte', 'Table à cartes', [.82, .93, 1.34], [.93, .47, .70], .93); add('carre', 'Carré', [-.42, SC + TAILLE, -.50], [-.45, 1.02, -1.4]); add('avant', 'Cabine avant', [.30, SC + 1.52, -1.74], [0, .40, -3.2]); add('moteur', 'Échelle, moteur', [0, .62, .62], [0, .10, 1.60], .62); return L; };
const NC = { pied: [0, 1.00], mil: [0, .18], cuisine: [-.10, .60], moteur: [0, .62], siege: [.36, 1.16], carte: [.82, 1.34], pb: [-.42, -.06], carre: [-.42, -.50], tb: [.42, -.06], pt: [.40, -1.16], porte: [.35, -1.42], avant: [.30, -1.74] }, AC = ['pied cuisine', 'cuisine mil', 'pied moteur', 'moteur mil', 'pied siege', 'siege carte', 'siege mil', 'mil pb', 'pb carre', 'mil tb', 'tb pt', 'pt porte', 'porte avant', 'pied mil'].map(q => q.split(' '));
function trajet(a, b) { const P = { [a]: null }, F = [a]; while (F.length) { const n = F.shift(); if (n === b) break; for (const [p, q] of AC) for (const [u, v] of [[p, q], [q, p]]) if (u === n && !(v in P)) { P[v] = n; F.push(v); } } const R = []; for (let n = b; n; n = P[n]) R.unshift(n); return R; }
const plafC = z => z > 1.24 ? 9 : surfY(B, 0, z) - .10, oeilC = (x, z, h) => V3(x, h ?? Math.min(SC + TAILLE, plafC(z) - .13), z), ESC = [[0, 1.95, 2.12], [0, 1.60, 1.80], [0, 1.44, 1.46]];
const ouverte = () => BD.capot && !BD.pann && !BD.ech, fermeeDit = () => BD.ech ? 'L’échelle est posée derrière : il faut d’abord la remettre.' : BD.capot ? 'Les panneaux de descente sont en place.' : 'Le capot de descente est fermé.';
// Le chemin qui passe par l'échelle : on enjambe le seuil, on se baisse sous l'arceau, on descend.
function cheminCab(de, id, depart) {
  const a = BD.L[de]?.ded, b = BD.L[id].ded, near = (x, z) => Object.keys(NC).reduce((r, k) => { const d = Math.hypot(NC[k][0] - x, NC[k][1] - z); return d < r[1] ? [k, d] : r; }, ['', 9])[0], P = [], d0 = a ? near(depart.x, depart.z) : 'pied', pas = n => oeilC(...NC[n], BD.L[n]?.h);
  if (!a) P.push(...chemin(de, 'descente', depart).P, ...ESC.map(q => V3(...q))); else P.push(depart.clone()); const T = b ? trajet(d0, id) : trajet(d0, 'pied'); P.push(...T.slice(a && T.length > 1 ? 1 : 0).map(pas)); if (!b) { P.push(...ESC.slice().reverse().map(q => V3(...q))); const s = chemin('descente', id, BD.L.descente.e.clone()).P; P.push(...s); }
  let l = 0; const cum = [0]; for (let i = 1; i < P.length; i++) cum.push(l += P[i].distanceTo(P[i - 1])); return { P, cum, l: Math.max(.01, l), cab: 1 };
}
const dedans = () => !!(BD.tr ? BD.tr.cab && VU.oeil.z < 1.87 && VU.oeil.y < 1.75 : BD.L[BD.lieu]?.ded);
const SOLS = [[-.33, .34, .12, 1.24], [-.46, .46, -.06, .32], [-.47, -.37, -1.22, .1], [.36, .47, -1.28, .1], [.27, .46, -1.62, -1.2], [-.40, .48, -1.92, -1.55]], passeC = (x, z) => SOLS.some(([a, b, c, d]) => x >= a && x <= b && z >= c && z <= d);

// ----- ce qu'on lit de près. e : où l'on met la tête, c : ce qu'on regarde, w et h : ce qui doit tenir dans la vue -----
const p_ = CAB.plan, PRS = { elec: { l: 'carte', e: [.71, .775, .87], c: p_.elec, w: .42, h: .51 }, carte: { l: 'carte' }, livre: { l: 'carte', e: [p_.livre[0] + .03, .84, p_.livre[2] + .20], c: p_.livre, w: .31, h: .22 }, vhf: { l: 'carte', e: [.86, .90, .62], c: [1.15, .86, .59], w: .20, h: .15 }, gps: { l: 'carte', e: [1.02, .66, .74], c: p_.gps, w: .09, h: .13 }, horloge: { l: 'carre', e: [-.42, 1.13, -.92], c: p_.horloge, w: .20, h: .19 }, baro: { l: 'carre', e: [-.62, 1.13, -.92], c: p_.baro, w: .20, h: .19 } };
const surfs_ = () => ['elec', 'carte', 'livre', 'vhf', 'gps', 'horloge', 'baro'].map(k => MOD.cabine['s_' + k]), rayC = new THREE.Raycaster();
function viseCab(x, y) { if (!CAB.vu) return null; rayC.setFromCamera(new THREE.Vector2(x / W * 2 - 1, 1 - y / Hh * 2), cam); const h = rayC.intersectObjects(surfs_(), false)[0]; if (!h) return null; const k = h.object.userData.surf, u = h.uv.clone(); return { k, u: u.x, v: u.y, d: h.distance, p: boat.worldToLocal(h.point.clone()) }; }
const zoomSurf = (f, a) => { const q = PRS[VU.surf], d = Math.hypot(...q.e.map((v, i) => v - q.c[i])); return clamp(Math.tan(f * RAD / 2) / Math.max(q.h * .54 / d, q.w * .54 / d / a), .8, 6); };
function quitterSurf() { VU.surf = null; VU.loupe = null; }
function voirSurf(k) {
  const q = PRS[k]; if (BD.lieu !== q.l || BD.tr) return vaA(q.l, () => voirSurf(k)); if (k === 'carte') { VU.regarde = V3(.80, TY_, .82); VU.libre = false; return ouvreCarte(''); }
  VU.surf = k; const c = V3(...q.c.slice(0, 3)); VU.loupe = () => c; VU.libre = false; VU.zoom = 1; CAB.t = 0;
}
const TY_ = .40;
// Une touche sur une face : la première fois on s'en approche, ensuite on agit dessus.
function toucheCab(x, y) {
  const h = viseCab(x, y); if (VU.surf) { if (!h || h.k !== VU.surf) { quitterSurf(); return true; } VU.appui = { p: h.p, t: .45 }; if (h.k === 'elec') { const px = h.u * 780, py = h.v * 960, z = PAN.elec.zones().find(q => px >= q.x && px <= q.x + q.w && py >= q.y && py <= q.y + q.h); if (z) { clac(1); z.f(1); CAB.t = 0; } } else gesteSurf(h.k, h.p); return true; }
  if (!h || h.d > 2.8) return false; voirSurf(h.k); return true;
}
function gesteSurf(k, p) {
  if (k === 'livre') choisirV(p, CAB.page === 'livre' ? 'Livre de bord' : 'Annuaire des marées', [[CAB.page === 'livre' ? 'Prendre l’annuaire des marées' : 'Reprendre le livre de bord', () => { CAB.page = CAB.page === 'livre' ? 'mar' : 'livre'; CAB.t = 0; }]]);
  else if (k === 'baro') choisirV(p, `Baromètre, ${fr(BD.baro ?? 1016)} hectopascals`, [['Poser le repère sur l’aiguille', () => { BD.rep = [BD.baro ?? 1016, heureBord()]; CAB.t = 0; journal(`Baromètre ${fr(BD.baro ?? 1016)} hPa`); }]]);
  else if (k === 'gps') { BD.gps = !BD.gps; clac(1); CAB.t = 0; } else if (k === 'vhf') { if (!(BD.dj.vhf && sousV())) return vois('La VHF ne s’allume pas.', '', 2.5); choisirV(p, 'VHF, canal 16', [['Écouter la météo', () => { journal('Bulletin météo écouté'); radioV(bulletinReel()); }]]); }
}
// La radio parle : une phrase après l'autre, au rythme de la voix.
let radT = []; function radioV(t) { radT = t.split(/(?<=[.!?])\s+|\n/).filter(Boolean); }
function vieRadio() { if (!radT.length || G.msgT > .15) return; if (!(BD.dj.vhf && sousV())) { radT = []; return; } const t = radT.shift(); vois(`« ${t} »`, '', 1.4 + t.length * .055); }

// ----- ce qui s'ouvre et s'allume -----
const lampesC = () => BD.dj.ecl && sousV() ? clamp((BD.vS - 10.4) / 1.8, 0, 1.1) : 0;
const capotOb = () => _ob('capot', 'Capot de descente', () => BD.capot ? 'poussé vers l’avant' : 'fermé', V3(0, CAB.ded ? 1.50 : 1.66, BD.capot ? 1.30 : 1.86), () => [[BD.capot ? 'Le refermer' : 'Le pousser vers l’avant', 1.5, () => { BD.capot = !BD.capot; clac(1); }]]);
function objetsDescente(L) { L.push(capotOb(), _ob('pann', 'Panneaux de descente', () => BD.pann ? 'en place' : 'rangés dans le coffre', BD.pann ? V3(0, 1.12, 1.88) : V3(-.72, surfY(B, -.72, 2.75) + .04, 2.75), () => [[BD.pann ? 'Les tirer vers le haut et les ranger' : 'Les remettre en place', 3.5, () => { BD.pann = !BD.pann; }, () => BD.capot ? '' : 'Le capot les bloque par le haut.']])); }
function objetsCab(id) {
  const L = [], s = (k, n, et) => L.push(_ob(k, n, et, V3(...PRS[k].c.slice(0, 3)), null, { surf: k }));
  if (id === 'carte') { s('elec', 'Tableau électrique', () => sousV() ? 'sous tension' : 'mort, aucun voyant'); s('vhf', 'VHF', () => BD.dj.vhf && sousV() ? 'canal 16' : 'éteinte'); s('livre', 'Livre de bord', () => 'ouvert'); s('gps', 'GPS portatif', () => BD.gps ? 'allumé' : 'éteint'); L.push(_ob('lis', 'Lampe rouge', () => BD.lis ? 'allumée' : 'éteinte', V3(...p_.liseuse), () => [[BD.lis ? 'L’éteindre' : 'L’allumer', 0, () => { BD.lis = !BD.lis; if (BD.lis && !lampesC()) vois('Rien : pas de courant.', '', 2); }]])); }
  if (id === 'carre') { s('horloge', 'Horloge', heureBord); s('baro', 'Baromètre', () => `${fr(BD.baro ?? 1016)} hectopascals`); }
  if (id === 'cuisine') { objetsCuisine(L); L.push(fondOb()); } if (id === 'carre') L.push(coucher(V3(-.85, .12, -.35))); if (id === 'avant') L.push(coucher());
  if (id === 'cuisine') L.push(capotOb(), _ob('plaf', 'Plafonniers', () => !BD.plaf ? 'éteints' : lampesC() ? 'allumés' : 'sans courant', V3(-.62, 1.50, .75), () => [[BD.plaf ? 'Les éteindre' : 'Les allumer', 0, () => { BD.plaf = !BD.plaf; if (BD.plaf && !lampesC()) vois('Rien : pas de courant.', '', 2); }]]));
  if (id === 'moteur') {
    L.push(_ob('ech', 'Échelle', () => BD.ech ? 'posée derrière' : 'devant le moteur', BD.ech ? V3(0, .80, 1.60) : V3(0, .20, 1.40), () => [[BD.ech ? 'La remettre en place' : 'La décrocher et la poser derrière', 4, () => { BD.ech = !BD.ech; BD.jau = 0; }]])); if (!BD.ech) return L;
    for (const [k, [n]] of Object.entries(PCM)) { const [x, y, z] = OUM[k], de = () => { BD.pm = 0; BD.pc = k; return PAN.cale; }; L.push(_ob('m_' + k, n, () => de().dit().replace(/\.$/, '').replace(/^./, c => c.toLowerCase()), V3(x, y, z), () => de().gestes())); }
  } return L;
}

// ----- le moteur, derrière l'échelle -----
const OUM = (() => { const p = JSON.parse(MOD.moteur.moteur.userData.plan), d = (k, x, y, z) => [p[k][0] + x, p[k][1] + y, p[k][2] + z]; return { ve: d('lev_v', 0, .07, -.01), fe: d('eau', 0, .06, -.05), vg: d('lev_g', 0, .03, -.01), fg: d('gaz', 0, .05, -.04), ja: d('jauge', 0, .03, 0), tu: d('couvercle', 0, 0, -.01), co: [.095, -.015, 1.72] }; })(), OJAU = V3(-.02, .47, .93);
function majMoteur(dt) {
  const m = BD.mot[0], P = CAB.pi; if (!m) return; CAB.eK = am(CAB.eK || 0, BD.ech ? 1 : 0, 2.4, dt); const e = CAB.eK; CAB.ech.position.set(0, .10 * Math.sin(e * Math.PI) - .042 * e, -1.12 * e); CAB.ech.rotation.x = .13 * e; CAB.mo.visible = e > .01; CAB.bas.visible = !CAB.mo.visible; if (!CAB.mo.visible) return;
  const t = m.tr > 60 ? 1 : 0, w = Math.min(26, m.tr / 60 * 2 * Math.PI) * dt; P.poulie_v.rotation.z += w; P.poulie_e.rotation.z += w * 1.32; P.poulie_a.rotation.z += w * 1.88; const f = t * .0008; CAB.mo.position.set(f * Math.sin(E.t * 71), f * Math.sin(E.t * 93 + 1), 0); P.courroie.scale.x = 1 + t * .006 * Math.sin(E.t * 57);
  P.lev_v.rotation.z = am(P.lev_v.rotation.z, m.ve ? 0 : Math.PI / 2, 6, dt); P.lev_g.rotation.z = am(P.lev_g.rotation.z, m.vg ? 0 : -Math.PI / 2, 6, dt); P.couvercle.visible = !m.vue; for (const [k, a, b] of [['turb_ok', .85, 9], ['turb_us', .15, .85], ['turb_mo', -9, .15]]) P[k].visible = m.vue && m.turb > a && m.turb <= b;
  P.eau.scale.y = am(P.eau.scale.y, .094 * (m.ve ? .93 : .45), 2, dt); P.gaz.scale.y = am(P.gaz.scale.y, .088 * (m.air ? .28 : .9), 2, dt);
  if (BD.jau && !CAB.jo) { CAB.jo = 1; VU.libre = false; VU.loupe = () => OJAU; } else if (CAB.jo && !VU.loupe) { CAB.jo = 0; BD.jau = 0; } const j = CAB.jK = am(CAB.jK || 0, CAB.jo ? 1 : 0, 5, dt), q = CAB.pm.jauge; P.jauge.position.set(lerp(q[0], OJAU.x + .265, j), lerp(q[1], OJAU.y, j) + .3 * Math.sin(j * Math.PI), lerp(q[2], OJAU.z, j)); P.jauge.rotation.z = -Math.PI / 2 * j; P.huile.visible = j > .5; P.huile.scale.y = clamp(.016 + (m.niv - .3) / .67 * .04, .004, .07);
}

// ----- à chaque image -----
const cJ = V3(), cK = V3();
function majCabine(dt) {
  if (B.id !== 'croiseur') { CAB.ded = CAB.vu = false; EXPO.k = 1; return; } const Q = MOD.cockpit, pres = Q.cockpit.visible, on = BD.on, ici = on && O.cam === 1, z = VU.oeil.z; CAB.ded = ici && dedans(); CAB.cap = am(CAB.cap, on && BD.capot ? 1 : 0, 3.2, dt); Q.capot.visible = pres; Q.capot.position.z = (CAB.z0 ??= Q.capot.position.z) - .655 * CAB.cap; Q.panneaux.visible = pres && on && BD.pann;
  CAB.vu = CAB.ded || ici && BD.lieu !== 'ponton' && z > 1.9 && z < 5.6 && (!!BD.capot || !BD.pann); CAB.g.visible = CAB.vu; Q.interieur.visible = pres && !CAB.vu; const nuit = O.amb === 'nuit', l = lampesC(); CAB.pl = am(CAB.pl, BD.plaf ? l : 0, 18, dt); CAB.ro = am(CAB.ro, BD.lis ? l : 0, 18, dt);
  // l'œil s'habitue : plus de lumière dedans le jour, et la nuit une lampe blanche l'éblouit pour longtemps. La lampe rouge, non.
  CAB.nuit = !on || !nuit ? 1 : am(CAB.nuit, CAB.ded && CAB.pl > .3 ? 0 : 1, CAB.ded && CAB.pl > .3 ? 1.2 : .035, dt); const but = !on ? 1 : CAB.ded ? nuit ? CAB.pl > .3 ? .85 : 1.25 : BD.ech && BD.lieu === 'moteur' ? 3.5 : 2.7 : nuit ? lerp(.30, 1, CAB.nuit) : 1; EXPO.k = dt > 5 || !on ? but : am(EXPO.k, but, CAB.ded ? 1.6 : 2.4, dt); R.toneMappingExposure = EXPO.b * EXPO.k; if (!CAB.vu) return;
  const cv = U.uCov.value * .6, S_ = U.uSun.value.y; cJ.copy(U.uHor.value).lerp(U.uZen.value, .5).lerp(cK.copy(U.uCl0.value).lerp(U.uCl1.value, .5), cv).addScaledVector(U.uSunC.value, .30 * clamp(S_ + .05, 0, 1) * (1 - cv)); qC.copy(boat.quaternion); for (const m of matsC) m.envMapRotation.setFromQuaternion(qC); cabU.uJo.value.copy(cJ).multiplyScalar(2.2 * (.86 + .14 * CAB.cap - (BD.pann ? .06 : 0))); cabU.uPl.value.set(1, .74, .46).multiplyScalar(CAB.pl * .62); cabU.uRo.value.set(1, .09, .035).multiplyScalar(CAB.ro * .55); cabU.uLe.value = nuit ? .5 : .9;
  cabU.uVe.value.set(0, .5, -.87).applyQuaternion(boat.quaternion).transformDirection(cam.matrixWorldInverse); majMoteur(dt);
  if ((CAB.t -= dt) > 0) return; CAB.t = .5; const d = VU.oeil.distanceTo(cK.set(1.1, .7, .85)); if (CAB.ded && d < 2.6) { dessineElec(); dessineCarte(); dessineLivre(); } dessinePetits();
}
const redessine = (s, k, f) => { if (s.k === k) return; s.k = k; f(s.g, s.c.width, s.c.height); s.t.needsUpdate = true; };
const mC = new THREE.Matrix4(), qC = new THREE.Quaternion(), eC = new THREE.Euler(), uC = V3(1, 1, 1);
function dessineElec() {
  const [x, y, z, w, h] = p_.elec, pos = (px, py, d = 0) => V3(x - .006 - d, y + (.5 - py / 960) * h, z + (px / 780 - .5) * w), k = [Object.keys(NDJ).map(q => +!!BD.dj[q]).join(''), +BD.batS, +BD.batM, +BD.coup, BD.vsel, +sousV(), +!!BD.cable, (BD.vsel ? BD.vM : BD.vS).toFixed(1), Math.round(BD.aS)].join(); if (CAB.S.elec.k === k) return;
  redessine(CAB.S.elec, k, (g, a, b) => { g.setTransform(a / 780, 0, 0, b / 960, 0, 0); g.textBaseline = 'alphabetic'; PAN.elec.dessine(g, 780, 960, 1); });
  Object.keys(NDJ).forEach((q, i) => { eC.set(0, 0, BD.dj[q] ? .21 : -.21); CAB.rupteur.setMatrixAt(i, mC.compose(pos(73 + (i % 2) * 368, 583 + (i >> 1) * 101), qC.setFromEuler(eC), uC)); }); ['batS', 'batM', 'coup'].forEach((q, i) => { eC.set(BD[q] ? Math.PI / 2 : 0, 0, 0); CAB.coupe.setMatrixAt(i, mC.compose(pos(150 + i * 240, 398), qC.setFromEuler(eC), uC)); }); CAB.rupteur.instanceMatrix.needsUpdate = CAB.coupe.instanceMatrix.needsUpdate = true;
}
function dessineCarte() { const o = G.dep || { x: S.x, z: S.z }, k = [MR ? MR.n : '', Math.round(o.x / 400), Math.round(o.z / 400), RT.p.length, REL.length, PT.length].join(); redessine(CAB.S.carte, k, (g, w, h) => { g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = '#f4f1e4'; g.fillRect(0, 0, w, h); g.save(); g.translate(34, 34); g.beginPath(); g.rect(0, 0, w - 68, h - 68); g.clip(); carteSur(g, w - 68, h - 68, { x: o.x - 900, z: o.z - 300, k: .16 }, { e: 1.5 }); g.restore(); g.strokeStyle = '#2a3236'; g.lineWidth = 3; g.strokeRect(34, 34, w - 68, h - 68); g.lineWidth = 9; g.setLineDash([46, 46]); g.strokeRect(27, 27, w - 54, h - 54); g.setLineDash([]); g.strokeStyle = 'rgba(70,60,40,.16)'; g.lineWidth = 3; g.beginPath(); g.moveTo(w / 2, 0); g.lineTo(w / 2, h); g.moveTo(0, h / 2); g.lineTo(w, h / 2); g.stroke(); }); }
document.fonts?.load('500 37px Caveat').then(() => { if (CAB.S.livre) CAB.S.livre.k = null; });
const main_ = (g, t, w = 500) => { g.font = `${w} ${t}px Caveat,"Barlow Condensed",cursive`; };
function lignesDe(g, t, w) { const R = []; for (const p of t.split('\n')) { let l = ''; for (const m of p.split(' ')) { const q = l ? l + ' ' + m : m; if (g.measureText(q).width > w && l) { R.push(l); l = m; } else l = q; } R.push(l); } return R; }
function dessineLivre() {
  const mar = CAB.page !== 'livre', J = BD.jrn, k = mar ? 'mar' + Math.floor(BD.h / 3600) : 'li' + J.length + (J.at(-1) || ''); redessine(CAB.S.livre, k, (g, w, h) => {
    g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = mar ? '#f6f4ec' : '#f4eedc'; g.fillRect(0, 0, w, h); const L = g.createLinearGradient(w / 2 - 70, 0, w / 2 + 70, 0); L.addColorStop(0, 'rgba(60,45,20,0)'); L.addColorStop(.5, 'rgba(60,45,20,.30)'); L.addColorStop(1, 'rgba(60,45,20,0)'); g.fillStyle = L; g.fillRect(w / 2 - 70, 0, 140, h); g.textAlign = 'left'; g.textBaseline = 'alphabetic';
    if (mar) { police(g, 34, 700); g.fillStyle = '#22282b'; g.fillText('ANNUAIRE DES MARÉES', 44, 62); police(g, 27, 500); let y = 118; for (const l of lignesDe(g, annuaire(), 420)) { g.fillText(l, 44, y); y += 36; } g.strokeStyle = '#22282b'; g.lineWidth = 1.5; for (let i = 0; i < 17; i++) { g.beginPath(); g.moveTo(560, 70 + i * 36); g.lineTo(980, 70 + i * 36); g.stroke(); } return; }
    for (const x0 of [30, 540]) { police(g, 21, 600); g.fillStyle = '#7a4a34'; g.fillText('HEURE', x0 + 6, 44); g.fillText('OBSERVATIONS', x0 + 112, 44); g.strokeStyle = 'rgba(90,120,150,.55)'; g.lineWidth = 1.5; for (let y = 58; y < h - 20; y += 41) { g.beginPath(); g.moveTo(x0, y); g.lineTo(x0 + 455, y); g.stroke(); } g.strokeStyle = 'rgba(170,70,50,.6)'; g.beginPath(); g.moveTo(x0 + 100, 24); g.lineTo(x0 + 100, h - 24); g.stroke(); }
    main_(g, 37); const R = []; for (const [t, m] of J.slice(-24)) lignesDe(g, m, 335).forEach((l, i) => R.push([i ? '' : t.replace(' h ', 'h'), l])); const D = R.length > 32 ? R.slice(-32 + (R.length % 4)) : R; D.forEach(([t, l], i) => { const c = i >= 16 ? 1 : 0, x0 = c ? 540 : 30, y = 92 + (i - c * 16) * 41; g.fillStyle = '#20386b'; g.save(); g.translate(x0, y + 2 * Math.sin(i * 2.3)); g.rotate(.006 * Math.sin(i * 1.7)); g.fillText(t, 8, 0); g.fillText(l, 114, 0); g.restore(); });
  });
}
function dessinePetits() {
  const v = BD.dj.vhf && sousV(), P = BD.gps ? latlon(S) : '', m = Math.floor(BD.h / 15), k = [m, (BD.baro ?? 1016).toFixed(1), BD.rep?.[0], v, P, BD.gps && Math.round(S.sog * 19.4), BD.gps && cap3(S.cog)].join(); redessine(CAB.P, k, g => {
    g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = '#f3eedf'; g.fillRect(0, 0, 512, 256); const sans = { ...STYLES.email, cercle: ['#f3eedf', '#f3eedf', '#ded6c0'] }, x = 128, y = 128, r = 134;
    cadranFond(g, x, y, r, { ech: echelle([[0, 0], [12, 360]]), pas: [3, 1], corps: .26, tait: q => q === 0, nom: '' }, sans); aiguille(g, x, y, r, BD.h / 43200 * 2 * Math.PI, '#16191b', .45, .05); aiguille(g, x, y, r, BD.h / 3600 * 2 * Math.PI, '#16191b', .7, .035);
    cadranFond(g, x + 256, y, r, CAD.baro(), sans); aiguille(g, x + 256, y, r, CAD.baro().ech(BD.baro ?? 1016), '#16191b'); if (BD.rep) aiguille(g, x + 256, y, r, CAD.baro().ech(BD.rep[0]), '#c08a2a', .80, .02);
    g.fillStyle = v ? '#8fdc62' : '#0d120e'; g.fillRect(512, 0, 256, 256); if (v) { g.fillStyle = '#12200c'; police(g, 104, 700); g.textAlign = 'left'; g.fillText('16', 526, 104); police(g, 26, 600); g.fillText('25 W', 652, 46); g.fillText('INT', 652, 84); g.fillText('SQL 3', 652, 122); }
    g.fillStyle = P ? '#8fdc62' : '#262d26'; g.fillRect(768, 0, 256, 256); if (P) { g.fillStyle = '#12200c'; g.textAlign = 'left'; const [a, b] = P.split(/ {2,}/); police(g, 25, 600); g.fillText('POSITION', 780, 32); police(g, 30, 700); g.fillText(a || '', 780, 68); g.fillText(b || '', 780, 102); police(g, 23, 600); g.fillText('VITESSE FOND', 780, 142); g.fillText('ROUTE FOND', 780, 208); police(g, 34, 700); g.fillText(`${(S.sog * KN).toFixed(1).replace('.', ',')} nd`, 780, 174); g.fillText(cap3(S.cog), 780, 242); }
  });
}
