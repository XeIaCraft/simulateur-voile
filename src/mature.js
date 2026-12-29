// ===== La drisse qui s'use, qui casse, et la montée au mât en chaise =====
// BD.dri : la drisse de grand-voile. us : usure là où elle passe sur son réa (0 à 1) ; cas : cassée, partie dans le mât ; bal : la balancine la remplace, ub son usure ; bc : balancine cassée ;
//   neuf : la souris et la drisse neuve sont dans le mât, il reste à les sortir en bas ; t : depuis combien de temps l'équipier les cherche. Rien sur les petits bateaux.
// BD.mat : je suis dans la chaise. y : hauteur du siège ; p, v : place et vitesse du siège (x, z) ; c : le bord ; eq : l'équipier me hisse ; lache : mes mains ont lâché ; bras : leur fatigue (0 à 1).
const MTR = { n: 0, w: V3(), wv: V3(), a: V3(), G: V3(), P: V3(), f: V3() }, _mt = V3(), _mq = new THREE.Quaternion();
const grandM = () => B.masts[B.sails[0].m], teteU = () => MOD.tete['tete_' + B.id]?.userData, enTete = (u, o = V3()) => o.set(u[0], u[1], u[2]).applyAxisAngle(UP, K.mat?.rotation.y || 0).add(_mt.set(0, grandM().h, grandM().z));
const ANN = MOD.tete.chaise.userData.anneau, assisM = () => { const r = K.crew[0].r; return .10 + r.oeil.y - r.cuisse1G.y; };
const neuveD = (h = Math.random) => B.L > 8 ? { us: .06 + .74 * h() ** 1.7, cas: 0, bal: 0, ub: 0, bc: 0, neuf: 0, t: 0 } : null;

// ----- l'usure et la rupture -----
// Une drisse s'use toujours au même endroit : là où elle plie sur son réa, voile haute. Voile en bas, cet endroit pend juste au-dessus du nœud : on le voit en la manillant.
function vieDrisse(dt) {
  const d = BD.dri; if (!d) return; const s = gvState(), v = BD.v.gv;
  if (d.cas && !d.bal) { if (s.h > 0) { const l = ROPES.dr.libre(); s.h = Math.max(0, s.h - dt * (l > .02 ? Math.max(.05, l * 2.4) : s.h < .06 ? .05 : 0)); gvApply(); } }
  else if (v.dr && s.up > .5 && PCH.on) { const c = clamp(ROPES.dr.load() / (1300 * B.L / 10 + B.SA * 4), .2, 3), k = d.bal ? 'ub' : 'us'; if (d.bal && s.up > .9) BD.uneFois.bome = 0; d[k] += dt / 3600 * (B.race ? .5 : 1) * (d.bal ? 3 : 1) * (.004 + .010 * c * c * (1 + (S.aws / 9) ** 2)); if (d[k] >= 1 && c > .6) casserDrisse(); }
  if (d.neuf && BD.eq && !(BD.eq.froid > 0) && BD.barre !== 'eq') { const a = d.t; d.t += dt; const dit = (t, m) => a < t && d.t >= t && vois(m, '', 3.5); dit(4, '« Elle descend, continue… »'); dit(15, '« Je vois le plomb derrière la fente ! »'); if (d.t > 27) { finDrisse(); vois('« Je l’ai ! La drisse neuve est passée. »', 'ok', 5); } }
}
function casserDrisse() {
  const d = BD.dri, g = gvState(), h = lvl(g.reef) * g.up; if (Math.abs(g.h - h) > .05) g.h = h; if (d.bal) { d.bal = 0; d.bc = 1; } else { d.cas = 1; d.neuf = 0; } BD.v.gv.dr = false; if (ST.rope?.k === 'dr') { ST.rope = null; ST.w = null; } sonCoup(); navigator.vibrate?.([60, 40, 160]);
  vois(gvState().h > .4 ? 'Un claquement sec en tête de mât, et la grand-voile descend toute seule.' : 'Un claquement sec en tête de mât.', 'bad', 6); journal(d.bc ? 'Balancine cassée, elle servait de drisse' : 'Drisse de grand-voile cassée'); if (BD.eq) BD.eq.dri = 3;
}
function finDrisse() { const d = BD.dri; Object.assign(d, { us: 0, cas: 0, neuf: 0, bc: 0, t: 0 }); if (!d.bal) BD.v.gv.dr = false; journal('Drisse de grand-voile neuve passée'); }
const ditUs = u => u < .35 ? '' : u < .6 ? 'la gaine peluche au-dessus du nœud' : u < .85 ? 'au-dessus du nœud la gaine est coupée, on voit l’âme' : 'au-dessus du nœud, il ne reste que quelques torons de l’âme';
function drisseOb(L, p) {
  const d = BD.dri, v = BD.v.gv, haute = () => gvState().h > .03 ? 'La voile est haute, elle tient dessus.' : '', prise = () => haute() || (v.taud ? `Pas d’accès à la têtière : ${HOUSSE[BD.F.gv][0].toLowerCase()} en place.` : ''), us = () => ditUs(d.us);
  L.push(_ob('tetgv', 'Manille de drisse', () => d.bal ? 'c’est la balancine qui est manillée sur la têtière' : d.cas ? d.neuf ? 'un moignon de drisse ; la neuve n’est pas encore ressortie du mât' : 'une main de bout déchiqueté, le reste est parti dans le mât' : v.dr ? us() ? `sur la têtière ; ${us()}` : 'frappée sur la têtière, goupille vissée' : `accrochée au pied de mât${us() ? ` ; ${us()}` : ''}`, p, () =>
    d.bal ? [['Rendre la balancine à la bôme', 14, () => { d.bal = 0; v.dr = false; BD.bal = 1; journal('Balancine rendue à la bôme'); }, haute]]
      : d.cas ? d.bc ? [] : [['Maniller la balancine à la place', 24, () => { d.bal = 1; v.dr = true; BD.bal = 0; BD.uneFois.bome = 1; journal('Grand-voile sur la balancine'); return 'La balancine tient la têtière. La bôme repose sur le capot.'; }, prise]]
        : [v.dr ? ['La décrocher et la ranger au mât', 4, () => { v.dr = false; }, haute] : ['La frapper sur la têtière', 5, () => { v.dr = true; }, prise], ...(d.us > .35 ? [['Couper le bout usé et refaire le nœud', 55, () => { d.us = .05; journal('Drisse raccourcie, nœud refait'); return 'Du bout sain, et un nœud neuf.'; }, haute]] : [])]));
}
enveloppe('dr', 'load', f => BD.dri?.cas && !BD.dri.bal ? 8 : f() * (BD.dri?.bal ? 1.3 : 1));

// ----- s'asseoir dans la chaise -----
// y0, y1 : le siège tout en bas et tout en haut. A : là où la drisse de secours sort de son réa.
function geoMat() { const m = grandM(), A = enTete(teteU().d_av), sol = Math.max(solVrai(B, .28, m.z - .27), solVrai(B, -.28, m.z - .27)); return { A, sol, y0: sol + .52, y1: A.y - ANN[1] - .17, lg: uMat(B).long[B.sails[0].m] }; }
// La place du siège contre le mât : sur l'avant et de côté, puis par le travers en haut, pour avoir le réa sous les mains.
const reposM = (g, o) => { const m = BD.mat, k = smooth(g.y1 - 1.8, g.y1 - .4, m.y); return o.set(m.c * lerp(.27, .33, k), 0, grandM().z + lerp(-.27, clamp(teteU().rea[2] - .42, -.14, .2), k)); };
const refusMat = () => sail('gv').up > .05 ? 'La grand-voile est haute : elle te battrait dans le dos, et tu ne verrais rien du réa.' : BD.spi.haut ? 'Cette drisse porte déjà une voile.' : !auRepos() && !tenueBarre() ? 'Personne ne tiendrait le bateau pendant que tu es là-haut.' : BD.barre === 'eq' && !BD.eq?.dmat ? (BD.eq.dmat = 1, '« Je barre, je ne peux pas te hisser. Tu monterais seul, au palan ? »') : BD.longe ? 'Ta longe est encore crochée sur la ligne de vie.' : '';
function objetsMature(L, id) {
  const d = BD.dri; if (id !== 'mat' || !d || BD.mat) return; const m = grandM(), y = solVrai(B, .05, m.z - .4), lg = uMat(B).long[B.sails[0].m];
  L.push(_ob('chaise', 'Drisse de secours', () => BD.spi.haut ? 'raide, elle porte une voile' : 'sur l’avant du mât, son mousqueton croché au pied de mât', V3(-.02, y + .80, m.z - lg - .05), () => BD.spi.haut ? [] : [['Y frapper la chaise de mât et t’asseoir dedans', 32, asseoir, refusMat]]));
  if (d.neuf && !(BD.eq && BD.barre !== 'eq')) L.push(_ob('souris', 'Sortie de drisse', () => 'un petit plomb pend derrière la fente du mât', V3(lg * .6, y + 1.05, m.z + .02), () => [['Crocheter la souris et haler la drisse neuve', 42, () => { finDrisse(); effort(.3); }]]));
}
function asseoir() {
  const m = BD.mat = { c: Math.sign(BD.L.mat.e.x) || 1, y: 0, vy: 0, p: V3(), v: V3(), be: 0, gl: 0, lache: 0, tl: 0, bras: 0, coups: 0, force: 0, ph: 0, cl: 0, cap: 0, eq: 0, pause: 0, tr: 0, dc: 0, dit: {} }, g = geoMat(), e = BD.eq; m.y = g.y0; reposM(g, m.p); MTR.n = 0; m.cap = Math.atan2(m.p.x, m.p.z - grandM().z);
  if (e && BD.barre !== 'eq' && !(e.froid > 0) && !e.t && !e.bout && BD.L.pT) { if (e.lieu !== 'pT') envoyer('pT'); m.eq = e.lieu === 'pT' ? 1 : 0; }
  VU.marche = VU.vers = VU.regarde = VU.loupe = VU.surf = null; VU.libre = true; VU.y = Math.atan2(-m.p.x, m.p.z - grandM().z); VU.t = -.1; ST.rope = null; ST.w = m.eq ? 'pT' : null; fermeChoix(); journal(m.eq ? 'Dans la chaise de mât, l’équipier au winch' : 'Dans la chaise de mât, seul au palan'); if (!m.eq) return 'Assis, sanglé. Le garant du palan est dans tes mains.';
}
function sortirChaise() { const m = BD.mat, l = BD.L.mat; if (m.eq && BD.eq) BD.eq.t = null; BD.mat = null; ST.w = null; VU.marche = null; VU.pied.set(l.e.x, 0, l.e.z); if (m.haut) journal('Redescendu sur le pont'); }

// ----- monter, descendre -----
// Le pouce qui fait marcher sur le pont fait ici monter et descendre. À deux, l'équipier vire au winch ; seul, on se hisse à la force des bras sur un palan.
function vieMat(dt) {
  const m = BD.mat; if (!m) return; if (S.cap) { BD.mat = null; return tomber(); } TPS.k = 1; const g = geoMat(), e = BD.eq, n = VU.marche, j = n ? clamp(-n.y * 1.3, -1, 1) : 0, c = BD.cp, dire1 = (k, t, d = 4) => { if (!m.dit[k]) { m.dit[k] = 1; vois(t, '', d); } };
  if (m.eq && (!e || BD.barre === 'eq')) m.eq = 0; if (m.eq && !(e.tr > 0) && !e.t) { e.t = { n: 'Te hisser', d: 1e9, t: 0, w: 'pT', f() {} }; e.p = K.deck.win.pT.p.clone(); vois('« Trois tours au winch, je te tiens. Tu montes quand tu veux. »', '', 5); }
  let w = m.force ? -1 : Math.abs(j) < .15 ? 0 : j; if (BD.t && w) w = 0; if (m.lache && w > 0) w = 0; if (m.eq && !e.t) w = 0; if (m.y >= g.y1 && w > 0 || m.y <= g.y0 && w < 0) w = 0;
  let but = w > 0 ? m.eq ? .17 * Math.min(1, w + .2) : m.pause ? 0 : .078 * w * (1 - .5 * smooth(.6, 1, c.b)) : .34 * w; if (w > 0 && !m.eq) { if (!m.pause) effort(dt * .046 * w); if (c.b > .97 && !m.pause) { m.pause = 1; dire1('bras', 'Tes bras brûlent. Tu bloques le palan et tu souffles.'); } } if (c.b < .55) m.pause = m.dit.bras = 0;
  if (w < 0) but *= smooth(-.05, .8, m.y - g.y0) * .85 + .15; m.vy = am(m.vy, but, 5, dt); if (Math.abs(m.vy) < .002) m.vy = 0; const y0 = m.y; m.y = clamp(m.y + m.vy * dt, g.y0, g.y1); const dy = m.y - y0; m.ph += Math.max(0, dy) * 2.1;
  // le cliquet du winch monte le long du mât, de plus en plus faible ; le palan, lui, grince devant le nez
  if (m.eq && dy) { const W = K.deck.win.pT; W.sens = 1; W.a += dy > 0 ? -dy * 20 : -dy * 6; } if ((m.cl += Math.abs(dy)) > (m.eq ? .05 : .22)) { m.cl = 0; dy > 0 ? bruit(m.eq ? 520 : 240, m.eq ? .16 / (1 + .12 * (m.y - g.y0)) : .10) : bruit(130, .05); }
  if (m.eq) { e.regarde = m.vy > .01 ? 0 : .6; const al = uMat(B).aile; if (al.length > 2 && m.vy > 0 && Math.abs(m.y + .5 - al[1]) < .15) dire1('bar', '« Attention à la barre de flèche. »', 3); if (m.y > g.y1 - .05) dire1('top', '« Tu y es ! Je bloque. »', 3.5); } if (m.y > g.y1 - .4 && !m.haut) { m.haut = 1; journal('En tête de mât'); }
  if (m.force && m.y <= g.y0) { m.force = 0; m.coups = 0; m.bras = Math.min(m.bras, .7); if (m.eq) vois('« Voilà. On attend que ça se calme. »', '', 4); }
  // les bras tiennent le mât : ils fatiguent quand ça roule, ils reposent quand c'est calme
  m.bras = clamp(m.bras + dt * (m.be > .25 ? Math.max(0, m.be - .25) ** 1.4 / 55 : -1 / 80), 0, 1); if (m.bras > .55) dire1('fat', 'Tu serres le mât, tes avant-bras tremblent.', 4); if ((m.bras >= 1 || m.coups > 5) && !m.force) { m.force = m.eq ? 1 : 0; m.coups = 0; if (m.eq) { BD.t = null; vois('« Tu vas te faire mal ! Je te descends ! »', 'bad', 5); } }
}
const objetsMat = () => {
  const m = BD.mat, d = BD.dri, g = geoMat(), u = teteU(), L = [], oe = VU.oeil, z = grandM().z, loin = () => Math.hypot(m.p.x, m.p.z - z);
  if (m.lache) L.push(_ob('mat', 'Mât', () => 'il passe et repasse devant toi', V3(0, oe.y - .1, z), () => [['T’y rattraper', .3, reprendreMat, () => loin() > .95 ? 'Tes doigts se referment sur le vide.' : '']])); else if (m.y < g.y0 + .4) L.push(_ob('sortir', 'Chaise de mât', () => 'le nœud est souqué devant ton nez', noeudM(), () => [['En sortir', 7, sortirChaise]]));
  if (m.y > g.y1 - .8) {
    L.push(_ob('rea', 'Réa de grand-voile', () => d.cas ? d.neuf ? 'la drisse neuve court dessus' : 'il tourne à vide : la drisse est tombée dans le mât' : d.us > .6 ? 'la joue du réa est vive, elle a mangé la gaine' : 'il tourne rond, la drisse bien au fond de sa gorge', enTete(u.rea), () => d.cas && !d.neuf ? [['Passer la souris et la drisse neuve dans le réa, laisser filer le plomb', 38, () => { d.neuf = 1; d.t = 0; return m.eq ? '' : 'Le plomb descend dans le mât en tintant. Il s’arrête en bas.'; }, () => m.lache ? 'Il te faudrait une main de plus.' : '']] : []));
    L.push(_ob('feu', 'Feu de tête de mât', () => BD.dj.hune && sousV() ? 'allumé, il éblouit d’aussi près' : 'éteint, le verre est voilé de sel', enTete(u.feu))); if (u.anemo) L.push(_ob('anemo', 'Anémomètre', () => S.aws < 1.5 ? 'les coupes tournent à peine' : S.aws < 8 ? 'les coupes tournent, la girouette frétille' : 'les coupes tournent si vite qu’on ne les voit plus', enTete(u.anemo)));
  }
  return L;
};
function reprendreMat() { const m = BD.mat; if (!m?.lache) return; m.lache = 0; m.gl = 0; m.tl = 0; bruit(110, .2); effort(.08); }

// ----- le balancier, image par image -----
// Là-haut, c'est le mât qui bouge : j'ai mesuré son accélération à ma hauteur, et j'y suis pendu. Les genoux encaissent quand il me vient dessus, les mains retiennent quand il s'en va.
// La chaise pend dans l'axe de sa drisse : l'anneau et le nœud sont toujours sur la droite qui va du siège au réa.
const ligneM = (h, o = V3()) => { const m = BD.mat, A = geoMat().A, x = m.p.x + ANN[2] * Math.sin(m.cap), z = m.p.z + ANN[2] * Math.cos(m.cap), k = h / Math.max(.5, A.y - m.y); return o.set(x + (A.x - x) * k, m.y + h, z + (A.z - z) * k); }, noeudM = o => ligneM(ANN[1], o);
function oeilMat(dt) {
  const m = BD.mat, g = geoMat(), z = grandM().z, w = _mt.set(0, m.y, z).applyMatrix4(boat.matrixWorld), q = MTR, sec = dt > 0 && dt < .3; if (!sec || q.n && w.distanceTo(q.w) > 4) q.n = 0; else if (q.n) { const v = sub(w, q.w).divideScalar(dt); if (q.n > 1) q.a.lerp(sub(v, q.wv).divideScalar(dt).clampLength(0, 9), 1 - Math.exp(-7 * dt)); else q.a.set(0, 0, 0); q.wv.copy(v); } if (sec || !q.n) { q.w.copy(w); q.n = Math.min(9, q.n + 1); }
  const G = q.G.set(-q.a.x, -q.a.y - 9.81, -q.a.z).applyQuaternion(_mq.copy(boat.quaternion).invert()), P0 = reposM(g, q.P), k = -G.y / Math.max(1.6, g.A.y - m.y - ANN[1] + .6), P = m.p, V = m.v, bas = m.y < g.y0 + .5;
  // ce que mes mains doivent retenir : rien de ce qui me plaque contre le mât
  let fx = G.x - k * (P0.x - g.A.x), fz = G.z - k * (P0.z - g.A.z); { const l = Math.hypot(P0.x, P0.z - z), nx = P0.x / l, nz = (P0.z - z) / l, r = Math.min(0, fx * nx + fz * nz); fx -= r * nx; fz -= r * nz; } const max = 5 * (1 - .45 * m.bras) * (1 - .25 * BD.cp.f), f = Math.hypot(fx, fz); m.be = am(m.be, bas ? 0 : f / max, 8, Math.min(dt, .1));
  if (!m.lache) { m.gl = m.be > 1 ? m.gl + dt : 0; if (m.gl > .2) { m.lache = 1; m.tl = 0; effort(.15); if (BD.t) { BD.t = null; } vois('Le mât part sans toi, tes mains lâchent.', 'bad', 4); } }
  const n = Math.max(1, Math.ceil(Math.min(dt, .1) / .01)), h = Math.min(dt, .1) / n; for (let i = 0; i < n; i++) {
    if (!m.lache) { V.x += (-80 * (P.x - P0.x - fx * .010) - 16 * V.x) * h; V.z += (-80 * (P.z - P0.z - fz * .010) - 16 * V.z) * h; } else { V.x += (G.x - k * (P.x - g.A.x) - .22 * V.x) * h; V.z += (G.z - k * (P.z - g.A.z) - .22 * V.z) * h; }
    P.x += V.x * h; P.z += V.z * h; const dx = P.x, dz = P.z - z, l = Math.hypot(dx, dz) || .01, nx = dx / l, nz = dz / l; if (l > 3.2) { P.x = nx * 3.2; P.z = z + nz * 3.2; V.multiplyScalar(.6); }
    if (l < .29) { P.x = nx * .29; P.z = z + nz * .29; const vn = V.x * nx + V.z * nz; if (vn < 0) { V.x -= 1.2 * vn * nx; V.z -= 1.2 * vn * nz; if (vn < -.45 && m.lache) { const c = Math.min(1, -vn / 2.2); m.coups++; bruit(66, .2 + .5 * c); navigator.vibrate?.(30 + 90 * c); effort(.05 + .25 * c); MOUIL.vy -= .5 * c; if (!m.dit.cogne || c > .7) { m.dit.cogne = 1; vois(c > .6 ? 'Le choc te coupe le souffle.' : 'Ton épaule cogne le mât.', 'bad', 3); } } } }
  }
  if (m.lache) { m.tl += dt; if (m.tl > 1.1 && f < .7 * max && Math.hypot(P.x, P.z - z) < .62 && V.length() < 1.2) { reprendreMat(); vois('Tu rattrapes le mât, tu serres les genoux.', '', 3); } }
  // on pivote dans la chaise vers ce qu'on fait
  let c = Math.atan2(P.x, P.z - z); { const o = BD.t && VU.fait && BD.t === VU.fait.t && VU.fait.id !== 'mat' ? VU.fait.p : null; m.tr = am(m.tr, o ? 1 : 0, 2.5, dt); if (o) { const d = wrap(Math.atan2(P.x - o.x, P.z - o.z) - c); m.dc = clamp(d, -.6, .6); } c += m.dc * m.tr; } m.cap += wrap(c - m.cap) * (1 - Math.exp(-(m.lache ? 1.6 : 9) * dt)); const av = q.f.set(-Math.sin(m.cap), 0, -Math.cos(m.cap)); if (VU.fait && BD.t && BD.t === VU.fait.t && VU.vers) { const d = _mt.copy(VU.fait.p).sub(VU.oeil), k = 1 - Math.exp(-3.5 * dt); VU.y += wrap(Math.atan2(d.x, -d.z) - VU.y) * k; VU.t += (Math.atan2(d.y, Math.hypot(d.x, d.z)) - .06 - VU.t) * k; } else VU.vers = null;   // je lève les yeux vers ce que mes mains font, jusqu'à ce que le doigt regarde ailleurs
  VU.oeil.set(P.x, m.y + assisM(), P.z).addScaledVector(av, -.06); VU.pied.set(P.x, 0, P.z); return VU.oeil;
}
// Mon corps dans la chaise : le buste droit, les genoux de part et d'autre du mât, une main sur le bout, l'autre sur le mât.
function grimpeur(T) {
  const m = BD.mat, oe = VU.oeil, g = geoMat(), z = grandM().z, av = MTR.f.clone(), dr = V3(-av.z, 0, av.x), n = noeudM(), bout = sub(g.A, n).normalize(), X = mainsV(T), pr = T * 1.3, so = K.mtr.souris; let mains = X; if (X?.[0] && X[1]) { X[0].pole = V3(0, -.35, 0).addScaledVector(dr, -1.5); X[0].g.addScaledVector(dr, -.04).y -= .03; } if (X?.[1] && so.visible) X[1] = { g: so.position.clone().add(V3(0, .06, 0)), a: UP.clone(), d: av.clone().multiplyScalar(.8).addScaledVector(dr, -.6), pole: V3(0, -1, 0).addScaledVector(dr, .9) };   // le filin du plomb est pincé dans la main droite
  if (!X) { const hisse = !m.eq && m.vy > .004, pole = e => V3(0, -1, 0).addScaledVector(dr, e * .8); mains = hisse ? prisesV({ p: n.clone().addScaledVector(bout, .34), bout: 1 }, oe, m.ph, T) : [-1, 1].map(e => {
    const u = ((m.y / .42 + (e > 0 ? .5 : 0)) % 1 + 1) % 1, y = u < .8 ? .20 - .42 * u / .8 : lerp(-.22, .20, smooth(0, 1, (u - .8) / .2)); if (e > 0 && m.be < .6 || m.lache) return { g: n.clone().addScaledVector(bout, e > 0 ? -.19 : .02).addScaledVector(dr, e * .006), a: bout.clone(), d: av.clone().addScaledVector(dr, -e * .6), pole: V3(0, -1, 0).addScaledVector(dr, e * .8) };
    return { g: V3(0, oe.y - .16 + y, z).addScaledVector(av, -g.lg * .25).addScaledVector(dr, e * (g.lg * .62 + .012)), a: UP.clone(), d: av.clone().addScaledVector(dr, -e * .25).add(V3(0, .2, 0)), pole: pole(e), repos: .25, lache: u > .8 ? .8 : 0 }; }); }
  const pieds = [-1, 1].map(e => { const p = m.lache ? V3(m.p.x, m.y - .40 + .03 * Math.sin(pr + e), m.p.z).addScaledVector(av, .40 + .05 * Math.sin(pr * 1.7 + e * 2)).addScaledVector(dr, e * .15) : V3(0, m.y - .43, z).addScaledVector(av, .06).addScaledVector(dr, e * (g.lg + .035)); p.y = Math.max(p.y, g.sol + .10); return { p, q: rY(m.cap - e * .12).multiply(rX(-.35)), pole: V3(0, .55, 0).addScaledVector(av, .7).addScaledVector(dr, e * .75) }; });
  const c = X ? .04 : .02; return { x: oe.x + av.x * .07, z: oe.z + av.z * .07, sol: oe.y - TAILLE, oeil: oe.clone().addScaledVector(dr, -c), cap: -VU.y, corps: m.cap + (X ? clamp(wrap(-VU.y - m.cap), -.6, .6) : 0), tan: VU.t, vit: 0, moi: 1, assis: 1, mains, pieds };
}

// ----- ce qu'on en voit : têtes de mât, girouette, chaise et drisses, modelées dans blender/tete.py -----
const TEINTE = { corde: '#e9e4d2', bosse: '#2c6f9e' };
for (const o of Object.values(MOD.tete)) if (o.isMesh) {
  const n = o.material.name.split('.')[0], g = o.geometry, c = g.attributes.color, p = g.attributes.position, m = g.attributes.normal; if (!TEINTE[n] || !o.name.startsWith('tete_')) { o.material = matiere(n, true); continue; }
  // les brins qui sortent des réas : même tressage et même teinte que le cordage qu'ils prolongent
  const k = new THREE.Color(TEINTE[n]), C = new Float32Array(p.count * 3), U = new Float32Array(p.count * 2), e = o.scale.y * (o.parent?.scale.y || 1) / (2 * Math.PI * .0068); for (let i = 0; i < p.count; i++) { const a = c ? .7 + .3 * c.getX(i) : 1; C[i * 3] = k.r * a; C[i * 3 + 1] = k.g * a; C[i * 3 + 2] = k.b * a; U[i * 2] = p.getY(i) * e; U[i * 2 + 1] = Math.atan2(m.getZ(i), m.getX(i)) / (2 * Math.PI); }
  g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.setAttribute('uv', new THREE.BufferAttribute(U, 2)); o.material = cordage('sommets');
}
function monterTete(b) {
  K.mtr = null; const T = MOD.tete; if (!T['tete_' + b.id]) return; const m = b.masts[b.sails[0].m], u = T['tete_' + b.id].userData, q = K.mtr = { vieux: [...K.vane.children] }, pose = (n, p = boat) => { const o = new THREE.Group(); o.add(T[n].clone()); p.add(o); o.traverse(x => { x.layers.set(0); x.castShadow = false; }); return o; };
  q.t = new THREE.Group(); if (K.mat) { q.t.position.set(0, m.h, 0); K.mat.add(q.t); } else { q.t.position.set(0, m.h, m.z); boat.add(q.t); } pose('tete_' + b.id, q.t); q.gv = pose(`tete_${b.id}_gv`, q.t); if (u.anemo) for (const n of ['coupes', 'volet']) { q[n] = pose(n, q.t); q[n].position.set(...u.anemo); }
  q.fl = pose('fleche', K.vane); q.fl.scale.setScalar(1 / K.vane.scale.x); for (const n of ['chaise', 'pele', 'moignon', 'souris']) { q[n] = pose(n); q[n].visible = false; } q.glene = pose('glene', q.chaise); q.glene.position.set(-.275, .06, -.10); q.chaise.matrixAutoUpdate = false; q.noeud = new THREE.Mesh(boutGeo(NOEUD, .0056, 7, .16), cordage('#2c6f9e')); q.noeud.matrixAutoUpdate = false; boat.add(q.noeud); q.v = new Vifs(5); q.v.m.castShadow = false; ['#e9e4d2', '#2c6f9e', '#2c6f9e', '#c9ccc4', '#d8d3c0'].forEach((c, i) => q.v.teinte(i, c)); boat.add(q.v.m); q.v.m.layers.set(0);
}
const _ma = V3(), _mb = V3(), _mc = V3(), _md = V3();
// Le nœud de chaise : la drisse passe dans l'anneau, fait le tour d'elle-même et revient dans sa boucle. Mesuré depuis le haut du nœud.
const NOEUD = [[0, 0, 0], [0, -.11, 0], [.004, -.148, .006], [.013, -.175, .012], [.018, -.215, .004], [.013, -.248, .001], [.002, -.262, -.002], [-.012, -.25, -.003], [-.018, -.216, -.004], [-.012, -.182, -.010], [-.004, -.16, -.0125], [.010, -.147, -.009], [.015, -.139, .004], [.004, -.132, .0125], [-.011, -.136, .006], [-.013, -.146, -.006], [-.004, -.16, .001], [-.009, -.19, .002], [-.008, -.23, .003], [-.012, -.27, .010]].map(p => V3(...p));
function montrerMature(dt) {
  const q = K.mtr; if (!q) return; const sim = BD.on, d = BD.dri, u = teteU(), mt = grandM(), P = _ma.set(0, mt.h, mt.z).applyMatrix4(boat.matrixWorld), pres = !CAB.ded && cam.position.distanceTo(P) / (sim ? Math.max(1, VU.zo) : 1) < 11; q.t.visible = pres; q.fl.visible = sim; for (const o of q.vieux) o.visible = !sim; q.v.m.visible = sim && !CAB.ded && !BD.mer?.ap; q.noeud.visible = q.chaise.visible = sim && !!BD.mat; q.pele.visible = q.moignon.visible = q.souris.visible = false; if (pres) { q.gv.visible = !(sim && d?.cas && !d.neuf); if (q.coupes) { q.coupes.rotation.y -= Math.min(16, S.aws * 5) * dt; q.volet.rotation.y = -S.awa - (K.mat?.rotation.y || 0); } } if (!sim || CAB.ded) return;
  const V = q.v, k = K.sails.find(k => k.sl.k === 'gv'), vb = k.vb, v = BD.v.gv, s = k.sl, t = E.t, pied = _mb.set(.05, k.d.yb - .30, mt.z + uMat(B).long[B.sails[0].m] + .03), tend = s.up > .9 ? 400 : 25;
  // la têtière, voile en bas : elle repose sur le tas de plis
  if (!vb.e.visible && !v.taud) { vb.e.visible = true; vb.e.position.set(0, k.d.yb + vb.B[1] + taillePlis(vb, .02, 1, v.rab ? 1 : 0)[0] * (1 - s.up) + s.up * k.d.P + .02, mastX(B, k.d.m) + .10); vb.e.rotation.y = -s.ang; }
  const A = _ma.set(0, .062, -.05).applyAxisAngle(UP, vb.e.rotation.y).add(vb.e.position), H = enTete(u.d_gv, _mc), dir = sub(H, A).normalize(), bout = (o, y) => { o.visible = true; o.position.copy(A); o.quaternion.setFromUnitVectors(UP, dir); return A.addScaledVector(dir, y); };
  if (d?.cas && !d.neuf) { V.cache(0); if (!d.bal && !v.taud) bout(q.moignon, 0); } else if (d?.neuf || !v.dr) V.pose(0, H, pied, .005, 60, t); else { if (d.us > .5 && !v.taud) bout(q.pele, .2); V.pose(0, H, A, .005, tend, t); }
  // la balancine : au bout de la bôme, ou sur la têtière quand elle sert de drisse
  if (d?.bc) V.cache(3); else if (d?.bal) V.pose(3, enTete(u.d_bal, _mc), A, .004, tend, t); else { const an = s.ang, z0 = pivotB(mt), e = k.d.E * .985; V.pose(3, enTete(u.d_bal, _mc), _mb.set(-Math.sin(an) * e, k.d.yb + vb.B[1] + .02, z0 + Math.cos(an) * e), .0035, s.up > .9 ? 22 : 60 + 260 * BD.bal, t, s.up > .9 ? .02 : 0); }
  const m = BD.mat, F = enTete(u.d_av, _mc), dev = _mb.set(-.015, solVrai(B, .05, mt.z - .4) + .55, mt.z - uMat(B).long[B.sails[0].m] - .05);
  if (m) { const n = noeudM(), h = _ma.copy(F).sub(n).normalize(); V.pose(1, F, n, .0055, 700, t); if (m.eq) V.cache(2); else V.pose(2, F.add(_ma.set(.02, 0, 0)), n.add(_ma.set(.03, .06, 0)), .0045, 90, t); 
    // les hanches sont en arrière du nœud : les sangles penchent, le siège reste à plat ; le nœud, lui, est dans l'axe
    const M = q.chaise.matrix.makeRotationY(m.cap), e = M.elements, s = Math.sin(m.cap), c = Math.cos(m.cap), l = ligneM(ANN[1] - .29, _md), y = ANN[1] - .29, r = .21 + ANN[2]; e[4] = (l.x - m.p.x - r * s) / y; e[6] = (l.z - m.p.z - r * c) / y; M.setPosition(m.p.x + .21 * s, m.y, m.p.z + .21 * c);
    // la drisse neuve monte avec moi, lovée à la hanche ; la souris pend au bout des doigts tant qu'elle n'a pas filé dans le réa
    q.glene.visible = !!d?.cas && !d.neuf; if (BD.t?.n.startsWith('Passer la souris') && BD.t.t < BD.t.d * .55) { const f = smooth(.35, .55, BD.t.t / BD.t.d); q.souris.visible = true; enTete(u.rea, q.souris.position); q.souris.position.z += .05; q.souris.position.y -= .12 - .16 * f; q.souris.rotation.set(.16 * Math.sin(t * 3.1), 0, .13 * Math.sin(t * 2.3 + 1)); }
    q.noeud.quaternion.setFromUnitVectors(UP, h).multiply(_mq.setFromAxisAngle(UP, m.cap)); q.noeud.matrix.compose(ligneM(ANN[1], _md), q.noeud.quaternion, q.noeud.scale); } else { V.cache(2); if (BD.spi.haut) V.cache(1); else V.pose(1, F, dev, .005, 60, t); }
  { const [y, z] = B.stay[1], h = mt.h - y < 1.4 && B.sails[0].m === 0; V.pose(4, enTete(u.d_av2, _mc), h ? _mb.set(0, y - .22, z - .05) : _mb.set(.02, dev.y, dev.z), .005, 200, t); } V.fini();
}
