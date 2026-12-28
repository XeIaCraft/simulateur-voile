// ===== Cadrans à aiguille =====
// Un même dessin sert aux instruments posés sur le bateau et aux tableaux qu'on regarde de près.
// Une échelle est une liste de repères [valeur, angle en degrés] : l'aiguille suit une ligne brisée, comme sur un sondeur à échelle serrée dans les grands fonds.
const echelle = (E_) => { const f = table(E_.map(([v, a]) => [v, a * RAD])); f.t = E_; return f; };
const STYLES = { noir: { fond: '#12171a', encre: '#f1ece0', cercle: ['#5d666b', '#d9dfe1', '#6d767b'], aig: '#ff6a2b' }, email: { fond: '#f3eedf', encre: '#1b1f22', cercle: ['#8a6326', '#f0cf86', '#9a7230'], aig: '#16191b' } };
const styleB = () => B.id === 'ketch' || B.id === 'goelette' ? STYLES.email : STYLES.noir;
// o : ech (échelle), pas (graduations [grand, petit]), nom, unite, fmt (texte d'un repère), zones [[de, à, couleur]], sym (graduations des deux bords)
function cadranFond(g, x, y, r, o, st = STYLES.noir) {
  const P = (a, q) => [x + Math.sin(a) * q, y - Math.cos(a) * q], arc = (a, b, q) => { g.beginPath(); g.arc(x, y, q, a - Math.PI / 2, b - Math.PI / 2); }, L = g.createLinearGradient(x - r, y - r, x + r, y + r); st.cercle.forEach((c, i) => L.addColorStop(i / 2, c));
  g.fillStyle = L; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill(); g.fillStyle = '#05080a'; g.beginPath(); g.arc(x, y, r * .925, 0, 7); g.fill(); const F = g.createRadialGradient(x, y - r * .2, r * .1, x, y, r * .92); F.addColorStop(0, st.fond); F.addColorStop(1, st === STYLES.noir ? '#0a0e10' : '#ded6c0'); g.fillStyle = F; g.beginPath(); g.arc(x, y, r * .90, 0, 7); g.fill();
  for (const [a, b, c] of o.zones || []) { g.strokeStyle = c; g.lineWidth = r * .075; g.lineCap = 'butt'; arc(o.ech(a), o.ech(b), r * .80); g.stroke(); }
  g.strokeStyle = g.fillStyle = st.encre; g.lineCap = 'butt'; g.textAlign = 'center'; g.textBaseline = 'middle'; const [gr, pt] = o.pas, n0 = o.ech.t[0][0], n1 = o.ech.t.at(-1)[0], bords = o.sym ? [-1, 1] : [1];
  for (const s of bords) { for (let v = n0; v <= n1 + 1e-6; v += pt) { const a = o.ech(v) * s, G_ = Math.abs(v / gr - Math.round(v / gr)) < 1e-4; if (o.saute?.(v)) continue; g.lineWidth = r * (G_ ? .028 : .013); g.beginPath(); g.moveTo(...P(a, r * .845)); g.lineTo(...P(a, r * (G_ ? .71 : .775))); g.stroke(); if (G_ && !o.tait?.(v)) { police(g, r * (o.corps || .20), 600); g.fillText(o.fmt ? o.fmt(v) : v, ...P(a, r * (o.rn || .555))); } } }
  if (o.nom) { police(g, r * .15, 600); g.fillText(o.nom, x, y + r * (o.yn ?? .30)); } if (o.unite) { police(g, r * .13, 500); g.fillText(o.unite, x, y + r * (o.yu ?? .45)); }
  g.textBaseline = 'alphabetic';
}
function aiguille(g, x, y, r, a, c, k = .74, w = .034) {
  g.save(); g.translate(x, y); g.rotate(a); g.fillStyle = 'rgba(0,0,0,.35)'; g.beginPath(); g.moveTo(-r * w + r * .02, r * .2 + r * .02); g.lineTo(r * .03, -r * k + r * .02); g.lineTo(r * w + r * .02, r * .2 + r * .02); g.fill(); g.fillStyle = c; g.beginPath(); g.moveTo(-r * w, r * .2); g.lineTo(-r * .008, -r * k); g.lineTo(r * .008, -r * k); g.lineTo(r * w, r * .2); g.closePath(); g.fill(); g.fillStyle = '#1d2326'; g.beginPath(); g.arc(0, 0, r * .085, 0, 7); g.fill(); g.fillStyle = '#4a5358'; g.beginPath(); g.arc(-r * .02, -r * .02, r * .035, 0, 7); g.fill(); g.restore();
}
const cadran = (g, x, y, r, o, v, st = STYLES.noir) => { cadranFond(g, x, y, r, o, st); aiguille(g, x, y, r, v == null ? o.ech.t[0][1] * RAD - .05 : o.ech(v), st.aig); };
const vMaxLoch = () => B.race ? 40 : B.L > 12 ? 16 : B.L > 8 ? 12 : 10;
const CAD = {
  loch: () => { const m = vMaxLoch(), p = m > 12 ? 4 : 2; return { nom: 'LOCH', unite: 'NŒUDS', ech: echelle([[0, -140], [m, 140]]), pas: [p, p / 4] }; },
  sondeur: () => ({ nom: 'SONDEUR', unite: 'MÈTRES', ech: echelle([[0, -140], [5, -50], [10, 10], [20, 65], [50, 140]]), pas: [5, 1], tait: v => ![0, 5, 10, 20, 50].includes(v), saute: v => v > 20 && v % 10 || v > 10 && v % 2, zones: [[0, B.draft + .6, '#c23a22']] }),
  vent: () => ({ ech: echelle([[0, 0], [180, 180]]), pas: [30, 10], sym: 1, corps: .15, rn: .60, zones: [], tait: v => v === 0 }),
  anemo: () => ({ ech: echelle([[0, -130], [50, 130]]), pas: [10, 5], corps: .25, rn: .52, nom: 'NŒUDS', yn: .62 }),
  tours: () => ({ nom: 'TR/MIN', unite: '× 100', ech: echelle([[0, -135], [40, 135]]), pas: [10, 2], zones: [[36, 40, '#c23a22']] }),
  temp: () => ({ nom: 'EAU', unite: '°C', ech: echelle([[40, -120], [80, 10], [120, 120]]), pas: [40, 10], zones: [[97, 120, '#c23a22']] }),
  gazole: () => ({ nom: B.motor > 1000 ? 'GAZOLE' : 'ESSENCE', ech: echelle([[0, -115], [4, 115]]), pas: [2, 1], fmt: v => ['0', '', '½', '', '1'][v], zones: [[0, .5, '#c23a22']], corps: .24 }),
  volts: () => ({ nom: 'VOLTS', ech: echelle([[8, -120], [16, 120]]), pas: [2, .5], zones: [[8, 11.6, '#c23a22'], [12.2, 14.6, '#2a8f62']] }),
  amperes: () => ({ nom: 'AMPÈRES', ech: echelle([[-60, -120], [60, 120]]), pas: [30, 10], fmt: v => Math.abs(v) }),
  baro: () => ({ nom: 'BAROMÈTRE', unite: 'hPa', ech: echelle([[970, -135], [1050, 135]]), pas: [20, 2], corps: .15, rn: .56, yn: .36, yu: .50 }),
};
// ----- instruments posés sur le bateau : cadrans fixes, aiguilles en relief qui bougent à chaque image -----
const gAig = () => { const p = [], q = (x, y, z) => p.push(x, y, z); for (const [a, b, c] of [[[-.034, -.2], [.034, -.2], [.008, .74]], [[-.034, -.2], [.008, .74], [-.008, .74]]]) for (const [x, y] of [a, b, c]) q(x, y, 0); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.computeVertexNormals(); return g; };
let gAiguille; const _qi = new THREE.Quaternion(), _zi = new THREE.Vector3(0, 0, 1);
// c : liste de cadrans [clef, x, y, rayon] dans l'image w × h ; la géométrie du support est déjà faite par l'appelant
function poserAiguilles(dk, m, liste) {                                        // m : le support (déjà placé) ; liste : [clef, x, y, z, rayon] dans son repère
  gAiguille ||= gAig(); const st = styleB(), I = new THREE.InstancedMesh(gAiguille, new THREE.MeshBasicMaterial({ toneMapped: false }), liste.length); I.frustumCulled = false; m.add(I); (dk.aig ||= []).push({ I, liste, st, v: liste.map(() => 0) }); liste.forEach(([k], i) => I.setColorAt(i, new THREE.Color(k === 'anemo' ? '#f4f1e8' : k === 'vent' ? '#ffb52e' : st.aig))); return I;
}
// Le poste de barre de la goélette : l'habitacle vient de blender/voilier.py, le coffret des cadrans de barre.py.
const PBG = { hy: .90, hz: .16, r: .53, comp: [0, 1.07, -.06], tab: [0, 1.36, -.26, .42, .004], thr: [[.24, .86, -.1]], pil: [-.22, 1.0, .02], frein: [.12, .85, .05], ecran: [-.46, 1.24, -.28, .42, .3] };
const cadDe = k => k.replace(/\d$/, ''), mot1 = k => BD.mot[+k.at(-1)] || BD.mot[0], leve = k => Math.abs(clamp(S.gas + (B.twin ? (k.at(-1) === '1' ? -1 : 1) * S.gd : 0), -1, 1));
// Tableau du moteur : les faces dans une seule image, derrière les lunettes polies du modèle ; les aiguilles en relief par-dessus.
const disque = (P, U, I, x, y, z, r, u, du, n = 30) => { const k = P.length / 3; for (let i = 0; i < n; i++) { const a = i / n * 2 * Math.PI, c = Math.cos(a), s = Math.sin(a); P.push(x + c * r, y + s * r, z); U.push(u + c * du, .5 + s * .5); if (i > 1) I.push(k, k + i - 1, k + i); } };   // face ronde : rien ne dépasse de la lunette
function cadransMoteur(dk, pb, p) {
  oublieEch(); const st = styleB(), n = 256, L = pb.cad, s = scr(n * L.length, n, 1, 1), g = s.g, P = [], U = [], I = [], e = (pb.tab[4] || 0) + .0022; g.fillStyle = '#05080a'; g.fillRect(0, 0, n * L.length, n);
  L.forEach(([k, x, y, r], i) => { const o = CAD[cadDe(k)](); if (B.twin && /tours/.test(k)) o.nom = k === 'tours1' ? 'TRIBORD' : 'BÂBORD'; cadranFond(g, (i + .5) * n, n / 2, n * .492, o, st); disque(P, U, I, x, y, e, r * 1.02, (i + .5) / L.length, .5 / L.length); });
  s.m.geometry = bg(P, U, I); s.m.material = matCadran(s.t); s.m.position.copy(p); s.m.rotation.x = -pb.tab[3]; s.t.needsUpdate = true; boat.add(s.m); dk.tmot = s; poserAiguilles(dk, s.m, L.map(([k, x, y, r]) => [k, x, y, e, r]));
}
const lireInst = () => !BD.on || inst0();                                      // instruments alimentés
// sous tension ? Les cadrans du moteur vivent avec la clé de contact, les autres avec le disjoncteur des instruments.
const vivant = k => !/^(tours|temp|gazole)/.test(k) ? lireInst() : !BD.on || !!(mot1(k)?.cle > 0 && sousMot());
const valeurs = { tours: k => BD.on ? mot1(k).tr / 100 : S.on ? 8.5 + leve(k) * 25 : 0, temp: k => BD.on ? mot1(k).T : S.on ? 82 : 40, gazole: () => BD.on ? BD.gaz / BD.cuve * 4 : 3, loch: () => S.u * KN * (BD.on && BD.heliceSale ? 0 : 1), sondeur: () => S.depth > 50 ? 50 : Math.max(0, S.depth), vent: () => S.awa, anemo: () => S.aws * KN };
function majAiguilles(dk, dt) {
  if (!dk.aig) return; for (const A of dk.aig) {
    A.liste.forEach(([k, x, y, z, r], i) => { const c = cadDe(k), on = vivant(k), t = CAD[c]._e ||= CAD[c]().ech, w = k === 'vent' ? on ? S.awa : 0 : t(on ? Math.max(0, valeurs[c](k)) : -9) - (on ? 0 : .06), kk = 1 - Math.exp(-dt * 5); A.v[i] += k === 'vent' ? wrap(w - A.v[i]) * kk : (w - A.v[i]) * kk; _qi.setFromAxisAngle(_zi, -A.v[i]); A.I.setMatrixAt(i, _m.compose(V3(x, y, z + .0016 + i * .0004), _qi, V3(r, r, r))); }); A.I.instanceMatrix.needsUpdate = true;
  }
}
const oublieEch = () => { for (const k in CAD) delete CAD[k]._e; };
// Trois cadrans dans les trois fenêtres de l'arceau. e : profondeur, pe : pas, le × he : fenêtre.
function troisCadrans(dk, [x, y, z], e, pe, le, he, inc = 0, rond = false) {
  oublieEch(); const st = styleB(), n = 256, s = dk.inst = scr(n * 3, n, 1, 1), g = s.g, P = [], U = [], I = [], h = n * he / le; g.fillStyle = st === STYLES.noir ? '#0b0f11' : '#5b3a1e'; g.fillRect(0, 0, n * 3, n); const k = le / he;
  // l'image est étirée en largeur dans la fenêtre : on la dessine serrée pour que le cadran reste rond
  const pose1 = (i, f) => { g.save(); g.translate(i * n + n / 2, n / 2); g.scale(1 / k, 1); f(); g.restore(); }, R0 = n * .492;
  pose1(0, () => cadranFond(g, 0, 0, R0, CAD.loch(), st)); pose1(1, () => cadranFond(g, 0, 0, R0, CAD.sondeur(), st)); pose1(2, () => { const o = CAD.vent(); o.zones = []; cadranFond(g, 0, 0, R0, o, st); g.lineWidth = R0 * .06; for (const [a, b, c] of [[-60, -25, '#d6341d'], [25, 60, '#1c9a62']]) { g.strokeStyle = c; g.beginPath(); g.arc(0, 0, R0 * .815, (a - 90) * RAD, (b - 90) * RAD); g.stroke(); } cadranFond(g, 0, R0 * .30, R0 * .345, { ...CAD.anemo(), nom: '' }, st); g.fillStyle = st.encre; g.beginPath(); g.moveTo(0, -R0 * .64); g.lineTo(R0 * .05, -R0 * .50); g.lineTo(-R0 * .05, -R0 * .50); g.fill(); police(g, R0 * .1, 600); g.textAlign = 'center'; g.fillText('VENT APPARENT', 0, -R0 * .16); });
  for (let i = 0; i < 3; i++) if (rond) disque(P, U, I, (i - 1) * pe, 0, e, he * .5, (i + .5) / 3, 1 / 6); else { for (const [u, v] of [[0, 0], [1, 0], [1, 1], [0, 1]]) { P.push((i - 1) * pe + (u - .5) * le, (v - .5) * he, e); U.push((i + u) / 3, v); } I.push(...[0, 1, 2, 0, 2, 3].map(q => q + i * 4)); }
  s.m.geometry = bg(P, U, I); s.m.material = matCadran(s.t); s.m.position.set(x, y, z); s.m.rotation.x = -inc; s.t.needsUpdate = true; boat.add(s.m); const r = he * .492; poserAiguilles(dk, s.m, [['loch', -pe, 0, e, r], ['sondeur', 0, 0, e, r], ['vent', pe, 0, e, r], ['anemo', pe, -r * .30, e, r * .345]]); return s;
}
// Cadran éclairé par le jour, et rétroéclairé la nuit quand l'éclairage est allumé.
const mCadrans = []; const matCadran = t => { const m = new THREE.MeshStandardMaterial({ map: t, roughness: .42, metalness: 0, emissive: '#ffffff', emissiveMap: t, emissiveIntensity: .16, envMapIntensity: .6 }); mCadrans.push(m); if (mCadrans.length > 12) mCadrans.shift(); return m; };
const eclaireCadrans = () => { const n = O.amb === 'nuit', v = n ? BD.on && !(BD.dj.ecl && sousV()) ? .01 : .5 : .16; for (const m of mCadrans) m.emissiveIntensity = v; };
// Petits bateaux : un loch et un compas de cloison sur la plaque du mât.
function deuxCadrans(dk, x, y, z, w, h) {
  oublieEch(); const n = 256, s = dk.inst = scr(n * 2, n, w, h), g = s.g, st = STYLES.noir, R0 = n * .47; g.fillStyle = '#0b0f11'; g.fillRect(0, 0, n * 2, n); cadranFond(g, n / 2, n / 2, R0, CAD.loch(), st); cadranFond(g, n * 1.5, n / 2, R0, { ech: echelle([[0, 0], [1, 1]]), pas: [9, 9], tait: () => 1, saute: () => 1 }, st);
  s.m.material = matCadran(s.t); s.m.position.set(x, y, z); s.t.needsUpdate = true; boat.add(s.m); const r = h * .47; poserAiguilles(dk, s.m, [['loch', -w / 4, 0, 0, r]]);
  const c = dk.rose = new THREE.Mesh(new THREE.CircleGeometry(r * .88, 40), new THREE.MeshStandardMaterial({ map: roseTex(), roughness: .5 })); c.position.set(w / 4, 0, .002); s.m.add(c); const l = new THREE.Mesh(box, new THREE.MeshBasicMaterial({ color: '#ffd23c' })); l.scale.set(.003, r * .22, .001); l.position.set(w / 4, r * .78, .004); s.m.add(l); return s;
}
const roseTex = () => canvasTex(256, 256, (c, w) => { c.fillStyle = '#0c1216'; c.fillRect(0, 0, w, w); c.translate(w / 2, w / 2); for (let i = 0; i < 72; i++) { c.save(); c.rotate(i * 5 * RAD); c.fillStyle = '#f4f1e8'; c.fillRect(-1, -122, i % 6 ? 1.6 : 3, i % 6 ? 10 : 18); c.restore(); } c.fillStyle = '#f4f1e8'; c.textAlign = 'center'; for (let i = 0; i < 12; i++) { c.save(); c.rotate(i * 30 * RAD); c.fillStyle = i ? '#f4f1e8' : '#ff6a4d'; c.font = `700 ${i % 3 ? 26 : 40}px "Barlow Condensed",sans-serif`; c.fillText(i % 3 ? i * 3 : 'NESO'[i / 3], 0, i % 3 ? -76 : -70); c.restore(); } });
