// ===== Outils =====
const RAD = Math.PI / 180, KN = 1.94384;
const clamp = (x, a, b) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t;
const wrap = a => Math.atan2(Math.sin(a), Math.cos(a)), smooth = (a, b, x) => { x = clamp((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
const table = T => x => { if (x <= T[0][0]) return T[0][1]; for (let i = 1; i < T.length; i++) if (x <= T[i][0]) { const [a, b] = T[i - 1], [c, d] = T[i]; return b + (d - b) * (x - a) / (c - a); } return T[T.length - 1][1]; };
const hsh = (i, j) => { const s = Math.sin(i * 127.1 + j * 311.7) * 43758.5453; return s - Math.floor(s); };
const vnoise = (x, y) => { const i = Math.floor(x), j = Math.floor(y), s = t => t * t * (3 - 2 * t), u = s(x - i), v = s(y - j); return lerp(lerp(hsh(i, j), hsh(i + 1, j), u), lerp(hsh(i, j + 1), hsh(i + 1, j + 1), u), v); };
const fbm = (x, y) => vnoise(x, y) * .5 + vnoise(x * 2.1, y * 2.1) * .27 + vnoise(x * 4.3, y * 4.3) * .15 + vnoise(x * 9, y * 9) * .08;

// ===== Aérodynamique et carène =====
const CL = table([[0, 0], [4, .3], [8, .85], [14, 1.32], [20, 1.5], [27, 1.4], [35, 1.15], [50, .9], [70, .45], [90, 0], [120, -.4], [180, 0]]);
const CD = table([[0, .07], [8, .09], [14, .13], [20, .2], [27, .35], [35, .55], [50, .88], [70, 1.15], [90, 1.28], [120, 1.05], [180, .1]]);
const CLS = table([[0, 0], [8, .2], [14, .8], [22, 1.35], [32, 1.55], [45, 1.35], [60, 1.05], [80, .5], [95, 0], [180, 0]]);   // spi : profond, exige plus d'incidence
const CDS = table([[0, .12], [14, .18], [22, .3], [32, .5], [45, .85], [60, 1.15], [90, 1.4], [120, 1.1], [180, .2]]);
const RWp = table([[0, 0], [.2, .0015], [.28, .007], [.34, .02], [.4, .05], [.45, .083], [.5, .1], [.6, .128], [.8, .165], [1.2, .27]]);   // carène planante
const RWd = table([[0, 0], [.2, .0012], [.28, .005], [.33, .013], [.37, .026], [.41, .05], [.45, .09], [.5, .15], [.6, .25], [.8, .4]]);       // carène à déplacement

const RWc = table([[0, 0], [.2, .0015], [.3, .0047], [.35, .008], [.4, .0135], [.45, .023], [.5, .031], [.6, .039], [.8, .056], [1, .08], [1.4, .15]]);   // deux coques fines (longueur / racine cubique du volume = 7,4) : presque pas de mur de vitesse

// ===== Flotte ===== (mètres, kilos ; z positif vers l'arrière, y vers le haut)
const BOATS = {
  deriveur: { oh: [.03, 0], co: [.018, .6, .1, 0], cb: 0, c: { hull: '#f2b21d', line: '#ffffff', boot: '#ffffff', bot: '#ffffff', sail: '#f8f4e8', acc: '#1f6fb2' }, hz: 1.15, cz: [.25], sit: [.62, .2, .66, .16], n: 'Dériveur', t: '4,2 m', d: 'Vif et léger. Il chavire si tu ne choques pas à temps.', L: 4.2, W: 3.95, b: .78, tr: .22, draft: 1.05, m: 255, fb: [.4, .5], gm: .36, dinghy: 1, crewM: 1450, plan: 1, td: .16, keel: [.42, 3.6], rud: [.085, 1.95], dc: 1, wind: .5, motor: 0, wheel: 0,
    masts: [{ z: -.62, h: 6.35, y: .5, v: .062, vs: .032 }], stay: [[.55, -2.0], [4.75, -.68]],
    sails: [{ k: 'gv', s: 'GV', n: 'Grand-voile', t: 'boom', m: 0, E: 2.3, P: 5.05, yb: 1.12, yo: .08, ro: .32, reefs: 1 }, { k: 'foc', s: 'Foc', n: 'Foc', t: 'stay', foot: 1.45 }] },
  quillard: { oh: [.03, 0], co: [.035, .5, .13, .39], cb: 0, c: { hull: '#f4f1e8', line: '#e23c22', boot: '#e23c22', bot: '#10313d', sail: '#f8f4e8', acc: '#e23c22' }, hz: 1.55, cz: [.35], sit: [.8, .14, .84, .22], n: 'Quillard', t: '6,2 m', d: 'Stable et réactif, l’idéal pour apprendre les réglages.', L: 6.2, W: 5.6, b: 1.1, tr: .24, draft: 1.2, m: 750, fb: [.56, .82], gm: 1.1, crewM: 1500, plan: 1, td: .3, keel: [1.05, 3.4], rud: [.17, 2.7], dc: 1, wind: 1.1, motor: 480, wheel: 0,
    masts: [{ z: -.72, h: 8.75, y: .75, v: .090 }], stay: [[.9, -3.06], [7.5, -.78]],
    sails: [{ k: 'gv', s: 'GV', n: 'Grand-voile', t: 'boom', m: 0, E: 2.75, P: 7.05, yb: 1.6, yo: .085, ro: .4, reefs: 2 }, { k: 'foc', s: 'Foc', n: 'Foc', t: 'stay', foot: 2.3 }, { k: 'spi', s: 'Spi', n: 'Spi asymétrique', t: 'spi', A: 25, h: 7.9, foot: 4.1 }] },
  croiseur: { oh: [.14, 0], co: [.055, .3, .52, .93], cb: [.302, .74, .5, .34], c: { hull: '#f6f4ee', line: '#143d5c', boot: '#143d5c', bot: '#7c1f1a', sail: '#f7f4ea', acc: '#143d5c' }, hz: 4.05, wz: 3.5, cz: [2.35], sit: [1.12, .12, 1.36, .98], n: 'Croiseur', t: '10,4 m', d: 'Cabine, roue, moteur : le voilier de croisière classique.', L: 10.4, W: 9.3, b: 1.72, tr: .16, draft: 1.9, m: 5600, fb: [1.02, 1.32], gm: 1.3, crewM: 1700, plan: .12, td: .75, keel: [3.1, 3.3], rud: [.62, 4.3], dc: 2.4, wind: 3.6, motor: 3600, wheel: 1,
    masts: [{ z: -1.25, h: 16.3, y: 1.75, v: .145 }], stay: [[1.45, -5.1], [15.7, -1.35]],
    sails: [{ k: 'gv', s: 'GV', n: 'Grand-voile', t: 'boom', m: 0, E: 4.1, P: 12.7, yb: 3.15, yo: .13, ro: .5, reefs: 2 }, { k: 'foc', s: 'Génois', n: 'Génois', t: 'stay', foot: 4.7 }, { k: 'spi', s: 'Spi', n: 'Spi asymétrique', t: 'spi', A: 82, h: 15.6, foot: 7.4 }] },
  ketch: { oh: [.55, .3], co: [.2, .4, .9, 1.36], cb: [.402, .77, .55, .36], ab: [.02, .17, .3], c: { hull: '#1b3f58', line: '#e8d9a8', boot: '#f4f1e8', bot: '#7c1f1a', sail: '#f6f1e2', acc: '#c8472c' }, hz: 3.46, wz: 2.92, cz: [2.0], sit: [1.3, .12, 1.8, 1.42], n: 'Ketch', t: '14 m, deux mâts', d: 'Artimon à l’arrière : voilure divisée, équilibre facile.', L: 14.2, W: 12.2, b: 2.12, tr: .34, draft: 2.05, m: 15500, fb: [1.42, 1.95], gm: 1.12, crewM: 1700, plan: 0, td: 1.15, keel: [6.4, 2.7], rud: [1.15, 5.9], dc: 2.4, wind: 6.5, motor: 8200, wheel: 1,
    masts: [{ z: -2.35, h: 18.6, y: 2.3, v: .167 }, { z: 4.3, h: 12.7, y: 1.7, v: .125 }], stay: [[2.1, -6.95], [18, -2.45]],
    sails: [{ k: 'gv', s: 'GV', n: 'Grand-voile', t: 'boom', m: 0, E: 4.8, P: 14.4, yb: 3.8, yo: .135, ro: .45, reefs: 2 }, { k: 'foc', s: 'Génois', n: 'Génois', t: 'stay', foot: 5.7 }, { k: 'art', s: 'Artimon', n: 'Artimon', t: 'boom', m: 1, E: 2.95, P: 8.6, yb: 3.75, yo: .115, ro: .25, reefs: 1 }] },
  goelette: { oh: [.95, .95], co: [.08, .25, .95, 1.42], cb: [.29, .56, .42, .34], c: { hull: '#13262b', line: '#d9b25a', boot: '#efe6cf', bot: '#6d2a1e', sail: '#b9532f', acc: '#e9dcb8' }, hz: 6.80, wz: 6.22, cz: [5.1], sit: [1.45, .12, 1.86, 1.48], n: 'Goélette', t: '18 m, deux mâts', d: 'Grand mât à l’arrière, misaine devant. Lourde et majestueuse.', L: 18.4, W: 15.2, b: 2.42, tr: .42, draft: 2.5, m: 27000, fb: [1.5, 2.3], gm: 1.1, crewM: 1700, plan: 0, td: 1.5, keel: [10.5, 2.4], rud: [1.75, 7.6], dc: 2.3, wind: 9, motor: 13500, wheel: 1,
    masts: [{ z: -3.9, h: 17.2, y: 2.2, v: .175 }, { z: 1.35, h: 20.4, y: 2.0, v: .195 }], stay: [[2.5, -9.1], [15.2, -4.0]],
    sails: [{ k: 'gv', s: 'GV', n: 'Grand-voile', t: 'boom', m: 1, E: 6.9, P: 16.1, yb: 3.9, yo: .14, ro: .5, reefs: 2 }, { k: 'foc', s: 'Foc', n: 'Foc', t: 'stay', foot: 4.7 }, { k: 'mis', s: 'Misaine', n: 'Misaine', t: 'boom', m: 0, E: 4.55, P: 12.9, yb: 3.9, yo: .12, ro: .3, reefs: 1 }] },
  // multi : écart de l'axe de chaque coque, demi-largeur d'une coque, hauteur du centre de gravité. b reste la demi-largeur hors tout.
  catamaran: { multi: { x: 2.95, b: .98, g: 1.9 }, oh: [.10, 0], co: [.27, .47, 2.98, 3.46], cb: 0, c: { hull: '#f4f3ee', line: '#5b6b73', boot: '#5b6b73', bot: '#1d2c35', sail: '#f7f5ee', acc: '#3a6f8c' }, hz: 1.38, wz: .92, cz: [2.35], sit: [1.35, .12, 3.9, 3.46], n: 'Catamaran', t: '14 m, 2 coques', d: 'Il ne gîte presque pas : c’est le vent qui te dit quand réduire. Deux moteurs.', L: 14, W: 13.3, b: 3.93, tr: .12, draft: 1.3, m: 15500, fb: [1.78, 1.96], gm: 1, crewM: 0, plan: 0, td: .62, keel: [4.8, 2.0], kd: .3, rud: [1.0, 5.7], dc: 2.6, wind: 13, motor: 10400, twin: 1, wheel: 1,
    masts: [{ z: -1.15, h: 23.4, y: 3.3, v: .205 }], stay: [[2.32, -6.35], [20.6, -1.3]],
    sails: [{ k: 'gv', s: 'GV', n: 'Grand-voile', t: 'boom', m: 0, E: 6.3, P: 17.2, yb: 5.3, yo: .15, ro: 1.6, tete: .24, lim: 62, reefs: 2 }, { k: 'foc', s: 'Génois', n: 'Génois', t: 'stay', foot: 5.9 }] },
  // quille : angle maximal, moment du lest (N·m), durée d'un bord à l'autre ; bal : ballast plein (moment, masse, durée) ; foil : surface portante, écart du centre de poussée
  imoca: { race: 1, quille: { a: 38 * RAD, M: 128000, t: 18 }, bal: { M: 45000, m: 1900, t: 30 }, foil: { A: 1.55, x: 3.7, t: 8 }, fo: [.42, 2.4, .62], oh: [.12, .10], co: [.122, .2407, .92, 1.55], cb: 0, c: { hull: '#eef1f2', line: '#d8301c', boot: '#15191c', bot: '#15191c', sail: '#9da4a6', acc: '#d8301c' }, hz: 5.75, cz: [4.9], sit: [1.36, 0, 1.72, .92], n: 'IMOCA', t: '18 m, course', d: 'La course au large en solitaire : quille qui bascule, ballasts et foils. Il décolle à moitié.', L: 18.28, W: 17.9, b: 2.9, tr: .05, draft: 4.5, m: 8000, fb: [1.25, 1.75], gm: 3, crewM: 900, plan: 1, td: .42, keel: [2.7, 4.4], kd: .07, rud: [.75, 8.1], dc: .55, wind: 5, motor: 3600, wheel: 0,
    masts: [{ z: -.8, h: 28.2, y: 1.6, v: .325 }], stay: [[1.95, -7.4], [22.6, -1.05]],
    sails: [{ k: 'gv', s: 'GV', n: 'Grand-voile', t: 'boom', m: 0, E: 7.6, P: 24.4, yb: 3.05, yo: .165, ro: 1.5, tete: .34, lim: 74, reefs: 2 }, { k: 'foc', s: 'J2', n: 'J2', t: 'stay', foot: 6.3 }, { k: 'spi', s: 'Gennaker', n: 'Gennaker', t: 'spi', A: 215, h: 25.4, foot: 10.5, am: [2.05, -11.0], tete: [26.6, -.9] }] },
  // tri : trois coques. x : axe d'un flotteur, qui effleure l'eau bateau à plat. Tout le poids passe sur le flotteur sous le vent quand la coque centrale sort de l'eau, vers 9° de gîte.
  trimaran: { race: 1, multi: { tri: 1, x: 7.9, b: .42, g: 1.9, gm: 50, ok: .80 }, foil: { A: 1.05, x: 0, t: 5, max: .5 }, fo: [.42, 2.2, .72], oh: [.05, .08], co: [.105, .245, 1.45, 1.98], cb: 0, c: { hull: '#e9edee', line: '#f0b51c', boot: '#10283a', bot: '#10283a', sail: '#8f979b', acc: '#f0b51c' }, hz: 7.0, cz: [6.2], sit: [1.58, 0, 2.15, 1.45], n: 'Trimaran', t: '21 m, course', d: 'Trois coques, trois fois plus rapide qu’un croiseur. La coque centrale vole : trop de gîte, et il se retourne.', L: 21.2, W: 20.6, b: 8.32, tr: .10, draft: 4.5, m: 6300, fb: [1.45, 1.80], gm: 1, crewM: 0, plan: 1, td: .42, keel: [2.6, 4.4], kd: .06, rud: [1.5, 9.4], dc: 1.1, wind: 7, motor: 4200, wheel: 0,
    masts: [{ z: -1.0, h: 29.4, y: 1.9, v: .275 }], stay: [[1.95, -9.7], [24.2, -1.2]],
    sails: [{ k: 'gv', s: 'GV', n: 'Grand-voile', t: 'boom', m: 0, E: 9.5, P: 25.2, yb: 3.45, yo: .18, ro: 1.0, tete: .30, lim: 70, reefs: 2 }, { k: 'foc', s: 'J1', n: 'J1', t: 'stay', foot: 8.2 }, { k: 'spi', s: 'Gennaker', n: 'Gennaker', t: 'spi', A: 215, h: 25.4, foot: 10.8, am: [2.15, -12.6], tete: [27.2, -1.1] }] },
};
for (const [id, b] of Object.entries(BOATS)) {
  b.id = id; b.Tc = b.td * 1.2; b.zs = b.L * .484; b.zb = b.zs - b.L; b.zq = b.multi ? b.stay[0][1] : b.zb + .3; b.xq = b.multi ? b.multi.x + .8 : b.b * .5; const [T0, T1] = b.stay, luff = Math.hypot(T1[0] - T0[0], T1[1] - T0[1]);
  for (const s of b.sails) {
    if (s.t === 'boom') { s.A = .5 * s.P * s.E * (1.03 + (s.tete || .12) - .12) + s.ro * s.P * .55; s.ce = s.yb + .37 * s.P; s.cz = b.masts[s.m].z + .42 * s.E; }
    else if (s.t === 'stay') { s.luff = luff; s.A = .5 * luff * s.foot * .84; s.ce = T0[0] + .34 * (T1[0] - T0[0]); s.cz = T0[1] + .2 * (T1[1] - T0[1]) + .42 * s.foot; }
    else { s.ce = T0[0] + .42 * s.h; s.cz = T0[1] + .3 * s.foot; }
  }
  const w = b.sails.filter(s => s.t !== 'spi'); b.SA = w.reduce((a, s) => a + s.A, 0); b.lc = w.reduce((a, s) => a + s.A * s.cz, 0) / b.SA - .028 * b.L;       // centre de dérive placé pour une barre légèrement ardente
  b.arm = w.reduce((a, s) => a + s.A * s.ce, 0) / b.SA + .35 * b.draft; b.wh = Math.pow(b.arm / 4, .13);                              // le vent forcit avec la hauteur
  const mu = b.multi; const nc = mu ? mu.tri ? 1.2 : 2 : 1; b.S = 3.6 * Math.sqrt(b.m / 1025 * b.W * nc); b.Iz = b.m * ((.27 * b.L) ** 2 * (b.L > 8 ? 1.25 : .82) + (mu ? mu.x ** 2 : 0)); b.Ix = b.m * (mu ? mu.x ** 2 : b.L > 8 ? (.42 * b.b * 2) ** 2 * 1.3 : 1.25);
  if (mu || b.foil) b.fin = (7.4 * Math.cbrt(b.m / 1025 / nc) / b.W) ** 2.7;                                  // finesse d'une coque : plus elle est longue et légère, moins elle fait de vagues
  if (mu) { mu.gm ||= 1.5 * b.W * 1.5 * b.multi.b * mu.x ** 2 / (b.m / 1025); mu.rm = b.m * 9.81 * mu.x; }   // raideur au départ, couple maximal quand la coque au vent se déjauge
 
  b.Mr = b.m * 9.81 * b.gm; b.vh = 2.35 * Math.sqrt(b.W);                                                                                                                       // vitesse limite en nœuds
}

// ===== État =====
const E = { ws: 6.2, twd: 0, t: 0, gx: 0, gust: .26, cs: 0, cd: 90 * RAD, mar: 0, flux: null };                                                                        // vent, courant (vitesse, direction vers laquelle il porte)
const S = { x: 0, z: 0, psi: 0, u: 0, v: 0, r: 0, phi: 0, p: 0, helm: 0, cmd: 0, side: 1, crew: 0, awa: 0, aws: 0, twa: 0, tws: 0, g: 0, slam: 0, hit: 0, gas: 0, gasT: 0, gd: 0, gdT: 0, on: false, cap: 0, aground: 0, lines: [], sl: [], sog: 0, cog: 0, depth: 30, auto: null, lock: false,
  q: 0, qT: 0, bl: 0, blT: 0, fo: 0, foT: 0, vole: 0, rm: 0, mh: 0, qB: 0, blB: 0, foB: 0 };                                                                                       // quille (−1 bâbord, 1 tribord), ballasts (idem), foil sorti, part du poids portée par le foil, couple de redressement ajouté
let B = BOATS.quillard;
function setBoat(id) { B = BOATS[id]; S.sl = B.sails.map(d => ({ d, k: d.k, sheet: .5, ang: 0, av: 0, up: d.t === 'spi' ? 0 : 1, upT: d.t === 'spi' ? 0 : 1, reef: 0, reefT: 0, furl: 1, furlT: 1, back: false, best: .5, lo: .4, hi: .6, alpha: 0, fx: 0, fs: 0, man: false })); Object.assign(S, { gas: 0, gasT: 0, gd: 0, gdT: 0, on: false, cap: 0, lines: [], phi: 0, p: 0, auto: null, lock: false, q: 0, qT: 0, bl: 0, blT: 0, fo: 0, foT: 0, vole: 0, rm: 0, mh: 0, qB: 0, blB: 0, foB: 0, qM: false, blM: false, foM: false }); }
const sail = k => S.sl.find(s => s.k === k);
const limit = (d, s) => (d.t === 'boom' ? 4 + (d.lim || 82) * Math.pow(1 - s, 1.25) : d.t === 'stay' ? 9 + 60 * Math.pow(1 - s, 1.2) : 18 + 62 * Math.pow(1 - s, 1.1)) * RAD;
const areaOf = s => s.d.A * s.up * (s.de && !s.rep ? 1 - .55 * s.de : 1) * (s.d.t === 'boom' ? 1 - .27 * s.reef : s.d.t === 'stay' ? Math.pow(s.furl, 1.25) : 1), ceOf = s => lerp(1.2, s.d.ce, s.up) - (s.d.t === 'boom' ? .085 * s.d.P * s.reef : s.d.t === 'stay' ? .16 * s.d.luff * (1 - s.furl) : 0);

// ===== Plan d'eau : relief et fonds (H > 0 terre, H < 0 profondeur) =====
const PORT = { x: 640, z: 0, x0: 575, x1: 712, hz: 58 };
const coastX = z => lerp(PORT.x1, 775 + 60 * Math.sin(z * .006) + 38 * Math.sin(z * .013 + 1), smooth(85, 190, Math.abs(z)));
const ISL = { x: -480, z: -400, r: 105 }, SHO = { x: 330, z: 245 };
function H0(x, z) {                                                          // le plan d'eau des leçons, inchangé
  const d = x - coastX(z); let h;
  if (d > 0) h = 2.4 + smooth(38, 330, d) * (18 + 95 * fbm(x * .0042 + 5, z * .0042)) + smooth(6, 40, d) * smooth(80, 200, Math.abs(z)) * 9 * fbm(x * .02, z * .02); else h = -Math.min(32, .4 - d * (d > -14 ? .16 : .034) + (d > -14 ? 0 : 1.76));
  const bas = smooth(PORT.hz + 14, PORT.hz - 6, Math.abs(z)) * smooth(PORT.x0 - 40, PORT.x0, x), ch = smooth(40, 26, Math.abs(z)) * smooth(380, 430, x) * smooth(PORT.x0 + 40, PORT.x0, x); if (d < -1) h = lerp(h, -5.6, Math.max(bas, ch * .9));
  const a = Math.atan2(z - ISL.z, x - ISL.x), ri = Math.hypot(x - ISL.x, z - ISL.z) - ISL.r * (.78 + .5 * vnoise(Math.cos(a) * 1.7 + 9, Math.sin(a) * 1.7 + 9)); if (ri < 330) h = Math.max(h, ri > 0 ? -.3 - ri * .1 : Math.min(-ri * .55, 7 + 20 * smooth(0, 60, -ri)) * (.6 + .8 * fbm(x * .03, z * .03)));
  const rs = Math.hypot((x - SHO.x) / 1.35, z - SHO.z); if (rs < 130) h = Math.max(h, lerp(-.9, -24, smooth(12, 130, rs)));
  return h;
}
// ----- le monde : 20 km sur 24 autour du port de départ. Au-delà de 1,3 km, la côte, les îles, les dangers et les ports viennent d'ici -----
const MONDE = { x0: -15000, z0: -12000, x1: 5000, z1: 12000 }, PRES = 1300;
const TRAIT = [[-16000, 900], [-12600, -300], [-11400, -2300], [-10500, -2500], [-9300, -900], [-7900, 1700], [-6300, 2600], [-4700, 2000], [-3300, 650], [-2300, 120], [-PRES, 0], [PRES, 0], [2300, 260], [3500, 820], [4500, 950], [5600, 250], [6900, -1500], [8100, -3000], [8900, -3100], [9900, -2100], [11200, -300], [13000, 900], [16000, 1400]];   // écart de la côte vers l'est, selon z
const COTE = (() => {                                                          // place de la côte et allongement (une côte en biais est plus proche qu'elle n'en a l'air), tous les 20 m
  const n = 1601, X = new Float32Array(n), K = new Float32Array(n), f = z => { let i = 1; while (i < TRAIT.length - 1 && TRAIT[i][0] < z) i++; const [a, b] = TRAIT[i - 1], [c, d] = TRAIT[i], u = clamp((z - a) / (c - a), 0, 1), w = smooth(PRES, 2600, Math.abs(z)); return coastX(z) + b + (d - b) * u * u * (3 - 2 * u) + w * ((fbm(z * .0013 + 3, 7.3) - .5) * 900 + (vnoise(z * .0052, 5.1) - .5) * 240); };
  for (let i = 0; i < n; i++) X[i] = f(i * 20 - 16000); const L = new Float32Array(n), moy = (A, i, r) => { let t = 0, m = 0; for (let j = i - r; j <= i + r; j += 4) { t += A[clamp(j, 0, n - 1)]; m++; } return t / m; }; for (let i = 0; i < n; i++) L[i] = moy(X, i, 32); for (let i = 0; i < n; i++) K[i] = 1 / Math.hypot(1, (L[Math.min(n - 1, i + 20)] - L[Math.max(0, i - 20)]) / 800); return { X, K, en: z => { const u = clamp((z + 16000) / 20, 0, n - 1.001), i = u | 0, k = u - i; return [X[i] + (X[i + 1] - X[i]) * k, K[i] + (K[i + 1] - K[i]) * k]; } };
})();
// Îles : centre, demi-axes, angle, hauteur, graine. Roches : centre, rayon, sommet (négatif : couverte d'autant d'eau).
const ILES = [{ n: 'Grande Île', x: -4500, z: -2700, rx: 1350, rz: 640, a: .5, h: 150, s: 3 }, { n: 'Île aux Genêts', x: -5400, z: 4300, rx: 820, rz: 520, a: -.55, h: 72, s: 17 }, { n: 'Île Plate', x: -2500, z: 6000, rx: 340, rz: 210, a: .3, h: 13, s: 29 }, { n: 'Île du Corbeau', x: -4700, z: -9500, rx: 430, rz: 270, a: 1.1, h: 46, s: 41 }, { n: 'Grande Veuve', x: -11200, z: -1500, rx: 310, rz: 170, a: .2, h: 24, s: 53 }, { n: 'Petite Veuve', x: -11750, z: -1000, rx: 180, rz: 110, a: -.5, h: 14, s: 61 }, { n: 'La Sœur', x: -10800, z: -850, rx: 130, rz: 90, a: .9, h: 9, s: 71 }, { n: 'Île du Sud', x: -9700, z: 8200, rx: 540, rz: 320, a: -.2, h: 44, s: 83 }];
const ROCHES = [{ n: 'Les Chiens', x: -2500, z: -1050, r: 150, t: 1.6 }, { n: 'Basse du Milieu', x: -1750, z: 2900, r: 170, t: -1.4 }, { n: 'Plateau des Veuves', x: -10350, z: -250, r: 460, t: -1.9 }, { n: 'Roche Torte', x: -250, z: -4600, r: 130, t: .9 }, { n: 'Basse des Genêts', x: -4300, z: 5250, r: 190, t: -1.6 }, { n: 'La Truie', x: -3300, z: -7300, r: 150, t: 1.3 }, { n: 'Haut-fond de l’Ancre', x: -7600, z: 900, r: 620, t: -7 }, { n: 'Les Moutons', x: -3450, z: 7050, r: 170, t: 1.1 }];
const RIA = [[900, 4300, 230, 8], [1700, 4300, 170, 7], [2250, 4420, 130, 6.5], [2700, 4180, 110, 6], [3250, 4260, 90, 5], [3800, 3900, 70, 4], [4500, 3950, 40, 2.5]];   // la rivière : x, z, demi-largeur, profondeur
function ile(o, x, z) {
  const dx = x - o.x, dz = z - o.z; if (Math.abs(dx) > o.rx + 1500 || Math.abs(dz) > o.rx + 1500) return -99; o.c ??= Math.cos(o.a); o.sn ??= Math.sin(o.a); const r = o.rz, u = (dx * o.c + dz * o.sn) / o.rx, v = (-dx * o.sn + dz * o.c) / r, q = Math.sqrt(u * u + v * v); let d = q > .02 ? (q - 1) * Math.hypot(dx, dz) / q : -r; d += (vnoise(x * .9 / r + o.s, z * .9 / r + o.s) - .5) * r * 1.1 + (fbm(x * 2.3 / r + o.s, z * 2.3 / r) - .5) * r * .85 + (vnoise(x * .011 + o.s, z * .011) - .5) * 44;
  if (d > 0) return -.4 - d * (d < 14 ? .16 : .042) - (d < 14 ? 0 : 1.65); return 1.6 + smooth(4, 46, -d) * (3 + o.h * .09) * (.5 + fbm(x * .02, z * .02)) + smooth(20, r * .8, -d) * o.h * (.28 + .95 * fbm(x * .0035 + o.s, z * .0035));
}
let MR = null;                                                                 // le monde réel (globe.js), quand il est ouvert : il remplace le terrain inventé
function terre(x, z) {                                                         // le terrain sans les ports
  if (MR) return MR.h(x, z);
  if (Math.abs(z) < PRES && x > -PRES) return H0(x, z); const w = smooth(PRES, 2700, Math.max(Math.abs(z), -x)), [cx, k] = COTE.en(z), fd = lerp(32, 24 + 44 * fbm(x * .00045 + 11, z * .00045), w); let d = (x - cx) * lerp(1, k, w), h; if (d > -900) d += w * ((fbm(x * .0021 + 31, z * .0021) - .5) * 330 * smooth(-900, -200, d) + (vnoise(x * .014, z * .014) - .5) * 26);
  if (d > 0) h = 2.4 + smooth(38, 330, d) * (18 + 95 * fbm(x * .0042 + 5, z * .0042)) + smooth(6, 40, d) * 9 * fbm(x * .02, z * .02) + smooth(400, 3200, d) * 170 * fbm(x * .0008 + 3, z * .0008) * w; else h = -Math.min(fd, .4 - d * (d > -14 ? .16 : .034) + (d > -14 ? 0 : 1.76));
  for (const o of ILES) h = Math.max(h, ile(o, x, z)); for (const o of ROCHES) { const r = Math.hypot(x - o.x, z - o.z); if (r < o.r) { const c = r + (vnoise(x * .05, z * .05) - .5) * 22 * (o.t > 0 ? 1 : .4); h = Math.max(h, lerp(o.t, -30, smooth(o.r * .06, o.r, c))); } }
  if (x > 800 && z > 3300 && z < 5200) { let m = 9, W = 1, D = 1; for (let i = 1; i < RIA.length; i++) { const [ax, az, aw, ad] = RIA[i - 1], [bx, bz, bw, bd] = RIA[i], ux = bx - ax, uz = bz - az, t = clamp(((x - ax) * ux + (z - az) * uz) / (ux * ux + uz * uz), 0, 1), l = lerp(aw, bw, t), q = Math.hypot(x - ax - ux * t, z - az - uz * t) / l; if (q < m) { m = q; W = l; D = lerp(ad, bd, t); } } m += (vnoise(x * .012, z * .012) - .5) * .35; if (m < 2.4) h = Math.min(h, lerp(-D, lerp(2.2, 90, smooth(1.1, 2.4, m)), smooth(.35, 1.1, m))); }
  return h;
}
// Ports : (x, z) centre du bassin, a : direction de la terre. hx, hz : demi-tailles du bassin ; ent : demi-ouverture de la passe. Le premier est celui des leçons, dessiné à part.
const HAVRES = [{ n: 'Port-Émeraude', x: 641.5, z: 0, a: 0, hx: 70, hz: PORT.hz, ent: 16 }];
const local = (o, x, z) => { const dx = x - o.x, dz = z - o.z; return [dx * o.c + dz * o.sn, -dx * o.sn + dz * o.c]; }, monde = (o, u, v) => [o.x + u * o.c - v * o.sn, o.z + u * o.sn + v * o.c];
function H(x, z) {
  if (MR) return MR.h(x, z);
  let h = terre(x, z); for (let i = 1; i < HAVRES.length; i++) { const o = HAVRES[i], dx = x - o.x, dz = z - o.z; if (dx * dx + dz * dz > 490000) continue; const [u, v] = local(o, x, z), av = Math.abs(v);
    const pl = smooth(o.hx - 2, o.hx + 3, u) * smooth(o.hx + 190, o.hx + 90, u) * smooth(o.hz + 100, o.hz + 34, av); if (pl > 0) h = lerp(h, 2.4 + smooth(o.hx + 30, o.hx + 190, u) * 9, pl); const ba = smooth(o.hz + 14, o.hz - 6, av) * smooth(-o.hx - 40, -o.hx, u) * smooth(o.hx + 3, o.hx - 1, u), ch = smooth(44, 28, av) * smooth(-o.hx - 520, -o.hx - 470, u) * smooth(-o.hx + 40, -o.hx, u), k = Math.max(ba, ch); if (k > 0) h = Math.min(h, lerp(h, -o.p, k)); else if (u < o.hx + 2 && u > -o.hx - 30 && h > -1) h = lerp(h, -1, smooth(-.5, .5, 1) * smooth(o.hz + 40, o.hz + 16, av)); }
  return h;
}
{ // chaque port se pose là où la côte passe : on avance depuis le large jusqu'à la terre
  const poser = (n, x, z, a, o) => { const c = Math.cos(a), sn = Math.sin(a); let t = 0; while (t < 6000 && terre(x + c * t, z + sn * t) < .5) t += 4; t -= o.hx - 6; HAVRES.push({ n, x: x + c * t, z: z + sn * t, a, c, sn, p: 4.6, ent: 15, ...o }); };
  Object.assign(HAVRES[0], { c: 1, sn: 0, p: 5.6 }); const g = ILES[0], j = ILES[1];
  poser('Port-Argent', g.x + 2300, g.z + 900, Math.PI + .38, { hx: 58, hz: 50, gaz: 1 }); poser('Les Genêts', j.x + 500, j.z - 1700, Math.PI / 2 + .12, { hx: 46, hz: 40, p: 3.8, ent: 13 }); poser('Le Corbeau', -900, -6500, .08, { hx: 64, hz: 54, p: 5, gaz: 1 }); poser('Port-Blanc', -5200, 7500, .35, { hx: 60, hz: 52, p: 5 });
}
const inPort = (x, z) => { if (MR) return MR.port(x, z); const k = smooth(PORT.x0 - 12, PORT.x0 + 14, x) * smooth(PORT.hz + 12, PORT.hz - 4, Math.abs(z)); if (k > 0) return k; for (let i = 1; i < HAVRES.length; i++) { const o = HAVRES[i]; if (Math.abs(x - o.x) > 130 || Math.abs(z - o.z) > 130) continue; const [u, v] = local(o, x, z); if (u < o.hx + 8) return smooth(-o.hx - 12, -o.hx + 14, u) * smooth(o.hz + 12, o.hz - 4, Math.abs(v)); } return 0; };
let shT = 0, shV = 1, shR = 0, shA = 0;                                             // part du vent qui reste, déviation, agitation sous le relief
function shelterWind(x, z) {                                                 // dévent sous une côte haute, air tassé devant une paroi ; dans le monde réel, le champ de souffle.js, et ce calcul-ci pour ce qui est tout près
  const f = MR?.vent?.(x, z); shR = f ? f[1] : 0; shA = f ? f[2] : 0;
  const ux = Math.sin(E.twd), uz = -Math.cos(E.twd); let m = 0; for (const d of [30, 70, 120, 190]) { const h = H(x + ux * d, z + uz * d); if (h > 3) m = Math.max(m, h / d); } let c = 0; if (f) for (const d of [20, 45, 90, 150]) { const h = H(x - ux * d, z - uz * d); if (h > 8) c = Math.max(c, h / d); } const k = (1 - .6 * clamp(m * 1.7, 0, 1)) * (1 - .4 * smooth(.3, 1.1, c)); return (f ? f[0] < .9 ? Math.min(k, f[0]) : k * f[0] : k) * (1 - .22 * inPort(x, z));
}
// Sous une paroi, le vent tombe par paquets : de longs creux, puis une rafale qui arrive en deux secondes et tourne
const tourbillon = t => { const n = Math.sin(t * .39) * .5 + Math.sin(t * .23 + 1.3) * .6 + Math.sin(t * .71 + 2.6 * Math.sin(t * .11)) * .35; return n > .25 ? Math.min(1.6, (n - .25) * 2.1) : -.35 * Math.min(1, .25 - n); };
const girouette = t => Math.sin(t * .31 + 1.7 * Math.sin(t * .083)) * .6 + Math.sin(t * .57 + .9) * .4;
function gustAt(x, z) {                                                      // même champ que dans le shader de l'eau
  const wx = -Math.sin(E.twd), wz = Math.cos(E.twd), a = x * wx + z * wz - E.gx, b = -x * wz + z * wx;
  const n = Math.sin(a * .031 + 1.9 * Math.sin(b * .023 + .7)) * Math.sin(b * .037 + 1.4 * Math.sin(a * .019 + 2.1)), m = Math.sin(a * .083 + 2.3 * Math.sin(b * .061)) * Math.sin(b * .097 + 1.7 * Math.sin(a * .047 + 1));
  return clamp(n * .8 + m * .35, -1, 1);
}

// ===== Obstacles : rectangles orientés [x, z, demi-largeur, demi-longueur, angle] =====
const OB = [];
const hullPts = () => { const P = [], mu = B.multi; if (mu) { for (const [t, w] of [[0, .9], [.12, 1], [.3, 1], [.5, 1], [.68, .92], [.82, .7], [.93, .4], [1, 0]]) for (const s of [-1, 1]) for (const e of w ? [-1, 1] : [0]) P.push([s * (mu.x + e * w * mu.b), B.zs - B.L * t]); for (const x of [-1.4, 0, 1.4]) P.push([x, B.zq]); return P; } for (const [t, w] of [[0, 1], [.12, 1], [.3, 1], [.5, 1], [.68, .92], [.82, .7], [.93, .4], [1, 0]]) for (const s of w ? [-1, 1] : [0]) P.push([s * w * B.b * (t < .1 ? 1 - B.tr : 1), B.zs - B.L * t]); return P; };
function collide(cx, cz) {
  const sn = Math.sin(S.psi), cs = Math.cos(S.psi), R = B.L * .6;
  for (const o of OB) {
    if (Math.abs(o.x - S.x) > R + o.r || Math.abs(o.z - S.z) > R + o.r) continue;
    for (const [px, pz] of B.pts ??= hullPts()) {
      const rx = px * cs - pz * sn, rz = px * sn + pz * cs, dx = S.x + rx - o.x, dz = S.z + rz - o.z, lx = dx * o.c + dz * o.s, lz = -dx * o.s + dz * o.c, ex = o.hx - Math.abs(lx), ez = o.hz - Math.abs(lz);
      if (ex <= 0 || ez <= 0) continue; let nx, nz, d; if (ex < ez) { d = ex; const g = Math.sign(lx) || 1; nx = o.c * g; nz = o.s * g; } else { d = ez; const g = Math.sign(lz) || 1; nx = -o.s * g; nz = o.c * g; }
      S.x += nx * Math.min(d, .25); S.z += nz * Math.min(d, .25); S.tc = { x: px, z: pz, k: o.k, t: E.t };                 // où ça touche, pour qui se demande ce qui retient le bateau
      const vx = S.u * sn + S.v * cs + cx - S.r * rz, vz = -S.u * cs + S.v * sn + cz + S.r * rx, vn = vx * nx + vz * nz; if (vn >= 0) continue; const rn = rx * nz - rz * nx, j = -1.1 * vn / (1 / B.m + rn * rn / B.Iz);
      const ix = nx * j / B.m, iz = nz * j / B.m; S.u += ix * sn - iz * cs; S.v += ix * cs + iz * sn; S.r += rn * j / B.Iz; if (-vn > S.hit) { S.hit = -vn; S.hitK = o.k; }
    }
  }
}
const addOb = (x, z, hx, hz, a = 0, k = 'quai') => { const o = { x, z, hx, hz, c: Math.cos(a), s: Math.sin(a), r: Math.hypot(hx, hz), k }; OB.push(o); return o; };

// ===== Dynamique =====
const flowAt = (x, z) => { if (E.flux) return E.flux(x, z); const k = E.cs * (1 - .92 * inPort(x, z)); return [Math.sin(E.cd) * k, -Math.cos(E.cd) * k]; };
// Bordure : plus ou moins de creux. Hale-bas : il tient la bôme en bas quand l'écoute choquée ne le fait plus ; sinon le haut de la voile s'ouvre (vrille).
const boIdeal = () => lerp(.3, .95, smooth(4, 12, S.awm ?? S.aws)), hbIdeal = () => lerp(.35, .75, smooth(3, 11, S.awm ?? S.aws));   // awm : vent apparent moyen, on ne règle pas à chaque rafale
const vrille = s => { if (s.hb == null) return 0; const d = hbIdeal() - s.hb; return d > 0 ? d * 34 * (1 - smooth(.5, .85, s.sheet)) : d * 14; };                 // degrés d'ouverture en trop (ou en moins) dans le haut
function sailF(s, awa, aws, ang, c) {                                       // force d'une voile dans le repère du bateau
  const q = .5 * 1.225 * aws * aws * c * c, ef = -Math.cos(awa), es = -Math.sin(awa), al = wrap(awa - ang), g = Math.sign(al) || 1, d = Math.abs(al) / RAD, spi = s.d.t === 'spi', l = (spi ? CLS : CL)(d) * g, k = (spi ? CDS : CD)(d); let A = areaOf(s); const aw = Math.abs(awa) / RAD, cr = s.cr || 0, kl = 1 + .22 * cr, kd = 1 + (cr < 0 ? .3 : 1) * cr;   // cr : creux en trop (> 0) ou voile trop plate (< 0)
 
  if (s.d.t === 'stay') A *= lerp(1, .3, smooth(130, 165, aw)) * lerp(1, .35, sail('spi')?.up || 0); else if (spi) A *= lerp(1, .7, smooth(150, 178, aw)); else if (s.k === 'art') A *= lerp(.84, 1, smooth(30, 60, aw)); else if (B.id === 'goelette' && s.k === 'mis') A *= lerp(1, .45, smooth(135, 165, aw)); else if (B.id === 'ketch') A *= lerp(1, .75, smooth(140, 170, aw));
  return [q * A * (l * kl * -es + k * kd * ef), q * A * (l * kl * ef + k * kd * es)];
}
// Couple de redressement en plus de la coque : quille basculée, ballast rempli, foil sous le vent. Même signe que GZ : positif s'il s'oppose à une gîte positive.
function appoint(phi) {
  let m = 0; if (B.quille) m += B.quille.M * (Math.sin(phi - S.q * B.quille.a) - Math.sin(phi)); if (B.bal) m -= S.bl * B.bal.M * Math.cos(phi); if (B.foil) m += (Math.sign(phi) || -S.side) * S.vole * B.m * 9.81 * B.foil.x * Math.cos(phi); return m;
}
function trims() {                                                           // réglage conseillé, voile par voile ; la grand-voile soulage en premier
  const a = Math.abs(S.awa), Mok = B.multi ? B.multi.rm * (B.multi.ok || .42) : B.Mr * (B.dinghy ? .8 : Math.sin(21 * RAD)) + B.crewM * .9 + (B.quille ? Math.max(-.6 * B.Mr * Math.sin(21 * RAD), -S.side * appoint(-S.side * 18 * RAD)) : 0); let used = 0; const order = [...S.sl].sort((p, q) => (p.k === 'gv') - (q.k === 'gv'));
  for (const s of order) {
    if (areaOf(s) < .3) { s.best = .5; s.lo = 0; s.hi = 1; continue; } if (B.race && s.k === 'gv' && S.u < 2.6 && a < (s.dep ? 38 : 32) * RAD) { s.dep = 1; s.best = .12; s.lo = 0; s.hi = .3; continue; } s.dep = 0;   // planté trop près du vent : grand-voile choquée en grand, le foc fait abattre
    if (a < 23 * RAD && s.d.t !== 'spi') { s.best = .56; s.lo = .44; s.hi = .68; continue; }
    const arm = ceOf(s) + .35 * B.draft, room = s.k === 'gv' ? Math.max((B.multi?.tri ? .06 : .12) * Mok, Mok - used) / arm : B.multi?.tri ? .6 * Mok / arm : 1e9; let mx = -1e9, bi = 0, bf = 0; const out = [];
    for (let i = 0; i <= 40; i++) { const f = sailF(s, a, S.aws, Math.min(limit(s.d, i / 40), a), 1), v = f[0] - (B.multi?.tri ? 3 : .55) * Math.max(0, Math.abs(f[1]) - room); out.push(v); if (v > mx) { mx = v; bi = i; bf = f[1]; } }
    const tol = Math.max(B.SA, Math.abs(mx) * .06); let lo = bi, hi = bi; while (lo > 0 && out[lo - 1] > mx - tol) lo--; while (hi < 40 && out[hi + 1] > mx - tol) hi++; used += Math.abs(bf) * arm; s.best = bi / 40; s.lo = lo / 40; s.hi = hi / 40;
  }
  conseilCourse();
}
const GZ = p => { const a = Math.abs(p), g = Math.sign(p); if (B.multi) { const { gm, x, g: h } = B.multi; if (a > 2.2) return g * (a - Math.PI) * 3.5; const r = gm * Math.sin(a), m = x * Math.cos(a) - h * Math.sin(a); return g * (m <= 0 ? m : r * m / Math.pow(r ** 3 + m ** 3, 1 / 3)); } if (!B.dinghy) return g * Math.sin(a) * (1 - Math.pow(a / 2.25, 2.6)); return g * (a < 1.28 ? Math.sin(Math.PI * a / 1.28) : a < 1.6 ? -.35 * Math.sin((a - 1.28) / .32 * Math.PI) : (a - 1.6) * 5); };
function step(dt) {
  E.t += dt; E.gx += E.ws * .85 * dt; if ((shT -= dt) < 0) { shT = .25; shV = shelterWind(S.x, S.z); S.depth = E.mar - H(S.x, S.z); }
  S.g = gustAt(S.x, S.z); const tb = shA > .01 ? tourbillon(E.t) : 0; S.tws += (E.ws * Math.max(.03, (1 + E.gust * S.g) * shV + shA * tb * .55 * Math.max(.25, 1 - shV * .5)) - S.tws) * Math.min(1, dt * 3);
  const d = E.twd + .06 * Math.sin(E.t * .1) + .05 * S.g + shR + shA * (1.15 - .9 * Math.min(1, shV)) * girouette(E.t), sn = Math.sin(S.psi), cs = Math.cos(S.psi), pose = S.aground ? Math.max(0, 1 - (B.draft * (B.keelUp ? .3 : 1) - S.depth) / .3) : 1, [cx, cz] = flowAt(S.x, S.z).map(c => c * Math.min(1, pose)), gx = S.u * sn + S.v * cs + cx, gz = -S.u * cs + S.v * sn + cz;
  S.twdNow = d; S.twa = wrap(d - S.psi); S.sog = Math.hypot(gx, gz); if (S.sog > .15) S.cog = Math.atan2(gx, -gz);
  const Wt = S.tws * B.wh, wx = -Wt * Math.sin(d) - gx, wz = Wt * Math.cos(d) - gz, af = wx * sn - wz * cs, as = wx * cs + wz * sn, ch = Math.cos(S.phi); S.aws = Math.hypot(af, as); S.awm = S.awm == null ? S.aws : S.awm + (S.aws - S.awm) * Math.min(1, dt / 12); S.awa = Math.atan2(-as * (S.cap ? 1 : ch), -af);
  const aw = Math.abs(S.awa), sd = Math.sign(S.awa) || 1; if (sd !== S.side && (aw < 90 * RAD || aw < 163 * RAD)) { S.side = sd; S.crossing = 1; S.peak = 0; }
  let Fx = 0, Fs = 0, Mh = 0, N = 0; const kap = S.cap ? .04 : 1;
  for (const s of S.sl) {
    s.up += clamp(s.upT - s.up, -dt * .22, dt * .16); s.reef += clamp(s.reefT - s.reef, -dt * .2, dt * .2); s.furl += clamp(s.furlT - s.furl, -dt * .22, dt * .22);
    const lim = limit(s.d, s.sheet), stiff = 2 + S.aws * S.aws * .35 * (B.L > 8 ? .55 : 1);
    if (s.d.t === 'boom') {
      const tgt = S.side * (sd === S.side ? Math.min(lim, aw) : lim); s.av += ((tgt - s.ang) * stiff - s.av * (1.3 + Math.sqrt(stiff))) * dt; s.ang += s.av * dt; if (s.k === 'gv' && S.crossing) S.peak = Math.max(S.peak, Math.abs(s.av) * lim * s.up);
      if (Math.abs(s.ang) > lim) { s.ang = clamp(s.ang, -lim, lim); s.av *= -.1; } if (s.k === 'gv' && S.crossing && Math.abs(tgt - s.ang) < .08) { S.crossing = 0; S.slam = S.peak; }
    } else { const g = s.back && s.d.t === 'stay' ? -S.side * 28 * RAD : S.side * (sd === S.side ? Math.min(lim, aw) : lim) * (s.d.t === 'stay' && aw > 150 * RAD ? .8 : 1); s.ang += (g - s.ang) * Math.min(1, dt * 4); }
    s.alpha = wrap(S.awa - s.ang) * S.side / RAD; const arm = ceOf(s) + .35 * B.draft; let f = sailF(s, S.awa, S.aws, s.ang, ch);
    if (s.k === 'gv') { s.cr = s.bo == null ? 0 : boIdeal() - s.bo; const vr = s.vr = vrille(s); if (Math.abs(vr) > .5) { const h = sailF(s, S.awa, S.aws, s.ang + vr * RAD * S.side, ch), P = s.d.P; Mh += (h[1] - f[1]) * .45 * .55 * .36 * P * kap; f = [.55 * f[0] + .45 * h[0], .55 * f[1] + .45 * h[1]]; } }   // deux tranches : le haut travaille à un autre angle, avec un plus grand bras de levier
    s.fx = f[0]; s.fs = f[1]; Fx += f[0] * kap; Fs += f[1] * kap; Mh += f[1] * arm * kap; N -= f[1] * kap * (s.d.cz - B.lc) * .62;
  }
  const qa = .5 * 1.225 * S.aws * S.aws; Fx += -qa * B.wind * Math.cos(S.awa); const Fw = -qa * B.wind * 1.7 * Math.sin(S.awa); Fs += Fw; N += Fw * B.L * .055;           // fardage : l'étrave tombe sous le vent
  // moteur
  S.gas += clamp((S.on ? S.gasT : 0) - S.gas, -dt * .9, dt * .9); const pousse = (g, m) => m * g * (g < 0 ? .62 : 1) * Math.max(.12, 1 - Math.sign(g) * S.u / (B.vh / KN * 1.35)); let T;
  if (B.twin) { S.gd += clamp((S.on ? S.gdT : 0) - S.gd, -dt * .9, dt * .9); const tb = pousse(clamp(S.gas + S.gd, -1, 1), B.motor / 2) * (S.mk ? S.mk[0] : 1), tt = pousse(clamp(S.gas - S.gd, -1, 1), B.motor / 2) * (S.mk ? S.mk[1] : 1); T = tb + tt; Fx += T; N += (tb - tt) * B.multi.x; }        // deux moteurs écartés : l'un en avant, l'autre en arrière, le bateau pivote sur place
  else { T = pousse(S.gas, B.motor); Fx += T; if (S.gas < 0) { N += -T * B.L * .035; Fs += T * .1; } }          // marche arrière : le pas d'hélice chasse l'arrière à bâbord
  // quille pivotante, ballasts, foil
  let Df = 0; const mt = B.m + (B.bal ? Math.abs(S.bl) * B.bal.m : 0); if (B.quille) S.q += clamp(S.qT - S.q, -dt * 2 / B.quille.t, dt * 2 / B.quille.t); if (B.bal) S.bl += clamp(S.blT - S.bl, -dt / B.bal.t, dt / B.bal.t);
  if (B.foil) { S.fo += clamp(S.foT - S.fo, -dt / B.foil.t, dt / B.foil.t); const f = B.foil, qf = .5 * 1025 * f.A * S.u * S.u * S.fo, x = qf * .55 / (B.m * 9.81), l = S.u > 0 ? x / Math.pow(1 + (x / (f.max || .78)) ** 4, .25) : 0; S.vole += (l - S.vole) * Math.min(1, dt * 1.6); Df = S.vole * B.m * 9.81 / 11.5 + qf * .014; }   // la portance croît avec le carré de la vitesse, puis on la limite en réglant l'incidence
  // carène, plan antidérive
  const V = Math.hypot(S.u, S.v), lee = Math.atan2(S.v, Math.abs(S.u) + .05), [KA, ks] = B.keel, kc = B.keelUp ? .15 : 1, st = 14 * RAD, kl = (Math.abs(lee) < st ? ks * lee : Math.sign(lee) * ks * st) * kc, au = Math.abs(S.u);
  const Yk = -.5 * 1025 * KA * kl * V * V * (B.quille ? Math.cos(S.phi - S.q * B.quille.a) + .45 * S.fo : Math.cos(S.phi)) - 564 * B.W * B.td * (B.multi ? 1.7 : 1) * S.v * Math.abs(S.v) - B.m * .08 * S.v, Dk = .5 * 1025 * KA * kl * kl * (B.kd || .14) * V * V, fn = au / Math.sqrt(9.81 * B.W);
  S.leve = B.multi?.tri ? smooth(4 * RAD, 9.5 * RAD, Math.abs(S.phi)) : 0;                                                                  // trimaran : coque centrale hors de l'eau
  const Rh = Df + 2.4 * B.S * (1 - .30 * S.leve) * au * au * (1 - .8 * S.vole) + B.m * (B.L > 8 ? .006 : .018) * (1 - .5 * S.leve) * au + (mt - S.vole * B.m) * 9.81 * (1 - .12 * S.leve) * (B.fin ? RWc(fn) * B.fin : lerp(RWd(fn), RWp(fn), B.plan)) * (1 + (B.multi ? 5 : 1.2) * Math.max(0, Math.abs(S.phi) - (B.multi?.tri ? .24 : .3))) + Dk + B.m * .0036 * E.ws * Math.max(0, Math.cos(S.twa)) * au * (B.L > 8 ? .6 : 1) * (1 - inPort(S.x, S.z)) + (S.cap ? B.m * 1.6 * au : 0) + (S.on || !B.motor ? 0 : .02 * B.S * au * au);
  // safran ; en marche arrière l'effet s'inverse, le remous d'hélice aide à basse vitesse
  S.helm += clamp(S.cmd - S.helm, -dt * (B.wheel ? 1.1 : 6), dt * (B.wheel ? 1.1 : 6)); const [RA, ra] = B.rud, del = S.helm * 36 * RAD, wash = S.gas > 0 ? T / (1025 * .16 * Math.pow(B.L / 6.2, 1.6)) : 0, inflow = del - Math.atan2(S.r * ra - S.v, au + .3) * .55, cr = clamp(2.9 * inflow, -1.15, 1.15), qr = .5 * 1025 * RA * (S.u * au + wash) * Math.max(.25, Math.cos(S.phi * 1.15)), Fr = cr * qr, Rr = .5 * 1025 * RA * (.02 + (B.race ? .08 : .3) * cr * cr) * au * au;
  N += Fr * ra + .04 * 1025 * RA * ra * del * au - S.phi * Math.abs(Fx) * B.L * .09;                                                                   // gîte : tendance à lofer
  N -= S.r * B.dc * (.0026 * 1025 * B.L ** 3 * B.draft * (au + .55)) + S.r * Math.abs(S.r) * B.Iz * .35; if (aw < 34 * RAD && au < 1.3 && !S.on && B.SA) N -= Math.sign(S.awa) * .0115 * B.SA * B.L * S.aws * (1.3 - au) * 23 * (sail('foc').up * sail('foc').furl) * .1;
  // amarres, chaîne
  let lx = 0, lz = 0; for (const l of S.lines) { const rx = l.bx * cs - l.bz * sn, rz = l.bx * sn + l.bz * cs, ex = l.x - S.x - rx, ez = l.z - S.z - rz, D = Math.hypot(ex, ez), over = D - l.L; l.D = D; if (over > 0) { const vx = gx - S.r * rz, vz = gz + S.r * rx, rel = -(vx * ex + vz * ez) / D, f = Math.max(0, B.m * (l.k || 1.4) * over + B.m * 1.5 * rel), fx = ex / D * f, fz = ez / D * f; lx += fx; lz += fz; N += rx * fz - rz * fx; l.f = f; } else l.f = 0; }
  S.mh += (Mh + Fw * .8 - S.mh) * Math.min(1, dt * 1.2); Fx += lx * sn - lz * cs; Fs += lx * cs + lz * sn;
  const u0 = S.u; S.u += ((Fx - Math.sign(S.u) * (Rh + Rr)) / (B.m * 1.08) + S.v * S.r * .4 - (E.pente ? 9.81 * .93 * E.pente(Math.sin(S.psi), Math.cos(S.psi)) : 0)) * dt; if (Math.sign(S.u) !== Math.sign(u0) && Math.abs(Fx) < Rh) S.u = 0; S.v += ((Fs + Yk) / (B.m * 1.6) - S.u * S.r * .55) * dt; S.r += N / B.Iz * dt; S.psi = wrap(S.psi + S.r * dt);
  // gîte et chavirage
  if (S.cap === 2) { S.capT += dt; S.phi = S.capS * (Math.PI / 2 + .1) * (1 - smooth(3.5, 7, S.capT)); S.p = 0; if (S.capT > 7) { S.cap = 0; S.phi = 0; } }
  else { S.crew += ((B.crewM ? clamp(-Mh / (B.crewM * 1.3), -1, 1) : 0) - S.crew) * Math.min(1, dt * (B.dinghy ? 2.6 : 1.7)); const RM = B.Mr * GZ(S.phi) + (S.rm = appoint(S.phi)); S.p += ((Mh + Fw * .8) * Math.cos(S.phi) + (S.cap ? 0 : S.crew * B.crewM * (Math.cos(S.phi) - (B.dinghy ? .55 * Math.sin(Math.abs(S.phi)) : 0))) - RM - S.p * (B.dinghy ? 900 : Math.sqrt(B.Mr * B.Ix) * .95)) / B.Ix * dt; S.phi = B.multi ? clamp(S.phi + S.p * dt, -3.2, 3.2) : clamp(S.phi + S.p * dt, -1.75, 1.75); if (B.multi) S.ch = lerp(S.ch || 0, Math.abs(Mh) / B.multi.rm, Math.min(1, dt / .8)); if (!S.cap && Math.abs(S.phi) > (B.dinghy ? 1.2 : B.multi ? 1.05 : 9)) { S.cap = 1; S.capS = Math.sign(S.phi); } }
  const n1 = Math.sin(S.psi), n2 = Math.cos(S.psi); S.x += (S.u * n1 + S.v * n2 + cx) * dt; S.z += (-S.u * n2 + S.v * n1 + cz) * dt;
  // talonnage
  const need = B.draft * (B.keelUp ? .3 : 1) * Math.cos(Math.min(1, Math.abs(S.phi)) * .8); if (S.depth < need) { const e = 4, hx = (H(S.x + e, S.z) - H(S.x - e, S.z)), hz = (H(S.x, S.z + e) - H(S.x, S.z - e)), m = Math.hypot(hx, hz) || 1, up = ((S.u * n1 + S.v * n2) * hx + (-S.u * n2 + S.v * n1) * hz) / m; const k = up > 0 ? 9 : 1.2; S.u *= Math.exp(-dt * k); S.v *= Math.exp(-dt * k); S.r *= Math.exp(-dt * 3); if (up > .4) S.hitG = up; if (!S.aground) S.em = E.mar; S.aground = 1; if (S.depth + Math.max(0, S.em - E.mar) < need - .25) { S.x -= hx / m * dt * .4; S.z -= hz / m * dt * .4; } } else S.aground = 0;
  collide(cx, cz);
}
// ===== Pilotes =====
const steerTo = (psi, k = 1) => { const e = wrap(psi - S.psi), tau = B.L < 8 ? 1.1 : B.L < 12 ? .62 : .42, want = clamp(e * tau, -.75, .75) * k; S.cmd = clamp((want - S.r) * (B.L < 8 ? 1.5 : 3.2) * (S.u < -.05 && S.gas <= 0 ? -1 : 1), -1, 1); };
function pilotTwa(twa) { steerTo(wrap(S.psi + wrap(S.twa - twa))); if (Math.abs(wrap(S.twa - twa)) > 2.6) { /* on garde le sens demandé par l'angle signé */ } }
// Bateau de course : ce que ferait un bon skipper avec la quille, les ballasts et les foils. qB, blB : part à mettre au vent ; foB : foil sorti.
function conseilCourse() {
  if (!B.quille) { if (B.foil) S.foB = S.u * KN > (S.foB ? 10 : 12) ? 1 : 0; return; } const a = Math.abs(S.awa), w = S.awm ?? S.aws, q = .5 * 1.225 * w * w, k = 1.3 * Math.max(0, Math.cos(a)) + .3 * Math.sin(a); let M = 0; for (const s of S.sl) M += q * areaOf(s) * (s.d.t === 'spi' ? .8 : 1) * k * (ceOf(s) + .35 * B.draft);
  const g = 13 * RAD, reste = M * Math.cos(g) - B.Mr * GZ(g) - (S.foB ? S.vole : 0) * B.m * 9.81 * B.foil.x * .9, kq = B.quille.M * (Math.sin(g + B.quille.a) - Math.sin(g)), v = S.u * KN; S.qB = clamp(reste / kq, 0, 1); const r2 = reste - kq; S.blB = r2 > (S.blB ? 0 : .3 * B.bal.M) ? clamp(r2 / B.bal.M, .3, 1) : 0;
  S.foB = v > (S.foB ? 10.5 : 12) || r2 > (S.foB ? .2 : .8) * B.bal.M && v > 7 ? 1 : 0;
}
function crewTrim(dt, all) {
  if (B.quille) { if (all || !S.qM) S.qT = S.side * S.qB; if (all || !S.blM) S.blT = S.side * S.blB; } if (B.foil && (all || !S.foM)) S.foT = S.foB;
  for (const s of S.sl) if (all || !s.man) s.sheet += clamp(s.best - s.sheet, -.55 * dt, .55 * dt); }

// ===== Géométrie de coque (partagée avec le shader) =====
// Un multicoque : coqueB est la demi-largeur d'une coque, halfB celle du bateau entier.
const FO = [.38, 2.2, .8];                                                  // forme vue de dessus : début de l'affinement vers l'avant, puis deux exposants (fo dans la fiche du bateau)
const sq = x => x * x, halfB = (b, t) => (b.multi?.x || 0) + coqueB(b, t), coqueB = (b, t, [t0, e, f] = b.fo || FO) => (b.multi?.b || b.b) * (t > t0 ? Math.pow(Math.max(0, 1 - Math.pow((t - t0) / (1 - t0), e)), f) : 1 - b.tr * sq((t0 - t) / t0)), sheerB = (b, t) => b.fb[0] + (b.fb[1] - b.fb[0]) * t * t;
const keelB = (b, t) => -b.Tc * Math.pow(Math.max(0, 1 - Math.pow(Math.abs(t - .5) / .5, 2.4)), .8) + b.oh[0] * sq(clamp((.16 - t) / .16, 0, 1)) + b.oh[1] * sq(clamp((t - .82) / .18, 0, 1));

// ===== Autres bateaux et règles de barre =====
const POL = table([[0, 0], [30, .1], [42, .42], [60, .5], [90, .55], [130, .5], [180, .38]]), pol = (a, w, vh) => { const v = POL(Math.abs(a)) * w, m = vh * .8; return v < m ? v : m + (1 - Math.exp(-(v - m) / (vh * .5))) * vh * .35; };
const AIS = [];
const WPS = [[[100, -200], [380, 70], [120, 190], [-150, 60]], [[-200, -130], [-290, 160], [60, 330], [240, -70]], [[-60, -300], [330, -210], [180, 20], [-220, -40]], [[470, 0], [60, 130], [-560, 260], [-100, 420], [430, 60]], [[-820, 470], [150, 520], [-820, 640]]];
function addAI(o) { const a = Object.assign({ L: 10.4, W: 9.3, b: 1.72, vh: 7.2, u: 2, i: 0, dodge: 0, psi: 0, tr: .22, tack: 0 }, o); AIS.push(a); return a; }
function aiStep(a, dt) {
  if (a.fige) { [a.x, a.z, a.psi] = a.fige; a.u = a.vx = a.vz = 0; a.twa = wrap(E.twd - a.psi); return; }
  let want = a.psi0 ?? a.psi; if (a.wp) { const p = a.wp[a.i]; if (Math.hypot(p[0] - a.x, p[1] - a.z) < 22) a.i = (a.i + 1) % a.wp.length; const b = Math.atan2(p[0] - a.x, -(p[1] - a.z)); if (a.motor) want = b; else { const n = wrap(E.twd - b) / RAD; if (!a.tack || Math.abs(n) > 52) a.tack = Math.sign(n) || 1; const t = Math.abs(n) >= 48 && Math.sign(n) === a.tack ? n : a.tack * 47; want = E.twd - t * RAD; } }
  if (a.dodge > 0) { a.dodge -= dt; want = a.psiD; } a.psi = wrap(a.psi + clamp(wrap(want - a.psi), -a.tr * dt, a.tr * dt)); a.twa = wrap(E.twd - a.psi); const vt = a.motor || a.kin ? (a.vm || 3) * (a.k || 1) : pol(a.twa / RAD, E.ws * KN * (MR?.vent ? MR.vent(a.x, a.z)[0] : 1), a.vh) / KN * (a.k || 1); a.u += (vt - a.u) * Math.min(1, dt * .35); const [cx, cz] = flowAt(a.x, a.z); a.vx = Math.sin(a.psi) * a.u + cx; a.vz = -Math.cos(a.psi) * a.u + cz; a.x += a.vx * dt; a.z += a.vz * dt;
}
function rule(a) {                                                           // [c'est à moi de m'écarter, explication] ; loi : la réponse est imposée par la situation
  if (a.loi) return a.loi;
  const rb = wrap(Math.atan2(S.x - a.x, -(S.z - a.z)) - a.psi) / RAD, mb = wrap(Math.atan2(a.x - S.x, -(a.z - S.z)) - S.psi) / RAD;
  if (Math.abs(rb) > 112.5 && S.sog > a.u) return [true, 'Tu le rattrapes : c’est à toi de t’écarter.']; if (Math.abs(mb) > 112.5 && a.u > S.sog) return [false, 'Il te rattrape : garde ton cap.'];
  if (a.big) return [true, 'Navire peu manœuvrant : ne le gêne pas.']; if (S.on && !a.motor) return [true, 'Tu es au moteur, il est à la voile : écarte-toi.']; if (!S.on && a.motor) return [false, 'Il est au moteur, à lui de s’écarter. Garde ton cap.'];
  if (S.on) { if (Math.abs(mb) < 15 && Math.abs(rb) < 15) return [true, 'Face à face au moteur : venez chacun à droite.']; return mb > 0 ? [true, 'Il vient de ta droite : écarte-toi.'] : [false, 'Il vient de ta gauche : garde ton cap.']; }
  const m = Math.sign(S.twa), h = Math.sign(a.twa); if (m !== h) return m < 0 ? [true, 'Il est tribord amures, toi bâbord amures : écarte-toi.'] : [false, 'Tu es tribord amures, donc prioritaire : garde ton cap.'];
  return Math.sin(E.twd) * (S.x - a.x) - Math.cos(E.twd) * (S.z - a.z) > 0 ? [true, 'Même amure et tu es au vent : écarte-toi.'] : [false, 'Même amure, tu es sous le vent : garde ton cap.'];
}
function cpa(a) { const [cx, cz] = flowAt(S.x, S.z), rx = a.x - S.x, rz = a.z - S.z, vx = a.vx - (S.u * Math.sin(S.psi) + S.v * Math.cos(S.psi) + cx), vz = a.vz - (-S.u * Math.cos(S.psi) + S.v * Math.sin(S.psi) + cz), v2 = vx * vx + vz * vz, t = v2 > .01 ? clamp(-(rx * vx + rz * vz) / v2, 0, 90) : 0; return { d: Math.hypot(rx, rz), t, m: Math.hypot(rx + vx * t, rz + vz * t) }; }
function traffic(dt) {
  for (const a of AIS) {
    if (a.hom) { const s1 = S.psi, dx = a.x - S.x, dz = a.z - S.z, ax = Math.sin(s1), az = -Math.cos(s1), bx = Math.sin(a.psi), bz = -Math.cos(a.psi), det = -ax * bz + az * bx; if (Math.abs(det) > .1) { const t1 = (-dx * bz + dz * bx) / det, t2 = (ax * dz - az * dx) / det; if (t1 > 0 && t2 < 0) a.k = clamp(a.k * (1 + ((-t2 / a.u) - t1 / Math.max(.6, S.sog)) * .02 * dt * 10), .55, 1.7); } if (Math.abs(wrap(S.psi - a.p0)) > 12 * RAD) a.hom = false; }
    aiStep(a, dt); const c = a.cpa = cpa(a), safe = 6 + (B.L + a.L) * .8; a.risk = c.m < safe && c.t < 55 && c.t > 0 && c.d < 230 && !S.lines.length; if (a.risk || !a.rule) a.rule = rule(a);
    if (a.risk && !a.rule[0] && c.d < (a.at || 6.5) * a.L + 20 && a.dodge <= 0 && !a.big) { const sx = S.x - Math.sin(S.psi) * (B.L * 1.6 + 16), sz = S.z + Math.cos(S.psi) * (B.L * 1.6 + 16); let w = wrap(Math.atan2(sx - a.x, -(sz - a.z)) - a.psi); a.hom = false; a.dodge = 9; a.psiD = wrap(a.psi + (Math.sign(w) || 1) * clamp(Math.abs(w), 30 * RAD, 65 * RAD)); if (!a.motor && Math.abs(wrap(E.twd - a.psiD)) < 44 * RAD) a.psiD = wrap(E.twd - Math.sign(a.twa) * 80 * RAD); }
    const D = Math.hypot(a.x - S.x, a.z - S.z); if (D < (B.L + a.L) * .5) { const s = Math.sin(a.psi), k = Math.cos(a.psi), lx = Math.abs((S.x - a.x) * k + (S.z - a.z) * s), lz = Math.abs(-(S.x - a.x) * s + (S.z - a.z) * k); if (lx < B.b + a.b + .3 + B.L * .28 * Math.abs(Math.sin(S.psi - a.psi)) && lz < (a.L + B.L) * .46) { S.hit = Math.max(S.hit, 1.4); S.hitK = 'bateau'; S.x += (S.x - a.x) / D * .3; S.z += (S.z - a.z) / D * .3; S.u *= .97; } }
  }
}
// ===== Port : quais, pontons, digues =====
const MOLES = [[641.5, -63, 70.5, 5], [571, -39.5, 5, 23.5], [571, 39.5, 5, 23.5], [641.5, 63, 70.5, 5]], PONT = [[671.5, -24, 39.5, 1.2], [675.5, 14, 35.5, 1.3], [675.5, 46, 35.5, 1.2]], MOOR = [], VIS = { z: 14, hz: 1.3, x0: 640, x1: 711 };
for (const [x, z, a, b] of MOLES) addOb(x, z, a, b, 0, 'digue'); addOb(740, 0, 28, 64); const PGAZ = [610, 51.8, 13, 1.2]; addOb(...PGAZ, 0, 'ponton'); for (const [x, z, a, b] of PONT) addOb(x, z, a, b, 0, 'ponton');
{ let n = 0; for (const [zc, sides] of [[-24, [-1, 1]], [46, [-1, 1]]]) for (const s of sides) for (let x = zc < 0 ? 637 : 645; x < 706; x += 4.7) { n++; if (hsh(n, 3) < .16) continue; const L = 8.4 + hsh(n, 7) * 2.2, k = L / 10.4; const m = { x, z: zc + s * (1.6 + L / 2), a: s > 0 ? 0 : Math.PI, k, c: n % 5 }; if (hsh(n, 5) < .3) m.a += Math.PI; MOOR.push(m); addOb(m.x, m.z, 1.5 * k, L * .47, 0, 'bateau'); } }
const COFF = [[470, -140], [505, -105], [510, -170], [545, -140], [430, -185]];   // le premier est libre
const MARKS = [['bab', 505, -24], ['tri', 505, 24], ['bab', 425, -30], ['tri', 425, 30], ['cardN', SHO.x, SHO.z - 74], ['cardW', SHO.x - 100, SHO.z]]; for (const m of MARKS) addOb(m[1], m[2], .8, .8, 0, 'bouée');
const ANSE = [610, 178];
// Digues, quai, pontons et bateaux des autres ports, dans le repère de chacun : [u, v, demi-longueur, demi-largeur].
for (const [i, o] of HAVRES.entries()) {
  if (!i) continue; const { hx, hz, ent } = o, c = (hz - ent) / 2, ob = (L, k) => { for (const [u, v, a, b] of L) { const [x, z] = monde(o, u, v); addOb(x, z, a, b, o.a, k); } };
  o.moles = [[0, -hz - 5, hx + 6, 5], [-hx - 1, -ent - c, 5, c], [-hx - 1, ent + c, 5, c], [0, hz + 5, hx + 6, 5]]; const l = hx - 12; o.pont = [[hx - l - 1, -hz * .42, l, 1.2], [hx - l - 1, hz * .22, l, 1.3]]; ob(o.moles, 'digue'); ob([[hx + 30, 0, 28, hz + 6]], 'digue'); ob(o.pont, 'ponton'); if (o.gaz) { o.pgaz = [hx - 18, hz - 4.6, 11, 1.2]; ob([o.pgaz], 'ponton'); }
  let n = i * 40; for (const s of [-1, 1]) for (let u = hx - l * 2 + 4; u < hx - 6; u += 4.8) { n++; if (hsh(n, 3) < .3) continue; const L = 8 + hsh(n, 7) * 2.4, k = L / 10.4, [x, z] = monde(o, u, -hz * .42 + s * (1.5 + L / 2)); MOOR.push({ x, z, a: (s > 0 ? 0 : Math.PI) - o.a + (hsh(n, 5) < .3 ? Math.PI : 0), k, c: n % 5 }); addOb(x, z, 1.5 * k, L * .47, o.a, 'bateau'); }
  for (const [d, k] of [[70, 26], [190, 32]]) for (const s of [-1, 1]) { const [x, z] = monde(o, -hx - d, s * k); MARKS.push([s < 0 ? 'bab' : 'tri', x, z, i]); addOb(x, z, .8, .8, 0, 'bouée'); }
}
for (const [k, x, z] of [['dan', -2500, -1050 + 95], ['cardW', -2660, -1050], ['cardN', -1750, 2740], ['cardS', -1750, 3070], ['cardE', -9850, -250], ['cardS', -10350, 260], ['cardW', -380, -4600], ['cardN', -4300, 5060], ['cardE', -4100, 5250], ['cardW', -3460, -7300], ['cardN', -3450, 6870], ['cardW', -3630, 7050], ['sai', -400, -6300], ['sai', 60, 4300], ['bab', 1150, 4215], ['tri', 1150, 4385]]) { MARKS.push([k, x, z, 9]); addOb(x, z, .8, .8, 0, 'bouée'); }
