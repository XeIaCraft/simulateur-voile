// ===== Le vent du relief : dévent sous le vent d'une paroi, rafales qui en tombent, matelas d'air au vent, accélération aux caps =====
// L'atelier calcule un champ de 12 km de côté autour du bateau, pour la direction du moment (souffle, dans atelier.js). La physique le lit sous le bateau, l'eau le montre : lisse dans le dévent, ridée dans l'accélération.
const SFL = { f: null, o: null, enc: false, t: 0, twd: 9, n: 0, m: null }, SFN = 96, SFC = 12288;
const texSou = new THREE.DataTexture(new Uint8Array(SFN * SFN * 4), SFN, SFN); texSou.magFilter = texSou.minFilter = THREE.LinearFilter; wu.uSo.value = texSou;
// [part du vent du large, déviation en radians, agitation de 0 à 1]
function souffleEn(x, z) {
  const f = SFL.f; if (!f || SFL.m !== MR) return [1, 0, 0]; const u = (x - f.cx) / SFC * SFN + SFN / 2 - .5, v = (z - f.cz) / SFC * SFN + SFN / 2 - .5; if (u < 0 || v < 0 || u >= SFN - 1 || v >= SFN - 1) return [1, 0, 0];
  const i = u | 0, j = v | 0, a = u - i, b = v - j, o = (j * SFN + i) * 3, V = f.v, L = k => (V[o + k] * (1 - a) + V[o + 3 + k] * a) * (1 - b) + (V[o + SFN * 3 + k] * (1 - a) + V[o + SFN * 3 + 3 + k] * a) * b; return [L(0), L(1), L(2)];
}
function majSouffle(dt) {
  if (!MR) { if (SFL.m) { SFL.m = SFL.f = null; wu.uSx.value.w = 0; } return; } MR.vent ||= souffleEn; const f = SFL.f; if (f && SFL.m === MR) wu.uSx.value.set(f.cx, f.cz, SFC, 1); else wu.uSx.value.w = 0;
  if ((SFL.d = (SFL.d || 0) - dt) < 0) { SFL.d = 1.5; ditSouffle(); } if (SFL.enc || (SFL.t -= dt) > 0 || RM.rec || !RM.niv[3] || !RM.niv[2]) return; SFL.t = 1; const net = !f || SFL.m !== MR; if (!net && Math.abs(wrap(E.twd - SFL.twd)) < 4 * RAD && Math.hypot(S.x - f.cx, S.z - f.cz) < 1600 && SFL.n === RM.niv[2]) return;
  SFL.enc = true; const m = MR, o = m.o, q = { cx: Math.round(S.x / 128) * 128, cz: Math.round(S.z / 128) * 128, twd: E.twd, ma: E.mar }, n = RM.niv[2];
  atelier('souffle', q).then(r => { if (MR !== m || m.o !== o) return; SFL.f = { cx: q.cx, cz: q.cz, v: r.v }; SFL.m = m; SFL.twd = q.twd; SFL.n = n; SFL.ms = r.ms; texSou.image.data.set(r.c); texSou.needsUpdate = true; wu.uSx.value.set(q.cx, q.cz, SFC, 1); }).catch(e => { SFL.t = 20; console.warn('souffle', e.message); }).finally(() => { SFL.enc = false; });
}
// L'équipier sent la même chose que toi, et le dit une fois : pas plus d'une remarque toutes les dix minutes.
let sflDit = -1e9, sflK = 1;
function ditSouffle() {
  if (!SFL.f || !BD.on || !BD.eq || BD.eq.froid > 0 || BD.dort || BD.mer || BD.mat || CAB.ded || BD.am.some(Boolean) || E.ws * KN < 7) return; const [k, , t] = souffleEn(S.x, S.z), a = sflK, dit = m => { if (BD.h - sflDit < 600) return; sflDit = BD.h; vois(m, '', 4); };
  if (k < .5 && a >= .5) { sflK = .4; dit(t > .5 ? '« Plus d’air : c’est la côte qui nous masque. Méfie-toi, ça va tomber par paquets. »' : '« On perd le vent, la côte nous masque. »'); } else if (k > .82 && a < .5) { sflK = 1; dit('« L’eau fonce devant : le vent revient. »'); } else if (k > 1.16 && a < 1.1) { sflK = 1.2; dit('« Ça accélère le long du cap. »'); } else if (k < 1.05 && a > 1.1) sflK = 1;
}
