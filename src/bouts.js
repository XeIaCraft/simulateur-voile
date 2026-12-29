// ===== Bouts : ce qui les retient, et ce qui arrive quand plus rien ne les retient =====
// f : bloqueur fermé, taquet garni, frein serré ou écoute prise dans le self-tailer. pr : part de la charge reprise par le winch, de 0 à 1. vit : vitesse à laquelle le bout file, en part de sa course par seconde.
const BT = {}, etat = k => BT[k] ||= { f: true, pr: 0, vit: 0, t: 0 }, petit = () => B.L < 8, tenue = r => r.tenue === 'bloqueur' && petit() ? 'taquet' : r.tenue;
const MOTS = {                                                                // [ouvrir, fermer, état fermé, état ouvert, ce qu'on dit quand il tient et qu'on veut mollir]
  bloqueur: ['Ouvrir le bloqueur', 'Fermer le bloqueur', 'fermé', 'ouvert', 'Le bloqueur tient le bout : ouvre-le pour mollir.'],
  taquet: ['Libérer du taquet', 'Tourner au taquet', 'au taquet', 'libre', 'Le bout est au taquet : libère-le pour mollir.'],
  winch: ['Larguer du winch', 'Remettre sur le winch', 'sur le winch', 'larguée', ''],
  frein: ['Desserrer le frein', 'Serrer le frein', 'freiné', 'libre', 'Le frein du guindeau est serré : desserre-le pour filer de la chaîne.'],
};
const DUR = { bloqueur: 1800, taquet: 2500, winch: 1e9, frein: 1e9 };            // au-delà, en newtons, le levier ne s'ouvre plus à la main
function rangerBouts() { S.awm = null; for (const k in BT) delete BT[k]; for (const s of S.sl) { s.co = B.L < 8 && !B.dinghy; delete s.hb; delete s.bo; s.cr = 0; } }
// Surpattage : du mou avalé trop vite, puis la voile qui se charge d'un coup, et le tour du haut passe sous les autres. Plus rien ne file.
const MORDU = 'Rien ne vient, dans aucun sens : un tour a mordu sur les autres.', mordre = (k, e, ld) => { if (!BD.on || !(e.mou > .16) || ld < 420) return; if (PCH.on && Math.random() < .05) { e.sp = 1; bruit(70, .2); } e.mou = 0; };
function objetMordu(k, p) {
  const e = etat(k), r = ROPES[k], fini = t => { e.sp = 0; e.mou = 0; clac(0); return t; }; return _ob('sp_' + k, 'Tour coincé', () => `le tour du haut a passé sous les autres, ${r.load() > 300 ? 'écrasé par la charge' : 'à peine serré'}`, p, () => [
    ['Tirer le bout vers le haut pour dégager le tour', 5, () => r.load() > 200 ? 'Il est écrasé, il ne bouge pas.' : fini('Le tour saute, l’écoute est claire.'), () => r.load() > 200 ? 'La voile tire bien trop : il faut d’abord la soulager.' : ''],
    ...(B.L > 8 ? [['Frapper une bosse sur l’écoute, devant le winch, et la reprendre sur l’autre', 42, () => { effort(.5); journal('Surpattage dégagé à la bosse'); return fini('La bosse prend la charge, les tours mollissent, l’écoute est claire.'); }]] : []),
    ['Couper l’écoute au couteau', 3, () => { fini(); const s = sail('foc'); BD.av.ec = false; if (ST.rope?.k?.startsWith('foc')) ST.rope = null; s.back = false; s.stuck = 0; s.sheet = 0; sonCoup(); journal('Écoute coupée au couteau'); return 'Le bout part comme un fouet. La voile claque, libre.'; }]]);
}
const surWinch = k => ST.id && ST.rope?.k === k && !!K.deck.win?.[ST.w];

// Ouvrir ou fermer. Rend faux si le levier refuse.
function tenir(k, ferme) {
  const r = ROPES[k], e = etat(k), m = tenue(r), ld = r.load(); if (e.f === ferme) return true; if (e.sp && !ferme) { note(MORDU); return false; }
  if (ferme) { const v = e.vit; e.f = true; e.vit = 0; e.pr = 0; clac(1); note(v > .25 ? 'Refermé en catastrophe : le bout a chauffé dans les mâchoires.' : `${r.n} : ${MOTS[m][2]}.`); }
  else {
    if (r.side && sail('foc').back && r.side === leeW()) { freeJib(); clac(0); note('Écoute larguée : elle file, le foc passe.'); return true; }
    const reste = ld * (1 - (surWinch(k) ? e.pr : 0)); if (reste > DUR[m]) { note(ld > 1e5 ? 'Ce bout est bloqué par la voile.' : `Levier coincé : ${fr(ld / 10)} daN dessus. ${surWinch(k) ? 'Tourne d’abord la manivelle, le winch reprendra la charge.' : 'Prends ce bout au winch d’abord.'}`); return false; }
    e.f = false; clac(0); if (m === 'bloqueur' && surWinch(k)) { if (e.pr < .7 && ld > 250) { r.set(Math.max(0, r.get() - Math.min(.04, ld / 4e4))); note('Le bout a claqué sur le winch : reprends la charge avant d’ouvrir.'); } else note('Le winch tient seul. Mollis en douceur.'); e.pr = 1; }
  }
  if (ST.id) posts(); return true;
}
const basculer = k => tenir(k, !etat(k).f);

// À quelle vitesse le bout file-t-il si on le lâche ?
const file = r => r.libre ? r.libre() : clamp((r.load() - 45) / 700, 0, 1.6) * 1.2;
let clT = 0;
function bouts(dt) {
  if (!O.bouts || G.mode === 'home') return;
  for (const k in BT) {
    const e = BT[k], r = ROPES[k], m = tenue(r); if (r.side && r.side !== leeW()) { e.vit = 0; continue; } if (e.mou) mordre(k, e, r.load()); if (e.sp) { e.vit = 0; continue; }
    if (e.f || (m === 'bloqueur' && surWinch(k)) || (e.t -= dt) > 0) { e.vit = 0; continue; }      // tenu : mâchoires, tambour, ou main sur le bout
    const v = r.get(), veut = v > 0 ? file(r) : 0; e.vit += (veut - e.vit) * Math.min(1, dt * 5); if (v <= 0 || e.vit < .002) { e.vit = 0; continue; }
    if (e.vit > .05 && ST.rope?.k !== k && G.msgT <= 0) say(BD.on ? `${r.n} : le bout file tout seul.` : `${r.n} : plus rien ne retient ce bout, il file ! Reprends-le vite.`, '', 2.5);
    r.set(Math.max(0, v - e.vit * dt)); const w = K.deck.win?.[ST.rope?.k === k ? ST.w : r.w]; if (w) w.a += e.vit * dt * 14; if ((clT -= dt) < 0) { clT = .05; if (e.vit > .08) { bruit(90 + e.vit * 160, .05); if (ST.id) navigator.vibrate?.(4); } }
  }
  // dériveur et quillard : l'écoute est dans la main, ou coincée au taquet
  if (petit() && !G.demo) for (const s of S.sl) {
    if (!s.man || s.up < .5) continue; const ld = chargeEc(s), g = s.co ? 1600 : (s.k === 'gv' ? 1 : 1.5) * (B.dinghy ? 95 : 230); if (ld <= g) { s.gl = 0; continue; }
    s.sheet = Math.max(0, s.sheet - clamp((ld - g) / g, 0, 1) * 1.1 * dt); s.gl = 1; if (G.msgT <= 0 && !s.co) say(`${s.d.n} : l’écoute te glisse des mains, ${fr(ld / 10)} daN.`, '', 1.6);
  }
}
const chargeEc = s => s.k === 'gv' ? ROPES.gvs.load() : force(s) * .55 * (.35 + .65 * s.sheet);

// ----- tirer, tourner la manivelle, mollir -----
const HAND = 330, winK = () => (K.deck.win?.[ST.w]?.k || 1) * (B.race ? 2 : 1);   // bateau de course : la colonne de moulin, à deux mains, double la force
function haul(dt, how, turns = 0) {                                          // how : 'main', 'winch' (turns > 0 : 1re vitesse, < 0 : 2e), 'mollir'
  const r = ST.rope; if (!r) return; const w = K.deck.win?.[ST.w], v = r.get(), ld = r.load(), e = etat(r.k), m = tenue(r), vrai = O.bouts, pal = petit() && r.pal || 1; if (e.sp) { note(MORDU); return false; }
  if (how === 'mollir') {
    if (vrai && e.f && MOTS[m][4]) { note(MOTS[m][4]); return false; }
    const l = r.libre ? r.libre() : 9, n = Math.max(0, v - dt * Math.min(r.sp * 1.5, l)); if (v > 0 && l < .02 && r.coince) note(r.coince); r.set(n); if (w) w.a += dt * 3; e.t = .15; return true;
  }
  if (w) w.sens = how === 'main' ? 0 : turns < 0 ? -1 : 1;
  if (how === 'main') { if (ld > forceMain() * pal) { note(typeof r.why === 'function' ? r.why() : w && ld < 3200 * winK() ? 'Trop dur à la main : tourne la manivelle.' : r.why); return false; } e.t = .2; effort(dt * .11 * Math.min(1, ld / HAND / pal)); r.set(Math.min(1, v + dt * r.sp * (BD.on ? 1 - .45 * smooth(.5, 1, BD.cp.b) : 1))); if (w) w.a -= dt * 5; if (r.side && w && ld < 260) e.mou = Math.min(1, (e.mou || 0) + dt * r.sp); return true; }
  if (!w) return false; const lim = (turns > 0 ? 950 : 3200) * winK(); w.a -= Math.abs(turns) * 2 * Math.PI * (ld < lim ? 1 : .05);
  if (ld > lim) { note(ld > 1e5 || turns < 0 ? (typeof r.why === 'function' ? r.why() : r.why) : 'Trop de charge en 1re vitesse : tourne dans l’autre sens, c’est la 2e.'); return false; }
  if (vrai && m === 'bloqueur' && e.f && e.pr < 1) { e.pr = Math.min(1, e.pr + Math.abs(turns) * 3); if (e.pr === 1) note('Le winch a repris la charge. Tu peux ouvrir le bloqueur.'); return true; }   // les premiers degrés de manivelle ne font que tendre le bout
  e.t = .2; effort(Math.abs(turns) * .05 * Math.min(1, ld / lim)); r.set(Math.min(1, v + Math.abs(turns) * r.tr * (turns > 0 ? 1 : .38))); return true;
}
// Prise d'un autre bout : le winch lâche le premier.
function selRope(k) {
  const a = ST.rope?.k, e = a && etat(a); ST.rope = Object.assign(ROPES[k], { k }); ST.w = petit() && !K.deck.win?.gB ? null : ROPES[k].w || ST.post.w; if (a && a !== k) { if (e.pr) e.pr = 0; if (O.bouts && !e.f && tenue(ROPES[a]) === 'bloqueur') note(`${ROPES[a].n} : son bloqueur est resté ouvert, elle file !`); } posts();
}
// Une voix pour les démonstrations : ouvrir, régler, refermer, comme un équipier.
function op(dt, k, v) {
  if (!ST.rope || ST.rope.k !== k) { if (ST.rope && !etat(ST.rope.k).f) return void tenir(ST.rope.k, true); selRope(k); } const r = ST.rope, e = etat(k), c = r.get(), m = tenue(r), l = r.load(), tourne = () => haul(dt, 'winch', (l < 950 * winK() ? 1 : -1) * dt * 1.1);
  if (c > v + .012) { if (O.bouts && e.f && MOTS[m][4]) { if (m === 'bloqueur' && e.pr < 1) tourne(); else tenir(k, false); } else haul(dt, 'mollir'); }
  else if (c < v - .004) { if (l < forceMain() * (petit() && r.pal || 1)) haul(dt, 'main'); else tourne(); } else if (!e.f) tenir(k, true);
}

// ----- le bruit -----
const bruit = (f, v) => { if (typeof ac !== 'undefined' && ac && O.sound) clic(f, v); }, clac = f => { bruit(f ? 150 : 230, .22); navigator.vibrate?.(f ? 18 : 28); };

// ===== Écoutes et hale-bas vivants : tendus sous la charge, pendants quand ils sont mous =====
// Une seule géométrie pour tous. La flèche est celle d'un vrai bout : poids × longueur² / (8 × tension), un bout de 12 mm pèse 1 newton par mètre.
const VN = 24, VK = 6, _apV = [], _apM = [];
class Vifs {
  constructor(n) {
    this.n = n; this.P = new Float32Array(n * (VN + 1) * (VK + 1) * 3); this.N = new Float32Array(this.P.length); this.U = new Float32Array(n * (VN + 1) * (VK + 1) * 2); const c = this.C = new Float32Array(this.P.length).fill(1), I = [];
    for (let q = 0; q < n; q++) for (let i = 0; i < VN; i++) for (let j = 0; j < VK; j++) { const o = q * (VN + 1) * (VK + 1) + i * (VK + 1) + j; I.push(o, o + VK + 1, o + 1, o + VK + 1, o + VK + 2, o + 1); }
    const g = this.g = new THREE.BufferGeometry(); for (const [k, a, s] of [['position', this.P, 3], ['normal', this.N, 3], ['uv', this.U, 2], ['color', c, 3]]) g.setAttribute(k, new THREE.BufferAttribute(a, s)); g.setIndex(I); this.m = new THREE.Mesh(g, cordage('sommets')); this.m.frustumCulled = false; this.m.castShadow = this.m.receiveShadow = true;
  }
  teinte(q, c) { const k = new THREE.Color(c), o = q * (VN + 1) * (VK + 1) * 3, e = (VN + 1) * (VK + 1) * 3; for (let i = 0; i < e; i += 3) { this.C[o + i] = k.r; this.C[o + i + 1] = k.g; this.C[o + i + 2] = k.b; } }
  cache(q) { const o = q * (VN + 1) * (VK + 1) * 3; if (this.P[o] === 0 && this.P[o + 3] === 0) return; this.P.fill(0, o, o + (VN + 1) * (VK + 1) * 3); }
  suivre(q, pt, r) {                                                            // le long d'un tracé quelconque : pt(0) à pt(VN)
    let o = q * (VN + 1) * (VK + 1), l = 0, [px, py, pz] = pt(0);
    let A = pt(0); for (let i = 0; i <= VN; i++) {
      const Bp = i < VN ? pt(i + 1) : A, D = i ? [Bp[0] - px, Bp[1] - py, Bp[2] - pz] : [Bp[0] - A[0], Bp[1] - A[1], Bp[2] - A[2]], d = hyp(...D) || 1, tx_ = D[0] / d, ty = D[1] / d, tz = D[2] / d; let ux = -tz, uz = tx_; const ul = hyp(ux, uz) || 1; if (hyp(tx_, tz) < .05) { ux = 1; uz = 0; } else { ux /= ul; uz /= ul; } const vx = ty * uz, vy = tz * ux - tx_ * uz, vz = -ty * ux; if (i) l += hyp(A[0] - px, A[1] - py, A[2] - pz);
      for (let j = 0; j <= VK; j++, o++) { const w = j / VK * 2 * Math.PI, ca = Math.cos(w), sa = Math.sin(w), X = ux * ca + vx * sa, Y = vy * sa, Z = uz * ca + vz * sa; this.N[o * 3] = X; this.N[o * 3 + 1] = Y; this.N[o * 3 + 2] = Z; this.P[o * 3] = A[0] + X * r; this.P[o * 3 + 1] = A[1] + Y * r; this.P[o * 3 + 2] = A[2] + Z * r; this.U[o * 2] = l / (2 * Math.PI * r); this.U[o * 2 + 1] = j / VK; }
      [px, py, pz] = A; A = Bp;
    }
  }
  pose(q, a, c, r, T, t, bat = 0, sol = null, par = null) {                     // T : tension en newtons ; bat : ce que la voile qui claque lui donne de fouet ; par : ce qu'il contourne (le mât)
    const L1 = par ? hyp(par.x - a.x, par.z - a.z) : 0, L2 = par ? hyp(c.x - par.x, c.z - par.z) : 0, L = par ? hyp(L1 + L2, c.y - a.y) : a.distanceTo(c), n0 = par ? clamp(Math.round(VN * L1 / (L1 + L2 || 1)), 1, VN - 1) : 0, fl = Math.min(L * .28, L * L / (8 * Math.max(3, T))), dx = c.x - a.x, dy = c.y - a.y, dz = c.z - a.z, h = hyp(dx, dz) || 1, nx = dz / h, nz = -dx / h;
    const pt = i => {
      let u = i / VN, x = a.x + dx * u, z = a.z + dz * u, g = 1; if (par) { const w = i < n0 ? i / n0 : (i - n0) / (VN - n0), d = i < n0 ? a : par, e = i < n0 ? par : c; x = lerp(d.x, e.x, w); z = lerp(d.z, e.z, w); u = (i < n0 ? w * L1 : L1 + w * L2) / (L1 + L2 || 1); g = Math.min(1, Math.abs(i - n0) / 5); }
      const k = 4 * u * (1 - u), f = bat * g * k * (Math.sin(t * 13 - u * 8 + q) * .6 + Math.sin(t * 21 + u * 11 + q * 2) * .4); x += nx * f; z += nz * f; let y = a.y + dy * u - fl * k + f * .5; if (sol && i && i < VN) y = Math.max(y, sol(x, z) + r); return [x, y, z];
    };
    if (!sol) return this.suivre(q, pt, r);
    // Posé sur le pont, un bout ne peut pas creuser plus que sa tension ne le permet : entre deux appuis il pend, il ne suit pas la marche.
    const A = _apV, cr = (L / VN) ** 2 / (2 * Math.max(3, T)); for (let i = 0; i <= VN; i++) A[i] = pt(i); for (let i = 0; i < VN; i++) _apM[i] = sol((A[i][0] + A[i + 1][0]) / 2, (A[i][2] + A[i + 1][2]) / 2) + r;
    for (let k = 0; k < 14; k++) for (let i = 1; i < VN; i++) { const m = _apM[i] - (A[i][1] + A[i + 1][1]) / 2; if (m > 0) { A[i][1] += m; if (i + 1 < VN) A[i + 1][1] += m; } A[i][1] = Math.max(A[i][1], (A[i - 1][1] + A[i + 1][1]) / 2 - cr); } this.suivre(q, i => A[i], r);
  }
  fini() { for (const k of ['position', 'normal', 'uv']) this.g.attributes[k].needsUpdate = true; }
}
