"""Plage avant, filières, balcons et accastillage de pont du croiseur. python3 blender/pont.py [rendu.jpg] -> blender/sorties/pont.glb
pont : tout ce qui ne bouge pas, dans le repère du bateau. ancre, tambour (enrouleur) : à part, le jeu les cache ou les tourne."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from coque import *
vide(); INOX, ALU, NOIR, GEL, BOSSE, TECK = Matiere('inox', (.76, .765, .77), .16, 1.).m, Matiere('alu', (.62, .63, .64), .34, 1.).m, simple('noir', (.014, .014, .015), .5), simple('gelcoat', (.76, .745, .70), .24, .3), simple('bosse', (.03, .15, .32), .85), texture('teck', 'teck_couleur.png', 'teck_relief.png', .72); JAUNE = simple('bouee', (.87, .53, .02), .6)
B_ = lambda z: H(z) / .985; Z = lambda t: zs - L * t; ZB = zs - L; pieces, centre = [], []; HF = .61                # HF : hauteur des filières
bord = lambda z, d=.085: Vector((max(.0, B_(z) - d), SH(z), z)); add = pieces.append
def tube2(nom, a, c, r, mat, n=8): return tige(nom, [tuple(a), tuple(c)], r, mat, K=n)
def orienter(o, a, dir_): o.data.transform(Matrix.Translation(P(*a)) @ P(*dir_).to_track_quat('Z', 'Y').to_matrix().to_4x4()); return o   # pièce tournée autour de y, dressée vers dir_
def pied(p, r=.0125): add(tournee('pied', [(r + .021, .0), (r + .021, .004), (r + .017, .007), (r + .005, .009), (r + .0045, .045), (r, .047)], INOX, tuple(p), 'y', 10))

# ---------- chandeliers et filières ----------
TC = [.284, .418, .552, .687]; CH = [bord(Z(t)) for t in TC]
for p in CH:
    pied(p); h = p + Vector((.012, HF, 0)); add(tube2('chandelier', p, h, .0125, INOX, 8)); add(tournee('bouchon', [(.0125, -.002), (.0145, .0), (.0145, .012), (.010, .018), (0, .019)], INOX, tuple(h), 'y', 8))
def fil(P_, r=.0044):
    """Câble gainé de blanc entre des points, avec un peu de flèche."""
    pts = []
    for a, c in zip(P_, P_[1:]):
        for i in range(3): t = i / 3; q = a.lerp(c, t); q.y -= .010 * 4 * t * (1 - t); pts.append(tuple(q))
    pts.append(tuple(P_[-1])); C = [P(*q) for q in pts]; o = objet('cable', tube('cable', C, r, 5, .1), GEL); add(tourner(o, lambda f: f.normal.dot(f.calc_center_median() - min(C, key=lambda p: (p - f.calc_center_median()).length))))
def ridoir(a, c, l=.17, r=.0062):
    a, c = Vector(a), Vector(c); d = (c - a).normalized(); add(orienter(tournee('ridoir', [(r * .55, 0), (r * .55, l * .16), (r * 1.3, l * .17), (r * 1.3, l * .27), (r, l * .29), (r, l * .72), (r * 1.3, l * .74), (r * 1.3, l * .84), (r * .55, l * .85), (r * .55, l)], INOX, (0, 0, 0), 'y', 6), a, d))
# ---------- balcon avant : un tube continu, il passe devant l'étai ----------
AV = [bord(Z(.815)), bord(Z(.935), .075)]; zf = ZB - .075; lisse = lambda z, y: Vector((max(.17, B_(z) - .05), SH(z) + y, z))
rail = [tuple(AV[0]), tuple(AV[0] + Vector((.012, HF, 0)))] + [tuple(lisse(Z(t), HF + .01 + .05 * lis(.83, .97, t))) for t in (.87, .925)] + [(.20, SH(ZB) + HF + .065, zf + .16), (.155, SH(ZB) + HF + .065, zf), (0, SH(ZB) + HF + .065, zf - .012)]
add(tige('balcon', rail, .0125, INOX, 8, .075, 5)); q = lisse(Z(.945), HF + .05); add(tige('jambe', [tuple(AV[1]), (AV[1].x + .02, AV[1].y + .30, AV[1].z - .03), (q.x, q.y, q.z)], .0125, INOX, 8, .10, 3)); [pied(p) for p in AV]
mi = [AV[0] + Vector((.006, .32, 0)), AV[1] + Vector((.016, .32, -.035))]; add(tige('mi', [tuple(mi[0]), tuple(mi[1])], .0095, INOX, 8))
# feu de route : boîtier noir, verre de couleur posé par le jeu
FEU = (.165, SH(ZB) + HF + .020, zf + .10); add(boite('feu', FEU[0] - .010, FEU[0] + .024, FEU[1] - .028, FEU[1] + .026, FEU[2] - .034, FEU[2] + .034, NOIR, .007, 2))
# ---------- balcons arrière : un de chaque bord, le passage est à bâbord de l'axe ----------
AR = [bord(Z(.165)), bord(Z(.030), .095)]; c0 = AR[1]; ye = SH(zs) + HF + .012
def balcon_ar(xi):
    o = [tige('balcon', [tuple(AR[0]), tuple(AR[0] + Vector((.012, HF, 0))), (B_(Z(.02)) - .055, ye, zs - .02), (xi, ye, zs + .015), (xi, SH(zs) + .02, zs - .055)], .0125, INOX, 8, .085, 5), tige('jambe', [tuple(c0), (c0.x + .02, ye, c0.z)], .0125, INOX, 8)]
    o += [tige('mi', [tuple(AR[0] + Vector((.006, .32, 0))), (B_(Z(.02)) - .070, ye - .29, zs - .035), (xi, ye - .29, zs - .02)], .0095, INOX, 8, .08, 4), tournee('pied', [(.034, 0), (.034, .004), (.030, .007), (.018, .009), (.0125, .046)], INOX, (xi, SH(zs) + .018, zs - .055), 'y', 14)]
    return o
for p in AR: pied(p)
bab = balcon_ar(.80); [o.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))) or o.data.flip_normals() for o in bab]; centre += bab + balcon_ar(-.26)
for h, dx in ((HF - .012, .012), (.32, .006)):
    A = AR[0] + Vector((dx, h, 0)); F_ = [A] + [p + Vector((dx, h, 0)) for p in CH] + [AV[0] + Vector((dx, h, 0))]; fil(F_); ridoir(F_[-1], F_[-2]); ridoir(A, F_[1], .12)
# ---------- cadènes et ridoirs des haubans : mêmes départs que rigInto dans src/scene.js ----------
TY, MY = 15.7, 1.75
for x, z, c in (((B_(ZM + .1)) * .93, ZM + .25, (B_(ZM + .1) * .93 * .62, lerp(MY, TY, .4), ZM + .1)), (B_(ZM + .1) * .93 * .95, ZM + .7, (0, lerp(MY, TY, .4), ZM))):
    a = Vector((x, SH(z) + .012, z)); ridoir(a + Vector((0, .02, 0)), c, .36, .0095); add(boite('cadene', x - .004, x + .004, SH(z), SH(z) + .055, z - .016, z + .016, INOX, .002, 1)); add(boite('plat', x - .020, x + .020, SH(z) + .008, SH(z) + .013, z - .045, z + .045, INOX, .002, 1))
# ---------- taquets : deux pieds, deux cornes ----------
def taquet(p, l=.20, k=1.):
    x, y, z = p; pr = [(.0035, -l / 2), (.0068, -l / 2 + .006), (.0085, -l * .30), (.0115, -l * .14), (.0125, 0), (.0115, l * .14), (.0085, l * .30), (.0068, l / 2 - .006), (.0035, l / 2)]; n = 8
    R = [[P(x + r * k * 1.15 * math.cos(2 * math.pi * i / n), y + (.036 + .030 * (h / l * 2) ** 2 * .5 + r * math.sin(2 * math.pi * i / n)) * k, z + h * k) for i in range(n)] for r, h in pr]; add(anneaux('taquet', R, ALU, 50))
    for s in (-1, 1): add(tournee('jambe', [(.019, 0), (.019, .003), (.012, .008), (.009, .018), (.010, .034)], ALU, (x, y, z + s * .036 * k), 'y', 8))
for t in (.945, .5, .035): z = Z(t); taquet((B_(z) - .165, SH(z) + .014, z), .24, 1.05)
WX, WZ_, WK = .56, 3.02, 1.3; z = WZ_ + .42 * WK; taquet((B_(WZ_) - WX - .02, SH(z) + haut(z) + .002, z), .20, .8)
# ---------- rail et chariot de foc : il suit le livet ----------
ZC, LR = .45, .62; xr = lambda z: B_(z) - .30; pr = [(-.016, 0), (-.016, .003), (-.006, .006), (-.006, .013), (-.0155, .016), (-.0155, .023), (-.013, .025), (.013, .025), (.0155, .023), (.0155, .016), (.006, .013), (.006, .006), (.016, .003), (.016, 0)]
def pont_y(x, z): h = B_(z); w = cabW(z); m = (H(z) + w) / 2; return SH(z) + (lerp(0, .015, (H(z) - x) / (H(z) - m)) if x > m else .015)
zz = [ZC - LR + 2 * LR * i / 8 for i in range(9)]; R = [[P(xr(z) + dx, pont_y(xr(z), z) + dy, z) for dx, dy in pr] for z in zz]; add(anneaux('rail', R, NOIR, 40))
for z in (ZC - LR, ZC + LR): add(boite('butee', xr(z) - .021, xr(z) + .021, pont_y(xr(z), z), pont_y(xr(z), z) + .033, z - .016, z + .016, NOIR, .004, 1))
x, y = xr(ZC), pont_y(xr(ZC), ZC); add(boite('chariot', x - .030, x + .030, y + .010, y + .034, -0.068 + ZC, .068 + ZC, ALU, .006, 2)); add(tournee('rea', [(.026, -.0125), (.026, -.010), (.019, -.005), (.019, .005), (.026, .010), (.026, .0125)], NOIR, (x, y + .066, ZC), 'x', 20)); add(tournee('axe', [(.0065, -.021), (.0065, .021)], INOX, (x, y + .066, ZC), 'x', 8))
for s in (-1, 1): add(boite('joue', *sorted((x + s * .0145, x + s * .0175)), y + .032, y + .084, ZC - .017, ZC + .017, INOX, .001, 1))
add(tournee('piton', [(.007, .034), (.007, .052), (.010, .053), (.010, .060), (0, .061)], INOX, (x, y, ZC + .050), 'y', 8))
# ---------- étrave : davier, guindeau, chaîne ----------
XD, ZG = .13, ZB + 1.04; yp = lambda x, z: SH(z) + .043 * b * (1 - (x / max(.05, H(z))) ** 2 * .75)
yd = SH(ZB) + .062; centre += [boite('fond', XD - .046, XD + .046, yd - .022, yd - .017, ZB - .10, ZB + .52, INOX, .001, 1)]
for s in (-1, 1):
    pts = [(ZB + .52, -.020), (ZB + .50, .012), (ZB + .16, .030), (ZB + .06, .062), (ZB - .06, .066), (ZB - .115, .040), (ZB - .115, -.030), (ZB - .04, -.045), (ZB + .1, -.022)]; m = len(pts); v = [P(XD + s * .046 + e, yd + y, z) for e in (-.002, .002) for z, y in pts]
    centre.append(tourner(objet('joue', maille('joue', v, [tuple(range(m))[::-1], tuple(range(m, 2 * m))] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)]), INOX, True, 40), lambda f: f.normal.dot(f.calc_center_median() - sum(v, Vector()) / len(v))))
for z, y, r in ((ZB - .070, .004, .030), (ZB + .22, -.002, .017)): centre += [tournee('rouleau', [(r, -.040), (r * .72, -.012), (r * .72, .012), (r, .040)], NOIR, (XD, yd + y, z), 'x', 16), tournee('axe', [(.0065, -.054), (.0065, .054)], INOX, (XD, yd + y, z), 'x', 8)]
yg = yp(0, ZG); XG = XD; AX = yg + .098                                          # axe du guindeau
centre += [boite('embase', -.115, .175, yg - .012, yg + .014, ZG - .125, ZG + .125, ALU, .010, 2, 2), tournee('carter', [(.052, -.108), (.074, -.100), (.082, -.080), (.082, .045), (.076, .058), (.045, .062)], ALU, (0, AX, ZG), 'x', 28), boite('pied', -.085, .045, yg, AX - .02, ZG - .070, ZG + .070, ALU, .016, 3, 2)]
centre += [tournee('barbotin', [(.030, -.034), (.066, -.034), (.071, -.028), (.052, -.007), (.052, .007), (.071, .028), (.066, .034), (.044, .036), (.044, .046), (.026, .049), (.026, .058), (0, .059)], INOX, (XG, AX, ZG), 'x', 28)]
for i in range(10): a = 2 * math.pi * i / 10; o = boite('cran', -.024, .024, -.005, .005, -.006, .006, INOX, .002, 1); o.data.transform(Matrix.Translation(P(XG, AX + .060 * math.sin(a), ZG + .060 * math.cos(a))) @ Matrix.Rotation(-a, 4, 'X')); centre.append(o)
centre += [boite('ecubier', XG - .035, XG + .035, yg + .010, yg + .040, ZG + .060, ZG + .118, INOX, .010, 2, 2)]
def maillon(p, d, cr):
    d = Vector(d).normalized(); up = Vector((0, 1, 0)); w = (up.cross(d)).normalized(); n_ = d.cross(w); w, n_ = (w * math.cos(cr) + n_ * math.sin(cr), n_ * math.cos(cr) - w * math.sin(cr)); R = []; r = .0046
    for i in range(8): a = 2 * math.pi * i / 8; c, s = math.cos(a), math.sin(a); ce = Vector(p) + d * (.0165 * c) + w * (.0115 * s); ra = (d * c + w * s).normalized(); R.append([P(*(ce + ra * r * math.cos(t) + n_ * r * math.sin(t))) for t in (0, math.pi / 2, math.pi, math.pi * 1.5)])
    v = [q for g in R for q in g]; f = [(i * 4 + j, i * 4 + (j + 1) % 4, ((i + 1) % 8) * 4 + (j + 1) % 4, ((i + 1) % 8) * 4 + j) for i in range(8) for j in range(4)]; C = [sum(g, Vector()) / 4 for g in R]
    return tourner(objet('maillon', maille('maillon', v, f), ALU, True, 80), lambda q: q.normal.dot(q.calc_center_median() - min(C, key=lambda c_: (c_ - q.calc_center_median()).length)))
route = [Vector((XD, yd + .030, ZB - .03)), Vector((XD, yd + .022, ZB + .22)), Vector((XG, AX + .058, ZG - .02)), Vector((XG, AX + .040, ZG + .050)), Vector((XG, yg + .040, ZG + .085))]; s_, k = .0, 0; lon = [(a, c, (c - a).length) for a, c in zip(route, route[1:])]; tot = sum(l for *_, l in lon)
while s_ < tot:
    q = s_
    for a, c, l in lon:
        if q <= l: break
        q -= l
    pt = a.lerp(c, min(1, q / l)); pt.y -= .012 * math.sin(math.pi * min(1, q / l)) * (l > .4); centre.append(maillon(pt, c - a, math.pi / 4 + (k % 2) * math.pi / 2)); s_ += .0245; k += 1
# baille à mouillage : panneau à fleur, poignée
zb_ = ZG + .52; w0, w1 = .20, .26; pts = [(-w0, zb_ - .22), (w0, zb_ - .22), (w1, zb_ + .20), (-w1, zb_ + .20)]
centre += [anneaux('baille', [[P(cx * k_, yp(abs(cx) * k_, cz) + e, zb_ + (cz - zb_) * k_) for cx, cz in pts] for k_, e in ((1, -.002), (1, .006), (.985, .009))], GEL, 50, (False, True)), anneaux('joint', [[P(cx * k_, yp(abs(cx) * k_, cz) + .0040, zb_ + (cz - zb_) * k_) for cx, cz in pts] for k_ in (1.035, 1.0)], NOIR, 50, (False, False)), tournee('poignee', [(.030, .007), (.030, .010), (.026, .012), (0, .012)], INOX, (0, yp(0, zb_ + .12), zb_ + .12), 'y', 18)]

# ---------- ancre : verge pliée, soc en V ----------
ya, za = yd + .034, ZB - .05; an = []
def plaque_(nom, pts, e, mat=ALU):                                                # polygone (z, y) épais de 2e selon x
    m = len(pts); v = [P(XD + s * e, ya + y, za + z) for s in (-1, 1) for z, y in pts]; return tourner(objet(nom, maille(nom, v, [tuple(range(m))[::-1], tuple(range(m, 2 * m))] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)]), mat, True, 40), lambda f: f.normal.dot(f.calc_center_median() - sum(v, Vector()) / len(v)))
an.append(plaque_('verge', [(.52, .012), (.55, .030), (.52, .046), (.10, .042), (-.06, .018), (-.19, -.110), (-.235, -.205), (-.175, -.215), (-.115, -.115), (.02, -.012), (.12, .006)], .009))
bec, dos, al = Vector((XD, ya - .345, za - .01)), Vector((XD, ya - .165, za - .315)), Vector((XD + .155, ya - .125, za - .245)); aile = Vector((XD + .150, ya - .155, za - .185))
for s in (-1, 1):
    q = [Vector((XD + s * (p.x - XD), p.y, p.z)) for p in (bec, aile, al, dos)]; nn = (q[1] - q[0]).cross(q[3] - q[0]).normalized() * .006; v = [P(*(p + nn * k_)) for k_ in (-1, 1) for p in q]
    an.append(tourner(objet('soc', maille('soc', v, [(0, 1, 2, 3), (7, 6, 5, 4)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]), ALU, True, 40), lambda f: f.normal.dot(f.calc_center_median() - sum(v, Vector()) / len(v))))
an.append(tournee('emerillon', [(.007, -.02), (.014, -.018), (.014, .018), (.007, .02)], INOX, (XD, ya + .030, za + .560), 'z', 10))
# ---------- enrouleur : tambour à cage, bosse enroulée ; tourne autour de l'étai ----------
J0, J1 = 1.45, -5.1; tb = [tournee('bas', [(.030, -.012), (.096, -.010), (.100, -.004), (.100, .002), (.094, .005), (.040, .006)], NOIR, (0, 0, 0), 'y', 28), tournee('haut', [(.040, .098), (.094, .099), (.100, .102), (.100, .108), (.094, .112), (.050, .118), (.034, .150), (.034, .215), (.026, .222)], NOIR, (0, 0, 0), 'y', 28)]
tb.append(tournee('bosse', [(.050, .006)] + [q for i in range(8) for q in ((.066 + .004 * (i % 3 == 1), .010 + .0108 * i), (.071 + .004 * (i % 3 == 1), .0154 + .0108 * i))] + [(.050, .098)], BOSSE, (0, 0, 0), 'y', 24)); tb += [tournee('profil', [(.017, .215), (.017, .60)], ALU, (0, 0, 0), 'y', 12)]
for i in range(4): a = 2 * math.pi * i / 4; tb.append(tournee('barre', [(.0042, .002), (.0042, .102)], INOX, (.094 * math.cos(a), 0, .094 * math.sin(a)), 'y', 8))
tambour = assembler(tb, 'tambour'); ancre = assembler(an, 'ancre'); dir_e = Vector((0, 15.7 - J0, -1.35 - J1)).normalized()
centre += [orienter(tournee('chape', [(.012, -.20), (.012, -.015), (.020, -.012), (.020, .0)], INOX, (0, 0, 0), 'y', 12), (0, J0 + .02, J1 + .01), dir_e), boite('cadene', -.005, .005, SH(J1) + .05, SH(J1) + .16, J1 - .05, J1 + .01, INOX, .002, 1)]
centre.append(boite('feu', .30 - .026, .30 + .026, ye - .062, ye - .008, zs - .006, zs + .046, NOIR, .007, 2)); centre.append(boite('collier', .30 - .013, .30 + .013, ye - .030, ye + .017, zs - .015, zs + .020, NOIR, .005, 2))          # feu de poupe, sous le balcon
# ---------- bouée fer à cheval, sanglée au balcon tribord ----------
XF, YF, ZF = .88, ye - .215, zs - .076; ax = [(-.150, -.235), (-.160, -.16), (-.170, -.08), (-.172, 0)] + [(-.172 * math.cos(math.pi * i / 10), .172 * math.sin(math.pi * i / 10)) for i in range(1, 10)] + [(.172, 0), (.170, -.08), (.160, -.16), (.150, -.235)]
def boudin(nom, C, gros, mat):
    """Coussin le long de C (x, y) : section arrondie, aplatie contre le balcon. gros(i) : épaisseur relative."""
    R = []
    for i, c in enumerate(C):
        t = (Vector(C[min(i + 1, len(C) - 1)]) - Vector(C[max(i - 1, 0)])).normalized(); n_ = Vector((-t.y, t.x)); g = gros(i); R.append([P(XF + c[0] + n_.x * .060 * g * k_(math.cos(a)), YF + c[1] + n_.y * .060 * g * k_(math.cos(a)), ZF + .046 * g * k_(math.sin(a))) for a in [2 * math.pi * j / 12 for j in range(12)]])
    return anneaux(nom, R, mat, 60)
BANDE = simple('bouee_b', (.62, .63, .63), .4); k_ = lambda v: math.copysign(abs(v) ** .8, v); u0, u1 = Vector(ax[0]), Vector(ax[-1]); d0, d1 = (u0 - Vector(ax[1])).normalized(), (u1 - Vector(ax[-2])).normalized()
corps = [tuple(u0 + d0 * .034), tuple(u0 + d0 * .024)] + ax + [tuple(u1 + d1 * .024), tuple(u1 + d1 * .034)]; m = len(corps); centre.append(boudin('bouee', corps, lambda i: {0: .45, 1: .80}.get(min(i, m - 1 - i), 1), JAUNE))
for i in (2, 6, 10, 14): c0_, c1_ = Vector(ax[i]), Vector(ax[i + 1 if i < 14 else i + 1]); d_ = (c1_ - c0_).normalized(); centre.append(boudin('sangle', [tuple(c0_ - d_ * .019), tuple(c0_ - d_ * .0185), tuple(c0_ + d_ * .0185), tuple(c0_ + d_ * .019)], lambda j: (.9, 1.045, 1.045, .9)[j], BANDE))
for s in (-1, 1): centre.append(tige('crochet', [(XF + s * .105, ye - .006, zs - .012), (XF + s * .105, ye + .020, zs - .040), (XF + s * .105, ye - .030, zs - .128), (XF + s * .105, ye - .085, zs - .128)], .0045, INOX, 6, .018, 3))
# ---------- pataras ----------
a = Vector((0, SH(zs) + .02, zs - .10)); c = Vector((0, 16.3, ZM)); d = (c - a).normalized(); centre += [orienter(tournee('ridoir', [(.006, 0), (.006, .05), (.0125, .052), (.0125, .085), (.0095, .09), (.0095, .28), (.0125, .285), (.0125, .315), (.006, .318), (.006, .38)], INOX, (0, 0, 0), 'y', 10), a, d), boite('cadene', -.004, .004, SH(zs), SH(zs) + .06, zs - .118, zs - .082, INOX, .002, 1)]
# ---------- échelle de bain repliée, au passage ----------
XE = -.53
for s in (-1, 1): centre.append(tige('echelle', [(XE + s * .15, SH(zs) + .05, zs + .035), (XE + s * .15, SH(zs) + .44, zs + .055)], .0125, INOX, 8))
for s in (-1, 1): centre.append(tournee('bouchon', [(.0125, -.004), (.0150, -.002), (.0150, .010), (.011, .016), (0, .017)], NOIR, (XE + s * .15, SH(zs) + .44, zs + .055), 'y', 12))
for i in range(3): y = SH(zs) + .10 + .13 * i; centre.append(boite('marche', XE - .15, XE + .15, y - .009, y + .009, zs + .020, zs + .070, TECK, .004, 1))
for s in (-1, 1): centre.append(boite('gond', XE + s * .15 - .018, XE + s * .15 + .018, SH(zs) + .022, SH(zs) + .060, zs - .03, zs + .050, INOX, .004, 1))
# ---------- filoirs de la bosse d'enrouleur, au pied des chandeliers bâbord ----------
FI = [AV[1], AV[0], *CH[::-1]]; route_ = []
for p in FI:
    q = Vector((-(p.x - .045), p.y + .046, p.z)); centre += [tournee('rea', [(.017, -.007), (.017, -.005), (.012, 0), (.017, .005), (.017, .007)], NOIR, tuple(q), 'x', 14), boite('joues', q.x - .012, q.x - .009, q.y - .019, q.y + .019, q.z - .015, q.z + .015, INOX, .001, 1), boite('joues', q.x + .009, q.x + .012, q.y - .019, q.y + .019, q.z - .015, q.z + .015, INOX, .001, 1), boite('patte', q.x - .034, q.x + .012, q.y - .005, q.y + .005, q.z - .008, q.z + .008, INOX, .002, 1)]; route_ += [q.x, q.y + .017, q.z]
# taquet coinceur de la bosse, sur l'hiloire
zq = 2.55; xq = -(B_(zq) - cote(zq) - .10); yq = SH(zq) + haut(zq); centre += [boite('coinceur', xq - .030, xq + .030, yq, yq + .010, zq - .030, zq + .030, NOIR, .004, 1)] + [tournee('machoire', [(.014, .010), (.014, .030), (.011, .033), (0, .034)], ALU, (xq + s * .017, yq, zq), 'y', 12) for s in (-1, 1)]; route_ += [xq, yq + .022, zq]

for o in pieces + centre:                                                         # rien ne doit manquer d'UV pour le teck
    if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
demi = assembler(pieces, 'demi'); autre = demi.copy(); autre.data = demi.data.copy(); bpy.context.scene.collection.objects.link(autre); autre.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))); autre.data.flip_normals(); pont = assembler([demi, autre, *centre], 'pont')
pont['bosse'] = [round(q, 4) for q in route_]; pont['feu'] = [*FEU, ye - .035]; pont['tambour'] = [0, J0 + .02, J1 + .01]
ombrer(pont, .12, mini=.3); ombrer(tambour, .08, mini=.3); ombrer(ancre, .15, mini=.45); exporter([pont, tambour, ancre], os.path.join(SORTIES, 'pont.glb'))
par = {}
for q in pont.data.polygons: n_ = pont.data.materials[q.material_index].name; par[n_] = par.get(n_, 0) + len(q.vertices) - 2
print('pont', sum(par.values()), 'triangles', par)
if len(sys.argv) > 1:
    for f in ('cockpit', 'rouf'): bpy.ops.import_scene.gltf(filepath=os.path.join(SORTIES, f + '.glb'))
    for n_ in ('levier', 'chariot'): bpy.data.objects[n_].hide_render = True
    N = 40; zz = [zs - L * i / N for i in range(N + 1)]; nappe('pontage', [[P(x * H(z), SH(z) + .043 * b * (1 - x * x) * (.3 if abs(x) > .6 else 1) * (0 if T(z) < .75 else 1), z) for x in (-1, -.75, -.6, -.3, 0, .3, .6, .75, 1)] for z in zz if T(z) > .74], GEL)
    for sg in (-1, 1): nappe('lateral', [[P(sg * lerp(H(z), min(cabW(z) + .05 if T(z) > .303 else H(z) - .3, H(z)), i / 3), SH(z) + .015 * i / 3, z) for i in range(4)] for z in zz if T(z) < .75], GEL); nappe('bordé', [[P(sg * H(z), SH(z), z), P(sg * H(z) * .9, 0, z)] for z in zz], GEL)
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.split('.')[0] in ('pontage', 'lateral', 'bordé'): o.data.materials[0].use_backface_culling = False
    tambour.matrix_world = Matrix.Translation(P(0, J0 + .02, J1 + .01)) @ P(*dir_e).to_track_quat('Z', 'Y').to_matrix().to_4x4()
    V = [((-1.0, 2.35, -3.3), (.1, 1.45, -5.0)), ((.75, 1.95, -3.75), (.08, 1.42, -4.75)), ((-1.4, 2.5, 7.0), (0, 1.1, 4.4)), ((-2.5, 1.9, 1.6), (-1.3, 1.2, .2)), ((1.2, 1.9, -6.4), (.1, 1.4, -5.2)), ((-1.0, 1.75, 3.0), (-1.5, 1.2, .8)), ((.35, 2.0, 6.3), (.85, 1.45, 5.0))]; rendre(sys.argv[1], V[int(sys.argv[2]):int(sys.argv[3])] if len(sys.argv) > 3 else V)
