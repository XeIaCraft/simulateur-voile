// ===== Ce qui casse, ce qui fuit, ce qui fatigue. Rien n'est affiché : on l'entend, on le voit, ou on va regarder =====
// BD.fond : litres d'eau dans la cale. BD.fuite : litres par seconde. BD.crep : crépine de pompe bouchée (0 à 1). BD.cp : le corps, f froid, k sommeil en retard, b souffle court, de 0 à 1.
// Une voile garde ses blessures : us (fatigue du tissu, elle cède à 1), de (déchirure, 0 à 1), dy (sa hauteur le long du guindant), rep (recollée).
const SAINE = { us: 0, de: 0, dy: .4, rep: 0 }, BLESS = Object.keys(SAINE);
function armerAvaries() {
  const h = Math.random; Object.assign(BD, { fond: h() < .4 ? 4 + 14 * h() : 0, fuite: 0, crep: h() < .18 ? 1 : .5 * h(), vuf: 0, cp: { f: 0, k: .1 * h(), b: 0 }, dort: null, sacs: {}, feu: 0, gazc: 0, eau: { t: 16, n: .9 }, spm: 0, ecu: .5 * h() });
  for (const s of S.sl) Object.assign(s, SAINE, { us: .35 * h() }); for (const m of BD.mot) { m.enc = .45 * h(); m.cour = .1 + .75 * h() ** 2; m.bou = .3 * h(); m.sac = 0; } PCH.cl = ''; PCH.L = []; PCH.alg = []; PCH.vus = null; BD.dri = neuveD();
}
// ----- bruits de l'avarie -----
function souffleE(f0, f1, q, d, g, ret = 0, type = 'bandpass') { if (!ac || !O.sound || !pB) return; const n = ac.currentTime + ret, s = ac.createBufferSource(), l = ac.createBiquadFilter(), e = ac.createGain(); s.buffer = pB.b; l.type = type; l.Q.value = q; l.frequency.setValueAtTime(f0, n); l.frequency.exponentialRampToValueAtTime(f1, n + d); e.gain.setValueAtTime(1e-4, n); e.gain.exponentialRampToValueAtTime(g, n + d * .3); e.gain.exponentialRampToValueAtTime(1e-4, n + d); s.connect(l).connect(e).connect(ac.destination); s.start(n, Math.random() * .4, d + .05); }
const sonDechire = () => { for (let i = 0; i < 7; i++) souffleE(1500 + 260 * i, 2600 + 300 * i, 1.4, .09, .5 * (.6 + .4 * Math.random()), i * .055); souffleE(700, 300, 1, .5, .4, .38); }, sonCoup = () => { souffleE(2400, 500, .5, .16, 1.1); souffleE(300, 70, .8, .4, 1, .01, 'lowpass'); };

// ----- voiles et écoutes -----
// Pression que la toile supporte, en pascals : un génois léger fatigue dès 33 nœuds de vent apparent, un tourmentin jamais.
const PRESSION = { gv: 250, foc: 230, art: 330, mis: 260, spi: 105 };
function tenueToile(s) { let p = (PRESSION[s.k] || 260) * (B.race ? 1.9 : B.dinghy ? .8 : 1); if (s.d.t === 'boom') p *= 1 + .35 * s.reef; if (s.d.t === 'stay' && s.k === 'foc') p *= /Tourmentin/.test(s.d.n) ? 6 : /Trinquette|J3|Foc/.test(s.d.n) && !B.dinghy ? 1.7 : lerp(1.25, 1, s.furl); return p; }
const visibleDe = s => s.de && !s.rep ? s.d.t === 'boom' ? smooth(-.01, .03, s.dy - 1 + Math.sqrt(1 - .27 * s.reef)) : 1 : 0;
function vieVoiles(dt) {
  const a = BD.av; if (a.voile != null && !a.ec && sail('foc').furl > .03) { sail('foc').sheet = 0; sail('foc').back = false; }
  for (const s of S.sl) {
    const A = areaOf(s); if (A < 1.5 || S.cap) { s.px = 0; continue; } const x = s.px = (s.px || 0) + (Math.min(3, force(s) / A / tenueToile(s)) - (s.px || 0)) * Math.min(1, dt / 1.5), bat = Math.abs(s.alpha) < 5 ? 1 : 0; let r = x > .78 ? ((x - .78) * 4) ** 2 * .02 : 0; if (bat && S.aws > 11) r += ((S.aws - 11) / 8) ** 2 * .012 * (B.race ? .4 : 1); if (!r) continue;
    if (s.de && visibleDe(s)) { s.de = Math.min(1, s.de + r * dt * 2.5); continue; } if ((s.us += r * dt) < 1) continue; s.us = .3; const nom = s.k === 'foc' ? nomAv() : s.d.n;
    if (s.d.t === 'spi') { s.up = s.upT = 0; BD.spi.haut = 0; BD.spi.et = 0; BD.spm = 1; sonDechire(); vois('La toile légère éclate de haut en bas. Il n’en reste que des rubans.', 'bad', 6); journal(`${nom} explosé`); continue; }
    if (s.k === 'foc' && a.ec && Math.random() < (bat ? .55 : .3)) { a.ec = false; ST.rope?.k?.startsWith('foc') && (ST.rope = null); s.sheet = 0; sonCoup(); vois('Un coup de fusil à l’avant : l’écoute a cassé. La voile claque à tout rompre.', 'bad', 6); journal(`Écoute ${deLa(nom)} cassée`); continue; }
    Object.assign(s, { de: s.rep ? .4 : .22, dy: s.rep ? s.dy : (s.k === 'gv' ? [.41, .54, .68] : [.30, .47, .64])[Math.floor(Math.random() * 3)], rep: 0 }); sonDechire(); vois(`Un bruit de tissu qu’on déchire, sec et long, dans ${{ gv: 'la grand-voile', art: 'l’artimon', mis: 'la misaine' }[s.k] || 'la voile d’avant'}.`, 'bad', 6); journal(`Déchirure : ${nom.toLowerCase()}`);
  }
}
// Chaque voile d'avant garde ses blessures quand elle retourne dans son sac.
function changerSac(de, vers) { const s = sail('foc'); if (de === vers) return; if (de != null) BD.sacs[de] = Object.fromEntries(BLESS.map(k => [k, s[k]])); Object.assign(s, SAINE, { us: .3 * Math.random() }, BD.sacs[vers]); }
const ditDe = s => s.rep ? 'recollée, une bande blanche en travers' : s.de < .35 ? 'une fente de la longueur du bras, partie de la chute' : s.de < .7 ? 'ouverte de la chute jusqu’au milieu' : 'ouverte presque jusqu’au guindant, les deux morceaux battent';
function dechirures(L, qui) {
  for (const s of S.sl) {
    if (!s.de || s.d.t === 'spi' || qui !== (s.k === 'foc' ? 'etrave' : s.k === 'gv' ? 'mat' : 'mat2') || s.k === 'foc' && s.furl < .05) continue; const a = s.ang, bas = s.up < .1, y = s.d.t === 'boom' ? s.d.yb + .2 + (bas ? 0 : (s.dy - 1 + Math.sqrt(1 - .27 * s.reef)) * s.d.P * s.up) : lerp(B.stay[0][0], B.stay[1][0], bas ? .03 : s.dy), z0 = s.d.t === 'boom' ? B.masts[s.d.m].z : lerp(B.stay[0][1], B.stay[1][1], bas ? .03 : s.dy), c = s.d.t === 'boom' ? s.d.E * (1 - s.dy) * .7 : s.d.foot * (1 - s.dy) * .7;
    L.push(_ob('de_' + s.k, s.rep ? 'Réparation' : 'Déchirure', () => ditDe(s), V3(-Math.sin(a) * c, y, z0 + Math.cos(a) * c), () => s.rep ? [] : [['Sécher la toile et coller de l’adhésif à voile, deux faces', 45, () => { s.rep = 1; s.us = .45; journal('Voile recollée à l’adhésif'); }, () => s.up > .1 ? 'Elle bat là-haut : impossible de la recoller tant qu’elle est hissée.' : MOUIL.m > .75 && S.aws > 12 ? 'Tout ruisselle : l’adhésif ne prend pas.' : '']]));
  }
}

// ----- l'eau dans le bateau -----
const trouDes = () => B.id !== 'croiseur' || !BD.capot ? 0 : BD.pann ? .25 : 1, debit = () => BD.dj.pompe && sousV() && BD.crep < 1 && BD.fond > 1 ? .5 * (1 - .6 * BD.crep) : 0;
function entrerEau(l, t) { if (l <= 0) return; BD.fond += l; if (t && (BD.uneFois.eauD || 0) < E.t) { BD.uneFois.eauD = E.t + 25; vois(t, 'bad'); journal('Paquet de mer dans la cabine'); } }
function vieCale(dt) {
  const t = trouDes(); if (t && Math.abs(S.phi) > .95) entrerEau(45 * t * dt, 'La mer entre à gros bouillons par la descente.'); entrerEau(MET.pluie * t * .012 * dt); BD.fond += BD.fuite * dt; const d = debit(); if (d) { BD.fond = Math.max(0, BD.fond - d * dt); if (BD.fond > 30) BD.crep = Math.min(1, BD.crep + dt * .0009); } BD.pompeT = BD.dj.pompe && sousV() && (BD.fond > (BD.pompeT ? 1 : 12) || BD.crep >= 1 && BD.fond > 12) ? 1 : 0;
  if (BD.fond > 90 && !BD.uneFois.cl) { BD.uneFois.cl = 1; vois(CAB.ded ? 'L’eau dépasse les planchers : elle court d’un bord à l’autre.' : 'De l’eau clapote dans le bateau, sous les planchers.', 'bad'); journal('Eau au-dessus des planchers'); } if (BD.fond < 40) BD.uneFois.cl = 0; if (BD.fond > 60) S.u *= 1 - dt * Math.min(.25, BD.fond / 9000 * (10 / B.L) ** 2);
  const max = B.m * .55; if (BD.fond > max) { BD.fond = max; if (!BD.uneFois.noye) { BD.uneFois.noye = 1; vois('Le pont est au ras de l’eau. Il ne répond plus.', 'bad', 8); journal('Le bateau est envahi'); } }
}
const niveauCale = () => BD.fond < 3 ? 'à sec, une odeur de gazole' : BD.fond < 20 ? 'un fond d’eau, de quoi remplir un seau' : BD.fond < 60 ? 'le puisard est à moitié plein' : BD.fond < 95 ? 'de l’eau au ras des planchers' : 'l’eau dépasse les planchers';
const pomperMain = o => [['Pomper une demi-minute, à fond', 30, () => { BD.fond = Math.max(0, BD.fond - 18); effort(1); return BD.fond < 2 ? 'La pompe aspire de l’air.' : ''; }, () => o || BD.cp.b < .8 ? '' : 'Plus de souffle. Il faut attendre un peu.']];
function gestesCale(ouvert) {
  return [...(ouvert ? [] : [['Soulever la trappe', 2.5, () => { BD.vuf = E.t; return cap1(niveauCale()) + '.'; }]]), ...(BD.fond > 25 ? [['Écoper au seau', 14, () => { BD.fond = Math.max(8, BD.fond - 24); effort(.4); }]] : []), ...(BD.crep > .55 ? [['Sortir la crépine et la nettoyer', 12, () => { BD.crep = 0; journal('Crépine de cale nettoyée'); return 'Des cheveux, un bout d’étiquette, de la filasse.'; }]] : []), ...(BD.fuite > 0 ? [['Bourrer la fuite de chiffon et de mastic', 25, () => { BD.fuite *= BD.fuite > .02 ? .12 : 0; journal('Voie d’eau colmatée'); }]] : [])];
}
const fondOb = () => _ob('fond', 'Fond de cale', () => BD.fond > 95 ? 'l’eau dépasse les planchers' : BD.vuf && E.t - BD.vuf < 60 ? niveauCale() : BD.pompeT && BD.crep >= 1 ? 'une trappe ; la pompe ronronne sans arrêt dessous' : 'une trappe dans le plancher', V3(0, SC + .02, .55), () => gestesCale(E.t - BD.vuf < 60 && BD.vuf));
const pompeOb = () => _ob('pompm', 'Pompe de cale à main', () => BD.fond > 2 ? 'le levier est dur, elle est amorcée' : 'le levier est mou, elle aspire de l’air', V3(...PMP), () => pomperMain());
// La pompe à main du croiseur, sur l'hiloire tribord, devant le winch : une cloche de caoutchouc, son collier, un levier d'inox qui va et vient.
const PMP = [.926, 1.09, 2.97], pmpM = { g: null, l: null, a: 0, s: 1 }; function pompeMain() {
  const g = new THREE.Group(), l = new THREE.Group(), M = new Mesher(), N = new Mesher(), tour = (P, c) => { const q = new THREE.LatheGeometry(P.map(p => new THREE.Vector2(...p)), 28); M.add(q, c); q.dispose(); };
  tour([[.001, 0], [.088, 0], [.090, .003], [.088, .008], [.076, .011], [.072, .011]], '#dfe3e1'); tour([[.074, .010], [.075, .020], [.066, .023]], '#2b3134'); tour([[.068, .018], [.071, .026], [.057, .031], [.061, .040], [.045, .044], [.049, .053], [.033, .057], [.022, .064], [.001, .066]], '#15191b'); for (let i = 0; i < 6; i++) { const a = i * 1.047 + .5; M.add(cyl, '#aab2b4', T(.082 * Math.cos(a), .011, .082 * Math.sin(a), .0052, .004, .0052)); }
  N.bar(V3(-.030, -.012, 0), V3(.062, .022, 0), .0135, '#23282a', cylH); N.bar(V3(.045, .015, 0), V3(.285, .100, 0), .0095, '#c9d0d2', cylH); N.bar(V3(.225, .079, 0), V3(.292, .1027, 0), .0135, '#191d1f', cylH);
  const a = new THREE.Mesh(M.geo(), std('#ffffff', .55, 0, { vertexColors: true, side: THREE.DoubleSide })), b = new THREE.Mesh(N.geo(), std('#ffffff', .30, .55, { vertexColors: true })); for (const o of [a, b]) o.castShadow = o.receiveShadow = true; l.position.set(0, .062, 0); l.add(b); g.add(a, l); g.position.set(...PMP); g.quaternion.setFromUnitVectors(UP, V3(-1, 0, -.05).normalize()); pmpM.l = l; return g;
}
function majPompe(dt) {
  const v = MOD.cockpit?.cockpit?.visible; if (!pmpM.g) boat.add(pmpM.g = pompeMain()); else if (pmpM.g.parent !== boat) boat.add(pmpM.g); pmpM.g.visible = v; const on = BD.t?.n?.startsWith('Pomper') || BD.eq?.t?.n?.startsWith('Pomper'), but = on ? .34 * Math.sin(E.t * 5.2) : 0; pmpM.a = am(pmpM.a, but, 14, dt); pmpM.l.rotation.z = pmpM.a; const s = Math.sign(Math.cos(E.t * 5.2)); if (on && s !== pmpM.s) { pmpM.s = s; BD.fond > 1 ? souffleE(s > 0 ? 260 : 420, s > 0 ? 520 : 240, 2.2, .42, .30) : souffleE(700, 1500, 1.2, .3, .14); }
}
const cap1 = t => t.replace(/^./, c => c.toUpperCase());
function voieEau(v, ou) { const f = Math.max(0, v - 1.5) ** 1.5 * .22 * (10 / B.L); if (f < .01 || Math.random() < .35) return; BD.fuite += f; journal(ou); }

// ----- moteur : le gazole sale et la courroie -----
function vieMoteur(dt) {
  if (BD.F.mot?.t !== 'diesel') return; const agite = smooth(.10, .32, Math.abs(pose.p) + Math.abs(pose.r)) * smooth(.5, .1, BD.gaz / BD.cuve); for (const m of BD.mot) {
    if (!m.on) continue; m.enc += dt / 3600 * (.012 + 1.6 * agite); if (m.enc > .85) m.tr *= 1 - .22 * smooth(.85, 1, m.enc) * (.5 + .5 * Math.sin(E.t * 2.1)); if (m.enc >= 1) { m.enc = 1; m.air = 1; cale(m, 'Le régime tombe, remonte, retombe. Puis le moteur s’étouffe.'); journal('Moteur étouffé, il manque de gazole'); continue; }
    if (m.cour < 1 && (m.cour += dt / 3600 * (.012 + .03 * smooth(20, 55, BD.aS))) >= 1) { m.cour = 1; vois('Un claquement derrière l’échelle, puis une odeur de caoutchouc chaud.', 'bad', 6); journal('Courroie cassée'); } if (m.cour >= 1) { m.al.charge = m.cle > 0; m.T += (.42 + .55 * Math.abs(S.gasT)) * dt; }
  }
}
PCM.co[0] = 'Courroie'; { const d = PAN.cale.dit, g = PAN.cale.gestes; PAN.cale.dit = function () { const m = BD.mot[BD.pm]; if (BD.pc === 'fg' && !m.air && m.enc > .6) return m.enc > .85 ? 'Le bol est noir, une boue épaisse couvre le filtre.' : 'Un dépôt brun s’est posé au fond du bol.'; if (BD.pc === 'fg' && m.air && m.enc >= 1) return 'Le bol est noir de boue, presque vide de gazole.'; if (BD.pc === 'co') return m.cour >= 1 ? 'Il n’y en a plus : des lambeaux de caoutchouc au fond.' : m.cour > .75 ? 'Elle est craquelée et brillante sur les flancs.' : 'Elle cède d’un centimètre sous le pouce.'; if (!BD.pc && BD.fond > 20) return cap1(niveauCale()) + '.'; return d.call(this); };
  PAN.cale.gestes = function () { const m = BD.mot[BD.pm], L = g.call(this), arr = () => m.on ? 'Le moteur tourne.' : m.T > 85 ? 'Tout est brûlant, il faut attendre.' : ''; if (BD.pc === 'fg') return [...L, ['Changer le filtre et vider le bol', 28, () => { m.enc = 0; m.air = 1; journal('Filtre à gazole changé'); }, () => m.on ? 'Le moteur tourne.' : m.vg ? 'Le gazole coulerait dans la cale : sa vanne est ouverte.' : '']]; if (BD.pc === 'co') return [['Poser une courroie neuve et la tendre', 38, () => { m.cour = 0; journal('Courroie changée'); }, arr]]; if (!BD.pc && !BD.L.carte) return [...gestesCale(true), ...(BD.fond > 2 ? pomperMain() : [])]; return L; }; }

// ----- le corps -----
const tempAir = () => { const d = TPR.d?.temperature_2m; if (MR && d) { const t = MR.ms() / 1000, i = TPR.d.time.findIndex(q => q > t); if (i > 0) return d[i] ?? 15; } const la = MR ? Math.abs(MR.ici()[0]) : 47; return 29 - la * la * .0055 - (U.uSun.value.y < 0 ? 3 : 0); };
const forceMain = () => BD.on ? HAND * (1 - .08 * BD.cp.b - .22 * smooth(.35, 1, BD.cp.f) - .18 * smooth(.5, 1, BD.cp.k)) : HAND, lenteur = () => 1 + .7 * smooth(.3, 1, BD.cp.f) + .5 * smooth(.45, 1, BD.cp.k) + .4 * smooth(.6, 1, BD.cp.b);
function effort(e) { if (!BD.on || !BD.cp) return; BD.cp.b = Math.min(1, BD.cp.b + e); BD.cp.k = Math.min(1, BD.cp.k + e * .0006); }
let soT = 0, frT = 0; function vieCorps(dt) {
  const c = BD.cp, d = CAB.ded, T = d ? Math.max(15, tempAir() + 3) : tempAir() - .5 * S.aws ** .8 * (1 + MOUIL.m) + (6 - 4.5 * MOUIL.m) * clamp(U.uSunC.value.y, 0, 1) * smooth(.1, .6, U.uSun.value.y), h = dt / 3600; c.f = clamp(c.f + h * (T < 13 ? (13 - T) / 13 * .75 : -(T - 13) / 6 * .8), 0, 1); c.b = Math.max(0, c.b - dt * .03 * (1 - .4 * c.k));
  if (BD.dort) c.k = Math.max(0, c.k - h / 5.5); else c.k = Math.min(1, c.k + h / 17 * (BD.lieu === 'barre' && BD.barre === 'moi' ? 1.4 : 1) * (1 + .6 * c.f));
  if (c.f > .45 && !BD.uneFois.fr) { BD.uneFois.fr = 1; vois('Tes doigts ne sentent plus grand-chose. Tu grelottes.', '', 5); } if (c.f < .25) BD.uneFois.fr = 0; if (c.k > .72 && !BD.uneFois.so && !BD.dort) { BD.uneFois.so = 1; vois('Tes paupières tombent toutes seules.', '', 5); } if (c.k < .5) BD.uneFois.so = 0;
  // le souffle s'entend quand on a hissé à la main ; de froid, il tremble
  if ((soT -= dt) < 0 && TPS.k === 1) { soT = 4; if (c.b > .35 || c.f > .55 || BD.dort) { const v = BD.dort ? .05 : .05 + .22 * c.b, r = BD.dort ? 4.2 : lerp(2.6, 1.25, c.b); souffleE(520, 900, 1.1, r * .36, v, 0); souffleE(700, 330, .9, r * .46, v * .8, r * .42); soT = r; } }
}
const _tr = [0, 0]; function trembler(dt) { const f = smooth(.5, 1, BD.cp.f); if (!f) return _tr.fill(0), _tr; frT += dt; const on = Math.sin(frT * .9) + Math.sin(frT * .37) > .4 ? 1 : 0; _tr[0] = on * f * .0035 * Math.sin(frT * 61); _tr[1] = on * f * .003 * Math.sin(frT * 53 + 1); return _tr; }
// ----- les paupières : elles clignent, tombent de sommeil, et se ferment pour dormir -----
const PAU = { v: 0, t: 0, n: 4 }; function paupieres(dt) {
  const o = $('oeil'); if (!BD.on || !BD.cp) { if (!o.hidden) o.hidden = true; PAU.v = 0; return; } const k = smooth(.7, 1, BD.cp.k); let but = BD.dort ? 1 : 0; if (!but && k) { if ((PAU.n -= dt) < 0) { PAU.n = lerp(16, 4, k) * (.6 + .8 * Math.random()); PAU.t = lerp(.25, 1.7, k * Math.random()); } if ((PAU.t -= dt) > 0) but = 1; else but = .16 * k; } PAU.v = am(PAU.v, but, BD.dort ? 1.6 : but ? 5 : 7, dt); const z = PAU.v < .004; if (o.hidden !== z) o.hidden = z; if (!z) { o.children[0].style.transform = `translateY(${(PAU.v * 90).toFixed(1)}%)`; o.children[1].style.transform = `translateY(${(PAU.v * -59).toFixed(1)}%)`; } o.classList.toggle('dort', !!BD.dort);
}
$('oeil').addEventListener('pointerdown', e => { if (BD.dort) { e.stopPropagation(); reveil(); } });
const auRepos = () => !!(BD.am.some(Boolean) || BD.anc.l || BD.cof);
function dormir() {
  if (BD.barre === 'moi') BD.barre = null; fermeChoix(); BD.dort = { h: BD.h, seul: !BD.eq, k: BD.cp.k }; TPS.ws = E.ws; TPS.t = 3; TPS.k = 8; VU.libre = false; journal(BD.eq ? 'Couché, l’équipier de quart' : 'Couché, minuterie sur vingt minutes');
}
function reveil(m) { const d = BD.dort; if (!d) return; BD.dort = null; TPS.k = 1; const t = (BD.h - d.h) / 60; journal(`Levé après ${dureeV(t / 60)} de repos`); if (m) vois(m, '', 6); }
// Qui te réveille ? L'équipier voit tout. Seul, il ne reste que les alarmes branchées, le bruit, et la minuterie de cuisine.
function quartDort() {
  const d = BD.dort, r = auRepos(); if (!r && !tenueBarre()) return 'Le bateau ne bouge plus pareil : plus personne ne le tient.'; if (d.seul && !r && BD.h - d.h > 1200) return 'La minuterie de cuisine sonne : vingt minutes.'; if (BD.cp.k <= .01 && BD.h - d.h > 1800) return 'Tu te réveilles tout seul, reposé.'; if (BD.fond > 90) return 'Tu poses le pied par terre : il y a de l’eau.'; if (r) return E.ws > TPS.ws * 1.6 && E.ws > 10 ? 'Le vent siffle dans les haubans, ça réveille.' : '';
  const g = guetter(); if (!g || g === 'x') return ''; if (!d.seul) return `« Debout ! ${g} »`; return /côte|fond/.test(g) ? BD.dj.inst && sousV() ? 'L’alarme du sondeur hurle.' : '' : /bateau approche/.test(g) ? BD.dj.vhf && sousV() ? 'L’alarme radio sonne : un bateau est tout près.' : '' : g;
}
const coucher = p => _ob('lit', p ? 'Banquette' : 'Couchette', () => p ? 'la toile de roulis est rangée dessous' : 'un duvet, un oreiller', p || V3(0, .30, -3.0), () => [['S’allonger et dormir', 6, dormir, () => BD.cp.k < .06 ? 'Pas sommeil.' : S.on && auRepos() ? 'Moteur en route, impossible.' : !auRepos() && !tenueBarre() ? 'Personne à la barre : le bateau ferait n’importe quoi.' : '']]);

// ----- la cuisinière -----
const FEUC = V3(-.76, .553, 1.265); function objetsCuisine(L) {
  L.push(_ob('gazc', 'Robinet de gaz', () => BD.gazc ? 'ouvert' : 'fermé', V3(-.52, .40, .84), () => [[BD.gazc ? 'Le fermer' : 'L’ouvrir', 1.5, () => { BD.gazc ^= 1; if (!BD.gazc) BD.feu = 0; }]]));
  L.push(_ob('boui', 'Bouilloire', () => BD.eau.n < .1 ? 'vide' : BD.eau.t > 94 ? 'l’eau bout, le couvercle tremble' : BD.eau.t > 55 ? 'elle fume un peu' : BD.feu ? 'sur la flamme' : 'pleine d’eau froide', V3(-.76, .66, 1.265), () => [
    ...(BD.eau.n < .1 ? [['La remplir à la pompe à pied', 6, () => { BD.eau = { t: 16, n: .9 }; }]] : []), BD.feu ? ['Éteindre la flamme', 1, () => { BD.feu = 0; }] : ['Craquer une allumette et allumer le feu', 4, () => { BD.feu = 1; }, () => BD.gazc ? '' : 'Rien ne sort du brûleur.'],
    ...(BD.eau.n >= .1 ? [['Se faire un thé et le boire', 14, () => { if (BD.eau.t < 60) return 'De l’eau tiède avec un sachet qui flotte.'; BD.eau.n -= .3; BD.cp.f = Math.max(0, BD.cp.f - .28); BD.cp.k = Math.max(0, BD.cp.k - .07); return 'La chaleur descend jusqu’aux doigts.'; }, () => Math.abs(S.phi) > .55 ? 'Ça gîte trop : tu te brûlerais.' : '']] : [])]));
}
const flammeM = (() => { const M = new Mesher(); for (let i = 0; i < 20; i++) { const a = i / 20 * 6.2832; M.add(cyl, '#ffffff', T(Math.cos(a) * .047, .010, Math.sin(a) * .047, .0052, .026, .0052)); } const m = new THREE.Mesh(M.geo(), new THREE.MeshBasicMaterial({ color: '#2c6dff', transparent: true, opacity: .8, depthWrite: false })); m.material.userData.garde = true; m.position.copy(FEUC); m.visible = false; return m; })();
let boT = 0; function vieCuisine(dt) { if (BD.feu) { BD.eau.t = Math.min(100, BD.eau.t + dt * .42 / Math.max(.3, BD.eau.n / .9)); if (BD.eau.t >= 100) BD.eau.n = Math.max(0, BD.eau.n - dt * .0008); } else BD.eau.t += (17 - BD.eau.t) * dt / 1500; if (BD.feu && BD.eau.t > 88 && CAB.ded && (boT -= dt) < 0) { boT = .5; souffleE(900, 1500, 1.5, .6, .05 + .012 * (BD.eau.t - 88)); } }
// L'eau qui a dépassé les planchers : une nappe qui reste à plat pendant que le bateau roule, avec un temps de retard.
const flaq = { m: null, n: V3(0, 1, 0), v: V3(), w: V3() }; function nappeEau(dt) {
  if (!CAB.vu || BD.fond < 55 || !BD.on) { if (flaq.m) flaq.m.visible = false; return; }
  const m = flaq.m ||= (() => { const g = new THREE.PlaneGeometry(1, 1, 16, 34), p = g.attributes.position, c = [], u = [], L = z => z > .1 ? .52 : z > -1.4 ? .50 : .46; g.rotateX(-Math.PI / 2); for (let i = 0; i < p.count; i++) { const z = lerp(-2.1, 1.60, p.getZ(i) + .5); p.setXYZ(i, p.getX(i) * 2 * L(z), 0, z); c.push(.045, .068, .058); u.push(.05, 1); } g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(u, 2)); g.userData.garde = true; const o = new THREE.Mesh(g, matMot({ transparent: true, opacity: .88, depthWrite: false })); o.castShadow = o.receiveShadow = false; o.renderOrder = 2; CAB.g.add(o); return o; })();
  m.visible = true; flaq.w.set(0, 1, 0).applyQuaternion(qC.copy(boat.quaternion).invert()); const h = Math.min(dt, .04); flaq.v.addScaledVector(flaq.w.sub(flaq.n), 26 * h).multiplyScalar(1 - 1.8 * h); flaq.n.addScaledVector(flaq.v, h); const p = m.geometry.attributes.position, y0 = SC + (BD.fond - 95) * .00014, [a, b] = [flaq.n.x / flaq.n.y, flaq.n.z / flaq.n.y], ag = .004 + .02 * Math.min(1, flaq.v.length());
  for (let i = 0; i < p.count; i++) { const x = p.getX(i), z = p.getZ(i); p.setY(i, y0 - a * x * .75 - b * (z + .2) * .5 + ag * (Math.sin(x * 11 + E.t * 5.1) + Math.sin(z * 8.3 - E.t * 4.3 + x * 5) + .6 * Math.sin((x - z) * 17 + E.t * 7))); } p.needsUpdate = true; m.geometry.computeVertexNormals();
}
// ----- à chaque image, et à chaque pas de calcul -----
function vieAvaries(dt) { vieVoiles(dt); vieCale(dt); vieMoteur(dt); vieCorps(dt); vieCuisine(dt); }
function montrerAvaries(dt) { paupieres(dt); if (B.id !== 'croiseur') { if (pmpM.g) pmpM.g.visible = false; return; } majPompe(dt); if (!BD.on) return; if (flammeM.parent !== CAB.g) CAB.g.add(flammeM); flammeM.visible = !!BD.feu && CAB.vu; if (flammeM.visible) flammeM.scale.set(1, .8 + .3 * Math.random(), 1); if (CAB.pi) CAB.pi.courroie.visible = BD.mot[0].cour < 1; nappeEau(dt); }
