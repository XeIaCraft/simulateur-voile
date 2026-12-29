"""Trimaran de course de 21,2 m : coque centrale étroite, deux flotteurs, deux bras arqués, filets, cockpit ovale sous une casquette. python3 blender/trimaran.py [rendu.jpg [vite [vue]]] -> blender/sorties/trimaran.glb
trimaran : ce qui ne bouge pas ; coque : les trois coques, peintes par le jeu ; detail : petites pièces, cachées de loin ; safran (barre comprise), safran_f, foil : le jeu les place, les tourne et les recopie.
Mêmes formules que src/phys.js (L, fb) et solTri dans src/scene.js. Ce qui est à tribord (x > 0) est recopié à bâbord par finir()."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from accastillage import *
ARG = sys.argv[1:]; CARB = simple('carbone', (.020, .021, .023), .34, .5); CORDE = simple('corde', (.55, .50, .40), .85); FILET = simple('maille', (.035, .036, .04), .8)
L, TC, FB0, FB1, XF, BF = 21.2, .504, 1.45, 1.80, 7.9, .42; zs, zb = L * .484, L * .484 - L; T = lambda z: (zs - z) / L; clamp = lambda x, a=0., c=1.: min(c, max(a, x))
# ---------- coque centrale ----------
def H(z):                                                                         # demi-largeur au livet
    t = clamp(T(z)); return (1.02 * (1 - .22 * ((.32 - t) / .32) ** 2) if t < .32 else 1.02 if t < .5 else 1.02 * max(0, 1 - ((t - .5) / .5) ** 2.3) ** .72) + .05 * math.sqrt(clamp((z - zb) / .06))
SH = lambda z: FB0 + (FB1 - FB0) * T(z) ** 2
def fond(z): t = T(z); return -TC * max(0, 1 - (abs(t - .48) / .52) ** 2.6) ** .8 + .10 * clamp((.14 - t) / .14) ** 2 + .16 * clamp((t - .84) / .16) ** 2
RZ = lambda y, z: z + .42 * (1 - lis(zb, zb + 2.2, z)) * clamp((y + .1) / 1.9)          # étrave inversée
dk = lambda x, z: SH(z) + .06 * (1 - min(1, abs(x) / max(.05, H(z))) ** 2)
ZC, AC, BC, FL, YH = 6.40, 1.85, 1.80, 1.45, 1.98                                    # cockpit : centre, demi-largeur, demi-longueur, plancher, dessus des hiloires
NAC = ((.95, 1.10), (.62, 1.16), (.26, 1.32), (.07, 1.56), (0, 1.78))                # dessous du cockpit : distance au bord, hauteur
def haut(z):                                                                      # livet peint : sous le cockpit, la muraille s'arrête à la nacelle
    if abs(z - ZC) >= BC: return SH(z)
    d = max((q / 100 for q in range(96) if (H(z) / (AC - q / 100)) ** 2.5 + (abs(z - ZC) / (BC - q / 100)) ** 2.5 <= 1), default=0); y = next((lerp(a[1], b[1], (a[0] - d) / (a[0] - b[0])) for a, b in zip(NAC, NAC[1:]) if b[0] <= d <= a[0]), 1.10); return min(SH(z), y + .02)
def sect(z, n=9):
    """Demi-section : un bas rond et étroit, puis la muraille s'évase jusqu'au pont."""
    h, k = H(z), fond(z); hw, yc = h * .60, .34; hs = haut(z); a = [math.pi / 2 * i / n for i in range(n + 1)]
    return [(hw * math.sin(q) ** .86, k + (yc - k) * (1 - math.cos(q))) for q in a] + [(lerp(hw, h, e), lerp(yc, hs, y)) for y, e in ((.10, .02), (.28, .16), (.48, .46), (.68, .78), (.86, .96), (1, 1))]
Y0, YH_ = -TC - .1, FB1 + TC + .2; uvc = lambda z, y: (T(z), 1 - (y - Y0) / YH_); zz = [zs] + vers(9.9, 8.3, .36) + vers(8.18, 4.62, .15) + vers(4.4, -8.2, .36) + [-8.6, -9.0, -9.4, -9.75, -10.05, -10.3, -10.5, -10.66, -10.78, -10.86, -10.91, zb]
add_(nappe_uv('coque', [[P(x, y, RZ(y, z)) for x, y in sect(z)] for z in zz], GEL, [[uvc(z, y) for x, y in sect(z)] for z in zz]), lambda f: f.normal.x if abs(f.normal.x) > .05 else -f.normal.z)
S0 = sect(zs); add_(nappe_uv('tableau', [[P(x, y, zs + .001), P(x * .5, y, zs + .001), P(0, y, zs + .001)] for x, y in S0], GEL, [[uvc(zs, y)] * 3 for x, y in S0]), lambda f: -f.normal.y)
# ---------- flotteurs ----------
ZF0, ZF1 = 9.35, -10.75; TF = lambda z: (ZF0 - z) / (ZF0 - ZF1)
hf = lambda z: BF * max(.004, 1 - (abs(TF(z) - .42) / .58) ** (2.4 if TF(z) > .42 else 3.2)) ** (.62 if TF(z) > .42 else .30)
yk = lambda z: .02 + .34 * clamp((TF(z) - .62) / .38) ** 2.2 + .26 * clamp((.22 - TF(z)) / .22) ** 2
yt = lambda z: 1.16 - .34 * clamp((TF(z) - .70) / .30) ** 1.8 - .16 * clamp((.25 - TF(z)) / .25) ** 2
def sect_f(z, n=22):                                                               # tour complet : fond en V arrondi, dessus bombé
    h, a, c = hf(z), yk(z), yt(z); m = lerp(a, c, .56); out = []
    for j in range(n + 1): q = 2 * math.pi * j / n; s, k = math.sin(q), -math.cos(q); out.append((XF + h * abs(s) ** (.92 if k < 0 else .74) * (1 if s >= 0 else -1), m + (m - a if k < 0 else c - m) * abs(k) ** (1.0 if k < 0 else .86) * (1 if k >= 0 else -1)))
    return out
zf = [ZF0 - .08, ZF0 - .2] + vers(8.9, -8.6, .44) + [-9.0, -9.4, -9.75, -10.05, -10.3, -10.48, -10.6, -10.69, -10.735, ZF1]; rzf = lambda y, z: z - .30 * (1 - lis(ZF1, ZF1 + 1.8, z)) * (1 - clamp(y / 1.0)) + .15
add_(nappe_uv('flotteur', [[P(x, y, rzf(y, z)) for x, y in sect_f(z)] for z in zf], GEL, [[uvc(z, y) for x, y in sect_f(z)] for z in zf]), lambda f: (f.calc_center_median() - Vector((XF, f.calc_center_median().y, .55))).dot(f.normal))
R0 = [(x, y) for x, y in sect_f(ZF0 - .08)]; ym0 = sum(y for x, y in R0) / len(R0); add_(nappe_uv('tableau_f', [[P(lerp(XF, x, k), lerp(ym0, y, k), rzf(lerp(ym0, y, k), ZF0) + e) for x, y in R0] for k, e in ((1, -.05), (.93, .0), (.5, .012), (.02, .015))], GEL, [[uvc(ZF0, y)] * len(R0) for x, y in R0[:4]]), lambda f: -f.normal.y)
coque = assembler(finir(), 'coque', 0); pieces.clear(); demi.clear()
# ---------- pont de la coque centrale ----------
ZR0, ZR1 = .1, 4.75; wr = lambda z: lerp(.30, .90, lis(-.1, 2.4, z)); hr = lambda z: .02 + .84 * lis(.0, 2.9, z)      # casquette : du pied de mât au cockpit
def toit(x, z): s = min(1, abs(x) / wr(z)); return dk(x, z) + (dk(0, z) - dk(x, z) + hr(z)) * math.sqrt(max(0, 1 - s ** 6))
def nappe_pont(z0, z1, xi, n=5): R = [[(lerp(H(z), xi(z), e), z) for e in [0, .02, .08, .18] + [.18 + .82 * i / n for i in range(1, n + 1)]] for z in vers(z0, z1, .34)]; o = nappe('pont', [[P(x, dk(x, z), RZ(dk(x, z), z)) for x, z in r] for r in R], GEL); add_(o, lambda f: f.normal.z); return o
ponts = [nappe_pont(ZR0, zb + .004, lambda z: 0, 7), nappe_pont(ZR1, ZR0, lambda z: wr(z) - .015 if z < ZR1 else .88), nappe_pont(zs, 7.9, lambda z: 0, 6)]
for Z_ in (vers(zs - .01, 8.1, .36), vers(4.7, zb + .03, .36)): ad(anneaux('lisse', [[P(H(z) - .012 + .024 * math.cos(a), SH(z) + .004 + .024 * math.sin(a), RZ(SH(z), z)) for a in [2 * math.pi * k / 8 for k in range(8)]] for z in Z_], GEL, 60))
# ---------- casquette et descente ----------
PH = [0, 3, 8, 14, 21, 29, 38, 48, 60, 74, 90]; sph = lambda p: math.sin(math.radians(p)) ** (1 / 3) if p else 0
sec_t = lambda z: [P(wr(z) * sph(p), dk(wr(z) * sph(p), z) + (dk(0, z) - dk(wr(z) * sph(p), z) + hr(z)) * math.cos(math.radians(p)), z) for p in PH]
rt = nappe('toit', [sec_t(z) for z in vers(ZR1, ZR0, .24)], GEL); add_(rt, lambda f: f.normal.z)
ZP = 3.55; XI, YT, YS = .76, 2.32, 1.60; inn = lambda z: [P(XI * sph(p), YS + (YT - YS) * math.cos(math.radians(p)), z) for p in PH]; ext = sec_t(ZR1); bd = lambda k, d: [Vector((p.x, p.y - d, p.z)) for p in (a.lerp(b, k) for a, b in zip(ext, inn(ZR1)))]
add_(nappe('jambage', [ext, bd(.10, .022), bd(.5, .026), bd(.9, .022), inn(ZR1)], GEL), lambda f: -f.normal.y)
add_(nappe('plafond', [inn(z) for z in (ZR1, 4.3, 3.9, ZP)], CARB), lambda f: -f.normal.z - f.normal.x)
add_(nappe('cloison', [[P(x, min(y, toit(x, ZP) - .05), ZP + .002) for y in (1.4, 1.75, 2.05, 2.40)] for x in (0, .5, .78)], CARB), lambda f: -f.normal.y); add(boite('porte', -.34, .34, 1.66, 2.16, ZP + .004, ZP + .03, PLEXI, .06, 3)); add(cadre('cadre', [P(-.36, 1.64, ZP + .032), P(.36, 1.64, ZP + .032), P(.36, 2.18, ZP + .032), P(-.36, 2.18, ZP + .032)], .03, .012, .08, ALU, normale=Vector((0, -1, 0))))
def sur_toit(p, z, d=.006): s = sph(p); x = wr(z) * s; q = P(x, dk(x, z) + (dk(0, z) - dk(x, z) + hr(z)) * math.cos(math.radians(p)), z); n = Vector((math.sin(math.radians(p)) ** .8, 0, math.cos(math.radians(p)) ** .8)).normalized(); return q + n * d
def lunette(z0, z1, p0, p1, mat=PLEXI, n=8): zv = vers(z0, z1, .16); e = lambda z: clamp(min(z0 - z, z - z1) / .20) ** .5; pm = (p0 + p1) / 2; add_(nappe('lunette', [[sur_toit(lerp(pm, lerp(p0, p1, i / n), max(.02, e(z))), z) for i in range(n + 1)] for z in [z0, z0 - .03, z0 - .08] + zv[1:-1] + [z1 + .08, z1 + .03, z1]], mat), lambda f: f.normal.x + f.normal.z)
lunette(4.45, 2.55, 40, 78)
# ---------- cockpit ovale, posé sur la coque et l'arrière du bras ----------
def tour_c(d, y, n=56, e=2.5):                                                     # contour à d du bord extérieur ; devant, l'hiloire s'abaisse pour laisser passer
    R = []
    for k in range(n): a = 2 * math.pi * k / n; s, c = math.sin(a), math.cos(a); x, z = (AC - d) * math.copysign(abs(s) ** (2 / e), s), ZC + (BC - d) * math.copysign(abs(c) ** (2 / e), c); bas = .16 * (1 - lis(4.6, 5.3, z)) * (1 - lis(.62, .95, abs(x))) if y > 1.8 else 0; R.append(P(x, y - bas, z))
    return R
add(anneaux('nacelle', [tour_c(d, y) for d, y in ((.95, 1.10), (.62, 1.16), (.26, 1.32), (.07, 1.56), (0, 1.78), (0, 1.90), (.012, 1.945), (.035, 1.970), (.07, YH), (.40, YH), (.425, 1.965), (.44, 1.94), (.465, 1.68), (.48, 1.53), (.51, 1.465), (.56, FL))], GEL, 40, (False, False)))
wf = lambda z, d=.55: (AC - d) * max(0, 1 - min(1, abs(z - ZC) / (BC - d)) ** 2.5) ** (1 / 2.5)
sol_ = nappe('sol', [[P(wf(z) * u, FL, z) for u in (0, .25, .5, .75, 1)] for z in [ZC + (BC - .55) * k for k in (1, .985, .94, .85, .7, .5, .25, 0, -.25, -.5, -.7, -.85, -.94, -.985, -1)]], GEL); add_(sol_, lambda f: f.normal.z)
ms = Moule(fondre([sol_]), SKID); bpy.data.objects.remove(bpy.data.objects['tout']); ad(ms.grille('sk', lambda z: .06, lambda z: wf(z, .66), 5.42, 7.42, .06, .0024, None, 6))
hil = [o for o in pieces if o.name.startswith('nacelle')]; mh_ = Moule(fondre(hil), SKID); bpy.data.objects.remove(bpy.data.objects['tout']); ad(mh_.grille('sk', lambda z: AC - .37 - .5 * (1 - (wf(z, 0) / AC)), lambda z: wf(z, .09), 5.55, 7.45, .05, .0022, None, 5))
# ---------- bras ----------
def bras(s, av):                                                                   # s : 0 à la coque, 1 au flotteur -> (x, y, z, corde, épaisseur)
    x = lerp(.0, XF, s); y = lerp(1.52, .98, s) + .66 * math.sin(math.pi * s ** 1.05) ** 1.1; return (x, y, lerp(-.75, -2.35, s ** 1.25) if av else lerp(4.40, 5.95, s ** 1.25), lerp(.92, .60, s), lerp(.46, .32, s))
def sec_b(s, av, n=20):
    x, y, z, co, ep = bras(s, av); x2, y2, *_ = bras(min(1, s + .01), av); x1, y1, *_ = bras(max(0, s - .01), av); t = Vector((x2 - x1, y2 - y1, 0)).normalized(); nn = Vector((-t.y, t.x, 0)); R = []
    for k in range(n): a = 2 * math.pi * k / n; c, q = math.cos(a), math.sin(a); R.append(P(*(Vector((x, y, z + co / 2 * math.copysign(abs(c) ** .82, c))) + nn * (ep / 2 * math.copysign(abs(q) ** .80, q)))))
    return R
for av in (True, False): ad(anneaux('bras', [sec_b(s, av) for s in [0, .06, .11, .16, .22, .29, .36, .44, .52, .60, .68, .76, .83, .89, .94, .98, 1]], GEL, 40, (False, True)))
for av in (True, False):                                                            # carénage à la jonction du flotteur
    x, y, z, co, ep = bras(1, av); ad(anneaux('selle', [[P(XF + r * .30 * math.cos(a), yt(z) - .10 + h, z + r * 1.0 * math.copysign(abs(math.sin(a)) ** .8, math.sin(a)) * co * .95) for a in [2 * math.pi * k / 20 for k in range(20)]] for r, h in ((1.15, .0), (1.12, .07), (1.0, .13), (.7, .17), (.3, .185))], GEL, 50, (False, True)))
# ---------- filets ----------
UF = .055; NU, NV = 14, 18; xa = lambda z: H(z) + .05; xb = lambda z: XF - hf(z) - .02; bz = lambda x, av: (lambda q: q[2] + (q[3] / 2 + .05 if av else -q[3] / 2 - .05))(bras(clamp(x / XF), av)); bys = lambda x, av: (lambda q: q[1] - q[4] * .12)(bras(clamp(x / XF), av))
def pf(u, v):
    x = lerp(1.07, 7.46, u); z = lerp(bz(x, False), bz(x, True), v); base = lerp(1.44, 1.06, u) - .10 * math.sin(math.pi * u) * math.sin(math.pi * v); e = (1 - lis(0, .17, v)) ** 1.4, lis(.83, 1, v) ** 1.4; return (x, base + (bys(x, False) - base) * e[0] + (bys(x, True) - base) * e[1], z)
VV = [0, .02, .05, .09, .14, .20] + [.20 + .60 * i / 9 for i in range(1, 10)] + [.86, .91, .95, .98, 1]; UU = [i / NU for i in range(NU + 1)]
add_(nappe_uv('filet', [[P(*pf(u, v)) for u in UU] for v in VV], FILET, [[(pf(u, v)[0] / UF, pf(u, v)[2] / UF) for u in UU] for v in VV]), lambda f: f.normal.z)
for u in (0, 1): ad(filet([pf(u, v) for v in VV], .010, NOIR))
for v in (0, 1): ad(filet([pf(u, v) for u in UU], .010, NOIR))
for u in (.30, .62): ad(filet([(lambda q: (q[0], q[1] + .004, q[2]))(pf(u, v)) for v in VV], .007, NOIR, 5))
for i in range(24):
    v = .03 + .94 * i / 23; q = pf(1, v); ad(tige('lacage', [(q[0] - .008, q[1] + .003, q[2]), (XF - hf(q[2]) * .93, .93, q[2] - .05)], .0038, CORDE, 5)); q = pf(0, v)
    if not 4.5 < q[2]: ad(tige('lacage', [(q[0] + .008, q[1] + .003, q[2]), (H(q[2]) - .01, SH(q[2]) + .02, q[2] - .05)], .0038, CORDE, 5))
for i in range(22):
    for v, av in ((0, False), (1, True)): q = pf(.03 + .94 * i / 21, v); ad(tige('lacage', [(q[0], q[1] + .003, q[2]), (q[0] + .05, bys(q[0], av) + .05, q[2] + (.10 if not av else -.10))], .0038, CORDE, 5))
# ---------- poutre d'écoute ----------
ZE, YE, XE = 8.35, 2.32, 2.45; add(anneaux('poutre', [[P(x, y - .10 * k, z) for y, z in ((YE - .10, ZE - .10), (YE - .03, ZE - .105), (YE, ZE - .08), (YE, ZE + .08), (YE - .03, ZE + .105), (YE - .10, ZE + .10), (YE - .14, ZE + .05), (YE - .14, ZE - .05))] for x, k in ((-XE - .16, .35), (-XE - .05, 0), (-1.2, 0), (0, 0), (1.2, 0), (XE + .05, 0), (XE + .16, .35))], CARB, 40))
prof_j = lambda x, y, k: [P(x + .038 * k * math.copysign(abs(math.sin(q)) ** 1.2, math.sin(q)), y, ZE + .02 + (.135 if math.cos(q) > 0 else .10) * k * math.cos(q)) for q in [2 * math.pi * i / 16 for i in range(16)]]
ad(anneaux('jambe', [prof_j(lerp(.80, .70, e), lerp(dk(.8, ZE) - .04, YE - .10, e), k) for e, k in ((0, 1.7), (.06, 1.25), (.16, 1.03), (.5, .95), (.84, 1.03), (.94, 1.25), (1, 1.6))], CARB, 50)); ad(tige('jambe', [(XE - .22, YE - .11, ZE), (H(ZE) - .03, SH(ZE) - .16, ZE)], .022, CARB, 10))
ke = 1.6; add(anneaux('rail', [[P(x, YE + dy * ke, ZE + dx * ke) for dx, dy in RAIL] for x in (-XE, XE)], NOIR, 40)); RL = [round(YE + .078 * ke, 4), ZE]
for s in (-1, 1): add(boite('butee', *sorted((s * (XE - .04), s * XE)), YE, YE + .05, ZE - .028, ZE + .028, NOIR, .005, 1)); poulie((s * (XE + .06), YE + .03, ZE), .026, 'y', 1., NOIR, add)
# ---------- deux colonnes de moulin ----------
for ZG in (5.85, 6.95): add(tournee('colonne', [(.17, 0), (.17, .012), (.11, .04), (.080, .12), (.068, .62), (.078, .74), (.088, .755), (.088, .855), (.055, .885), (0, .885)], CARB, (0, FL, ZG), 'y', 22))
# ---------- antidérapant, panneaux ----------
mp = Moule(fondre(ponts), SKID); bpy.data.objects.remove(bpy.data.objects['tout'])
for a, c in ((-1.45, -2.9), (-3.0, -4.7), (-5.8, -7.3), (-7.4, -8.7)): ad(mp.grille('sk', lambda z: .05, lambda z: H(z) - .13, c, a, .05, .0035, None, 10))
ad(mp.grille('sk', lambda z: .05, lambda z: H(z) - .12, 8.62, 9.35, .05, .0035, None, 8)); mt = Moule(fondre([rt]), SKID); bpy.data.objects.remove(bpy.data.objects['tout']); ad(mt.grille('sk', lambda z: .34, lambda z: .66, 1.75, 3.50, .05))
capot(-.32, .32, -5.55, -4.93, dk, add)
def solaire(z0, z1, x0, x1, y_):
    n = 4; X = lambda i: lerp(x0, x1, i / n); add_(nappe('solaire', [[P(X(i), y_(X(i), z) + .007, z) for i in range(n + 1)] for z in vers(z0, z1, .3)], PLEXI), lambda f: f.normal.z)
    for i in range(1, 4): x = lerp(x0, x1, i / 4); ad(filet([(x, y_(x, z) + .0075, z) for z in vers(z0 - .02, z1 + .02, .4)], .0012, ALU, 4))
    for z in vers(z0, z1, .165)[1:-1]: ad(filet([(X(i), y_(X(i), z) + .0075, z) for i in range(n + 1)], .0010, ALU, 4))
solaire(3.35, 2.15, .04, .30, toit)
# ---------- écrans, main courante ----------
XP, le, he, pas_ = 0., .165, .135, .18; ZEC = 4.64; YP = toit(0, 4.6) + .115; add(boite('boitier', XP - pas_ * 1.5 - .016, XP + pas_ * 1.5 + .016, YP - he / 2 - .040, YP + he / 2 + .020, ZEC - .10, ZEC - .004, CARB, .014, 2)); [add(boite('ecran', XP + (i - 1) * pas_ - le / 2 - .006, XP + (i - 1) * pas_ + le / 2 + .006, YP - he / 2 - .006, YP + he / 2 + .006, ZEC - .02, ZEC - .001, NOIR, .004, 1)) for i in range(3)]
ad(tige('main', [(.80, toit(.80, 4.4) - .01, 4.42), (.80, toit(.80, 4.4) + .09, 4.42), (.80, toit(.80, 3.0) + .09, 3.0), (.80, toit(.80, 3.0) - .01, 3.0)], .013, CARB, 8, .06, 5))
# ---------- bout-dehors ----------
yb = dk(0, -10.0); add(tige('bout-dehors', [(0, yb - .02, -9.2), (0, yb + .08, -10.5), (0, yb + .16, -12.65)], .080, CARB, 14, .5, 5)); add(tournee('embout', [(.082, 0), (.088, .02), (.088, .12), (.06, .15), (0, .15)][::-1], ALU, (0, yb + .165, -12.76), 'z', 16)); add(boite('selle', -.15, .15, yb - .10, yb + .06, -10.45, -10.15, CARB, .04, 3)); add(tige('sous-barbe', [(0, yb + .10, -12.6), (0, .50, zb - .03)], .008, NOIR, 6))
ad(tige('sous-barbe', [(0, yb + .15, -12.6), (XF - .02, yt(-8.6) - .02, -8.6)], .006, NOIR, 6)); add(boite('ferrure', -.012, .012, .42, .58, zb - .05, zb + .06, INOX, .003, 1)); add(tournee('embase', [(.075, 0), (.075, .012), (.045, .03), (.030, .10), (0, .10)], INOX, (0, dk(0, -9.7), -9.7), 'y', 18))
# ---------- balcons, filières ----------
HF = .62; by = lambda z: dk(H(z) - .08, z); xe = lambda z: H(z) - .080
ad(tige('balcon', [(xe(-9.0), by(-9.0) - .01, -9.0), (xe(-9.0) + .01, by(-9.0) + HF, -9.05), (.24, by(-10.2) + HF + .03, -10.22)], .0165, CARB, 9, .10, 6)); ad(tige('balcon', [(.24, by(-10.2) + HF + .03, -10.22), (.20, by(-10.0) - .01, -10.0)], .0150, CARB, 8)); FEU = [.24, by(-10.2) + HF + .065, -10.21]; ad(boite('feu', FEU[0] - .030, FEU[0] + .030, FEU[1] - .035, FEU[1] + .035, FEU[2] - .004, FEU[2] + .05, NOIR, .010, 2))
zc = [8.75, 9.95]; [ad(tige('chandelier', [(xe(z), by(z) - .01, z), (xe(z) + .02, by(z) + HF, z)], .0140, CARB, 8)) for z in zc]; [ad(tige('filiere', [(xe(zc[0]) + .02 * k, by(zc[0]) + HF * k, zc[0]), (xe(zc[1]) + .02 * k, by(zc[1]) + HF * k, zc[1])], .0045, NOIR, 5)) for k in (1, .53)]; ad(tige('balcon', [(xe(zc[1]) + .02, by(zc[1]) + HF, zc[1]), (.42, by(10.1) + HF, 10.14), (.42, by(10.1) - .01, 10.14)], .0165, CARB, 9, .10, 6))
# ---------- mâtereau d'antennes ----------
xm, zm, ya = -.42, 9.55, 3.35; add(tige('mat', [(xm, dk(xm, zm) - .02, zm), (xm, ya, zm + .05)], .026, CARB, 10)); add(tige('traverse', [(xm - .30, ya, zm + .05), (xm + .30, ya, zm + .05)], .018, CARB, 8)); add(tournee('dome', [(.15, 0), (.165, .03), (.165, .13), (.14, .21), (.09, .26), (0, .28)], GEL, (xm - .26, ya + .02, zm + .05), 'y', 18)); add(tournee('gps', [(.045, 0), (.050, .02), (.040, .05), (0, .06)], GEL, (xm + .26, ya + .02, zm + .05), 'y', 12)); add(tournee('antenne', [(.008, 0), (.005, 1.0), (0, 1.01)], NOIR, (xm, ya, zm + .05), 'y', 6)); POUPE = [xm, ya - .05, zm + .095]; add(tournee('feu', [(.016, -.02), (.024, -.015), (.024, .035), (.016, .04)], NOIR, (xm, ya - .06, zm + .07), 'y', 10))
# ---------- pied de mât, cadènes, winchs ----------
mz = -1.0; ym = bras(0, True)[1] + bras(0, True)[4] / 2; add(boite('emplanture', -.24, .24, ym - .10, ym + .07, mz - .34, mz + .34, CARB, .05, 3)); YM = ym + .07
ad(boite('cadene', XF - .035, XF + .035, yt(1.6) - .05, yt(1.6) + .10, 1.45, 1.75, CARB, .02, 2)); ad(boite('cadene', XF - .03, XF + .03, yt(7.6) - .05, yt(7.6) + .08, 7.5, 7.7, CARB, .02, 2)); [ad(tournee('platine', [(.11, -.01), (.11, .012), (.07, .03), (0, .03)], INOX, (XF, yt(z), z), 'y', 16)) for z in (1.6, 7.6)]
for z, x in ((-8.9, H(-8.9) - .16), (9.55, .60)): taquet((x, dk(x, z) + .001, z), .24, 1.7, ad, INOX)
for z in (8.5, -7.6): taquet((XF, yt(z) - .004, z), .24, 1.7, ad, INOX)
XR = .82; rail_long(lambda z: XR, lambda z: dk(XR, z) + .001, -.10, 1.05, 6); avale(XR, dk(XR, .55), .55, ad, 1.7); CAR = [XR, round(dk(XR, .55) + .115, 3)]
# ---------- piano, sur l'arrière de la casquette ----------
px, pz, pk = .50, 4.18, 1.2; ad(tournee('semelle', [(.125, -.05), (.125, .002), (.118, .0045), (0, .0045)], GEL, (px, toit(px, pz), pz), 'y', 26)); zq = pz - .42 * pk; XM, ZM, PM, XV, ZV, PV = .20, -.62, .040, .44, 1.45, .036; corps_piano = [XM, ZM, PM, XV, ZV, PV, round(zq, 4)]; Yr = toit
for i in range(4): x = XM + (i - 1.5) * PM; poulie((x, dk(x, -.05) + .044, -.05), .026, 'x', 1.1, NOIR, ad)
ad(boite('organiseur', XV - .088, XV + .088, Yr(XV + .08, ZV) - .010, Yr(XV + .08, ZV) + .006, ZV - .038, ZV + .038, NOIR, .003, 1)); [ad(tournee('rea', [(.022, .004), (.022, .009), (.017, .013), (.017, .019), (.022, .023), (.022, .027), (0, .027)], NOIR, (XV + (i - 1.5) * PV, Yr(XV, ZV) - .002, ZV), 'y', 12)) for i in range(4)]; ad(boite('couvercle', XV - .088, XV + .088, Yr(XV, ZV) + .026, Yr(XV, ZV) + .031, ZV - .036, ZV + .036, NOIR, .002, 1))
ad(boite('platine', px - .115, px + .110, Yr(px, zq) - .03, Yr(px, zq) + .006, zq - .10, zq + .10, INOX, .004, 1))
for i in range(4): x = px - .085 + i * .055; y = Yr(px, zq) + .004; ad(boite('bloqueur', x - .021, x + .021, y, y + .052, zq - .088, zq + .088, NOIR, .010, 2)); ad(tournee('axe', [(.006, -.024), (.006, .024)], INOX, (x, y + .034, zq - .02), 'x', 8))
# ---------- dérive, puits des foils ----------
def aile(nom, S, mat, n=16):
    """Aile : sections (centre, corde, épaisseur, axe de l'épaisseur). La corde suit l'axe du bateau, bord d'attaque vers l'avant."""
    R = []
    for c, co, ep, nn in S:
        r_ = []
        for j in range(n): a = 2 * math.pi * j / n; u = (1 - math.cos(a)) / 2; e = ep * co * 2.6 * (.2969 * math.sqrt(u) - .126 * u - .3516 * u * u + .2843 * u ** 3 - .1036 * u ** 4) * (1 if a <= math.pi else -1); r_.append(P(*(Vector(c) + Vector((0, 0, (u - .4) * co)) + Vector(nn) * e)))
        R.append(r_)
    return anneaux(nom, R, mat, 50)
X_ = (1, 0, 0); add(aile('derive', [((0, -.40, .30), 1.0, .11, X_), ((0, -2.0, .36), .95, .11, X_), ((0, -3.6, .46), .82, .11, X_), ((0, -4.35, .54), .62, .11, X_), ((0, -4.5, .58), .30, .10, X_)], CARB)); add(boite('fourreau', -.10, .10, dk(0, .0) - .02, dk(0, 0) + .05, -.12, .06, CARB, .02, 2))
RF, CX, CY, ZFO = 2.9, XF - 2.9, .92, -3.35                                         # foil : un arc de cercle, qui coulisse en tournant autour de son centre
ad(anneaux('puits', [[P(CX + (RF + .13 * k * math.cos(a)) , yt(ZFO) + h, ZFO + .40 * k * math.sin(a)) for a in [2 * math.pi * j / 18 for j in range(18)]] for k, h in ((1.15, -.04), (1.12, .035), (1.0, .055), (.85, .05), (.80, -.02))], CARB, 40, (False, False)))
FIN = {'maillon', 'rea', 'joue', 'embase', 'tete', 'poignee', 'bloqueur', 'charniere', 'axe', 'patte', 'organiseur', 'couvercle', 'ressort', 'butee', 'chape', 'goupille', 'vis', 'gps', 'lacage', 'poing', 'bras_m', 'chariot', 'piton'}; ALURE = [o for o in demi if o.name.startswith('filet') and o.data.materials and o.data.materials[0] == ALU]
for o in ALURE: o.name = 'vis'
tout_ = finir(); f_ = [o for o in tout_ if o.name.split('.')[0] in FIN]; detail = assembler(f_, 'detail', 0); corps = assembler([o for o in tout_ if o not in f_], 'trimaran', 0)
for k, v in dict(feu=FEU, poupe=POUPE, piano=corps_piano, ecrans=[round(q, 4) for q in (XP, YP, ZEC, pas_, le, he)], rail_gv=RL, car=CAR, mat=round(YM, 3), pivot=[0, 2.02, 9.62], pivot_f=[XF, .62, 8.7], moulins=[round(FL + .80, 3), 5.85, 6.95], foil_c=[CX, CY, ZFO]).items(): corps[k] = v
tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons); print('triangles du corps', tri(corps), 'coque', tri(coque), 'détail', tri(detail), 'YM', round(YM, 3), 'car', CAR)
# ---------- pièces mobiles ----------
pieces.clear(); demi.clear(); arc = lambda a, co, ep: ((CX + RF * math.cos(a), CY + RF * math.sin(a), ZFO), co, ep, (math.cos(a), math.sin(a), 0)); A_ = [math.radians(d) for d in (22, 10, -4, -14, -24, -34, -42, -48, -51, -52.5)]; add(aile('foil', [arc(a, c, .115) for a, c in zip(A_[:6], (.62, .62, .62, .61, .58, .53))], CARB)); add(aile('bout', [arc(a, c, .115) for a, c in zip(A_[5:], (.53, .46, .38, .29, .14))], JAUNE := simple('bouee', (.85, .47, .02), .4, .3))); foil = assembler(finir(), 'foil'); foil.data.transform(Matrix.Translation(-P(CX, CY, 0)))
pieces.clear(); demi.clear(); add(aile('pelle', [((0, -.62, .02), .44, .13, X_), ((0, -1.6, .03), .42, .12, X_), ((0, -2.6, .07), .34, .12, X_), ((0, -3.3, .13), .20, .11, X_), ((0, -3.38, .15), .10, .10, X_)], CARB)); add(tige('meche', [(0, .06, -.02), (0, -.80, -.02)], .042, ALU, 10)); add(boite('tete', -.05, .05, .0, .09, -.16, .10, CARB, .02, 2)); add(tige('barre', [(0, .055, -.06), (0, .075, -1.0), (0, .05, -2.0)], .026, CARB, 10, .3, 4)); add(boite('chape', -.09, .09, -.60, -.44, -.16, .14, CARB, .03, 2)); safran = assembler(finir(), 'safran')
pieces.clear(); demi.clear(); add(aile('pelle_f', [((0, .10, .02), .38, .13, X_), ((0, -.8, .02), .38, .13, X_), ((0, -1.6, .06), .30, .12, X_), ((0, -2.1, .11), .18, .11, X_), ((0, -2.17, .13), .09, .10, X_)], CARB)); safran_f = assembler(finir(), 'safran_f')
pieces.clear(); demi.clear(); add(tournee('axe', [(.024, -.22), (.024, .22)], INOX, (0, 0, 0), 'x', 12))                                           # manivelles du moulin : deux bras opposés
for s in (-1, 1): add(tige('bras_m', [(s * .215, 0, 0), (s * .225, s * .21, 0)], .016, CARB, 8)); add(tournee('poing', [(.019, 0), (.025, .02), (.025, .125), (.017, .145), (0, .145)] if s > 0 else [(0, -.145), (.017, -.145), (.025, -.125), (.025, -.02), (.019, 0)], NOIR, (s * .230, s * .21, 0), 'x', 12))
moulin = assembler(finir(), 'moulin')
pieces.clear(); demi.clear(); ph = .078; add(boite('chariot', -.070, .070, -ph + .010, -ph + .036, -.026, .026, ALU, .006, 2)); add(tournee('ressort', [(.012, 0), (.014, .005), (.012, .010), (.014, .015), (.012, .020)], INOX, (0, -ph + .036, 0), 'y', 12)); poulie((0, -.006, 0), .032, 'x', 1.5, NOIR, add); [poulie((s * .076, -ph + .030, 0), .014, 'x', .8, NOIR, add) for s in (-1, 1)]; chariot = assembler(finir(), 'chariot'); chariot.data.transform(Matrix.Scale(ke, 4))
mob = [foil, safran, safran_f, moulin, chariot]; objs = [corps, coque, detail, *mob]; print('mobiles', {o.name: tri(o) for o in mob})
if len(ARG) < 2: ombrer(corps, .8, 48, .13, [coque], .02); ombrer(coque, .8, 16, .4, [corps]); [ombrer(o, .3, 16, .4) for o in mob]; ombrer(detail, .25, 24, .25, [corps, coque])
if ARG:
    from mathutils import Matrix as M_; coque.data.materials[0] = simple('blanc', (.80, .81, .80), .22, .6); add(tournee('mat', [(.2, 0), (.2, 9)], CARB, (0, YM, mz), 'y', 16)); add(boite('mer', -60, 60, -.02, 0, -60, 60, simple('mer', (.02, .07, .10), .12), 0)); safran.location = P(0, 2.02, 9.62)
    for s in (1, -1):
        q = foil.copy(); q.data = foil.data.copy(); q.data.transform(M_.Translation(P(CX, CY, 0)) @ M_.Rotation(math.radians(-45 if s < 0 else 0), 4, 'Y')); q.data.transform(M_.Scale(s, 4, (1, 0, 0))); bpy.context.scene.collection.objects.link(q); s < 0 and q.data.flip_normals(); q = safran_f.copy(); q.location = P(s * XF, .62, 8.7); bpy.context.scene.collection.objects.link(q)
    foil.hide_render = safran_f.hide_render = chariot.hide_render = True; moulin.location = P(0, FL + .80, 5.85); v_ = [((12, 8, 22), (0, 1.0, 1)), ((-14, 5, -19), (0, 1.0, -2)), ((0, 26, 4), (0, 0, 0)), ((1.45, 2.95, 7.6), (-.5, 1.9, -2)), ((4.2, 5.2, 10.8), (-.3, 1.6, 5.6)), ((0, 2.85, 7.9), (0, 1.8, 3)), ((-5.6, 3.2, 1.5), (0, 1.7, 4.8)), ((-3, 3.4, 14), (0, 1.4, 8))]; rendre(ARG[0], v_ if len(ARG) < 3 else [v_[int(ARG[2])]], (900, 560), 10 if len(ARG) > 1 else 24, 26)
exporter(objs, os.path.join(SORTIES, 'trimaran.glb'))
