// ===== La mer du monde réel : une houle venue de loin (3 trains) et la mer levée par le vent du lieu (5 trains) =====
// Hauteur significative Hs = 4 écarts types, donc un train qui porte la part e de l'énergie a l'amplitude Hs / 4 × √(2e). Longueur en eau profonde : g T² / 2π.
// Les trois trains de houle ont des périodes voisines : ils battent, et les grosses vagues arrivent par séries, comme en vrai.
const MER = { hh: 0, th: 9, dh: 0, hv: 0, tv: 2, dv: 0, ab: 1, ab0: 1, fe: 2e4, n: 0, net: true }, HOU = [[1, 0, .5], [.9, .16, .28], [1.12, -.12, .22]], VAG = [[1, .1, .42], [.6, -.38, .26], [.36, .42, .17], [.2, -.75, .1], [.11, .8, .05]];
const lamT = T => 9.81 * T * T / 2 / Math.PI, angl = (a, b, t) => a + wrap(b - a) * t;
function onde(i, l, de, A) {                                                   // de : d'où vient la vague. La phase est reprise au bateau : la mer change sans sauter
  const w = waves[i], x = -Math.sin(de), z = Math.cos(de), k = 2 * Math.PI / l, o = Math.sqrt(9.81 * k), ph = k * (x * S.x + z * S.z) - o * E.t - (w.k * (w.x * S.x + w.z * S.z) - w.w * E.t - w.ph);
  w.x = x; w.z = z; w.k = k; w.w = o; w.ph = ph % (2 * Math.PI); w.A = A; uW[i].set(x, z, k, A);
}
// La distance libre dans une direction, jusqu'à la première terre
function libreMer(x0, z0, a, max = 9e4) { const dx = Math.sin(a), dz = -Math.cos(a); for (let d = 120; d < max; d += Math.max(60, d * .09)) if (MR.h(x0 + dx * d, z0 + dz * d) > MR.hm - .3) return d; return max; }
const RAIS = [[0, .3], [.3, .2], [-.3, .2], [.65, .1], [-.65, .1], [1.1, .05], [-1.1, .05]];
const expose = (x, z, de) => RAIS.reduce((s, [a, p]) => s + p * smooth(6e3, 5e4, libreMer(x, z, de + a)), .03);   // la houle contourne les pointes, en perdant sa force
// Mer du vent limitée par la distance à la côte (JONSWAP), puis par le vent lui-même
function merDuVent(U, F) { const f = 9.81 * F / U / U, q = U / 9.81; return [Math.min(.0016 * Math.sqrt(f), .22) * U * q, clamp(.286 * Math.cbrt(f), 1.2, 7.7) * q]; }
// Mers presque fermées : la grande houle n'y entre pas. [sud, nord, ouest, est]
const FERMEES = [[30, 46, -5.4, 36.5], [40, 47.5, 27, 42], [53.5, 66, 9.5, 30.5], [51, 58, 1, 9], [12, 30, 32, 44], [23, 30.5, 47.5, 57], [36, 47, 46, 55], [18, 31, -98, -82], [51, 65, -95, -77], [41, 49, -93, -76]];
function houleClimat(la, lo, ms) {                                             // sans prévision reçue : la houle habituelle de la région
  const a = Math.abs(la), N = la >= 0 ? 1 : -1, po = smooth(8, 2, a), al = smooth(31, 22, a) * (1 - po), ou = 1 - al - po, h = ms / 36e5 % 87660, n = ondes(h * .7 + 77, lo * .11 + 3), s = Math.cos((ms / 864e5 - 20) / 365.25 * 2 * Math.PI) * N, f = FERMEES.some(([s0, n0, w0, e0]) => la > s0 && la < n0 && lo > w0 && lo < e0) ? .3 : 1, d = al * 70 + po * 110 + ou * (285 + 25 * n);
  return [Math.max(.15, (al * 1.7 + po * 1.3 + ou * (1.9 + .9 * s) + .7 * n) * f), (al * 8.5 + po * 10.5 + ou * 11 + n) * (f < 1 ? .6 : 1), (N > 0 ? d : 180 - d) * RAD];
}
function mesureMer(ms) {                                                       // la mer du modèle à cette heure : { hh, th, dh } houle, { hv, tv, dv } mer du vent
  const m = TPR.m; if (!m?.time || !MR.temps) return null; const s = ms / 1000, i = m.time.findIndex(q => q > s); if (i < 1) return null; const u = clamp((s - m.time[i - 1]) / 3600, 0, 1), v = c => { const a = m[c]?.[i - 1], b = m[c]?.[i]; return a == null ? b ?? null : b == null ? a : lerp(a, b, u); }, d = c => { const a = m[c]?.[i - 1], b = m[c]?.[i]; return a == null || b == null ? (a ?? b ?? 0) * RAD : angl(a * RAD, b * RAD, u); };
  const hh = v('swell_wave_height'); if (hh == null) return null; const tm = v('swell_wave_period') || 7, tp = v('swell_wave_peak_period') || tm * 1.25, tw = v('wind_wave_period') || 0; return { hh, th: clamp(tp, tm, tm * 1.4), dh: d('swell_wave_direction'), hv: v('wind_wave_height'), tv: v('wind_wave_peak_period') || tw * 1.2, dv: d('wind_wave_direction') };
}
function merReelle(kn, net) {
  const ms = MR.ms(), [la, lo] = MR.ici(), m = mesureMer(ms), c = m || houleClimat(la, lo, ms), [hh, th, dh] = m ? [m.hh, m.th, m.dh] : c, q = net ? 1 : .012, k = MER.n++;
  if (net || k % 5 === 0) {                                                    // l'abri de la côte, comparé à celui du point de mesure quand il y en a un
    let e = expose(S.x, S.z, dh); if (m && TPR.pm) { const [x, z] = versXZ(...TPR.pm); if (net || k % 60 === 0) MER.ab0 = Math.hypot(x, z) < 6e4 ? Math.max(.12, expose(x, z, dh)) : 1; e = Math.min(1, e / MER.ab0); } MER.abV = e; MER.feV = libreMer(S.x, S.z, E.twd, 3e5);
  }
  const l = net ? 1 : .08; MER.ab = lerp(MER.ab, MER.abV, l); MER.fe = Math.exp(lerp(Math.log(MER.fe), Math.log(MER.feV), l)); const U = Math.max(1, MET.kh / KN), [cx, cz] = E.flux(S.x, S.z), cv = cx * Math.sin(E.twd) - cz * Math.cos(E.twd); let [hv, tv] = merDuVent(U, MER.fe), dv = E.twd;
  if (m?.hv != null) { const o = smooth(1e4, 6e4, MER.fe); hv = lerp(hv, Math.max(hv * .35, m.hv), o); if (m.tv > 1) { tv = lerp(tv, Math.max(tv * .6, m.tv), o); dv = angl(dv, m.dv, o * smooth(.1, .5, m.hv)); } } hv *= 1 + .42 * clamp(cv, -.5, 1.6);   // vent contre courant : la mer se creuse
  MER.hh = lerp(MER.hh, hh * MER.ab, q * 4 > 1 ? 1 : q * 4); MER.th = lerp(MER.th, clamp(th, 3, 20), q); MER.dh = angl(MER.dh, dh, q); MER.hv = lerp(MER.hv, hv, q * 4 > 1 ? 1 : q * 4); MER.tv = lerp(MER.tv, clamp(tv, 1.2, 16), q); MER.dv = angl(MER.dv, dv, q * 2 > 1 ? 1 : q * 2); MER.src = m ? 'reel' : 'climat';
  HOU.forEach(([p, a, e], i) => onde(i, lamT(MER.th * p), MER.dh + a, MER.hh / 4 * Math.sqrt(2 * e))); VAG.forEach(([p, a, e], i) => onde(i + 3, Math.max(2.1 + (4 - i) * .9, lamT(MER.tv) * p), MER.dv + a, MER.hv / 4 * Math.sqrt(2 * e)));
  let s = 0; for (const w of waves) s += w.k * w.A; for (const w of waves) w.Q = Math.min(1, .72 / s); wu.uQ.value = waves[0].Q; { let a = 0, c = 0; for (let i = 0; i < NW; i++) { a += (waves[i].l0 * WT[i][2] * Math.pow(MET.kh / 12, WT[i][3])) ** 2; if (i > 2) c += (waves[i].k * waves[i].A) ** 2; } wu.uMo.value = 1.25 * clamp(Math.sqrt(a / Math.max(1e-5, c)), 1, 2.4) * smooth(.12, .5, MER.hv); }   // les crêtes déferlent autant que le vent le veut, moins sous la côte
  wu.uRes.value = clamp(hsMer() * .9, .1, 1); wu.uKn.value = kn; wu.uWd.value.set(-Math.sin(E.twd), Math.cos(E.twd));
}
// L'eau claire laisse voir le fond : lagon sous les tropiques, bleu en Méditerranée, vert sombre en Bretagne et plus au nord
function clarte(la) { const a = Math.abs(la ?? 40), n = smooth(43.8, 47, a), t = smooth(30, 23, a); wu.uCla.value.set(lerp(1.15, 1.3, n), lerp(1.15, .95, n) + t * .15, lerp(1.15, .72, n) + t * .25, lerp(.75, .36, n) + t * .2); }
const hsMer = () => Math.hypot(MER.hh, MER.hv);
// La pente de la mer sous le bateau le freine en montant et le fait partir au surf en descendant. Les vagues plus courtes que la coque se compensent.
function penteMer(sn, cs) { let p = 0; for (let i = 0; i < NW; i++) { const w = waves[i], n = w.x * sn - w.z * cs, l = 2 * Math.PI / w.k, f = smooth(.8 * B.L, 2.5 * B.L, l / Math.max(.2, Math.abs(n))); if (f > 0) p += w.k * w.A * n * f * Math.cos(w.k * (w.x * S.x + w.z * S.z) - w.w * E.t - w.ph); } return p * calmK(S.x, S.z); }
// Les mots du bulletin : échelle de Douglas
const ETATS = [[.1, 'calme'], [.5, 'belle'], [1.25, 'peu agitée'], [2.5, 'agitée'], [4, 'forte'], [6, 'très forte'], [9, 'grosse'], [14, 'très grosse'], [99, 'énorme']], etatMer = h => ETATS.find(q => h <= q[0])[1];
function ditMer(ms, bf) {                                                       // la mer au large, comme dans un vrai bulletin : l'abri de la côte n'y est pas compté
  const m = mesureMer(ms), c = m ? [m.hh, m.th, m.dh] : houleClimat(...MR.ici(), ms), hv = m?.hv ?? merDuVent(Math.max(1, 1.55 * Math.pow(bf, 1.5)) / 1.85, 2e5)[0], v = q => fr(q, 1); return `Mer ${etatMer(Math.hypot(c[0], hv))}.${c[0] > .25 ? ` Houle ${deVent(c[2])}, ${v(c[0])} m, ${Math.round(c[1])} secondes.` : ''}`;
}
