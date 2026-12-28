"""Grands voiliers classiques : ketch de 14,20 m et goélette de 18,40 m. python3 blender/voilier.py ketch|goelette [rendu.jpg [vite]] -> blender/sorties/<nom>.glb
Pont latté qui suit la coque, rouf à hublots, descente, cockpit, accastillage. ketch | goelette : ce qui ne bouge pas ; chariot, ancre, roue : à part, le jeu les place.
Mêmes formules que src/phys.js (halfB, sheerB) et deckProf, cabW dans src/scene.js. Tout est à tribord (x > 0), finir() recopie à bâbord."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from accastillage import *
ID = sys.argv[1]; GO = ID == 'goelette'; ARG = sys.argv[2:]; VERNIS = simple('vernis', (.20, .062, .020), .14, 1); CORDE = simple('corde', (.55, .50, .40), .85)
D = dict(ketch=dict(b=2.12, tr=.34, L=14.2, fb=(1.42, 1.95), co=(.2, .4, .9, 1.36), cb=(.402, .77, .55, .36), ab=(.02, .17, .3), mats=[(-2.35, 18.6, 2.3, 18), (4.3, 12.7, 1.7, 12.7 * .93)], carz=-.95, win=(.56, 2.95), piano=(.5, .86, 1.25), tv=[('gv', .60, .75), ('art', 6.60, .6)]),
         goelette=dict(b=2.42, tr=.42, L=18.4, fb=(1.5, 2.3), co=(.08, .25, .95, 1.42), cb=(.29, .56, .42, .34), ab=None, mats=[(-3.9, 17.2, 2.2, 17.2 * .93), (1.35, 20.4, 2.0, 20.4 * .93)], carz=-4.1, win=(.56, 5.95), piano=(.62, 3.15, 1.25), tv=[('gv', 7.60, 1.0), ('mis', .15, .8)]))[ID]
b, trr, L, (FB0, FB1), (c0, c1, FL, SE), (k0, k1, r0, r1) = D['b'], D['tr'], D['L'], D['fb'], D['co'], D['cb']; zs, zb = L * .484, L * .484 - L; T = lambda z: (zs - z) / L; Z = lambda t: zs - L * t; WZ = 6.42 if GO else 3.18
def B_(z): t = min(1, max(0, T(z))); return b * (max(0, 1 - ((t - .38) / .62) ** 2.2) ** .8 if t > .38 else 1 - trr * ((.38 - t) / .38) ** 2)
H = lambda z: .985 * B_(z); SH = lambda z: FB0 + (FB1 - FB0) * T(z) ** 2
def pont_y(x, z): h = max(.02, H(z)); return SH(z) + .043 * b * min(1, h / .8) * (1 - min(1, abs(x) / h) ** 2)
def cabW(z): t = T(z); return max(.02, min(B_(z) - .42, b * .66) * (1 - .35 * lis(k1 - .2, k1, t) if t > .5 else 1))
wc = lambda z: H(z) - .42                                                       # bord extérieur de l'hiloire
# ---------- outils : contours arrondis emboîtés, bois veiné ----------
def contour(w, zf, za, rf, ra, bouts_, ns=14, nc=6):
    """Demi-contour vu de dessus, de l'axe avant à l'axe arrière. bouts_ : abscisses fixes le long des petits côtés."""
    xf, xa = w(zf + rf) - rf, w(za - ra) - ra; kf = min(1, (xf - .02) / max(bouts_[-1], .01)); o = [(x * kf, zf) for x in bouts_] + [(xf + rf * math.sin(i / nc * math.pi / 2), zf + rf * (1 - math.cos(i / nc * math.pi / 2))) for i in range(nc)]
    o += [(w(z), z) for z in (lerp(zf + rf, za - ra, i / ns) for i in range(ns + 1))]; return o + [(xa + ra * math.cos(i / nc * math.pi / 2), za - ra + ra * math.sin(i / nc * math.pi / 2)) for i in range(1, nc + 1)] + [(x, za) for x in bouts_[::-1]]
def nappe_uv(nom, R, mat, U=None, trou=None):
    o = nappe(nom, R, mat, trou)
    if U: l = o.data.uv_layers.new(name='UVMap'); u = [q for r in U for q in r]; [l.data.__getitem__(li).__setattr__('uv', u[vi]) for p in o.data.polygons for li, vi in zip(p.loop_indices, p.vertices)]
    return o
def long_de(R): return [[sum((r[i] - r[i - 1]).length for i in range(1, j + 1)) for j in range(len(r))] for r in R]
def veiner(o, g=0, u0=.06, e=.86):
    """Fil du bois le long de l'axe g du jeu (0 : x, 1 : y, 2 : z), une seule latte de la texture par pièce."""
    f = lambda c: (c.x, c.z, -c.y); V = [f(v.co) for v in o.data.vertices]; m = [(min(v[i] for v in V), max(v[i] for v in V)) for i in range(3)]; l = o.data.uv_layers.get('UVMap') or o.data.uv_layers.new(name='UVMap'); d = random.Random(len(V) + int(m[0][0] * 1e4)).random()
    for p in o.data.polygons:
        n = f(p.normal); a = min((i for i in range(3) if i != g), key=lambda i: abs(n[i]))
        for li, vi in zip(p.loop_indices, p.vertices): v = V[vi]; l.data[li].uv = ((u0 + e * (v[a] - m[a][0]) / max(.02, m[a][1] - m[a][0])) / 8, v[g] / TV + d)
    return o
def planche(nom, x0, x1, y0, y1, z0, z1, g=0, r=.004, mat=None): return veiner(boite(nom, x0, x1, y0, y1, z0, z1, mat or VERNIS, r, 1), g)
# ---------- roufs ----------
class Rouf:
    """Caisse de rouf : parois un peu penchées, toit bombé, angles ronds. r(z) : hauteur au-dessus du livet."""
    def __init__(s, w, zf, za, r, paroi, bouts_, rf=.32, ra=.12, trou=None):
        s.w, s.r, s.zf, s.za, s.lean, s.re = w, r, zf, za, .07, .05; we = lambda z: w(z) - .12; s.top = lambda x, z: SH(z) + r(z) + .09 * (1 - min(1, abs(x) / we(z)) ** 2); K = []
        for d, q in ((0, 0), (.035, .5), (.07, 1)): K.append((d, 0, d, lambda x, z, q=q: lerp(pont_y(x, z) - .014, s.top(x, z) - s.re, q)))
        for a in (30, 60, 90): c, i = math.cos(math.radians(a)), math.sin(math.radians(a)); K.append((.07 + s.re * (1 - c), s.re * (1 - c), .07 + s.re * (1 - c), lambda x, z, i=i: s.top(x, z) - s.re + s.re * i))
        R = [[P(x, y(x, z), z) for x, z in contour(lambda z: w(z) - d, zf + df, za - da, max(.03, rf - d), max(.03, ra - d * .6), bouts_)] for d, da, df, y in K]; M = long_de(R)
        s.mur = nappe_uv('mur', R[:4], paroi, [[((.06 + .86 * i / 3) / 8, l / TV) for l in M[i]] for i in range(4)], trou); add_(s.mur, lambda f: f.normal.x + f.normal.z * .1 + abs(f.normal.y) * 0)
        C = [(q_.x, -q_.y) for q_ in R[-1]]; s.toit = nappe('toit', R[3:] + [[P(x * q, s.top(x * q, z), z) for x, z in C] for q in (.92, .78, .62, .46, .30, .15, 0)], GEL); souder(s.toit); tourner(s.toit, lambda f: f.normal.z); ad(s.toit); s.m = Moule(s.toit, SKID)
        yf = lambda x, z: s.top(x, z) - s.re - .010; G = contour(lambda z: w(z) - .066, zf + .066, za, .27, .10, bouts_, 14, 4); C = [Vector((x, yf(x, z), z)) for x, z in G]; ad(filet(C, .016, VERNIS if paroi is not VERNIS else TECK))                       # filet de bois sous le toit
    def paroi(s, z, y, off=0): a, c = pont_y(s.w(z), z) - .014, s.top(s.w(z), z) - s.re; q = (y - a) / (c - a); return P(s.w(z) - .07 * q + off, y + off * .2, z)
    def hublot(s, z, a, c, dy=.5):
        ya, yc = pont_y(s.w(z), z), s.top(s.w(z), z) - s.re; y0 = lerp(ya, yc, dy); n = 10 if a else 12
        def bord(e, off): return [s.paroi(z + (a if math.cos(t) > 0 else -a) + (c + e) * math.cos(t), y0 + (c + e) * math.sin(t), off) for t in [math.pi * (k + .5) / n for k in range(2 * n)]]
        o = anneaux('hublot', [bord(e, f) for e, f in ((.026, -.004), (.026, .010), (.020, .015), (.006, .015), (0, .010), (0, .001))], INOX, 40, (False, False)); ad(o); ad(tourner(anneaux('verre', [bord(.002, .003), bord(-.008, .0055)], PLEXI, 50, (False, True)), lambda f: f.normal.x))
        for k in range(6): t = math.pi * (k + .5) / 3; q = s.paroi(z + (a if math.cos(t) > 0 else -a) + (c + .013) * math.cos(t), y0 + (c + .013) * math.sin(t), .015); ad(tournee('vis', [(.0045, 0), (.003, .002), (0, .0024)], INOX, (q.x, q.z, -q.y), 'x', 6))
def add_(o, juste): tourner(o, juste); ad(o); return o
def filet(C, r, mat, K=6):
    o = objet('filet', tube('filet', C_ := [P(*c) for c in C], r, K, .1), mat, True, 60); l = o.data.uv_layers.get('UVMap') or o.data.uv_layers.new(name='UVMap'); return tourner(o, lambda q: q.normal.dot(q.calc_center_median() - min(C_, key=lambda p: (p - q.calc_center_median()).length)))
rr = lambda z: lerp(r0, r1, min(1, max(0, (T(z) - k0) / (k1 - k0)))); ZA, ZAV = (Z(k0), Z(k1)) if GO else (1.185, Z(k1)); WO = .32; BX = [0, .16, WO, WO + .006, .52, .78]; SILL = pont_y(0, Z(D['co'][1])) + .012 if GO else SE + .06
nb = len(contour(cabW, ZAV, ZA, .3, .1, BX)); POR = {nb - 1 - j for j in range(3)}                                                  # faces de la descente, au milieu de la cloison arrière
rouf = Rouf(cabW, ZAV, ZA, rr, VERNIS if GO else GEL, BX, trou=None if GO else (lambda i, j: i < 2 and j + 1 in POR or i < 2 and j in POR and j + 1 in POR))
if not GO: zz0, zz1 = Z(D['ab'][1]), Z(D['ab'][0]); abri = Rouf(cabW, zz0, zz1, lambda z: D['ab'][2], GEL, BX, .26, .14)
# ---------- cockpit : hiloire, bancs, plancher ----------
ZC0, ZC1 = Z(c1), Z(c0); BC = [0, .16, WO, WO + .006, .45]; s_ = lambda o: (lambda x, z: SH(z) + o); y_ = lambda y: (lambda x, z: y)
HI = [(0, lambda x, z: pont_y(x, z) - .014), (.004, s_(.12)), (.010, s_(.205)), (.018, s_(.226)), (.030, s_(.237)), (.046, s_(.241)), (.174, s_(.241)), (.194, s_(.237)), (.208, s_(.226)), (.216, s_(.205)), (.228, s_(.08)), (.244, y_(SE + .034)), (.252, y_(SE + .012)), (.275, y_(SE))]
BA = [(.275, .275, SE), (.48, .277, SE - .004), (.695, .279, SE - .010), (.712, .281, SE - .016), (.722, .286, SE - .030), (.727, .290, SE - .06), (.735, .297, FL + .05), (.745, .302, FL + .02), (.765, .315, FL + .004), (.79, .335, FL)]
def tour_c(dx, dz, R, y): return [P(x, min(y(x, z), SILL) if x <= WO + .001 and z < ZC0 + .5 else y(x, z), z) for x, z in contour(lambda z: wc(z) - dx, ZC0 + dz, ZC1 - dz, R, R, BC, 12)]
Rh = [tour_c(d, d, max(.05, .25 - d), y) for d, y in HI]; Rb = [tour_c(dx, dz, .05, y_(y)) for dx, dz, y in BA]; Rb += [[P(q.x * k, q.z, -q.y) for q in Rb[-1]] for k in (.66, .33, 0)]; M = long_de(Rh); ihaut = lambda f: f.normal.z + .02
hil = nappe_uv('hiloire', Rh, VERNIS if GO else GEL, [[((.06 + .86 * (i % 7) / 6.5) / 8, l / TV) for l in M[i]] for i in range(len(Rh))]); souder(hil); add_(hil, ihaut); banc = nappe_uv('bancs', Rb, GEL); souder(banc); add_(banc, ihaut)
def fondre(objs):
    v, f = [], []
    for o in objs: k = len(v); v += [q.co.copy() for q in o.data.vertices]; f += [tuple(k + a for a in p.vertices) for p in o.data.polygons]
    return objet('tout', maille('tout', v, f), GEL)
tout = fondre([banc]); mc = Moule(tout, SKID); bpy.data.objects.remove(tout); za, zf = ZC1 - .31, ZC0 + .31; n = 4
for k in range(n): u = (za - zf) / n; [ad(o) for o in lattes(mc.plaque, f'banc{k}', lambda z: wc(z) - .706, lambda z: wc(z) - .285, zf + u * k + (.004 if k else 0), zf + u * (k + 1), 1)]; ad(tournee('anneau', [(.026, 0), (.026, .003), (.020, .004), (.018, .001), (0, .001)], INOX, (wc(zf + u * (k + .5)) - .62, mc.sol(wc(zf + u * (k + .5)) - .62, zf + u * (k + .5)) + .0083, zf + u * (k + .5)), 'y', 14))
[ad(o) for o in lattes(mc.plaque, 'fond', lambda z: 0, lambda z: wc(z) - .80, ZC0 + .345, ZC1 - .345)]
if not GO:                                                                        # chapeau de teck sur l'hiloire, de part et d'autre du winch
    for a, c in ((ZC0 + .32, D['win'][1] - .22), (D['win'][1] + .22, ZC1 - .30)): zz = pas(a, c); ad(bois('chapeau', [[P(wc(z) - d, SH(z) + y, z) for d, y in ((.040, .238), (.036, .252), (.046, .258), (.174, .258), (.184, .252), (.180, .238))] for z in zz], TECK))
xw = lambda z: B_(z) - D['win'][0]; zw = D['win'][1]; ad(tournee('console', [(.075, -.10), (.118, -.045), (.126, -.030), (.126, -.002), (.120, .0035), (0, .0035)], VERNIS if GO else GEL, (xw(zw), SH(zw) + .241, zw), 'y', 26))
# ---------- pont latté : les lattes suivent le livet ----------
def bande(z0, z1, xi, d=0):
    zz = vers(z1, z0, .32); X = lambda z: [lerp(H(z) - min(.11, H(z) * .5), max(0, min(xi(z), H(z) - .16)), i / 7) for i in range(8)]; o = nappe_uv('pont', [[P(x, pont_y(x, z), z) for x in X(z)] for z in zz], TECK, [[((H(z) - x) / TU, -z / TV) for x in X(z)] for z in zz]); add_(o, lambda f: f.normal.z)
nul, sous = (lambda z: 0), (lambda w: lambda z: w(z) - .10); trous = [(ZAV + .10, ZA - .05, sous(cabW)), (ZC0 + .10, ZC1 - .10, sous(wc))] + ([] if GO else [(zz0 + .10, zz1 - .07, sous(cabW))]); q = Z(.9965)
for a, c, w in trous: bande(q, a, nul); bande(a, c, w); q = c
bande(q, zs, nul); zl = vers(zs, Z(.90), .22) + [Z(t) for t in (.93, .955, .975, .988, .9965)]; pl = lambda z: min(.11, H(z) * .5)
add_(nappe_uv('platbord', [[P(H(z) + .012 - pl(z) * i / 2 - .006 * i, pont_y(H(z) - pl(z) * i / 2, z) + .0012, z) for i in range(3)] for z in zl], TECK, [[((.12 + .32 * i) / 8, -z / TV + .3) for i in range(3)] for z in zl]), lambda f: f.normal.z)
add_(nappe_uv('joint', [[P(H(z) - pl(z) + dx, pont_y(H(z) - pl(z), z) + .0018, z) for dx in (.004, -.004)] for z in zl], NOIR), lambda f: f.normal.z); zf_ = [z for z in zl if z < ZAV - .02]; lf = lambda z: min(.10, H(z) * .45)
add_(nappe_uv('faux_etambot', [[P(lf(z) * i, pont_y(lf(z) * i, z) + .0024, z) for i in range(2)] for z in zf_], TECK, [[((.12 + .7 * i) / 8, -z / TV + .7) for i in range(2)] for z in zf_]), lambda f: f.normal.z); add_(nappe_uv('joint', [[P(lf(z) + dx, pont_y(lf(z), z) + .0030, z) for dx in (.004, -.004)] for z in zf_], NOIR), lambda f: f.normal.z)
# ---------- tour du pont : liston de teck (ketch) ou pavois à lisse vernie (goélette) ----------
def long_bord(nom, S, mat): ad(bois(nom, [[P(max(.001, B_(z) + dx), SH(z) + dy, z) for dx, dy in S] for z in zl], mat, .10))
XT = B_(zs); arc_ = lambda x: pont_y(x, zs) - SH(zs); xx = [XT * i / 6 for i in range(7)]; add_(nappe_uv('tableau', [[P(x, SH(zs) - .012, zs + .004) for x in xx], [P(x, SH(zs) + arc_(x) + .004, zs + .004) for x in xx]], VERNIS if GO else TECK, [[((.1 + .8 * i) / 8, x / TV) for x in xx] for i in range(2)]), lambda f: -f.normal.y)
def travers(nom, S, mat): ad(bois(nom, [[P(min(x, XT + .02), SH(zs) + arc_(x) + dy, zs + dx) for dx, dy in S] for x in xx[:-1] + [XT + .012]], mat, .10))
if GO:
    PV = .205; pav = [(-.040, -.012), (.006, -.034), (.012, -.030), (.018, PV), (-.026, PV)]; lis_ = [(-.066, PV - .002), (.040, PV - .002), (.050, PV + .010), (.050, PV + .024), (.038, PV + .034), (-.062, PV + .034), (-.074, PV + .024), (-.074, PV + .010)]
    ad(anneaux('pavois', [[P(max(.001, B_(z) + dx), SH(z) + dy, z) for dx, dy in pav] for z in zl], GEL, 40)); long_bord('lisse', lis_, VERNIS); ad(anneaux('pavois', [[P(min(x, XT + .01), SH(zs) + arc_(x) * (dy < .1) + dy, zs + dx) for dx, dy in pav] for x in xx], GEL, 40)); ad(bois('lisse', [[P(x, SH(zs) + dy, zs + dx) for dx, dy in lis_] for x in xx[:-1] + [XT + .03]], VERNIS, .10))
    for z in vers(zs - .5, Z(.95), .95): ad(boite('jambette', B_(z) - .085, B_(z) - .034, pont_y(B_(z) - .06, z) - .01, SH(z) + PV, z - .028, z + .028, GEL, .008, 1))
else: PV = .062; S = [(-.046, -.004), (.006, -.004), (.013, .010), (.011, .048), (.002, PV), (-.032, PV), (-.042, .050)]; long_bord('liston', S, TECK); travers('liston', S, TECK)
# capuchon d'étrave : les deux bords s'y rejoignent
zE = Z(.9965); wE, hE = (B_(zE) + .034, SH(zb) + PV + .040) if GO else (B_(zE) + .020, SH(zb) + PV + .012); add(planche('capuchon', -wE, wE, SH(zb) - .03, hE, zb - .035, zE + .055, 1, .016, VERNIS if GO else TECK))
# ---------- chandeliers, filières, balcons ----------
yh = .035 if GO else 0; HF = .66 if GO else .62; base = lambda z: SH(z) + PV + yh; xc = lambda z: B_(z) - .022; n_ = round(L / 1.6); zc = [Z(t) for t in [lerp(.055, .925 if not GO else .955, i / n_) for i in range(n_ + 1)]]
for z in zc[1:]: ad(tige('chandelier', [(xc(z), base(z) - .01, z), (xc(z), SH(z) + HF, z)], .0125, INOX, 8)); ad(tournee('embase', [(.034, 0), (.034, .006), (.019, .012), (.017, .060), (.013, .064)], INOX, (xc(z), base(z), z), 'y', 10)); ad(tournee('tete', [(.0125, -.004), (.0165, 0), (.0165, .014), (.010, .022), (0, .024)], INOX, (xc(z), SH(z) + HF, z), 'y', 8))
for h in (HF, HF * .53): [ad(tige('filiere', [(xc(p), SH(p) + h, p), (xc(q), SH(q) + h, q)], .0036, INOX, 5)) for p, q in zip(zc, zc[1:])]
za_, zq = zc[0], zs - .05; xq = B_(zs) - .05
for h, r in ((HF, .0145), (HF * .53, .011)): ad(tige('balcon', [(0, SH(zs) + h, zq), (xq - .02, SH(zs) + h, zq), (xc(za_), SH(za_) + h, za_)], r, INOX, 9, .16, 7))
for x, z in ((xc(za_), za_), (xq - .04, zq), (xq * .42, zq)): ad(tige('pied', [(x, SH(z) + PV + yh - .01, z), (x, SH(z) + HF, z)], .0135, INOX, 9)); ad(tournee('embase', [(.034, 0), (.034, .006), (.019, .012), (.017, .04)], INOX, (x, SH(z) + PV + yh, z), 'y', 10))
S1 = SH(zb)
if GO:                                                                            # les filières descendent au bout-dehors
    for h in (HF, HF * .53): ad(tige('filiere', [(xc(zc[-1]), SH(zc[-1]) + h, zc[-1]), (.03, S1 + .42, zb - 1.38)], .0036, INOX, 5))
    add(tournee('cercle', [(.086, -.03), (.096, -.026), (.096, .026), (.086, .03)], INOX, (0, S1 + .275, zb - 1.42), 'z', 18)); add(tournee('cercle', [(.086, -.03), (.096, -.026), (.096, .026), (.086, .03)], INOX, (0, S1 + .02, zb - .22), 'z', 18)); FEU = [.20, SH(Z(.985)) + PV + .09, Z(.985)]; ad(boite('feu', FEU[0] - .030, FEU[0] + .030, FEU[1] - .06, FEU[1] + .03, FEU[2] - .02, FEU[2] + .05, NOIR, .008, 1))
else:
    z = zc[-1]
    for h, r in ((HF, .0145), (HF * .53, .011)): ad(tige('balcon', [(xc(z), SH(z) + h, z), (xc(Z(.975)), SH(z) + h + .02, Z(.975)), (.13, S1 + h, zb - .16), (0, S1 + h, zb - .16)], r, INOX, 9, .14, 7))
    ad(tige('pied', [(xc(Z(.975)), SH(Z(.975)) + PV - .01, Z(.975)), (xc(Z(.975)) - .01, SH(z) + HF + .02, Z(.975))], .0135, INOX, 9)); FEU = [.034, S1 + HF - .055, zb - .185]; add(boite('feu', -.038, .038, S1 + HF - .085, S1 + HF - .022, zb - .180, zb - .135, NOIR, .010, 2))
POUPE = [xq * .42, SH(zs) + HF - .05, zq + .022]; add(tournee('feu', [(.016, -.05), (.024, -.045), (.024, .018), (.016, .022)], NOIR, (POUPE[0], POUPE[1], zq + .01), 'y', 12))
# bouée fer à cheval et son feu
cx, cy, zb_ = -xq * .72, SH(zs) + HF * .56, zq + .06; R = []
for i in range(25): a = math.radians(-58 + 296 * i / 24); u = Vector((math.cos(a), math.sin(a) * 1.12, 0)); c = Vector((cx, cy, zb_)) + u * .185; R.append([P(*(c + u * .062 * k * math.cos(t) + Vector((0, 0, .046 * k * math.sin(t))))) for t in [2 * math.pi * j / 9 for j in range(9)] for k in (1 if 0 < i < 24 else .62,)])
add(anneaux('bouee', R, simple('bouee', (.87, .53, .02), .6), 50))
if not GO:                                                                        # échelle repliée au tableau
    for s in (-1, 1): add(tige('echelle', [(.62 + s * .15, SH(zs) - .28, zs + .085), (.62 + s * .15, SH(zs) + HF - .02, zs + .075)], .0125, INOX, 8)); add(tige('patte', [(.62 + s * .15, SH(zs) - .10, zs + .083), (.62 + s * .15, SH(zs) - .10, zs)], .010, INOX, 6))
    for i in range(4): add(planche('marche', .49, .75, SH(zs) - .20 + .22 * i, SH(zs) - .178 + .22 * i, zs + .055, zs + .110, 0, .005, TECK))
# ---------- descente ----------
ys = pont_y(0, ZA); yt = rouf.top(0, ZA)
if GO:                                                                            # capot de descente surélevé, portes à persiennes
    wx, y1, zq_ = .43, yt + .30, ZA - .95
    for s in (-1, 1): add(planche('joue', *sorted((s * wx, s * (wx - .035))), rouf.top(wx, ZA - .3) - .07, y1 - .01, zq_, ZA + .015, 2))
    add(planche('face', -wx, wx, yt - .05, y1 - .01, zq_, zq_ + .035, 0)); add(boite('fond', -wx + .03, wx - .03, ys - .01, y1 - .02, ZA - .04, ZA - .012, NOIR, .002, 1)); add(planche('seuil', -wx, wx, ys - .012, ys + .045, ZA - .03, ZA + .035, 0)); [add(planche('montant', *sorted((s * wx, s * (wx - .055))), ys + .04, y1 - .01, ZA - .02, ZA + .022, 1)) for s in (-1, 1)]
    for s in (-1, 1):                                                             # deux portes
        a, c = sorted((s * .006, s * .372)); [add(planche('cadre', *q, ZA - .008, ZA + .020, g)) for q, g in (((a, a + .055, ys + .05, y1 - .025), 1), ((c - .055, c, ys + .05, y1 - .025), 1), ((a + .05, c - .05, ys + .05, ys + .11), 0), ((a + .05, c - .05, y1 - .085, y1 - .025), 0))]; n = 9
        for i in range(n): y = lerp(ys + .125, y1 - .10, i / (n - 1)); o = planche('lame', a + .048, c - .048, -.019, .019, -.004, .004, 0, .002); o.data.transform(Matrix.Translation(P(0, y, ZA + .004)) @ Matrix.Rotation(math.radians(38), 4, 'X')); add(o)
        add(tournee('bouton', [(.010, 0), (.010, .012), (.019, .020), (.021, .030), (.012, .040), (0, .042)], INOX, (s * .030, lerp(ys, y1, .55), ZA + .020), 'z', 12))
    R = lambda e, y: [P(sx * (wx + e - (.05 if k else 0) * 0), y, z) for sx, z, k in ((-1, zq_ - .03 - e, 0), (1, zq_ - .03 - e, 0), (1, ZA + .05 + e, 0), (-1, ZA + .05 + e, 0))]; add(planche('panneau', -wx - .02, wx + .02, y1 - .008, y1 + .030, zq_ - .03, ZA + .05, 2, .010)); [add(planche('tasseau', -wx - .015, wx + .015, y1 + .028, y1 + .042, z - .02, z + .02, 0)) for z in (ZA + .02, zq_ + .01)]; add(tige('main', [(-.10, y1 + .028, ZA - .02), (-.10, y1 + .068, ZA - .02), (.10, y1 + .068, ZA - .02), (.10, y1 + .028, ZA - .02)], .009, INOX, 8, .02, 4)); XP, YP, le, he, pas_ = .84, lerp(pont_y(.84, ZA), rouf.top(.84, ZA) - .05, .52), .205, .165, .222
else:
    y0, y1 = SILL - .004, rouf.top(WO, ZA) - rouf.re - .02; co = [P(-WO, y0, ZA), P(WO, y0, ZA), P(WO, y1, ZA), P(-WO, y1, ZA)]; zp = ZA - 1.25; v = [P(x, y, z) for z in (ZA + .002, zp) for x, y in ((-WO, y0 - (.55 if z < ZA else 0)), (WO, y0 - (.55 if z < ZA else 0)), (WO, y1), (-WO, y1))]
    cale = objet('cale', maille('cale', v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]), GEL, False); m = bmesh.new(); m.from_mesh(cale.data); bmesh.ops.subdivide_edges(m, edges=m.edges, cuts=5, use_grid_fill=True); m.to_mesh(cale.data); m.free(); c_ = sum(v, Vector()) / 8; add(tourner(cale, lambda f: (c_ - f.calc_center_median()).dot(f.normal))); veiner(cale, 0)
    for k in range(3): add(planche('marche', -.24, .24, y0 - .10 - .17 * k, y0 - .072 - .17 * k, ZA - .34 - .20 * k, ZA - .10 - .20 * k, 0, .006, TECK))
    for q, g in (((-WO - .05, -WO, y0, y1 + .045), 1), ((WO, WO + .05, y0, y1 + .045), 1), ((-WO, WO, y1, y1 + .045), 0)): add(planche('cadre', *q, ZA - .02, ZA + .026, g))
    add(planche('seuil', -WO, WO, y0 - .004, y0 + .026, ZA - .02, ZC0 + .28, 0, .006, TECK)); add(planche('fermeture', -WO, WO, y0 + .02, y0 + .20, ZA - .006, ZA + .010, 0, .003))
    zt = .46; h = lambda z: rouf.top(0, z)
    for s in (-1, 1): add(planche('glissiere', *sorted((s * .335, s * .372)), rouf.top(.36, .4) - .03, h(.4) + .040, -.42, ZA - .035, 2))
    add(boite('capot', -.330, .330, h(.8) - .02, h(.8) + .034, zt, ZA + .004, PLEXI, .012, 2)); [add(boite('bord', -.336, .336, h(.8) - .016, h(.8) + .040, z - .018, z + .018, ALU, .006, 1)) for z in (ZA - .006, zt + .01)]; add(tige('main', [(-.10, h(.8) + .036, ZA - .06), (-.10, h(.8) + .075, ZA - .06), (.10, h(.8) + .075, ZA - .06), (.10, h(.8) + .036, ZA - .06)], .009, INOX, 8, .02, 4))
    add(boite('garage', -.385, .385, h(0) - .03, h(0) + .072, -.42, zt - .01, GEL, .022, 3)); XP, YP, le, he, pas_ = .735, lerp(SH(ZA) + .241, rouf.top(.73, ZA) - .05, .5), .165, .135, .18
ZE = ZA + .046; add(boite('boitier', XP - pas_ * 1.5 - .016, XP + pas_ * 1.5 + .016, YP - he / 2 - .020, YP + he / 2 + .020, ZA - .03, ZE - .004, NOIR, .014, 2) if not GO else planche('boitier', XP - pas_ * 1.5 - .018, XP + pas_ * 1.5 + .018, YP - he / 2 - .022, YP + he / 2 + .022, ZA - .03, ZE - .004, 0, .010)); [add(boite('ecran', XP + (i - 1) * pas_ - le / 2 - .006, XP + (i - 1) * pas_ + le / 2 + .006, YP - he / 2 - .006, YP + he / 2 + .006, ZA, ZE - .001, NOIR, .005, 1)) for i in range(3)]
# ---------- sur les roufs ----------
for z in ((2.80, 2.05, 1.30, .55, -.20) if GO else (.62, -.28, -1.16, -1.98)): rouf.hublot(z, 0 if GO else .19, .082 if GO else .066, .50)
if not GO: [abri.hublot(z, .15, .052, .50) for z in (5.95, 5.15)]
def main_courante(R, z0, z1, k=.80):
    f = lambda z: (R.w(z) - .12) * k; y = lambda z: R.top(f(z), z); zz = vers(z0, z1, .22); ad(bois('main', [[P(f(z) + dx, y(z) + dy, z) for dx, dy in ((-.014, .048), (.014, .048), (.018, .060), (.012, .074), (-.012, .074), (-.018, .060))] for z in zz], VERNIS if GO else TECK)); m = max(2, round((z0 - z1) / .62))
    for i in range(m + 1): z = lerp(z0 - .04, z1 + .04, i / m); ad(planche('pied', f(z) - .013, f(z) + .013, y(z) - .012, y(z) + .052, z - .038, z + .038, 2, .004, VERNIS if GO else TECK))
main_courante(rouf, (ZA - 1.0) if GO else ZA - .75, ZAV + .55)
if not GO: main_courante(abri, zz1 - .25, zz0 + .32, .84)
Yr = lambda x, z: rouf.top(x, z)
if GO: capot(-.27, .27, -.98, -.48, Yr); capot(-.33, .33, -2.75, -2.15, pont_y); SK = [(lambda z: .50, 2.60, .95), (lambda z: .12, .02, -.40)]
else: capot(-.27, .27, -1.62, -1.10, Yr); capot(-.22, .22, -3.32, -2.90, Yr); capot(-.22, .22, 6.02, 6.44, abri.top); SK = [(lambda z: .44, .42, -.36), (lambda z: .10, -.52, -1.02), (lambda z: .34, -1.10, -1.95), (lambda z: .10, -2.62, -2.82)]
for x0, a, c in SK: ad(rouf.m.grille('sk', x0, lambda z: (rouf.w(z) - .12) * .80 - .06, c, a, .04))
if not GO: ad(abri.m.grille('sk', lambda z: .42, lambda z: (abri.w(z) - .12) * .84 - .06, 4.90, 5.95, .04)); ad(abri.m.grille('sk', lambda z: 0, lambda z: (abri.w(z) - .12) * .84 - .06, 4.66, 4.84, .04))
if GO:                                                                            # claire-voie vitrée à deux battants, barreaux de bronze
    y0, y1 = Yr(.33, .7) - .02, Yr(0, .7) + .13; a, c = .42, .98
    for s in (-1, 1): add(planche('cv', *sorted((s * .33, s * .30)), y0, y1, a, c, 2)); add(planche('cv', -.33, .33, y0, y1 + .0, *sorted((a if s < 0 else c, (a if s < 0 else c) + s * .03)), 0))
    add(planche('faitage', -.03, .03, y1 + .055, y1 + .085, a - .03, c + .03, 2))
    for s in (-1, 1):
        q = [P(s * .350, y1 - .004, a - .025), P(s * .350, y1 - .004, c + .025), P(s * .02, y1 + .062, c + .025), P(s * .02, y1 + .062, a - .025)]; q = q if s > 0 else q[::-1]; nn = (q[1] - q[0]).cross(q[3] - q[0]).normalized(); nn = nn if nn.z > 0 else -nn; add(veiner(cadre('battant', q, .05, .022, .004, VERNIS, 2, nn), 2)); add(tourner(objet('verre', maille('verre', [p + nn * .010 for p in q], [(0, 1, 2, 3)]), PLEXI, False), lambda f: f.normal.z))
        for i in range(5): z = lerp(a + .08, c - .08, i / 4); u, w = Vector((s * .312, y1 + .004 + .030, z)), Vector((s * .058, y1 + .054 + .030, z)); add(tige('barreau', [tuple(u), tuple(w)], .0055, INOX, 6))
else:                                                                             # radeau de survie sur le rouf arrière
    y0 = abri.top(.3, 5.35); add(boite('radeau', -.36, .36, y0 + .045, y0 + .29, 5.06, 5.64, GEL, .07, 4)); [add(boite('sangle', -.365, .365, y0 + .042, y0 + .295, z - .02, z + .02, NOIR, .072, 4)) for z in (5.20, 5.50)]; [add(boite('ber', *sorted((s * .30, s * .27)), y0 - .02, y0 + .06, 5.10, 5.60, INOX, .004, 1)) for s in (-1, 1)]
def manche(x, y, z, k=1., cible=ad):
    """Boîte dorade et sa manche à air tournée vers l'avant."""
    cible(planche('dorade', x - .10, x + .10, y - .03, y + .10, z - .15, z + .13, 2, .008) if GO else boite('dorade', x - .10, x + .10, y - .03, y + .10, z - .15, z + .13, GEL, .02, 2)); zc_ = z + .03; y += .10; K = 14; R = []
    for t, h, r in [(0, 0, .058), (0, .010, .058), (0, .014, .046), (0, .070, .046)] + [(a, None, lerp(.046, .092, (a / 90) ** 1.6)) for a in (18, 36, 54, 72, 90)]:
        a = math.radians(t); cz, cy_ = zc_ - .075 * (1 - math.cos(a)), y + (h if h is not None else .070 + .075 * math.sin(a)); R.append((cz, cy_, a, r * k))
    pt = lambda cz, cy_, a, r: [P(x + r * math.cos(q), cy_ + r * math.sin(q) * math.sin(a), cz + r * math.sin(q) * math.cos(a)) for q in [2 * math.pi * j / K for j in range(K)]]; cible(anneaux('manche', [pt(*q) for q in R] + [pt(R[-1][0] - .008, R[-1][1], R[-1][2], R[-1][3] * .985)], INOX if GO else GEL, 60, (False, False))); o = anneaux('dedans', [pt(cz - .007, cy_, a, r * .94) for cz, cy_, a, r in R[-4:]][::-1], ROUGE, 60, (False, True)); cible(tourner(o, lambda f: f.normal.y * -1 + 0) if False else o); o.data.flip_normals()
manche(.60, Yr(.60, -1.15), -1.15) if GO else manche(.62, Yr(.62, -2.55), -2.55)
# ---------- barres d'écoute ----------
RL = {}; ke = 1.35
for k, z, w in D['tv']:
    f = Yr if ZAV < z < ZA else pont_y; y = f(0, z) + (.165 if f is Yr and not GO else .09); add(anneaux('poutre', [[P(x, y + dy, z + dz) for dz, dy in ((-.030, -.05), (.030, -.05), (.036, -.042), (.036, -.006), (.030, 0), (-.030, 0), (-.036, -.006), (-.036, -.042))] for x in (-w - .12, 0, w + .12)], VERNIS if GO else ALU, 40)); add(anneaux('rail', [[P(x, y + dy * ke, z + dx * ke) for dx, dy in RAIL] for x in (-w - .10, 0, w + .10)], NOIR, 40))
    for x in (w + .06, .43 if w > .7 else .28): ad(tournee('patin', [(.045, -.012), (.045, .004), (.022, .012), (.020, y - f(x, z) - .044)], INOX, (x, f(x, z), z), 'y', 12))
    for s in (-1, 1): add(boite('butee', *sorted((s * (w + .06), s * (w + .10))), y, y + .045, z - .026, z + .026, NOIR, .005, 1)); poulie((s * (w + .13), y + .02, z), .022, 'y', 1., NOIR, add)
    RL[k] = [round(y + .078 * ke, 4), z]
# rails de foc, taquets, cadènes, pieds de mât
zr = D['carz']; xr = lambda z: B_(z) - .30; rail_long(xr, lambda z: pont_y(xr(z), z) + .001, zr - .85, zr + .75, 8); avale(xr(zr), pont_y(xr(zr), zr), zr, ad, 1.6)
for t in (.945, .5, .035): z = Z(t); x = max(.10, B_(z) - .20); taquet((x, pont_y(x, z) + .001, z), .27, 1.9, ad, INOX)
for mz, mh, my, ty in D['mats']:
    r = mh * .0062 + .006; f = Yr if ZAV < mz < ZA else pont_y; y = f(0, mz); add(tournee('jupe', [(r + .085, -.012), (r + .080, .010), (r + .030, .085), (r + .008, .115), (r + .004, .118)], TOILE, (0, y, mz), 'y', 26)); add(tournee('collier', [(r + .004, .070), (r + .036, .072), (r + .036, .088), (r + .004, .090)], INOX, (0, y, mz), 'y', 26))
    for x, z in ((.17, .10), (.17, -.12), (.10, .20)): x += r - .08; ad(boite('patte', x - .004, x + .004, f(x, mz + z) - .005, f(x, mz + z) + .05, mz + z - .016, mz + z + .016, INOX, .002, 1)); poulie((x, f(x, mz + z) + .062, mz + z), .032, 'x', 1.3, NOIR, ad)
    bx = B_(mz + .1) * .93; c = (bx * .62, lerp(my, ty, .4), mz + .1)
    for x, z, h in ((bx, mz + .25, c), (bx * .95, mz + .70, (0, lerp(my, ty, .4), mz))): y = pont_y(x, z); u = (Vector(h) - Vector((x, SH(mz) if z < mz + .5 else SH(0), z))).normalized(); cadene(x, y, z, 1.7); ridoir((x, y + .05, z), h, .36, .0125)
# bloqueurs et semelles des winchs de rouf
px, pz, pk = D['piano']; ad(tournee('semelle', [(.118, -.02), (.118, .002), (.112, .0045), (0, .0045)], GEL, (px, Yr(px, pz), pz), 'y', 26)); zq = pz - .42 * pk; mz, my = D['mats'][1 if GO else 0][0::2][:2]; XM, ZM, PM, XV, ZV, PV = .30, mz + .20, .040, *((.55, 2.02) if GO else (.45, -1.80)), .038; corps_piano = [XM, ZM, PM, XV, ZV, PV, round(zq, 4)]
for i in range(4): x = XM + (i - 1.5) * PM; y = Yr(x, ZM); poulie((x, y + .044, ZM), .026, 'x', 1.1, NOIR, ad); ad(boite('patte', x - .003, x + .003, y - .004, y + .034, ZM - .012, ZM + .012, INOX, .001, 1))
ad(boite('organiseur', XV - .088, XV + .088, Yr(XV + .08, ZV) - .010, Yr(XV + .08, ZV) + .006, ZV - .038, ZV + .038, NOIR, .003, 1)); [ad(tournee('rea', [(.022, .004), (.022, .009), (.017, .013), (.017, .019), (.022, .023), (.022, .027), (0, .027)], NOIR, (XV + (i - 1.5) * PV, Yr(XV, ZV) - .002, ZV), 'y', 12)) for i in range(4)]; ad(boite('couvercle', XV - .088, XV + .088, Yr(XV, ZV) + .026, Yr(XV, ZV) + .031, ZV - .030, ZV + .030, INOX, .002, 1))
ad(boite('platine', px - .115, px + .110, Yr(px, zq) - .02, Yr(px + .1, zq) + .010, zq - .10, zq + .10, INOX, .004, 1))
for i in range(4): x = px - .085 + i * .055; y = Yr(x, zq); ad(boite('bloqueur', x - .021, x + .021, y, y + .052, zq - .088, zq + .088, NOIR, .010, 2)); ad(tournee('axe', [(.006, -.024), (.006, .024)], INOX, (x, y + .034, zq - .02), 'x', 8))
# ---------- étrave : guindeau, chaîne, davier ----------
zg = zb + L * .1; yg = pont_y(0, zg); XC = -.115; AX = yg + .125; add(boite('embase', -.17, .19, yg - .02, yg + .018, zg - .17, zg + .16, VERNIS if GO else GEL, .008, 1)); add(boite('corps', -.055, .075, yg + .01, yg + .215, zg - .105, zg + .105, INOX if GO else GEL, .035, 4)); add(tournee('poupee', [(.045, .07), (.078, .075), (.080, .085), (.056, .110), (.054, .150), (.074, .180), (.074, .190), (.030, .196), (0, .196)], INOX, (0, AX, zg), 'x', 22)); add(tournee('barbotin', [(.045, -.05), (.082, -.055), (.086, -.075), (.060, -.092), (.052, -.115), (.060, -.138), (.086, -.155), (.082, -.172), (.030, -.178), (0, -.178)], INOX, (0, AX, zg), 'x', 22)); add(tige('levier', [(.03, yg + .20, zg + .06), (.03, yg + .33, zg + .20)], .010, INOX, 8))
yd = S1 + (.10 if not GO else .27); zd = zb - .10; [add(boite('davier', XC + s * .036 - .004, XC + s * .036 + .004, yd - .10, yd + .035, zd - .05, zb + .52, INOX, .003, 1)) for s in (-1, 1)]; add(tournee('rouleau', [(.036, -.032), (.036, -.028), (.022, -.008), (.022, .008), (.036, .028), (.036, .032)], NOIR, (XC, yd - .01, zd), 'x', 16)); add(tournee('axe', [(.008, -.046), (.008, .046)], INOX, (XC, yd - .01, zd), 'x', 8))
def maillon(c, d, roul, l=.030, w=.015, r=.0055):
    d = d.normalized(); u = d.cross(Vector((0, 1, 0))).normalized(); u = u * math.cos(roul) + d.cross(u) * math.sin(roul); n = d.cross(u); R = []
    for i in range(11): a = 2 * math.pi * (i % 10) / 10; q = c + d * (l * math.cos(a)) + u * (w * math.sin(a)); t = (d * math.cos(a) / l + u * math.sin(a) / w).normalized(); R.append([P(*(q + t * (r * math.cos(e)) + n * (r * math.sin(e)))) for e in [math.pi / 2 * j for j in range(4)]])
    return anneaux('maillon', R, ALU, 80, (False, False))
a, c = Vector((XC, AX + .062, zg - .03)), Vector((XC, yd + .032, zd + .10)); l = (c - a).length; n = int(l / .047)
for i in range(n): q = a.lerp(c, (i + .5) / n); q.y -= .03 * math.sin(math.pi * (i + .5) / n); add(maillon(q, c - a, math.pi / 4 + (i % 2) * math.pi / 2))
# ---------- goélette : poste de barre, écoutille arrière ; divers ----------
if GO:
    q = lambda a, c, y, z: [P(sx * a, y, z + sz * c) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; zp = WZ - .06; o = anneaux('habitacle', [q(.17, .15, FL + .008, zp), q(.17, .15, FL + .06, zp), q(.150, .130, FL + .075, zp), q(.120, .105, FL + .94, zp), q(.150, .135, FL + .955, zp), q(.155, .140, FL + .975, zp), q(.155, .140, FL + 1.035, zp), q(.145, .130, FL + 1.045, zp)], VERNIS, 30); add(veiner(o, 1)); add(tournee('verrine', [(.125, 0), (.125, .012), (.112, .020), (.104, .020)], INOX, (0, FL + 1.045, WZ - .06), 'y', 28)); add(tournee('arbre', [(.030, .06), (.030, .10), (.020, .102), (.020, .22)], INOX, (0, FL + .98, WZ - .06), 'z', 14))
    y = pont_y(0, 8.25); add(planche('ecoutille', -.36, .36, y - .06, y + .07, 7.98, 8.52, 0, .008)); [add(planche('lame', lerp(-.33, .22, i / 5), lerp(-.33, .22, i / 5) + .10, y + .068, y + .082, 7.96, 8.54, 2, .003, TECK)) for i in range(6)]
corps = assembler(finir(), ID, 0); corps['feu'], corps['poupe'], corps['piano'], corps['ecrans'] = FEU, POUPE, corps_piano, [round(q, 4) for q in (XP, YP, ZE, pas_, le, he)]
for k, v in RL.items(): corps['rail_' + k] = v
print('triangles du corps', sum(len(p.vertices) - 2 for p in corps.data.polygons))
# ---------- chariot d'écoute (origine : la prise), ancre, roue ----------
pieces.clear(); demi.clear(); ph = .078
add(boite('chariot', -.060, .060, -ph + .010, -ph + .036, -.026, .026, ALU, .006, 2)); add(tournee('ressort', [(.012, 0), (.014, .005), (.012, .010), (.014, .015), (.012, .020)], INOX, (0, -ph + .036, 0), 'y', 12)); poulie((0, -.006, 0), .030, 'x', 1.4, NOIR, add)
for s in (-1, 1): poulie((s * .068, -ph + .030, 0), .014, 'x', .8, NOIR, add)
chariot = assembler(finir(), 'chariot'); chariot.data.transform(Matrix.Scale(ke, 4)); objs = [corps, chariot]; pieces.clear(); demi.clear()
o = Vector((XC, yd + .036, zd)); f = lambda x, y, z: P(o.x + x, o.y + y, o.z + z); vg = [(.46, -.004, .010, .018), (.30, 0, .010, .024), (0, .002, .011, .028), (-.10, -.004, .012, .030), (-.19, -.050, .012, .032), (-.235, -.13, .012, .034), (-.25, -.20, .012, .036)]
add(anneaux('verge', [[f(sx * e, y + sy * h * (abs(z) < .2 or z > 0), z + sy * h * (z < -.15)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, y, e, h in vg], ALU if GO else INOX, 50))
for s in (-1, 1):
    q = [(0, -.42, .10), (0, -.17, -.29), (s * .115, -.16, -.32), (s * .175, -.215, -.27), (s * .12, -.33, -.08)]; v = [f(*p) for p in q] + [f(p[0], p[1] - .014, p[2] + .008) for p in q]; m = 5; add(tourner(objet('soc', maille('soc', v, [tuple(range(m)), tuple(range(m, 2 * m))[::-1]] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)]), ALU if GO else INOX, True, 30), lambda g, c_=sum(v, Vector()) / 10: g.normal.dot(g.calc_center_median() - c_)))
objs.append(assembler(finir(), 'ancre')); pieces.clear(); demi.clear()
if GO:                                                                            # roue de bois : jante en segments, huit rayons tournés, cercle et moyeu de bronze
    N_ = 48; sec = [(.500, -.017), (.500, .017), (.508, .024), (.552, .024), (.560, .017), (.560, -.017), (.552, -.024), (.508, -.024)]; add(bois('jante', [[P(r * math.cos(2 * math.pi * i / N_), r * math.sin(2 * math.pi * i / N_), z) for r, z in sec] for i in range(N_ + 1)], VERNIS, .12, False))
    for s in (-1, 1): add(anneaux('cercle', [[P(r * math.cos(2 * math.pi * i / N_), r * math.sin(2 * math.pi * i / N_), s * z) for r, z in ((.522, .0235), (.524, .0262), (.538, .0262), (.540, .0235))] for i in range(N_ + 1)], INOX, 50, (False, False)))
    pr = [(.012, .05), (.016, .08), (.011, .11), (.0125, .20), (.017, .27), (.0125, .34), (.0115, .40), (.017, .46), (.017, .565), (.011, .575), (.0165, .595), (.019, .63), (.016, .675), (.012, .695), (.014, .705), (.009, .716), (0, .718)]
    for k in range(8): a = 2 * math.pi * k / 8; o = tournee('rayon', pr, VERNIS, (0, 0, 0), 'y', 10); veiner(o, 1); add(poser(o, (0, 0, 0), (math.sin(a), math.cos(a), 0)))
    for s in (-1, 1): add(tournee('moyeu', [(.078, .012 * s), (.080, .020 * s), (.070, .030 * s), (.030, .036 * s), (.026, .048 * s), (0, .050 * s)], INOX, (0, 0, 0), 'z', 24)); 
    add(veiner(tournee('noyau', [(.074, -.022), (.074, .022)], VERNIS, (0, 0, 0), 'z', 24), 0)); objs.append(assembler(finir(), 'roue'))
if len(ARG) < 2: ombrer(corps, .8, 48, .13, degager=.02); [ombrer(o, .2, 24, .3) for o in objs[1:]]
if ARG:
    n = 40
    for s in (-1, 1): nappe('coque', [[P(s * B_(Z(i / n)) * math.sin(q / 14 * math.pi / 2) ** .62, lerp(-.10, SH(Z(i / n)), (1 - math.cos(q / 14 * math.pi / 2)) ** 1.05), Z(i / n)) for q in range(15)] for i in range(n + 1)], simple('bleu', (.012, .05, .09), .25))
    for mz, mh, my, ty in D['mats']: tournee('mat', [(mh * .0062 + .006, 0), (mh * .0062, 3)], ALU, (0, my - .1, mz), 'y', 16)
    if GO: objs[-1].location = P(0, FL + .98, WZ + .16)
    zc_ = ZC0; rendre(ARG[0], [((3.6, 4.6, zs + 2.4), (0, 1.5, zs - 4.2)), ((.0, FL + 1.9, ZC1 - .5), (.15, 1.7, ZA - .6)), ((-2.6, 3.2, zb - 1.6), (0, 1.9, zb + 2.2)), ((2.4, 3.0, ZAV + .2), (.1, 1.9, ZA - 1.1))], (900, 600), 14, 24)
    for o in objs: o.location = (0, 0, 0)
exporter(objs, os.path.join(SORTIES, ID + '.glb'))
