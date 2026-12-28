"""Catamaran habitable de 14 m, poste de barre surélevé. python3 blender/catamaran.py [rendu.jpg [vite]] -> blender/sorties/catamaran.glb
catamaran : ce qui ne bouge pas ; coque : les deux coques, peintes par le jeu ; detail : petites pièces, cachées de loin ; chariot, ancre : le jeu les place.
Mêmes formules que src/phys.js (halfB, sheerB, keelB) et solCata dans src/scene.js. Tout est à tribord (x > 0), finir() recopie à bâbord."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from accastillage import *
ARG = sys.argv[1:]; FILET = simple('filet', (.035, .036, .04), .8); BOUDIN = simple('boudin', (.33, .35, .36), .6); FUME = simple('fume', (.03, .04, .045), .05)
L, XC, HW, TC, FB0, FB1 = 14., 2.95, .98, .744, 1.78, 1.96; zs, zb = L * .484, L * .484 - L; T = lambda z: (zs - z) / L
def H(z):                                                                         # demi-largeur d'une coque au livet
    t = min(1, max(0, T(z))); return HW * (max(0, 1 - ((t - .38) / .62) ** 2.2) ** .8 if t > .38 else 1 - .12 * ((.38 - t) / .38) ** 2) + .045 * math.sqrt(min(1, max(0, (z - zb) / .10)))
SH = lambda z: FB0 + (FB1 - FB0) * T(z) ** 2
def quille(z): t = T(z); return -TC * max(0, 1 - (abs(t - .5) / .5) ** 2.4) ** .8 + .10 * min(1, max(0, (.16 - t) / .16)) ** 2
haut = lambda z: lerp(SH(z), .62, lis(4.85, 6.40, z))                              # la jupe descend à l'arrière
def sect(z, n=12):
    """Demi-section d'une coque, de la quille au livet : carène étroite, bouchain, puis muraille droite."""
    h = H(z); w = h * .76; k = quille(z); yc = .38; a = [math.pi / 2 * i / n for i in range(n + 1)]
    return [(w * math.sin(q) ** .62 if q else 0, k + (yc - k) * (1 - math.cos(q)) ** 1.05) for q in a] + [(lerp(w, h, e), min(y, haut(z))) for y, e in ((.46, .22), (.55, .58), (.66, .86), (.80, .98), (1.0, 1), (1.4, 1))] + [(h, haut(z))]
def xh(y, z):
    S = sect(z)
    for (x0, y0), (x1, y1) in zip(S, S[1:]):
        if y0 <= y <= y1 and y1 > y0: return lerp(x0, x1, (y - y0) / (y1 - y0))
    return S[-1][0]
def dk(x, z): return SH(z) + .035 * (1 - min(1, abs(x - XC) / H(z)) ** 2 if x > XC or z < -3.35 else 1)
XR, ZR0, ZR1 = 2.74, -2.78, 5.05; toit = lambda x, z: 3.10 + .05 * (1 - min(1, abs(x) / XR) ** 2)                                        # dessus du rouf
XF, ZF0, ZF1, FLY = 1.86, .02, 3.35, 2.98                                           # baignoire du poste de barre
# ---------- coques ----------
zz = [zs] + vers(6.6, -6.6, .30) + [-6.8, -6.95, -7.06, -7.14, -7.19, -7.215, zb]; Y0, YH = -TC - .1, FB1 + TC + .2; uvc = lambda z, y: (T(z), 1 - (y - Y0) / YH)
for s in (1, -1): add_(nappe_uv('coque', [[P(XC + s * x, y, z) for x, y in sect(z)] for z in zz], GEL, [[uvc(z, y) for x, y in sect(z)] for z in zz]), lambda f, s=s: (f.normal.x * s if abs(f.normal.x) > .05 else -f.normal.z) or 1)
S0 = sect(zs); add_(nappe_uv('tableau', [[P(XC + s * x, y, zs + .001) for x, y in S0] for s in (-1, 0, 1)], GEL, [[uvc(zs, y) for x, y in S0]] * 3), lambda f: -f.normal.y)
coque = assembler(finir(), 'coque', 0); pieces.clear(); demi.clear()
# hublots de coque : longues vitres collées, au-dessus du bouchain
def vitre(z0, z1, y0, y1, s=1, n=7):
    zz = vers(z0, z1, .16); r = .07; e = lambda z: r - math.sqrt(max(0, r * r - (r - min(min(z0 - z, z - z1), r)) ** 2)); add_(nappe('vitre', [[P(XC + s * (xh(lerp(y0 + e(z), y1 - e(z), i / n), z) + .005), lerp(y0 + e(z), y1 - e(z), i / n), z) for i in range(n + 1)] for z in [z0, z0 - .01, z0 - .03] + zz[1:-1] + [z1 + .03, z1 + .01, z1]], PLEXI), lambda f, s=s: f.normal.x * s)
for a, c in ((3.1, 1.75), (1.55, -.35), (-.55, -2.45)): vitre(a, c, 1.02, 1.34)
vitre(-3.6, -4.3, 1.10, 1.30); vitre(2.6, 1.9, 1.10, 1.32, -1)
# ---------- pont des coques, plage avant de la nacelle ----------
def nappe_pont(z0, z1, xi, n=6): R = [[(lerp(XC + H(z), xi(z), i / n), z) for i in range(n + 1)] for z in vers(z0, z1, .30)]; o = nappe('pont', [[P(x, dk(x, z), z) for x, z in r] for r in R], GEL); add_(o, lambda f: f.normal.z); return o
av = lambda z: XC - H(z); ponts = [nappe_pont(-3.35, zb + .004, av, 8), nappe_pont(-1.6, -3.35, lambda z: 0, 12), nappe_pont(2.26, -1.6, lambda z: 2.30), nappe_pont(4.88, 2.26, lambda z: 2.42)]
def bord(x, y, r=.026, K=8): return [P(x + r * math.cos(a), y + r * math.sin(a), z_) for a in [2 * math.pi * k / K for k in range(K)] for z_ in (0,)]
def lisse_(s, zz, y): ad(anneaux('lisse', [[P(XC + s * (H(z) - .016) + .030 * math.cos(a), y(z) + .004 + .030 * math.sin(a), z) for a in [2 * math.pi * k / 8 for k in range(8)]] for z in zz], GEL, 60))
lisse_(1, vers(zs - .02, zb + .04, .25), haut); lisse_(-1, vers(-3.30, zb + .04, .25), haut); lisse_(-1, vers(zs - .02, 4.85, .15), haut)
# jupes : trois marches et une plage de bain dans chaque coque
xi_, xe_ = (lambda z: XC - H(z) + .045), (lambda z: XC + H(z) - .045); marches = [(4.86, 5.42, 1.42), (5.42, 5.96, 1.02), (5.96, zs - .024, .60)]
for z0, z1, y in marches:
    zm = (z0 + z1) / 2; o = boite('marche', xi_(zm), xe_(zm), .42, y, z0, z1 + .02, GEL, .018, 2); ad(o); q = boite('m', xi_(zm), xe_(zm), .42, y, z0, z1 + .02, GEL, 0); mo = Moule(q, SKID); bpy.data.objects.remove(q)
    [ad(k) for k in lattes(mo.plaque, 'marche', lambda z, a=xi_(zm): a + .07, lambda z, a=xe_(zm): a - .07, z0 + .06, z1 - .05)]
ad(boite('contremarche', xi_(4.9), xe_(4.9), .5, dk(3.2, 4.88) - .004, 4.80, 4.885, GEL, .012, 2))
for s in (1, -1): zz_ = vers(zs - .02, 4.86, .15); add_(nappe('paroi', [[P(XC + s * (H(z) - .044), y, z) for y in (haut(z), .45)] for z in zz_], GEL), lambda f, s=s: -f.normal.x * s)
for s in (1, -1): ad(tige('main', [(XC + s * .78, haut(5.1) - .02, 5.1), (XC + s * .78, 2.42, 5.05), (XC + s * .78, 1.62, 6.0), (XC + s * .78, haut(6.0) - .02, 6.0)], .0135, INOX, 9, .10, 6))
for s in (-1, 1): ad(tige('echelle', [(XC + s * .19, .30, zs + .05), (XC + s * .19, .62, zs + .05), (XC + s * .19, .64, zs - .15)], .012, INOX, 8, .05, 4))
for y in (.36, .52): ad(tige('barreau', [(XC - .19, y, zs + .05), (XC + .19, y, zs + .05)], .012, INOX, 8))
# ---------- nacelle : étrave arrondie, dessous, poutre arrière ----------
PN = [(-3.33, 1.985), (-3.42, 1.93), (-3.47, 1.80), (-3.44, 1.58), (-3.30, 1.34), (-3.02, 1.12), (-2.55, .94), (-1.9, .85), (-.5, .82), (2.5, .82), (4.80, .82), (5.02, .87), (5.08, 1.0)]; X_ = [0, .7, 1.4, 2.05, 2.55]
nac = nappe('nacelle', [[P(x, y - (.03 if i == 0 else 0), z) for i, (z, y) in enumerate(PN)] for x in X_], GEL); c_ = P(0, 1.4, 1); add_(nac, lambda f: f.normal.dot(f.calc_center_median() - Vector((f.calc_center_median().x, c_.y, c_.z))))
add(boite('traverse', -2.55, 2.55, .95, 1.74, 4.70, 5.08, GEL, .05, 4)); add(boite('assise_ar', -1.45, 1.45, 1.70, 1.76, 4.74, 5.05, TECK, .012, 2))
# ---------- cockpit abrité ----------
fond = boite('fond', -2.44, 2.44, 1.10, 1.22, 2.24, 4.72, GEL, 0); add(fond); mc = Moule(fondre([fond]), SKID); [ad(o) for o in lattes(mc.plaque, 'fond', lambda z: 0, lambda z: 2.30, 2.40, 4.62)]; bpy.data.objects.remove(bpy.data.objects['tout'])
add_(nappe('flanc', [[P(2.42, y, z) for y in (1.20, dk(2.42, z) + .004)] for z in vers(4.88, 2.24, .4)], GEL), lambda f: -f.normal.x)
def siege(x0, x1, z0, z1, y=1.60, cible=add): cible(boite('siege', x0, x1, 1.20, y, z0, z1, GEL, .02, 2)); cible(boite('coussin', x0 + .02, x1 - .02, y - .004, y + .075, z0 + .02, z1 - .02, TOILE, .03, 3))
siege(-2.41, -1.78, 2.55, 4.04); siege(-2.41, .95, 4.06, 4.70); siege(1.82, 2.41, 2.55, 3.55); add(boite('dossier', -2.41, .95, 1.66, 2.05, 4.60, 4.72, TOILE, .04, 3))
add(boite('table', -1.55, -.45, 1.90, 1.935, 2.75, 3.85, TECK, .014, 2)); add(tournee('pied', [(.16, 0), (.16, .012), (.05, .03), (.045, .66), (.10, .68)], ALU, (-1.0, 1.22, 3.3), 'y', 20))
# cloison arrière du carré : baies coulissantes
add(boite('cloison', -2.50, 2.50, 1.20, 1.30, 2.22, 2.27, GEL, .008, 1)); add(boite('bandeau', -2.50, 2.50, 2.78, 2.90, 2.20, 2.27, GEL, .01, 1)); ad(boite('jambage', 2.28, 2.46, 1.25, 2.86, 2.20, 2.27, GEL, .012, 1))
for a, c, dz in ((.0, .80, .012), (.76, 1.56, 0), (1.52, 2.30, .012)):
    ad(boite('baie', a, c, 1.29, 2.80, 2.236 + dz, 2.248 + dz, PLEXI, .001, 1)); [ad(boite('montant', *q, 2.226 + dz, 2.262 + dz, ALU, .004, 1)) for q in ((a, a + .035, 1.29, 2.80), (c - .035, c, 1.29, 2.80), (a, c, 1.29, 1.335), (a, c, 2.755, 2.80))]
ad(tige('poignee', [(.09, 1.95, 2.275), (.09, 1.95, 2.315), (.09, 2.30, 2.315), (.09, 2.30, 2.275)], .009, INOX, 8, .02, 4))
# ---------- carré : vitrage continu, incliné ----------
BX, NS = [0, .3, .7, 1.1, 1.45], 26; WS = 2.60
def tour_s(d, y): return [P(x, y(x, z) if callable(y) else y, z) for x, z in contour(lambda z: WS - d, -2.98 + 1.75 * d, 2.24, 1.05, .10, BX, NS, 8)]
base_ = lambda x, z: dk(max(x, 2.3), max(z, -3.3)) - .02
n_c = len(contour(lambda z: 1, -1, 1, .1, .1, BX, NS, 8)); MO = {4 + 7, 4 + 9 + 6, 4 + 9 + 14, 4 + 9 + 21}; bas = [tour_s(0, base_), tour_s(.004, 2.02), tour_s(.012, 2.055)]; vit = [tour_s(.010, 2.05), tour_s(.10, 2.45), tour_s(.205, 2.86)]; cont = lambda f: f.normal.x + (-f.normal.y if f.calc_center_median().y < 0 else 0) * -1
dehors = lambda f: Vector((f.normal.x, f.normal.y)).dot(Vector((max(.0, f.calc_center_median().x), f.calc_center_median().y - .4)))
add_(nappe('socle', bas, GEL), dehors); add_(nappe('vitrage', vit, PLEXI, lambda i, j: j in MO or j >= n_c - 5 - 8), dehors)
for j in MO: add_(nappe('montant', [[r[j], r[j + 1]] for r in [tour_s(.004, 2.05), tour_s(.094, 2.45), tour_s(.199, 2.88)]], GEL), dehors)
add_(nappe('montant', [r[n_c - 5 - 8 - 1:n_c - 4] for r in [tour_s(.004, 2.05), tour_s(.06, 2.45), tour_s(.12, 2.88)]], GEL), dehors)
# ---------- toit rigide, jusqu'au-dessus du cockpit ----------
BF = [0, .15, .32, .5, .68]; tr = lambda d: contour(lambda z: XR - d, ZR0 + d, ZR1 - d, 1.12 - d * .5, .40 - d * .5, BX, NS, 8); tf = lambda d, da, df: contour(lambda z: XF - d, ZF0 + df, ZF1 - da, max(.08, .46 - d * .7), max(.08, .42 - da * .5), BF, NS, 8)
A, C_ = tr(.18), tf(0, 0, 0); RT = [[P(x, y, z) for x, z in tr(d)] for d, y in ((.14, 2.885), (.03, 2.895), (.004, 2.925), (0, 2.965), (0, 3.01), (.022, 3.055), (.075, 3.088))] + [[P(lerp(a[0], c[0], k), toit(lerp(a[0], c[0], k), 0), lerp(a[1], c[1], k)) for a, c in zip(A, C_)] for k in (0, .2, .45, .7, 1)]
o = nappe('toit', RT, GEL); add_(o, lambda f: f.normal.z if f.calc_center_median().z > 3.03 else (dehors(f) if f.calc_center_median().z > 2.90 else -f.normal.z)); U = tr(.14); add_(nappe('dessous', [[P(x * q, 2.885, 1.1 + (z - 1.1) * q) for x, z in U] for q in (1, .5, 0)], GEL), lambda f: -f.normal.z); mt = Moule(fondre([o]), SKID); bpy.data.objects.remove(bpy.data.objects['tout'])
ad(boite('jambe', 2.36, 2.50, dk(2.5, 4.6) - .04, 2.90, 4.52, 4.72, GEL, .04, 3))
# ---------- baignoire du poste de barre ----------
KF = [(0, 0, 0, None), (.030, .030, .030, 3.40), (.055, .055, .055, 3.64), (.075, .075, .075, 3.695), (.110, .110, .110, 3.722), (.150, .150, .150, 3.728), (.215, .215, .200, 3.728), (.250, .250, .225, 3.716), (.270, .270, .240, 3.68), (.315, .315, .275, 3.30), (.335, .335, .290, 3.02), (.360, .360, .315, FLY), (.50, .50, .455, FLY)]
RF = [[P(x, y if y else toit(x, 0) - .004, z) for x, z in tf(d, da, df)] for d, da, df, y in KF]; F_ = tf(.50, .50, .455); RF += [[P(x * q, FLY, 1.35 + (z - 1.35) * q) for x, z in F_] for q in (.5, 0)]
def ver(f): c = f.calc_center_median(); return f.normal.z + (.0 if abs(f.normal.z) > .2 else 0)
fly = nappe('fly', RF, GEL); souder(fly); ce = P(0, 3.3, 1.5)
def juste_f(f): c = f.calc_center_median(); n = f.normal; r = math.hypot(c.x, c.y - ce.y); return n.z if abs(n.z) > .35 else (1 if (Vector((c.x, (c.y - ce.y) * .8)).dot(Vector((n.x, n.y))) > 0) == (c.x > 1.80 - (c.z - 3.1) * .09 or c.y > -.07 - (c.z - 3.1) * 0 - .02 or c.y < -(ZF1 - .10)) else -1)
add_(fly, juste_f); mf = Moule(fondre([fly]), SKID); bpy.data.objects.remove(bpy.data.objects['tout']); [ad(o) for o in lattes(mf.plaque, 'plancher', lambda z: 0, lambda z: .93, .46, 2.40)]
# banquette en U, sur les côtés et l'arrière : caisson moulé, puis coussins
def enU(nom, K, mat, z0):
    J = [j for j, (x, z) in enumerate(tf(.40, .40, .28)) if z > z0]; R = [[P(x, y, max(z, z0)) for x, z in [tf(d, da, .28)[j] for j in J]] for d, da, y in K]; m = [sum((r[k] for r in R), Vector()) / len(R) for k in range(len(J))]
    o = nappe(nom, R, mat); add_(o, lambda f: f.normal.dot(f.calc_center_median() - min(m, key=lambda p: (p - f.calc_center_median()).length))); a = [r[0] for r in R]; add_(objet('about', maille('about', a, [tuple(range(len(a)))]), mat), lambda f: f.normal.y)
enU('caisson', [(.300, .300, 3.41), (.86, .86, 3.41), (.88, .88, 3.395), (.89, .89, 3.36), (.93, .93, FLY)], GEL, 1.36); enU('coussin', [(.335, .335, 3.405), (.335, .335, 3.450), (.355, .355, 3.466), (.855, .855, 3.466), (.878, .878, 3.450), (.882, .882, 3.405)], TOILE, 1.38)
enU('dossier', [(.262, .262, 3.68), (.285, .285, 3.695), (.330, .330, 3.675), (.395, .395, 3.50), (.380, .380, 3.465), (.330, .330, 3.465)], TOILE, 1.38)
# pare-brise bas du poste de barre
JP = [j for j, (x, z) in enumerate(tf(.13, .13, .13)) if z < .95]; pb = [[tf(d, d, d)[j] for j in JP] for d in (.150, .235)]
for q, nm in ((0, 'parebrise'),): o = anneaux(nm, [[P(*(pb[0][j][0], 3.726, pb[0][j][1])), P(pb[1][j][0], 3.726 + .26 * lis(1.0, .55, pb[0][j][1]) + .02, pb[1][j][1]), P(pb[1][j][0] - .006, 3.726 + .26 * lis(1.0, .55, pb[0][j][1]) + .02, pb[1][j][1] + .006), P(pb[0][j][0] - .006, 3.726, pb[0][j][1] + .006)] for j in range(len(JP))], FUME, 40); ad(o)
ad(filet([(pb[1][j][0], 3.75 + .26 * lis(1.0, .55, pb[0][j][1]), pb[1][j][1]) for j in range(len(JP))], .008, INOX))
XP, YP, le, he, pas_ = .62, 3.52, .165, .135, .18; ZE = ZF0 + .335; add(boite('boitier', XP - pas_ * 1.5 - .016, XP + pas_ * 1.5 + .016, YP - he / 2 - .020, YP + he / 2 + .020, ZE - .10, ZE - .004, NOIR, .014, 2)); [add(boite('ecran', XP + (i - 1) * pas_ - le / 2 - .006, XP + (i - 1) * pas_ + le / 2 + .006, YP - he / 2 - .006, YP + he / 2 + .006, ZE - .02, ZE - .001, NOIR, .004, 1)) for i in range(3)]
# ---------- marches du passavant au toit, mains courantes, panneaux solaires ----------
for k, (a, c) in enumerate(((3.12, 3.50), (2.74, 3.12), (2.36, 2.74))): y = dk(3, a) + .325 * (k + 1); ad(boite('marche', 2.66, 3.06, dk(3.05, c) - .03, y, a, c + .01, GEL, .03, 3)); ad(boite('nez', 2.74, 3.03, y - .001, y + .006, a + .04, c - .03, SKID, .002, 1))
ad(tige('main', [(2.62, toit(2.62, 0) - .02, 3.30), (2.62, 3.72, 3.22), (2.62, 3.72, 2.42), (2.62, toit(2.62, 0) - .02, 2.30)], .0145, INOX, 9, .10, 6))
for z0, z1 in ((2.0, -1.35),): ad(tige('main', [(2.44, toit(2.44, 0) + .075, z0), (2.44, toit(2.44, 0) + .075, z1)], .0125, INOX, 8)); [ad(tige('pied', [(2.44, toit(2.44, 0) - .01, z), (2.44, toit(2.44, 0) + .075, z)], .011, INOX, 7)) for z in vers(z0, z1, .82)]
for x0, x1 in ((.22, 1.16), (1.22, 2.16)):
    y = toit(x0, 0) + .012; ad(boite('solaire', x0, x1, y, y + .020, 3.62, 4.42, PLEXI, .004, 1)); ad(cadre('cadre', [P(x0, y + .020, 3.62), P(x1, y + .020, 3.62), P(x1, y + .020, 4.42), P(x0, y + .020, 4.42)], .022, .005, .01, ALU, normale=Vector((0, 0, 1))))
    for i in range(1, 6): x = lerp(x0, x1, i / 6); ad(boite('trait', x - .0015, x + .0015, y + .0195, y + .0212, 3.65, 4.39, ALU, 0))
    for i in range(1, 5): z = lerp(3.62, 4.42, i / 5); ad(boite('trait', x0 + .02, x1 - .02, y + .0195, y + .0212, z - .0015, z + .0015, ALU, 0))
# ---------- antidérapant, panneaux de pont ----------
mp = Moule(fondre(ponts), SKID); bpy.data.objects.remove(bpy.data.objects['tout'])
e_, i_ = (lambda z: XC + H(z) - .13), (lambda z: XC - H(z) + .13); PC = [(2.68, 3.24, -4.22, -3.66), (2.70, 3.22, -5.42, -5.02)]
for a, c in ((-3.52, -3.60), (-4.32, -4.92), (-5.52, -6.25)):
    if a - c > .2: ad(mp.grille('sk', i_, e_, c, a, .05))
ad(mp.grille('sk', lambda z: 3.34, e_, -4.24, -3.52, .04)); ad(mp.grille('sk', i_, lambda z: 2.58, -4.24, -3.52, .04)); ad(mp.grille('sk', lambda z: 2.80, e_, -3.40, -1.9, .05)); ad(mp.grille('sk', lambda z: 2.76, e_, -1.82, 2.24, .05)); ad(mp.grille('sk', lambda z: 3.14, e_, 2.36, 4.70, .05)); ad(mp.grille('sk', lambda z: 2.52, lambda z: 3.08, 3.58, 4.46, .05))
for x0, x1, z0, z1 in PC: capot(x0, x1, z0, z1, dk, ad)
ad(mt.grille('sk', lambda z: .14, lambda z: 2.42, -2.30, -1.55, .05)); ad(mt.grille('sk', lambda z: 1.16, lambda z: 2.06, -1.45, -.28, .05)); ad(mt.grille('sk', lambda z: 1.98, lambda z: 2.32, .55, 3.40, .04)); capot(1.30, 1.86, -1.18, -.62, toit, ad)
# ---------- poutre avant, trampolines, poutre centrale ----------
YB, ZB = 1.735, -6.35; add(tournee('poutre', [(.105, -XC), (.105, -1.5), (.110, 0), (.105, 1.5), (.105, XC)], ALU, (0, YB, ZB), 'x', 22)); [ad(tournee('platine', [(.16, 0), (.16, .02), (.12, .05)], ALU, (XC - H(ZB) - .012, YB, ZB), 'x', 18))]
for s in (-1, 1): add(tige('mouette', [(s * 1.72, YB + .10, ZB), (0, YB + .50, ZB)], .021, INOX, 10))
add(tournee('chandelle', [(.045, .09), (.034, .12), (.030, .44), (.045, .47), (.045, .55), (0, .56)], INOX, (0, YB, ZB), 'y', 16))
SP = 1.80; add(anneaux('longeron', [[P(sx * e * k, y, z) for sx, y in ((-1, SP - .02), (-.88, SP), (.88, SP), (1, SP - .02), (.8, SP - .16), (-.8, SP - .16))] for z, e, k in ((-3.36, .30, 1), (-4.05, .27, 1), (-4.25, .17, 1), (-6.30, .15, 1))], GEL, 50))
UF = .055; yt_ = lambda x, u, v: 1.80 - .055 * math.sin(math.pi * u) * math.sin(math.pi * v)
def tramp(z0, z1, xi):
    zz = vers(z0, z1, .30); n = 8; X = lambda z: [lerp(xi(z), XC - H(z) - .050, i / n) for i in range(n + 1)]; add_(nappe_uv('filet', [[P(x, yt_(x, i / n, (z - z0) / (z1 - z0)), z) for i, x in enumerate(X(z))] for z in zz], FILET, [[(x / UF, z / UF) for x in X(z)] for z in zz]), lambda f: f.normal.z)
    for f in (lambda z: X(z)[0], lambda z: X(z)[-1]): ad(filet([(f(z), 1.80, z) for z in zz], .009, NOIR))
    for z in (z0, z1): ad(tige('ralingue', [(X(z)[0], 1.80, z), (X(z)[-1], 1.80, z)], .009, NOIR, 6))
    for z in vers(z0 - .1, z1 + .1, .24): a, c = X(z)[-1], XC - H(z); ad(tige('lacage', [(a - .006, 1.803, z), (c + .02, 1.83, z - .05)], .0035, CORDE, 5)); a, c = X(z)[0], xi(z) - .055; ad(tige('lacage', [(a + .006, 1.803, z), (c, 1.792, z - .05)], .0035, CORDE, 5))
CORDE = simple('corde', (.55, .50, .40), .85); tramp(-3.56, ZB + .16, lambda z: .33 if z > -4.15 else .225)
# ---------- chandeliers, filières, balcons ----------
HF = .66; xe = lambda z: XC + H(z) - .070; zc = vers(4.55, -6.15, 1.62); by = lambda z: dk(xe(z), z)
for z in zc[1:-1]: ad(tige('chandelier', [(xe(z), by(z) - .01, z), (xe(z), by(z) + HF, z)], .0125, INOX, 8)); ad(tournee('embase', [(.034, 0), (.034, .006), (.019, .012), (.017, .060), (.013, .064)], INOX, (xe(z), by(z), z), 'y', 10)); ad(tournee('tete', [(.0125, -.004), (.0165, 0), (.0165, .014), (.010, .022), (0, .024)], INOX, (xe(z), by(z) + HF, z), 'y', 8))
for h in (HF, HF * .53): [ad(tige('filiere', [(xe(p), by(p) + h, p), (xe(q), by(q) + h, q)], .0036, INOX, 5)) for p, q in zip(zc, zc[1:])]
a, zt, xi2 = zc[-1], zb + .22, lambda z: XC - H(z) + .070
for h, r in ((HF, .0145), (HF * .53, .011)): ad(tige('balcon', [(xe(a), by(a) + h, a), (xe(-6.75) + .02, by(a) + h + .02, -6.75), (XC, by(a) + h + .02, zt - .16), (xi2(-6.75) - .02, by(a) + h + .02, -6.75), (xi2(a), by(a) + h, a)] + ([(xi2(a), by(a) - .01, a)] if h == HF else []), r, INOX, 9, .14, 7))
ad(tige('pied', [(xe(a), by(a) - .01, a), (xe(a), by(a) + HF, a)], .0135, INOX, 9)); [ad(tige('pied', [(q, by(-6.75) - .01, -6.75), (q + d, by(a) + HF + .015, -6.75)], .0125, INOX, 9)) for q, d in ((xe(-6.75), .02), (xi2(-6.75), -.02))]; ad(boite('siege', XC - .20, XC + .20, by(a) + HF * .53 + .012, by(a) + HF * .53 + .034, -6.86, -6.50, TECK, .008, 1))
FEU = [XC, by(a) + HF - .038, zt - .145]; ad(boite('feu', XC - .038, XC + .038, by(a) + HF - .068, by(a) + HF - .004, zt - .14, zt - .09, NOIR, .010, 2)); POUPE = [1.62, 1.80, 5.092]; add(tournee('feu', [(.016, -.05), (.024, -.045), (.024, .018), (.016, .022)], NOIR, (POUPE[0], POUPE[1], 5.085), 'y', 12))
ad(tige('balcon', [(xe(4.55), by(4.55) - .01, 4.55), (xe(4.55), by(4.55) + HF, 4.55)], .0135, INOX, 9)); ad(tige('balcon', [(xe(4.55), by(4.55) + HF, 4.55), (xe(4.8) - .05, by(4.55) + HF, 4.80), (XC + .15, by(4.55) + HF, 4.82), (XC + .15, dk(3.1, 4.8) - .01, 4.82)], .0145, INOX, 9, .10, 6))
# ---------- bossoirs et annexe ----------
for s in (-1, 1): add(tige('bossoir', [(s * 1.05, 1.70, 4.92), (s * 1.05, 2.62, 5.12), (s * 1.05, 2.66, 6.30)], .034, INOX, 12, .22, 8)); [add(tige('palan', [(s * 1.05, 2.64, z), (s * 1.05, 1.92, z)], .006, CORDE, 6)) for z in (5.62, 6.24)]; add(boite('renfort', s * 1.05 - .09, s * 1.05 + .09, 1.735, 1.752, 4.80, 5.03, INOX, .004, 1))
rb = .185; yb_ = 1.72; za, zd = 5.52, 6.34; P_ = [(-1.42, yb_, za), (.75, yb_, za), (1.18, yb_ + .05, za + .10), (1.46, yb_ + .10, (za + zd) / 2), (1.18, yb_ + .05, zd - .10), (.75, yb_, zd), (-1.42, yb_, zd)]; add(tige('boudin', P_, rb, BOUDIN, 16, .18, 6))
for z in (za, zd): add(tournee('cone', [(rb, 0), (rb * .8, -.14), (rb * .35, -.26), (0, -.28)], BOUDIN, (-1.42, yb_, z), 'x', 16)); add(tige('liston', [(-1.40, yb_ + .02, z + (rb if z > 6 else -rb)), (.75, yb_ + .02, z + (rb if z > 6 else -rb))], .014, NOIR, 6))
add(anneaux('fond', [[P(x, yb_ + dy, z) for dy, z in ((-.02, za + .05), (-.24, (za + zd) / 2 - .22), (-.34, (za + zd) / 2), (-.24, (za + zd) / 2 + .22), (-.02, zd - .05), (-.03, (za + zd) / 2))] for x in (-1.30, -.4, .6, 1.12)], GEL, 40)); add(boite('tableau', -1.34, -1.29, yb_ - .22, yb_ + .20, za + .12, zd - .12, GEL, .012, 2)); add(boite('banc', -.42, -.18, yb_ + .12, yb_ + .15, za + .02, zd - .02, TECK, .006, 1))
# ---------- pied de mât, haubans, taquets, rails ----------
mz, mh, ty = -1.15, 23.4, 20.6; r = mh * .0062 + .006; y = toit(0, 0); add(boite('emplanture', -.24, .24, y - .04, y + .055, mz - .26, mz + .28, GEL, .04, 3)); y += .055
add(tournee('jupe', [(r + .060, -.012), (r + .055, .012), (r + .020, .060), (r + .006, .085), (r + .003, .088)], NOIR, (0, y, mz), 'y', 26)); add(tournee('collier', [(r + .004, .120), (r + .034, .122), (r + .034, .138), (r + .004, .140)], INOX, (0, y, mz), 'y', 26))
XH, ZH = 3.80, .55; y = dk(XH, ZH); cadene(XH, y, ZH, 2.2); u = (Vector((1.35, 12.6, -.80)) - Vector((XH, y, ZH))).normalized(); ridoir((XH, y + .08, ZH), u, .42, .0145)
for z, x in ((-6.2, XC + .0), (-1.0, XC + H(-1.0) - .15), (4.42, XC + H(4.42) - .16)): taquet((x, dk(x, z) + .001, z), .28, 1.9, ad, INOX)
xr = lambda z: 2.18; rail_long(xr, lambda z: toit(2.18, 0) + .001, -1.05, .42, 8); avale(2.18, toit(2.18, 0), -.35, ad, 1.6)
RL = {}; ke = 1.35; z, w = 4.72, 1.85; y = toit(0, 0) + .075
add(anneaux('poutre', [[P(x, y + dy, z + dz) for dz, dy in ((-.030, -.05), (.030, -.05), (.036, -.042), (.036, -.006), (.030, 0), (-.030, 0), (-.036, -.006), (-.036, -.042))] for x in (-w - .12, 0, w + .12)], ALU, 40)); add(anneaux('rail', [[P(x, y + dy * ke, z + dx * ke) for dx, dy in RAIL] for x in (-w - .10, w + .10)], NOIR, 40))
for x in (w + .06, .95, .12): ad(boite('patin', x - .05, x + .05, toit(x, 0) - .008, y - .044, z - .045, z + .045, ALU, .006, 1))
for s in (-1, 1): add(boite('butee', *sorted((s * (w + .06), s * (w + .10))), y, y + .045, z - .026, z + .026, NOIR, .005, 1)); poulie((s * (w + .13), y + .02, z), .022, 'y', 1., NOIR, add)
RL['gv'] = [round(y + .078 * ke, 4), z]
# ---------- winchs, piano ----------
XW, YW, ZW = 1.90, 3.70, 1.05; ad(tournee('console', [(.20, -.62), (.165, -.30), (.150, -.12), (.158, -.035), (.158, -.008), (.150, .0), (0, .0)], GEL, (XW, YW, ZW), 'y', 30))
px, pz, pk = .85, -.12, 1.15; Yr = toit; ad(tournee('semelle', [(.125, -.02), (.125, .002), (.118, .0045), (0, .0045)], GEL, (px, Yr(px, pz), pz), 'y', 26)); zq = pz - .42 * pk; XM, ZM, PM, XV, ZV, PV = .34, -.86, .044, .72, -.98, .038; corps_piano = [XM, ZM, PM, XV, ZV, PV, round(zq, 4)]
for i in range(4): x = XM + (i - 1.5) * PM; y = Yr(x, ZM); poulie((x, y + .044, ZM), .026, 'x', 1.1, NOIR, ad); ad(boite('patte', x - .003, x + .003, y - .004, y + .034, ZM - .012, ZM + .012, INOX, .001, 1))
ad(boite('organiseur', XV - .088, XV + .088, Yr(XV + .08, ZV) - .010, Yr(XV + .08, ZV) + .006, ZV - .038, ZV + .038, NOIR, .003, 1)); [ad(tournee('rea', [(.022, .004), (.022, .009), (.017, .013), (.017, .019), (.022, .023), (.022, .027), (0, .027)], NOIR, (XV + (i - 1.5) * PV, Yr(XV, ZV) - .002, ZV), 'y', 12)) for i in range(4)]; ad(boite('couvercle', XV - .088, XV + .088, Yr(XV, ZV) + .026, Yr(XV, ZV) + .031, ZV - .036, ZV + .036, NOIR, .002, 1))
ad(boite('platine', px - .115, px + .110, Yr(px, zq) - .02, Yr(px - .1, zq) + .006, zq - .10, zq + .10, INOX, .004, 1))
for i in range(4): x = px - .085 + i * .055; y = Yr(x, zq); ad(boite('bloqueur', x - .021, x + .021, y, y + .052, zq - .088, zq + .088, NOIR, .010, 2)); ad(tournee('axe', [(.006, -.024), (.006, .024)], INOX, (x, y + .034, zq - .02), 'x', 8))
# ---------- guindeau, chaîne, davier ----------
zg, yg, XA = -3.74, SP, 0.; AX = yg + .115; add(boite('corps', XA - .055, XA + .075, yg - .01, yg + .20, zg - .105, zg + .105, INOX, .035, 4)); add(tournee('poupee', [(.045, .07), (.078, .075), (.080, .085), (.056, .110), (.054, .150), (.074, .180), (.074, .190), (.030, .196), (0, .196)], INOX, (XA, AX, zg), 'x', 22)); add(tournee('barbotin', [(.045, -.05), (.070, -.062), (.074, -.070), (.050, -.088), (.050, -.096), (.074, -.114), (.070, -.122), (.030, -.128), (0, -.128)], INOX, (XA, AX, zg), 'x', 20)); XCh = XA - .092
yd = YB + .16; zd = ZB - .30; [add(boite('davier', XCh + s * .036 - .004, XCh + s * .036 + .004, yd - .12, yd + .035, zd - .05, ZB + .34, INOX, .003, 1)) for s in (-1, 1)]; add(tournee('rouleau', [(.036, -.032), (.036, -.028), (.022, -.008), (.022, .008), (.036, .028), (.036, .032)], NOIR, (XCh, yd - .01, zd), 'x', 16)); add(tournee('axe', [(.008, -.046), (.008, .046)], INOX, (XCh, yd - .01, zd), 'x', 8))
a, c = Vector((XCh, AX + .062, zg - .03)), Vector((XCh, yd + .032, zd + .10)); l = (c - a).length; n = int(l / .047)
for i in range(n): q = a.lerp(c, (i + .5) / n); q.y -= .05 * math.sin(math.pi * (i + .5) / n); add(maillon(q, c - a, math.pi / 4 + (i % 2) * math.pi / 2))
# ce qui fait moins de trois centimètres ne se voit que de près : à part, le jeu le cache de loin
FIN = {'maillon', 'rea', 'joue', 'embase', 'tete', 'poignee', 'bloqueur', 'charniere', 'lacage', 'axe', 'patte', 'organiseur', 'couvercle', 'ressort', 'patin', 'butee', 'chape', 'goupille', 'vis', 'nez'}
tout_ = finir(); f_ = [o for o in tout_ if o.name.split('.')[0] in FIN]; detail = assembler(f_, 'detail', 0); corps = assembler([o for o in tout_ if o not in f_], 'catamaran', 0)
for k, v in dict(feu=FEU, poupe=POUPE, piano=corps_piano, ecrans=[round(q, 4) for q in (XP, YP, ZE, pas_, le, he)], rail_gv=RL['gv']).items(): corps[k] = v
print('triangles du corps', sum(len(p.vertices) - 2 for p in corps.data.polygons), 'coque', sum(len(p.vertices) - 2 for p in coque.data.polygons), 'détail', sum(len(p.vertices) - 2 for p in detail.data.polygons))
# ---------- chariot d'écoute, ancre ----------
pieces.clear(); demi.clear(); ph = .078
add(boite('chariot', -.060, .060, -ph + .010, -ph + .036, -.026, .026, ALU, .006, 2)); add(tournee('ressort', [(.012, 0), (.014, .005), (.012, .010), (.014, .015), (.012, .020)], INOX, (0, -ph + .036, 0), 'y', 12)); poulie((0, -.006, 0), .030, 'x', 1.4, NOIR, add)
for s in (-1, 1): poulie((s * .068, -ph + .030, 0), .014, 'x', .8, NOIR, add)
chariot = assembler(finir(), 'chariot'); chariot.data.transform(Matrix.Scale(ke, 4)); pieces.clear(); demi.clear()
o = Vector((XCh, yd + .036, zd)); f = lambda x, y, z: P(o.x + x, o.y + y, o.z + z); vg = [(.46, -.004, .010, .018), (.30, 0, .010, .024), (0, .002, .011, .028), (-.10, -.004, .012, .030), (-.19, -.050, .012, .032), (-.235, -.13, .012, .034), (-.25, -.20, .012, .036)]
add(anneaux('verge', [[f(sx * e, y + sy * h * (abs(z) < .2 or z > 0), z + sy * h * (z < -.15)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, y, e, h in vg], INOX, 50))
for s in (-1, 1):
    q = [(0, -.42, .10), (0, -.17, -.29), (s * .115, -.16, -.32), (s * .175, -.215, -.27), (s * .12, -.33, -.08)]; v = [f(*p) for p in q] + [f(p[0], p[1] - .014, p[2] + .008) for p in q]; m = 5; add(tourner(objet('soc', maille('soc', v, [tuple(range(m)), tuple(range(m, 2 * m))[::-1]] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)]), INOX, True, 30), lambda g, c_=sum(v, Vector()) / 10: g.normal.dot(g.calc_center_median() - c_)))
ancre = assembler(finir(), 'ancre'); objs = [corps, coque, chariot, ancre, detail]
if len(ARG) < 2: ombrer(corps, .8, 48, .13, [coque], .02); ombrer(coque, .8, 16, .4, [corps]); [ombrer(o, .2, 24, .3) for o in objs[2:4]]; ombrer(detail, .25, 24, .25, [corps, coque])
if ARG:
    coque.data.materials[0] = simple('blanc', (.86, .85, .80), .25); tournee('mat', [(mh * .0062 + .006, 0), (mh * .0062, 9)], ALU, (0, 3.2, mz), 'y', 16); add(boite('mer', -40, 40, -.02, 0, -40, 40, simple('mer', (.02, .07, .10), .12), 0))
    v_ = [((11, 6.5, 13), (0, 1.8, 0)), ((-9, 5.0, -13), (0, 1.8, -1)), ((14, 2.2, -2), (0, 1.8, -.3)), ((.0, 4.75, 2.6), (.1, 3.6, -1.6)), ((3.4, 6.2, -2.5), (.2, 3.2, .6)), ((-1.6, 3.6, 10), (0, 2, 3))]; rendre(ARG[0], v_[:6] if len(ARG) < 3 else [v_[int(ARG[2])]], (900, 600), 12 if len(ARG) > 1 else 24, 28)
exporter(objs, os.path.join(SORTIES, 'catamaran.glb'))
