"""Cabine du croiseur. python3 blender/cabine.py [rendu.jpg] -> blender/sorties/cabine.glb et cabine_lumiere.png

De l'arrière à l'étrave : échelle et moteur derrière, cuisine à bâbord, table à cartes à tribord, carré, cloison, couchette avant.
Ce qui bouge ou se touche est une pièce à part (rupteur, coupe, echelle…) ; le jeu la pose d'après le plan `plan` du modèle.
La lumière est cuite dans une image à part (deuxième dépliage) : rouge, le jour par les hublots et la descente ; vert, les plafonniers ; bleu, la lampe rouge.
"""
import sys, os, math, json, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from coque import *
from mathutils import Vector, Matrix; from mathutils.bvhtree import BVHTree
vide(); random.seed(4); VITE = '--vite' in sys.argv; IMG = next((a for a in sys.argv[1:] if a.endswith('.jpg')), None)
def bois_(nom, f, r): m = Matiere(nom, (.8, .8, .8), r); nt = m.nt; uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(SORTIES, f)); nt.links.new(uv.outputs[0], t.inputs[0]); m.mettre('Base Color', t.outputs[0]); return m.m
BOIS, SOL = bois_('bois', 'bois_couleur.png', .28), bois_('plancher', 'plancher_couleur.png', .34)
VINYLE, STRAT, TISSU, NOIR, INOX, LAITON = simple('vinyle', (.80, .785, .74), .6), simple('stratifie', (.70, .69, .655), .3), simple('coussin', (.055, .085, .135), .9), simple('noir', (.014, .014, .015), .5), Matiere('inox', (.76, .765, .77), .2, 1.).m, Matiere('laiton', (.83, .60, .25), .24, 1.).m
BLANC, LUM, PAPIER, ROUGE = simple('email', (.80, .80, .78), .25), simple('lampe', (.9, .9, .86), .4), simple('papier', (.78, .75, .66), .9), simple('rouge', (.45, .03, .02), .35)
fixes = []; plan = {}
def ajoute(*o): fixes.extend(o); return o[0]
def fil(o, sens='y', ech=1.):
    """Dépliage du bois : le fil suit l'axe donné, le reste en travers. Chaque pièce vient d'un autre endroit de la feuille."""
    du, dv = random.random(), random.random(); me = o.data; lu = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap'); ax = {'x': 0, 'y': 1, 'z': 2}[sens]
    for p in me.polygons:
        n = p.normal; n = (abs(n.x), abs(n.z), abs(n.y)); a = max((i for i in range(3) if i != ax), key=lambda i: n[i]); t = next(i for i in range(3) if i != ax and i != a)
        for li, vi in zip(p.loop_indices, p.vertices):
            c = me.vertices[vi].co; q = (c.x, c.z, -c.y); lu.data[li].uv = (q[t] / 1.2 * ech + du, q[ax] / 2.4 * ech + dv) if n[a] > n[ax] else (q[t] / 1.2 + du, q[a] / 2.4 + dv)
    return o
def bloc(nom, x0, x1, y0, y1, z0, z1, mat=BOIS, r=.004, seg=2, sens='y'): o = boite(nom, min(x0, x1), max(x0, x1), y0, y1, z0, z1, mat, r, seg); return fil(o, sens)
def lame(nom, contour, z0, z1, mat, r=0, sens='y'):
    """Plaque découpée : contour (x, y) dans le plan de la cloison, épaisseur de z0 à z1."""
    n = len(contour); v = [P(x, y, z) for z in (z0, z1) for x, y in contour]; f = [tuple(range(n)), tuple(range(n, 2 * n))[::-1]] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]
    o = objet(nom, maille(nom, v, f), mat, True, 35); c = P(sum(p[0] for p in contour) / n, sum(p[1] for p in contour) / n, (z0 + z1) / 2); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if r: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if e.calc_face_angle(0) > .8], offset=r, segments=2, profile=.5, affect='EDGES')
    bm.to_mesh(o.data); bm.free(); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.set_sharp_from_angle(angle=math.radians(35)); return fil(o, sens)
# ---------- la coque vue du dedans ----------
S0, EP = -.35, .035                                                             # niveau du plancher, épaisseur du vaigrage
def kb(z): t = T(z); return -.9 * max(0, 1 - (abs(t - .5) / .5) ** 2.4) ** .8 + .14 * min(1, max(0, (.16 - t) / .16)) ** 2
def bord(z, y):
    """Demi-largeur intérieure de la coque à la hauteur y."""
    k = kb(z) + EP; s = SH(z); c = min(1, max(0, (y - k) / (s - k))) ** (1 / 1.05); return max(.0, H(z) / .985 * max(0, 1 - (1 - c) ** 2) ** .31 - EP)
plaf = lambda z, x: SH(z) + RH(z) + .09 * chute(z) * (1 - (x / max(.2, cabW(z))) ** 2) - .045                     # sous le toit du rouf
paroi = lambda z, u: (lerp(cabW(z), cabW(z) - .07 * chute(z), u) - .035, lerp(SH(z) + .03, SH(z) + RH(z) - .03, u))   # face intérieure du rouf, u de bas en haut
ZA, ZC, ZF = Z1 - .02, -1.40, -4.45                                             # cloison de descente, grande cloison, pointe avant
def coupe_(z, y0=S0, n=10):
    """La section intérieure, à tribord, du plancher à l'axe du plafond."""
    s = SH(z) - .035; w = paroi(z, 0)[0]; P_ = [(bord(z, lerp(y0, s, i / n)), lerp(y0, s, i / n)) for i in range(n + 1)]; P_ += [(lerp(P_[-1][0], w, .5), s), (w, s)] if P_[-1][0] > w + .03 else []
    if chute(z) > .15: P_ += [paroi(z, u) for u in (.02, .5, .97)] + [(paroi(z, 1)[0] * k, plaf(z, paroi(z, 1)[0] * k)) for k in (.93, .7, .4, 0)]
    else: P_ += [(P_[-1][0] * k, s + .03 * (1 - k)) for k in (.6, .3, 0)]
    return P_
def cloison(nom, z, ep, x0, x1, mat=BOIS, y0=S0):
    """Un morceau de cloison entre x0 et x1, qui suit la coque et le toit."""
    C = [p for p in coupe_(z, y0)]; haut_ = [p for p in C if x0 < p[0] < x1]; f = lambda x: next((lerp(b[1], a[1], (x - b[0]) / (a[0] - b[0])) for a, b in zip(C, C[1:]) if b[0] <= x <= a[0] and a[0] - b[0] > 1e-4 and a[1] > SH(z) - .1), C[-1][1])
    return lame(nom, [(x0, y0)] + ([(x1, y0), (x1, f(x1))] if x1 < C[0][0] else [(C[0][0], y0)]) + haut_ + [(x0, f(x0))], z - ep / 2, z + ep / 2, mat)
def miroir(o):
    q = o.copy(); q.data = o.data.copy(); bpy.context.scene.collection.objects.link(q); b = bmesh.new(); b.from_mesh(q.data)
    for v in b.verts: v.co.x = -v.co.x
    bmesh.ops.reverse_faces(b, faces=b.faces); b.to_mesh(q.data); b.free(); return q
def deux(o): ajoute(o, miroir(o)); return o
# ---------- plafond, parois du rouf avec leurs hublots, dessous des passavants ----------
HUB = ((1.42, .20), (.08, -1.02), (-1.14, -1.62)); PAN = ((-.55, .27), (-1.92, .25)); U0, U1 = .22, .84
zp = sorted({*[lerp(ZA, -2.78, i / 44) for i in range(45)], *[a for q in HUB for a in q], *[c + s * w for c, w in PAN for s in (-1, 1)], 1.24, ZC, ZC - .03})
def trou(z): return any(b < z < a for a, b in HUB)
us = (.0, .10, U0, .42, .63, U1, .93, 1.); mur = nappe('mur', [[P(*(lambda p: (p[0], plaf(z, p[0]) + .020 if u == 1 else p[1], z))(paroi(z, u))) for u in us] for z in zp], VINYLE, lambda i, j: trou((zp[i] + zp[i + 1]) / 2) and 2 <= j < 5); deux(tourner(mur, lambda f: -f.normal.x))
xs = (0, .12, .25, .27, .40, .60, .80, .92, 1.)
def xp(z, k): w = paroi(z, 1)[0]; q = xs[k]; return min(w, q) if q <= .27 else lerp(.27, w, (q - .27) / .73) if w > .3 else w * q
CAPOT = 1.24                                                                    # le capot coulissant découvre le toit de la descente jusqu'ici
def hp(z, x): return z > CAPOT and x < .269 or any(abs(z - c) < w and x < w - .001 for c, w in PAN)
toit = nappe('plafond', [[P(xp(z, k), plaf(z, xp(z, k)), z) for k in range(len(xs))] for z in zp], VINYLE, lambda i, j: hp((zp[i] + zp[i + 1]) / 2, (xp(zp[i], j) + xp(zp[i], j + 1)) / 2)); deux(tourner(toit, lambda f: -f.normal.z))
pas_ = nappe('passavant', [[P(lerp(paroi(z, 0)[0], bord(z, SH(z) - .035), k), SH(z) - .035 + (.070 * (1 - k * 8) if k < .125 else 0), z) for k in (0, .06, .125, .5, 1)] for z in zp], VINYLE); deux(tourner(pas_, lambda f: -f.normal.z))
cor = nappe('corniche', [[P(paroi(z, 0)[0] + a, SH(z) + b_, z) for a, b_ in ((.010, .052), (-.010, .050), (-.016, .042), (-.016, -.030), (-.008, -.040), (.030, -.040))] for z in zp if z > -2.6], BOIS); deux(fil(tourner(cor, lambda f: -f.normal.x), 'z'))   # baguette au pied du rouf
for a, b_ in HUB:                                                               # encadrement de hublot en teck, arrondi
    r = .05; c = []
    for cz, cu, a0 in ((a - r, U1, 0), (b_ + r, U1, 90), (b_ + r, U0, 180), (a - r, U0, 270)):
        for i in range(5): t = math.radians(a0 + 22.5 * i); c.append((cz + r * math.cos(t), cu, math.sin(t)))
    def pt(z, u, s, d, e): h = paroi(z, 1)[1] - paroi(z, 0)[1]; m = (a + b_) / 2; z_ = z + d * (1 if z > m else -1); u_ = u - (.05 * (1 if u > .5 else -1) - s * .05) / h + d * (1 if u > .5 else -1) / h; x, y = paroi(z_, u_); return P(x - e, y, z_)
    deux(fil(tourner(anneaux('cadre', [[pt(z, u, s, d, e) for z, u, s in c] for d, e in ((0, -.03), (0, .010), (.004, .014), (.026, .014), (.030, .010), (.030, -.004))], BOIS, 40, (False, False)), lambda f: -f.normal.x), 'z'))
for c, w in PAN:                                                                # habillage des panneaux de pont
    y = plaf(c, 0); R = [[(sx * (w + d), h, c + sz * (w + d)) for sx, sz in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for d, h in ((0, .07), (0, -.012), (.006, -.018), (.040, -.018), (.046, -.012), (.046, .02))]
    ajoute(fil(tourner(anneaux('trappe', [[P(x, plaf(z, x) + h, z) for x, h, z in q] for q in R], BOIS, 40, (False, False)), lambda f: P(0, y - .3, c).dot(f.normal) - f.calc_center_median().dot(f.normal)), 'x'))
deux(bloc('surbau', .268, .290, plaf(1.6, .27) - .016, plaf(1.6, .27) + .055, CAPOT - .02, ZA - .012, BOIS, .004, 2, 'z')); ajoute(bloc('surbau', -.290, .290, plaf(CAPOT, 0) - .030, plaf(CAPOT, 0) + .050, CAPOT - .022, CAPOT, BOIS, .004, 2, 'x'))   # surbau de l'ouverture
for z in (1.10, .12, -1.08): ajoute(fil(tourner(objet('barrot', maille('barrot', [P(x, plaf(z, x) - e, z + d) for x in [paroi(z, 1)[0] * (i / 8 - 1) for i in range(17)] for d, e in ((-.03, -.01), (-.026, .012), (.026, .012), (.03, -.01))], [(i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4) for i in range(16) for j in range(3)]), BOIS, True, 40), lambda f: -f.normal.z), 'x'))
for x in (.44,):                                                                # mains courantes au plafond
    for za, zb in ((.95, .30), (-.05, -.95)): o = tige('main', [(x, plaf(za, x) + .01, za), (x, plaf(za, x) - .055, za - .05), (x, plaf(zb, x) - .055, zb + .05), (x, plaf(zb, x) + .01, zb)], .013, BOIS, 10, .035, 4); deux(fil(o, 'z'))
# ---------- plancher, bas de coque ----------
sol = nappe('sol', [[P(x, S0, z) for x in (-bord(z, S0) - .012, -.85, -.29, 0, .29, .85, bord(z, S0) + .012)] for z in [ZA + .012, ZA - .29, *[lerp(ZA - .29, -2.15, i / 23) for i in range(1, 24)]]], SOL); tourner(sol, lambda f: f.normal.z)
bm = bmesh.new(); bm.from_mesh(sol.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.calc_center_median().x) < .29 and min(-v.co.y for v in f.verts) > ZA - .295], context='FACES'); bm.to_mesh(sol.data); bm.free()   # ouvert sous le moteur
lu = sol.data.uv_layers.new(name='UVMap')
for p in sol.data.polygons:
    for li, vi in zip(p.loop_indices, p.vertices): c = sol.data.vertices[vi].co; lu.data[li].uv = ((c.x + .03) / .48, c.y / 1.92)
ajoute(sol)
for z in (.55, -.62): ajoute(bloc('trappe_sol', -.17, .17, S0 - .002, S0 + .0012, z - .22, z + .22, SOL, .0008, 1), tournee('anneau', [(.021, .0), (.021, .002), (.016, .003), (.014, .0012), (.001, .0012)], INOX, (0, S0 + .001, z + .15), 'y', 16))
# ---------- cloison de descente, portes de la cabine arrière et du cabinet de toilette ----------
yl = SH(Z1) + .53; HO = .30
ajoute(cloison('cl_ar', ZA, .024, HO + .012, 9)); ajoute(miroir(fixes[-1])); ajoute(lame('seuil', [(-HO - .012, .60), (HO + .012, .60), (HO + .012, .86), (-HO - .012, .86)], ZA - .012, ZA + .012, BOIS, 0, 'x'))
def porte(x0, x1, y0, y1, z, s, ouverte=0):
    """Porte et son huisserie, sur la face avant (s = -1) ou arrière (s = 1) d'une cloison en z."""
    e = .034; L_ = [bloc('huis', x0 - e, x0, y0, y1 + e, z, z + s * .02), bloc('huis', x1, x1 + e, y0, y1 + e, z, z + s * .02), bloc('huis', x0 - e, x1 + e, y1, y1 + e, z, z + s * .021, BOIS, .004, 2, 'x')]
    d = [bloc('porte', x0 + .003, x1 - .003, y0 + .02, y1 - .003, z, z + s * .012, BOIS, .003), bloc('moulure', x0 + .07, x1 - .07, y1 - .36, y1 - .10, z + s * .012, z + s * .016, BOIS, .003), *[bloc('lame', x0 + .085, x1 - .085, y1 - .335 + i * .026, y1 - .317 + i * .026, z + s * .014, z + s * .022, BOIS, .002, 1, 'x') for i in range(9)]]
    xk = x0 + .045; d += [tournee('rosace', [(.020, 0), (.020, .003), (.014, .006), (.001, .006)], INOX, (xk, (y0 + y1) / 2, z + s * .012), 'z', 18), bloc('bec', xk - .008, xk + .085, (y0 + y1) / 2 - .009, (y0 + y1) / 2 + .009, z + s * .034, z + s * .046, INOX, .005, 2), tige('axe', [(xk, (y0 + y1) / 2, z + s * .01), (xk, (y0 + y1) / 2, z + s * .042)], .007, INOX, 10)]
    if s < 0: d = [tourner(q, lambda f: 1) if False else q for q in d]
    ajoute(*L_, *d)
porte(-1.02, -.52, S0 + .10, 1.16, ZA - .012, -1); porte(.56, 1.04, S0 + .10, 1.16, ZA - .012, -1)
zg = [lerp(ZA, ZC, i / 16) for i in range(17)]; deux(tourner(nappe('vaigrage', [[P(bord(z, y) , y, z) for y in [lerp(S0, SH(z) - .033, i / 9) for i in range(10)]] for z in zg], VINYLE), lambda f: -f.normal.x))
# ---------- cuisine en L, à bâbord ----------
FO, EV = (.92, 1.40), (.30, .72)                                                # four sur cardan, évier
g = -1; PT = .55; XC = .50                                                      # hauteur du plan de travail, bord côté passage
def corps(nom, z0, z1, x0, y0, y1, s, mat=BOIS): return bloc(nom, s * x0, s * (min(bord(z0, y0 + .02), bord(z1, y0 + .02)) - .0), y0, y1, z0, z1, mat, .004)
ajoute(bloc('meuble', -XC - .02, -XC - .04, S0 + .07, PT - .035, .12, FO[0], BOIS, .003), bloc('meuble', -XC - .02, -XC - .04, S0 + .07, PT - .035, FO[1], 1.62, BOIS, .003), corps('retour', .12, .14, XC + .02, S0 + .07, PT - .035, g), corps('retour', 1.60, 1.62, XC + .02, S0 + .07, PT - .035, g), corps('plinthe', .14, 1.60, XC + .06, S0, S0 + .075, g, NOIR))
def plan_travail(nom, x0, x1, z0, z1, trous, y, ep, mat):
    X, Z = sorted({x0, x1, *[q for t in trous for q in t[:2]]}), sorted({z0, z1, *[q for t in trous for q in t[2:]]}); v = {}; F = []
    for i in range(len(X) - 1):
        for j in range(len(Z) - 1):
            if any(t[0] <= X[i] < t[1] and t[2] <= Z[j] < t[3] for t in trous): continue
            F.append(bloc(nom, X[i], X[i + 1], y - ep, y, Z[j], Z[j + 1], mat, 0, 1, 'z'))
    return F
XE = 1.02; ajoute(*plan_travail('plan', -1.45, -XC, .12, 1.62, [(-XE, -XC, *FO), (-.94, -.62, *EV)], PT, .035, STRAT))
ajoute(bloc('listel', -XC - .014, -XC + .012, PT - .04, PT + .045, .12, FO[0], BOIS, .006, 3, 'z'), bloc('listel', -XC - .014, -XC + .012, PT - .04, PT + .045, FO[1], 1.62, BOIS, .006, 3, 'z'), bloc('listel', -1.40, -XC + .012, PT - .04, PT + .045, .10, .126, BOIS, .006, 3, 'x'), bloc('glaciere', -1.00, -.62, PT, PT + .004, 1.44, 1.60, STRAT, .003, 2))
cuve = [[P(-.78 + sx * w, y, (EV[0] + EV[1]) / 2 + sz * l) for sx, sz in ((1, .82), (.8, 1), (-.8, 1), (-1, .82), (-1, -.82), (-.8, -1), (.8, -1), (1, -.82))] for w, l, y in ((.178, .228, PT + .003), (.160, .210, PT + .004), (.152, .202, PT - .004), (.146, .196, PT - .13), (.12, .17, PT - .15), (.02, .02, PT - .153))]; ajoute(tourner(anneaux('evier', cuve, INOX, 50, (False, True)), lambda f: f.normal.z))
ajoute(tournee('bonde', [(.022, 0), (.022, .003), (.012, .001), (.001, .001)], NOIR, (-.78, PT - .152, .51)), tige('robinet', [(-1.02, PT, .51), (-1.02, PT + .20, .51), (-.90, PT + .24, .51), (-.84, PT + .17, .51)], .010, INOX, 12, .05, 6), tournee('pied_r', [(.026, 0), (.026, .008), (.016, .014), (.013, .05)], INOX, (-1.02, PT, .51)), bloc('levier_r', -1.005, -.955, PT + .055, PT + .065, .503, .517, INOX, .003))
# cuisinière : façade, porte vitrée, deux feux, grille, serre-casseroles, bouilloire
zc = (FO[0] + FO[1]) / 2; cz0, cz1 = FO[0] + .012, FO[1] - .012
ajoute(bloc('niche', -XE - .01, -XE + .0, S0 + .1, PT, FO[0], FO[1], NOIR, 0), bloc('four', -.98, -.53, PT - .50, PT - .01, cz0, cz1, INOX, .008), bloc('porte_four', -.532, -.508, PT - .47, PT - .12, cz0 + .01, cz1 - .01, NOIR, .006), bloc('vitre_four', -.510, -.505, PT - .43, PT - .20, cz0 + .06, cz1 - .06, simple('verre_noir', (.02, .02, .022), .06), .003), tige('poignee_four', [(-.51, PT - .145, cz0 + .05), (-.482, PT - .145, cz0 + .05), (-.482, PT - .145, cz1 - .05), (-.51, PT - .145, cz1 - .05)], .007, INOX, 10, .015, 3), bloc('bandeau', -.532, -.512, PT - .11, PT - .015, cz0, cz1, INOX, .004))
for i in range(4): ajoute(tournee('bouton', [(.019, 0), (.019, .003), (.0155, .006), (.0145, .022), (.012, .024), (.001, .024)], NOIR, (-.512, PT - .06, cz0 + .075 + i * .102), 'x', 18))
for z in (zc - .105, zc + .105):
    ajoute(tournee('bruleur', [(.050, 0), (.050, .006), (.036, .012), (.036, .020), (.030, .024), (.001, .024)], NOIR, (-.76, PT - .010, z), 'y', 22))
    for a in range(4): q = a * math.pi / 2 + .785; ajoute(tige('grille', [(-.76 + .028 * math.cos(q), PT + .026, z + .028 * math.sin(q)), (-.76 + .098 * math.cos(q), PT + .026, z + .098 * math.sin(q)), (-.76 + .098 * math.cos(q), PT - .008, z + .098 * math.sin(q))], .0035, NOIR, 6, .012, 2))
ajoute(tige('serre', [(-.55, PT - .005, cz0 + .02), (-.55, PT + .055, cz0 + .02), (-.55, PT + .055, cz1 - .02), (-.55, PT - .005, cz1 - .02)], .006, INOX, 10, .02, 3), tige('serre', [(-.96, PT - .005, cz0 + .02), (-.96, PT + .055, cz0 + .02), (-.96, PT + .055, cz1 - .02), (-.96, PT - .005, cz1 - .02)], .006, INOX, 10, .02, 3))
kx, ky, kz = -.76, PT + .030, zc + .105; ajoute(tournee('bouilloire', [(.078, 0), (.084, .006), (.084, .05), (.074, .085), (.045, .108), (.028, .112), (.028, .118), (.001, .122)], INOX, (kx, ky, kz), 'y', 28), tournee('pommeau', [(.006, .120), (.013, .128), (.012, .140), (.001, .144)], NOIR, (kx, ky, kz), 'y', 14), tige('bec_b', [(kx + .06, ky + .05, kz), (kx + .115, ky + .085, kz), (kx + .13, ky + .105, kz)], .011, INOX, 10, .02, 3), tige('anse', [(kx, ky + .09, kz - .062), (kx, ky + .19, kz - .055), (kx, ky + .19, kz + .055), (kx, ky + .09, kz + .062)], .006, NOIR, 10, .03, 4))
def facade(x, s, y0, y1, z0, z1, trait=1):
    """Porte de placard ou tiroir : panneau, moulure, bouton-poussoir."""
    a, b_ = x, x + s * .014; ajoute(bloc('facade', a, b_, y0, y1, z0, z1, BOIS, .004), bloc('creux', b_, b_ + s * .002, y0 + .035, y1 - .035, z0 + .035, z1 - .035, BOIS, .0015, 1)); ajoute(tournee('poussoir', [(.013, 0), (.013, .003), (.009, .005), (.008, .003), (.001, .003)], LAITON, (b_ + s * .000, y1 - .025 if y1 - y0 < .2 else y1 - .05, (z0 + z1) / 2 if y1 - y0 < .2 else z0 + .025), 'x', 14))
facade(-XC - .02, 1, S0 + .10, PT - .20, .16, .52); facade(-XC - .02, 1, S0 + .10, PT - .20, .54, .90); facade(-XC - .02, 1, PT - .18, PT - .06, .16, .52); facade(-XC - .02, 1, PT - .18, PT - .06, .54, .90); facade(-XC - .02, 1, S0 + .10, PT - .06, 1.43, 1.60)
# équipets de la cuisine, sous le passavant : portes coulissantes, assiettes, bocaux
def equipet(s, z0, z1, x0, y0, y1, portes=0):
    n = max(2, round((z1 - z0) / .3)); zz = [lerp(z0, z1, i / n) for i in range(n + 1)]
    ajoute(tourner(nappe('fond', [[P(s * (bord(z, y) - .004), y, z) for y in (y0 - .02, (y0 + y1) / 2, y1 + .02)] for z in zz], VINYLE), lambda f: -s * f.normal.x), bloc('tablette', s * x0, s * (min(bord(z0, y0), bord(z1, y0)) + .02), y0 - .018, y0, z0, z1, BOIS, .003, 1, 'z'), bloc('lisse', s * x0, s * (x0 + .018), y0 - .022, y0 + (.0 if portes else .055), z0, z1, BOIS, .005, 2, 'z'))
    for z in (z0, z1): ajoute(bloc('joue', s * x0, s * (min(bord(z0, y0), bord(z1, y0)) + .02), y0, y1, z - .009, z + .009, BOIS, .003))
    if portes: ajoute(bloc('lisse_h', s * x0, s * (x0 + .02), y1 - .022, y1, z0, z1, BOIS, .004, 2, 'z')); d = (z1 - z0) / portes; [ajoute(bloc('coulisse', s * (x0 + .004 + .008 * (i % 2)), s * (x0 + .011 + .008 * (i % 2)), y0 + .002, y1 - .02, z0 + d * i, z0 + d * (i + 1) + .02 * (i < portes - 1), BOIS, .002), tournee('doigt', [(.018, 0), (.018, .0015), (.013, .002), (.011, .0005), (.001, .0005)], LAITON, (s * (x0 + .004 + .008 * (i % 2)), (y0 + y1) / 2, z0 + d * (i + .5)), 'x', 16)) for i in range(portes)]
equipet(-1, .14, 1.60, 1.17, .74, SH(1) - .035, 4)
ajoute(tourner(nappe('credence', [[P(-min(bord(z, y) - .003, 1.45), y, z) for y in (PT - .02, .64, .725)] for z in (.12, .5, 1., 1.62)], STRAT), lambda f: f.normal.x))
# ---------- table à cartes, à tribord ----------
TY, TX, TZ = .40, (.50, 1.24), (.50, 1.16); ajoute(corps('caisson_t', .47, .52, .48, S0, TY + .30, 1), bloc('tiroir_t', .50, 1.24, TY - .10, TY - .022, TZ[0], TZ[1], BOIS, .004, 2, 'x'), bloc('dessus_t', *TX, TY - .022, TY, *TZ, BOIS, .004, 2, 'x'), bloc('rebord_t', .488, .506, TY - .03, TY + .022, *TZ, BOIS, .006, 3, 'z'), bloc('rebord_t', .49, 1.24, TY - .03, TY + .022, TZ[1] - .004, TZ[1] + .014, BOIS, .006, 3, 'x'), bloc('jambe_t', .50, .53, S0, TY - .02, TZ[1] - .06, TZ[1] - .01), corps('joue_t', TZ[1] + .52, TZ[1] + .55, .50, S0, .62, 1))
ajoute(bloc('siege', .52, 1.20, S0 + .02, S0 + .36, TZ[1] + .10, TZ[1] + .52, BOIS, .006), bloc('coussin_n', .53, 1.18, S0 + .36, S0 + .45, TZ[1] + .11, TZ[1] + .51, TISSU, .030, 4)); facade(.52, -1, S0 + .06, S0 + .32, TZ[1] + .13, TZ[1] + .49)
# tableau de bord du navigateur : un panneau de teck incliné contre la muraille, au-dessus de la table
XN = 1.20; ajoute(bloc('fronton', XN, XN + .02, TY, .985, TZ[0] - .0, TZ[1] + .10, BOIS, .004, 2, 'z'), bloc('dessus_f', XN - .012, 1.52, .985, 1.003, TZ[0], TZ[1] + .10, BOIS, .005, 2, 'z'))
plan['elec'] = [XN - .006, .725, .86, .40, .492]; e = plan['elec']; ajoute(bloc('cadre_e', XN - .010, XN + .004, e[1] - e[4] / 2 - .012, e[1] + e[4] / 2 + .012, e[2] - e[3] / 2 - .012, e[2] + e[3] / 2 + .012, NOIR, .005, 2))
plan['vhf'] = [XN - .055, .87, .575]; ajoute(bloc('vhf', XN - .055, XN, .82, .92, .505, .645, NOIR, .010, 3), bloc('ecran_v', XN - .058, XN - .054, .862, .905, .56, .635, simple('verre_noir2', (.03, .045, .03), .1), .003), tournee('vol', [(.013, 0), (.012, .012), (.001, .013)], NOIR, (XN - .055, .838, .535), 'x', 16), tournee('sq', [(.013, 0), (.012, .012), (.001, .013)], NOIR, (XN - .055, .838, .575), 'x', 16))
ajoute(bloc('combine', XN - .045, XN - .002, .60, .72, .515, .565, NOIR, .012, 3))
C = [(XN - .02, .60, .54)] + [(XN - .03 - .010 * math.cos(i * 1.257), .60 - .10 * math.sin(math.pi * i / 60) - .0 * i, .54 + .055 * i / 60 + .010 * math.sin(i * 1.257)) for i in range(61)] + [(XN - .03, .82, .60)]; ajoute(tige('cordon', C, .0028, NOIR, 5, .002, 1))
ajoute(tige('liseuse', [(XN, .955, 1.12), (XN - .07, .965, 1.12), (XN - .14, .90, 1.08), (XN - .20, .86, 1.04)], .006, NOIR, 8, .04, 5), tournee('tete_l', [(.001, .0), (.012, .0), (.021, .026), (.021, .040), (.001, .034)], NOIR, (XN - .205, .825, 1.035), 'y', 16), tournee('ampoule', [(.018, .006), (.010, .002), (.001, .001)], simple('lampe_r', (.5, .12, .08), .4), (XN - .205, .825, 1.035), 'y', 14)); plan['liseuse'] = [XN - .205, .83, 1.035]
plan['carte'] = [(TX[0] + XN) / 2 - .03, TY + .0015, (TZ[0] + TZ[1]) / 2, .58, .56]
surfs = []
def surf(nom, bg, bd, hd, hg, vers, n=1):
    """Face lisible : bas gauche, bas droite, haut droite, haut gauche, vus par le lecteur. vers : où est le lecteur."""
    m = maille(nom, [P(*q) for q in (bg, bd, hd, hg)], [(0, 1, 2, 3)]); lu = m.uv_layers.new(name='UVMap'); [setattr(lu.data[i], 'uv', q) for i, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; o = objet(nom, m, PAPIER, False); tourner(o, lambda f: f.normal.dot(P(*vers))); surfs.append(o); return o
def disque(nom, x, y, z, r, n=36):
    a = [2 * math.pi * i / n for i in range(n)]; m = maille(nom, [P(x + r * math.cos(q), y + r * math.sin(q), z) for q in a], [tuple(range(n))]); lu = m.uv_layers.new(name='UVMap'); [setattr(lu.data[i], 'uv', (.5 + .5 * math.cos(a[v]), .5 + .5 * math.sin(a[v]))) for i, v in enumerate(m.polygons[0].vertices)]; o = objet(nom, m, PAPIER, False); tourner(o, lambda f: -f.normal.y); surfs.append(o); return o
x, y, z, w, h = plan['elec']; surf('s_elec', (x - .0055, y - h / 2, z - w / 2), (x - .0055, y - h / 2, z + w / 2), (x - .0055, y + h / 2, z + w / 2), (x - .0055, y + h / 2, z - w / 2), (-1, 0, 0))
surf('s_vhf', (XN - .0585, .864, .562), (XN - .0585, .864, .633), (XN - .0585, .903, .633), (XN - .0585, .903, .562), (-1, 0, 0))
x, y, z, w, h = plan['carte']; surf('s_carte', (x - w / 2, y, z + h / 2), (x + w / 2, y, z + h / 2), (x + w / 2, y, z - h / 2), (x - w / 2, y, z - h / 2), (0, 1, 0))
# livre de bord ouvert, posé de biais au bas de la carte
def tourne(px, pz, a, u, v): return px + u * math.cos(a) + v * math.sin(a), pz - u * math.sin(a) + v * math.cos(a)
LV = (.70, 1.035, .10); hb = lambda u: .004 + .011 * math.exp(-((abs(u) - .035) / .045) ** 2) * min(1, abs(u) / .012); us_ = [-.145 + .29 * i / 20 for i in range(21)]
v_ = [P(*(lambda q: (q[0], TY + .004 + hb(u), q[1]))(tourne(LV[0], LV[1], LV[2], u, w))) for w in (.103, -.103) for u in us_]; m = maille('s_livre', v_, [(i, i + 1, i + 22, i + 21) for i in range(20)]); lu = m.uv_layers.new(name='UVMap')
for p in m.polygons:
    for li, vi in zip(p.loop_indices, p.vertices): lu.data[li].uv = ((vi % 21) / 20, vi // 21)
o = objet('s_livre', m, PAPIER, True); tourner(o, lambda f: f.normal.z); surfs.append(o); plan['livre'] = [LV[0], TY + .01, LV[1]]
def biais(o, px, pz, a): o.data.transform(Matrix.Translation(P(px, 0, pz)) @ Matrix.Rotation(a, 4, 'Z')); return o
ajoute(biais(bloc('couv', -.150, .150, TY + .002, TY + .0045, -.108, .108, simple('couverture', (.02, .06, .11), .6), .001, 1), *LV))
ajoute(biais(bloc('tranche', -.143, .143, TY + .0045, TY + .0075, -.102, .102, PAPIER, 0, 1), *LV))
# GPS portatif, appuyé au fronton ; crayon, compas à pointes sèches, règle, gomme
gx, gz = 1.125, .64; ajoute(biais(bloc('gps', -.029, .029, TY + .002, TY + .030, -.066, .066, NOIR, .010, 4), gx, gz, -.12), biais(tige('antenne', [(.014, TY + .016, -.06), (.014, TY + .018, -.088)], .008, NOIR, 10), gx, gz, -.12)); [ajoute(biais(bloc('touche', x_ - .005, x_ + .005, TY + .029, TY + .032, z_ - .004, z_ + .004, simple('gris', (.25, .26, .27), .6), .0015, 1), gx, gz, -.12)) for x_ in (-.013, .0, .013) for z_ in (.018, .034, .048)]
q = [(lambda r: (r[0], TY + .0306, r[1]))(tourne(gx, gz, -.12, *c)) for c in ((-.022, .008), (.022, .008), (.022, -.048), (-.022, -.048))]; surf('s_gps', *q, (0, 1, 0)); plan['gps'] = [gx, TY + .03, gz]
ajoute(tige('crayon', [(.94, TY + .006, .97), (1.06, TY + .006, .865)], .0036, simple('crayon', (.55, .36, .03), .5), 6), tige('mine', [(1.06, TY + .006, .865), (1.0705, TY + .0058, .856)], .0022, PAPIER, 6), bloc('gomme', 1.00, 1.045, TY + .002, TY + .013, 1.03, 1.052, simple('gomme', (.62, .60, .56), .9), .003, 2))
ajoute(tige('pointe', [(.735, TY + .016, .700), (.800, TY + .006, .600)], .0030, LAITON, 8), tige('pointe', [(.735, TY + .016, .700), (.690, TY + .006, .590)], .0030, LAITON, 8), tournee('charniere_c', [(.010, 0), (.011, .003), (.011, .012), (.006, .016), (.001, .016)], LAITON, (.735, TY + .010, .700), 'y', 18))
cr = simple('regle', (.42, .50, .42), .12); ajoute(biais(bloc('cras', -.075, .075, TY + .002, TY + .0045, -.0275, .0275, cr, .001, 1), .93, .78, .35)); [ajoute(biais(bloc('trait', -.070, .070, TY + .0046, TY + .0048, z_ - .0005, z_ + .0005, NOIR, 0, 1), .93, .78, .35)) for z_ in (-.018, 0, .018)]
equipet(1, .52, 1.66, 1.17, .74 if False else 1.004, SH(1) - .035) if False else None
# ---------- carré : banquettes, dossiers, équipets, table, épontille ----------
SY, SX = .08, .60
for s in (-1, 1):
    za, zb = (.44 if s > 0 else .10), ZC + .03; ajoute(corps('caisson', zb, za, SX + .02, S0 + .06, SY - .10, s), corps('plinthe_c', zb, za, SX + .06, S0, S0 + .065, s, NOIR), bloc('listel_b', s * (SX + .004), s * (SX + .024), SY - .13, SY - .02, zb, za, BOIS, .006, 3, 'z'))
    n = 2; d = (za - zb) / n
    for i in range(n): ajoute(bloc('assise', s * (SX + .012), s * 1.16, SY - .10, SY + .02, zb + d * i + .004, zb + d * (i + 1) - .004, TISSU, .034, 4), bloc('dossier', s * 1.10, s * 1.235, SY + .025, SY + .44, zb + d * i + .006, zb + d * (i + 1) - .006, TISSU, .040, 4)); facade(s * (SX + .02), -s, S0 + .10, SY - .15, zb + d * i + .06, zb + d * (i + 1) - .06)
    ajoute(corps('appui', zb, za, 1.17, SY - .10, SY + .47, s)); equipet(s, zb, za, 1.17, .63, SH(-.6) - .035, 0 if s > 0 else 3)
    ajoute(tourner(nappe('vaigre', [[P(s * (bord(z, y) - .003), y, z) for y in (SY + .4, .55, .62)] for z in (zb, (za + zb) / 2, za)], VINYLE), lambda f: -s * f.normal.x))
random.seed(9); z = -1.25                                                       # livres et jumelles dans l'équipet de tribord
while z < -.42: e_, h_, p_ = random.uniform(.016, .042), random.uniform(.17, .24), random.uniform(.12, .16); c_ = random.choice([(.05, .09, .16), (.30, .05, .04), (.55, .50, .40), (.04, .13, .10), (.35, .22, .05), (.10, .10, .11)]); ajoute(bloc('livre', 1.20, 1.20 + p_, .632, .632 + h_, z, z + e_, simple('livre%d' % int(c_[0] * 100), c_, .7), .003, 1), bloc('pages', 1.206, 1.20 + p_ - .004, .636, .632 + h_ + .0004, z + .003, z + e_ - .003, PAPIER, 0, 1)); z += e_ + .0015
TT, TW = .36, .24
ajoute(bloc('table', -TW, TW, TT - .024, TT, -1.08, -.06, BOIS, .006, 3, 'z'), bloc('coffre_t', -TW + .06, TW - .06, TT - .13, TT - .024, -.98, -.16, BOIS, .006, 2, 'z')); deux(bloc('abattant', TW + .003, TW + .021, TT - .34, TT - .008, -1.06, -.08, BOIS, .006, 3, 'z')); deux(bloc('fargue', TW - .020, TW - .004, TT, TT + .026, -1.02, -.12, BOIS, .006, 3, 'z'))
for z in (-.92, -.22): ajoute(tige('pied_t', [(0, S0, z), (0, TT - .1, z)], .030, INOX, 18), tournee('platine', [(.075, 0), (.075, .006), (.045, .014), (.032, .02)], INOX, (0, S0, z), 'y', 24))
ajoute(tige('epontille', [(0, S0, -1.25), (0, plaf(-1.25, 0) + .02, -1.25)], .032, INOX, 20), tournee('col', [(.062, 0), (.062, -.008), (.04, -.016), (.033, -.03)], INOX, (0, plaf(-1.25, 0), -1.25), 'y', 24), tournee('pied_e', [(.075, 0), (.075, .008), (.045, .016), (.034, .03)], INOX, (0, S0, -1.25), 'y', 24))
# ---------- grande cloison : porte ouverte sur la couchette avant, horloge et baromètre, lampe ----------
D0, D1, DH = .10, .60, 1.30
ajoute(cloison('cl_av', ZC, .022, D1, 9), miroir(cloison('cl_av', ZC, .022, -D0, 9)) if False else cloison('x', ZC, .022, D1, 9)); bpy.data.objects.remove(fixes.pop()); q = cloison('cl_av', ZC, .022, .0, 9); ajoute(miroir(q)); bpy.data.objects.remove(q)
ajoute(lame('cl_m', [(0, S0), (D0, S0), (D0, plaf(ZC, D0)), (0, plaf(ZC, 0))], ZC - .011, ZC + .011, BOIS), lame('cl_h', [(D0, DH), (D1, DH), (D1, plaf(ZC, D1)), (D0, plaf(ZC, D0))], ZC - .011, ZC + .011, BOIS), lame('cl_s', [(D0, S0), (D1, S0), (D1, S0 + .07), (D0, S0 + .07)], ZC - .011, ZC + .011, BOIS))
for a in ((D0 - .034, D0, S0, DH + .034), (D1, D1 + .034, S0, DH + .034)): ajoute(bloc('huis_v', a[0], a[1], a[2], a[3], ZC - .018, ZC + .018, BOIS, .005, 2))
ajoute(bloc('huis_v', D0, D1, DH, DH + .034, ZC - .018, ZC + .018, BOIS, .005, 2, 'x'), bloc('huis_v', D0, D1, S0 + .06, S0 + .08, ZC - .018, ZC + .018, BOIS, .005, 2, 'x'))
for k, (x, y) in {'horloge': (-.42, 1.08), 'baro': (-.72, 1.08)}.items(): plan[k] = [x, y, ZC + .055, .062]; ajoute(tournee(k, [(.082, 0), (.082, .012), (.074, .018), (.074, .044), (.078, .050), (.072, .056), (.064, .050), (.063, .044), (.001, .044)], LAITON, (x, y, ZC + .011), 'z', 36))
for k in ('horloge', 'baro'): x, y, z, r = plan[k]; disque('s_' + k, x, y, z + .0012, r + .001)
lx = -.57; ajoute(tournee('petrole', [(.040, 0), (.044, .01), (.044, .05), (.020, .07), (.018, .085), (.026, .09), (.026, .098), (.001, .098)], LAITON, (lx, .56, ZC + .10), 'y', 24), tournee('tube', [(.020, .098), (.028, .13), (.026, .18), (.018, .24), (.018, .29), (.0165, .29), (.0165, .1)], simple('verre', (.75, .8, .8), .05), (lx, .56, ZC + .10), 'y', 20), bloc('support', lx - .02, lx + .02, .545, .56, ZC + .011, ZC + .12, LAITON, .004), tige('cercle', [(lx + .03, .585, ZC + .02), (lx + .05, .585, ZC + .06), (lx + .046, .585, ZC + .11)], .003, LAITON, 8, .02, 3))
ajoute(tournee('extincteur', [(.050, 0), (.055, .008), (.055, .25), (.040, .285), (.020, .292), (.018, .31), (.001, .312)], ROUGE, (.70, S0 + .52, ZC + .075), 'y', 24), bloc('tete_ex', .665, .735, S0 + .83, S0 + .845, ZC + .06, ZC + .09, NOIR, .004), bloc('collier', .64, .76, S0 + .66, S0 + .69, ZC + .011, ZC + .135, NOIR, .004))
# ---------- couchette avant ----------
CY = .30; zz = [lerp(-2.05, ZF, i / 14) for i in range(15)]
mat_ = [[P(0, CY, z) if k == 0 else P(max(.02, bord(z, CY - .05) - .02) * k, CY - (.03 * max(0, (k - .85) / .15)) ** 1, z) for k in (0, .3, .6, .85, .95, 1.)] for z in zz]; mat_ = [[p - Vector((0, 0, .09)) + Vector((0, .0, 0)) for p in mat_[0]], [p - Vector((0, 0, .02)) for p in mat_[0]]] + mat_; deux(tourner(nappe('matelas', mat_, TISSU), lambda f: f.normal.z))
ajoute(bloc('front_c', -.95, .95, S0, CY - .07, -2.08, -2.055, BOIS, .004, 2, 'x'), bloc('listel_c', -.95, .95, CY - .10, CY - .05, -2.055, -2.03, BOIS, .006, 3, 'x')); [ajoute(bloc('tiroir_c', x - .20, x + .20, S0 + .12, CY - .16, -2.056, -2.04, BOIS, .004, 2, 'x'), tournee('pous_c', [(.013, 0), (.013, .003), (.009, .005), (.001, .003)], LAITON, (x, CY - .20, -2.04), 'z', 14)) for x in (-.30, .30)]
zv = [lerp(ZC - .02, ZF, i / 16) for i in range(17)]; vg = [[P(bord(z, y), y, z) for y in [lerp(S0 - .01, SH(z) - .035, i / 9) for i in range(10)]] for z in zv]; deux(tourner(nappe('vaigrage_av', vg, VINYLE), lambda f: -f.normal.x))
zq = [lerp(-2.78, ZF, i / 8) for i in range(9)]; pv = [[P(x * max(.03, bord(z, SH(z) - .035)), SH(z) - .035 + .03 * (1 - x * x) * min(1, (-2.78 - z) * 3), z) for x in (0, .3, .6, 1.)] for z in zq]; deux(tourner(nappe('pont_av', pv, VINYLE), lambda f: -f.normal.z))
ajoute(cloison('puits', ZF + .30, .02, 0, 9, BOIS, .05), bloc('porte_p', -.16, .16, .42, .82, ZF + .31, ZF + .322, BOIS, .004), tournee('pous_p', [(.013, 0), (.013, .003), (.009, .005), (.001, .003)], LAITON, (.12, .62, ZF + .322), 'z', 14)); ajoute(miroir(fixes[-3]))
for o in (fixes[-4], fixes[-1]):                                               # un peu plus large que la coque, pour ne laisser aucun jour
    for v in o.data.vertices: v.co.x *= 1.03
for s in (-1, 1): ajoute(bloc('oreiller', s * .16, s * .62, CY + .004, CY + .11, -2.42, -2.12, simple('drap', (.72, .70, .64), .95), .050, 5)); ajoute(bloc('lisse_av', s * .88, s * .90, .62, .68, -3.0, -2.1, BOIS, .006, 2, 'z')) if False else None
# ---------- échelle : capot du moteur, marches, mains ----------
mobiles = {}; LX = .27
ech = [lame('capot_m', [(-LX, S0 + .02), (LX, S0 + .02), (LX, .60), (-LX, .60)], ZA - .30, ZA - .28, BOIS, .004), bloc('joue_e', -LX - .02, -LX, S0 + .01, .60, ZA - .52, ZA - .28, BOIS, .006), bloc('joue_e', LX, LX + .02, S0 + .01, .60, ZA - .52, ZA - .28, BOIS, .006)]
MA = [(S0 + .235 * (i + 1), ZA - .52 + .055 * i) for i in range(4)]
for i, (y, z) in enumerate(MA): o = bloc(f'marche{i}', -LX, LX, y - .025, y, z, ZA - .28, SOL, .005, 2, 'x'); ech += [o, *[bloc('strie', -LX + .04, LX - .04, y, y + .0022, z + .02 + .022 * k, z + .031 + .022 * k, NOIR, .0008, 1) for k in range(4)]]
mobiles['echelle'] = ech; ajoute(bloc('flanc_m', -LX - .10, -LX - .022, S0, .838, ZA - .30, ZA - .012), bloc('flanc_m', LX + .022, LX + .10, S0, .838, ZA - .30, ZA - .012), bloc('dessus_m', -LX - .10, LX + .10, .84, .86, ZA - .302, ZA - .012, SOL, .004, 2, 'x'), bloc('marche_h', -LX, LX, .56, .84, ZA - .25, ZA - .23, BOIS, .004, 2, 'x'))
for s in (-1, 1): ajoute(tige('main_e', [(s * .36, .96, ZA - .012), (s * .36, .96, ZA - .07), (s * .36, 1.42, ZA - .07), (s * .36, 1.42, ZA - .012)], .013, INOX, 12, .03, 4))
plan['echelle'] = [0, .60, ZA - .28]
# ---------- plafonniers, vêtements de mer, divers ----------
plan['plafonniers'] = [[x, plaf(z, x) - .012, z] for x, z in ((-.62, .75), (.62, .75), (-.62, -.72), (.62, -.72), (0, -2.35))]
for x, y, z in plan['plafonniers']: ajoute(tournee('collerette', [(.052, .014), (.052, .004), (.044, -.004), (.040, -.004), (.040, .004)], INOX, (x, y, z), 'y', 26), tournee('lampe', [(.040, .003), (.034, -.001), (.001, -.002)], LUM, (x, y, z), 'y', 24))
def cire(x, y, z, s, c, nom):                                                   # une veste de quart pendue à sa patère
    m = simple(nom, c, .55); R = []
    for i in range(12): v = i / 11; w = .11 + .13 * min(1, v * 3) + .02 * math.sin(v * 5); d = .045 + .035 * min(1, v * 3); R.append([P(x + w * math.cos(a) * (1 + .10 * math.sin(a * 5 + v * 3)), y - .62 * v, z + s * (d + d * math.sin(a) * (1 + .22 * math.sin(a * 7 + v * 4)))) for a in [2 * math.pi * k / 22 for k in range(22)]])
    ajoute(anneaux(nom, R, m, 70), tige('patere', [(x, y - .02, z), (x, y - .02, z + s * .05), (x, y + .02, z + s * .06)], .005, INOX, 8, .015, 3))
ajoute(bloc('torchon', -.476, -.470, PT - .37, PT - .138, zc - .02, zc + .12, simple('torchon', (.13, .22, .36), .95), .002, 2))
# ---------- pièces mobiles : rupteur, coupe-batterie, prises ----------
mobiles['rupteur'] = [bloc('rupteur', -.0135, 0, -.0165, .0165, -.0125, .0125, NOIR, .003, 2)]
mobiles['coupe'] = [tournee('coupe', [(.034, 0), (.034, .006), (.030, .010), (.001, .010)], ROUGE, (0, 0, 0), 'x', 28), bloc('aile', -.034, -.008, -.0085, .0085, -.033, .033, ROUGE, .004, 3)]
# ---------- assemblage : quatre matières. « uni » porte sa couleur dans ses sommets, sa rugosité et son métal dans son premier dépliage ----------
GARDES = {'bois': BOIS, 'plancher': SOL, 'coussin': TISSU}; UNI = simple('uni', (.8, .8, .8), .5)
def reunir(L, nom):
    for o in L:
        me = o.data; m = me.materials[0]; lu = me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap'); at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); c = tuple(b.inputs['Base Color'].default_value)[:3]
        if nom.startswith('s_'): at.data.foreach_set('color', [1.] * (4 * len(me.vertices))); me.materials[0] = UNI
        elif m.name in GARDES: at.data.foreach_set('color', [1.] * (4 * len(me.vertices)))
        else: at.data.foreach_set('color', [*c, 1.] * len(me.vertices)); q = (b.inputs['Roughness'].default_value, 2. if m.name == 'lampe' else 1.7 if m.name == 'lampe_r' else b.inputs['Metallic'].default_value); lu.data.foreach_set('uv', [q[0], q[1] / 2] * len(me.loops)); me.materials[0] = UNI
        if m.name == 'coussin':
            for p in me.polygons:
                n = p.normal; a = max(range(3), key=lambda i: abs(n[i])); u, v = [i for i in range(3) if i != a]
                for li, vi in zip(p.loop_indices, p.vertices): w = me.vertices[vi].co; lu.data[li].uv = (w[u] / .064, w[v] / .064)
    o = assembler(L, nom, 0); me = o.data; o.data.color_attributes.active_color = me.color_attributes['Col']; return o
def eclaircir(objs, fixes):
    """Enlève les faces que personne ne peut voir : dos des meubles, dehors de la coque. La lumière cuite y gagne autant de place."""
    random.seed(3); V, F = [], []
    for o in objs: b = len(V); V += [o.matrix_world @ v.co for v in o.data.vertices]; F += [[b + i for i in p.vertices] for p in o.data.polygons]
    arbre = BVHTree.FromPolygons(V, F); yeux = [(x, y, z) for x0, x1, z0, z1 in ((-.33, .34, .12, 1.45), (-.46, .46, -.06, .32), (-.47, -.37, -1.22, .1), (.36, .47, -1.28, .1), (.27, .46, -1.62, -1.2), (-.40, .48, -1.92, -1.55)) for x in (x0, (x0 + x1) / 2, x1) for z in (z0, (z0 + z1) / 2, z1) for y in (.35, .8, 1.22)]
    yeux += [(x, y, z) for x in (-.5, -.2, 0, .2, .5) for y in (1.75, 2.15, 2.6) for z in (2.0, 2.6, 3.4)] + [(.82, .93, 1.34), (.71, .775, .87), (.85, .84, 1.03), (.86, .90, .62), (1.02, .66, .74), (.6, 1.1, 1.2), (0, .3, .9), (0, .1, 1.1), (0, .62, .62), (.25, .62, .62), (-.25, .62, .62), (0, .5, 1.1), (.2, .45, 1.25), (-.2, .35, 1.25), (-.1, 1.25, .9)]; random.shuffle(yeux); yeux = [Vector(P(*q)) for q in yeux]
    for o in fixes:
        bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); vus = set(); n0 = len(bm.faces)
        for f in bm.faces:
            c = f.calc_center_median(); pts = [c + f.normal * 3e-4] + [c.lerp(v.co, .8) + f.normal * 3e-4 for v in f.verts]
            for e in yeux:
                if (e - c).dot(f.normal) <= 0: continue
                if any(arbre.ray_cast(q, (e - q).normalized(), (e - q).length)[0] is None for q in pts): vus.add(f.index); break
        garde = {g.index for f in bm.faces if f.index in vus for k in f.edges for g in k.link_faces if g.normal.dot(f.normal) > .2} | vus; bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in garde], context='FACES'); print(o.name, 'faces', n0, 'vues', len(bm.faces)); bm.to_mesh(o.data); bm.free()
def debruiter(a):
    """Passe l'image cuite au débruiteur : on la photographie, collée sur un plan qui brille, et le rendu se nettoie tout seul."""
    import tempfile; h, w = a.shape; sc = bpy.data.scenes.new('debruit'); im = bpy.data.images.new('brut', w, h, float_buffer=True, is_data=True); im.pixels.foreach_set(np.dstack([a, a, a, np.ones_like(a)]).astype(np.float32).ravel()); im.update()
    me = maille('ecran', [(-.5, -.5, 0), (.5, -.5, 0), (.5, .5, 0), (-.5, .5, 0)], [(0, 1, 2, 3)]); uv = me.uv_layers.new(name='UVMap')
    for l, q in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))): l.uv = q
    m = bpy.data.materials.new('ecran'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); i = nt.nodes.new('ShaderNodeTexImage'); i.image = im; i.interpolation = 'Closest'; e = nt.nodes.new('ShaderNodeEmission'); s = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(i.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], s.inputs[0]); me.materials.append(m)
    sc.collection.objects.link(bpy.data.objects.new('ecran', me)); cd = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cd.data.type = 'ORTHO'; cd.data.ortho_scale = 1; cd.location = (0, 0, 1); sc.collection.objects.link(cd); sc.camera = cd
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 1; sc.cycles.pixel_filter_type = 'BOX'; sc.cycles.filter_width = .01; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.use_adaptive_sampling = False; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    sc.view_settings.view_transform = 'Raw'; sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'; sc.render.filepath = os.path.join(tempfile.mkdtemp(), 'net.exr'); bpy.ops.render.render(write_still=True, scene=sc.name)
    r = bpy.data.images.load(sc.render.filepath); r.colorspace_settings.name = 'Non-Color'; p = np.empty(w * h * 4, np.float32); r.pixels.foreach_get(p); return p.reshape(h, w, 4)[..., 0]
def dehors():
    """Ce qui entoure la cabine pendant la cuisson : pont, rouf et cockpit renvoient le jour, la coque empêche qu'il passe par les fentes. Rien de tout cela n'est exporté."""
    blanc, brun = simple('dehors', (.72, .71, .67), .6), simple('dehors_teck', (.42, .27, .15), .8)
    R9 = [i / 15 for i in range(16)]; rayons = [(Vector(P(s * (x - .01), y, z)), Vector(P(s, 0, 0))) for a, b_ in HUB for i in [k / 60 for k in range(61)] for u in R9 for z in [lerp(a - .01, b_ + .01, i)] for x, y in [paroi(z, lerp(U0 + .02, U1 - .02, u))] for s in (-1, 1)]
    rayons += [(Vector(P(x, plaf(z, x) - .01, z)), Vector(P(0, 1, 0))) for c, w in PAN for i in R9 for k in R9 for x, z in [(lerp(-w + .01, w - .01, i), lerp(c - w + .01, c + w - .01, k))]] + [(Vector(P(x, plaf(z, x) - .01, z)), Vector(P(0, 1, 0))) for i in R9 for k in R9 for x, z in [(lerp(-.25, .25, i), lerp(1.26, 1.84, k))]]
    for f in ('cockpit', 'rouf', 'pont'):
        avant = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(SORTIES, f + '.glb'))
        for o in set(bpy.data.objects) - avant:
            if o.type != 'MESH' or o.name.split('.')[0] != f: o.hide_render = True; continue
            bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); o.matrix_world = Matrix(); bmesh.ops.delete(bm, geom=[q for q in bm.faces if o.material_slots[q.material_index].name.startswith('plexi')], context='FACES')
            for _ in range(20):                                                 # derrière les vitres, le modèle du rouf a une paroi pleine : on l'ouvre en face de chaque hublot
                bm.faces.ensure_lookup_table(); arbre = BVHTree.FromBMesh(bm); touche = {i for a, d in rayons for i in [arbre.ray_cast(a, d, .45)[2]] if i is not None}
                if not touche: break
                bmesh.ops.delete(bm, geom=[bm.faces[i] for i in touche], context='FACES')
            bm.to_mesh(o.data); bm.free()
            for s in o.material_slots: s.material = brun if s.name.startswith('teck') else blanc
    zz = [lerp(-4.1, 3.2, i / 40) for i in range(41)]; L = [nappe('flanc', [[P(s * (H(z) + .012), y, z) for y in (SH(z) - .004, -.6)] for z in zz], blanc) for s in (1, -1)] + [nappe('fond_n', [[P(s * (H(z) + .012), -.6, z) for s in (-1, 1)] for z in zz], blanc)]
    for z, h in ((-4.1, SH(-4.1)), (3.2, .25)): L.append(nappe('bout_n', [[P(s * (H(z) + .012), y, z) for s in (-1, 1)] for y in (-.6, h)], blanc))
    # portails : par où le jour entre. Le rendu y cherche la lumière en premier, et l'image sort bien plus propre
    sc = bpy.context.scene
    for c, tx, ty in (((1.35, 1.27, -.10), (0, 0, 3.3), (0, .80, 0)), ((-1.35, 1.27, -.10), (0, 0, -3.3), (0, .80, 0)), ((0, 1.86, -.55), (.62, 0, 0), (0, 0, -.62)), ((0, 1.80, -1.92), (.58, 0, 0), (0, 0, -.58)), ((0, 1.84, 1.58), (.62, 0, 0), (0, 0, -.72)), ((0, 1.25, 2.02), (.74, 0, 0), (0, 1.1, 0))):
        l = bpy.data.lights.new('portail', 'AREA'); l.shape = 'RECTANGLE'; X, Y = Vector(P(*tx)), Vector(P(*ty)); l.size, l.size_y = X.length, Y.length; l.cycles.is_portal = True; X.normalize(); Y.normalize(); n = X.cross(Y); m = Vector(P(0, .9, .1)) - Vector(P(*c))
        if n.dot(m) > 0: X, n = -X, -n                                           # elle éclaire vers -n : vers l'intérieur
        o = bpy.data.objects.new('portail', l); o.matrix_world = Matrix.Translation(Vector(P(*c))) @ Matrix((X, Y, n)).transposed().to_4x4(); sc.collection.objects.link(o)
def reflet(chemin):
    """La cabine vue tout autour depuis son milieu : ce que les laitons et l'inox reflètent."""
    sc = cycles(24 if VITE else 256); sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; cd = bpy.data.cameras.new('tour'); cd.type = 'PANO'; o = bpy.data.objects.new('tour', cd); sc.collection.objects.link(o)
    for d in (cd, getattr(cd, 'cycles', None)):
        if hasattr(d, 'panorama_type'): d.panorama_type = 'EQUIRECTANGULAR'
    a, h = Vector(P(1, 0, 0)), Vector(P(0, 1, 0)); o.matrix_world = Matrix.Translation(Vector(P(0, .95, .45))) @ Matrix((a.cross(h), h, -a)).transposed().to_4x4(); sc.camera = o   # le milieu de l'image regarde à tribord
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 512, 256, 100; sc.view_settings.view_transform = 'Raw'; sc.render.image_settings.file_format = 'OPEN_EXR'; import tempfile; sc.render.filepath = os.path.join(tempfile.mkdtemp(), 'r.exr'); bpy.ops.render.render(write_still=True)
    r = bpy.data.images.load(sc.render.filepath); r.colorspace_settings.name = 'Non-Color'; p = np.empty(512 * 256 * 4, np.float32); r.pixels.foreach_get(p); from PIL import Image; Image.fromarray((np.sqrt(np.clip(p.reshape(256, 512, 4)[::-1, :, :3], 0, 1)) * 255 + .5).astype(np.uint8)).save(chemin)
def cuire_lumiere(objs, taille, ech, chemin):
    """Trois éclairages dans une image : le jour (ciel blanc uni, mer sombre dessous), les plafonniers, la lampe rouge."""
    for o in objs: o.data.uv_layers.new(name='lum'); o.data.uv_layers.active = o.data.uv_layers['lum']
    choisir(objs); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=.0015, area_weight=0, correct_aspect=True, scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.0016, rotate=True, shape_method='AABB'); bpy.ops.object.mode_set(mode='OBJECT')
    dehors(); sc = cycles(ech); sc.render.bake.use_selected_to_active = False; sc.render.bake.target = 'IMAGE_TEXTURES'; sc.cycles.max_bounces = 8; sc.cycles.diffuse_bounces = 6; sc.cycles.sample_clamp_indirect = 6; im = bpy.data.images.new('lum', taille, taille, float_buffer=True, is_data=True)
    for m in {s.material for o in objs for s in o.material_slots}:
        nt = m.node_tree; n = nt.nodes.new('ShaderNodeTexImage'); n.image = im; nt.nodes.active = n
        if m.name.startswith('uni'): b = next(q for q in nt.nodes if q.type == 'BSDF_PRINCIPLED'); a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; nt.links.new(a.outputs[0], b.inputs['Base Color'])
    mo = bpy.data.worlds.new('m'); sc.world = mo; mo.use_nodes = True; nt = mo.node_tree; bg = nt.nodes['Background']; geo = nt.nodes.new('ShaderNodeNewGeometry'); se = nt.nodes.new('ShaderNodeSeparateXYZ'); mp = nt.nodes.new('ShaderNodeMapRange'); nt.links.new(geo.outputs['Incoming'], se.inputs[0]); nt.links.new(se.outputs[2], mp.inputs[0]); mp.inputs[1].default_value, mp.inputs[2].default_value, mp.inputs[3].default_value, mp.inputs[4].default_value = -.03, .03, 1., .28; nt.links.new(mp.outputs[0], bg.inputs[0])
    lampes = [];   # « Incoming » pointe vers l'œil : son z est négatif quand on regarde le ciel
    for x, y, z in plan['plafonniers']: l = bpy.data.lights.new('l', 'AREA'); l.shape = 'DISK'; l.size = .07; l.energy = 1.; o = bpy.data.objects.new('l', l); o.location = P(x, y - .012, z); sc.collection.objects.link(o); lampes.append(o)
    l = bpy.data.lights.new('r', 'SPOT'); l.energy = 1.; l.spot_size = math.radians(118); l.spot_blend = .6; l.shadow_soft_size = .02; ro = bpy.data.objects.new('r', l); ro.location = P(plan['liseuse'][0], plan['liseuse'][1] - .012, plan['liseuse'][2]); sc.collection.objects.link(ro); out = []
    for k in range(3):
        bg.inputs[1].default_value = 1. if k == 0 else 0.
        for o in lampes: o.hide_render = k != 1
        ro.hide_render = k != 2; sc.cycles.samples = ech * (2 if k == 0 else 1); choisir(objs)
        for i, o in enumerate(objs): choisir([o]); bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, use_clear=i == 0, margin=6)
        p = np.empty(taille * taille * 4, np.float32); im.pixels.foreach_get(p); out.append(p.reshape(taille, taille, 4)[..., :3].mean(2)); out[-1] = debruiter(out[-1]); print('lumière', k, 'moyenne %.4f, 99 %% %.4f' % (out[-1].mean(), np.percentile(out[-1], 99)))
    bg.inputs[1].default_value = 1.; ro.hide_render = True; reflet(os.path.join(SORTIES, 'cabine_reflet.png'))
    ech_ = [1., float(np.percentile(out[1], 99.7)), float(np.percentile(out[2], 99.7))]; a = np.dstack([np.sqrt(np.clip(o / e, 0, 1)) for o, e in zip(out, ech_)])
    from PIL import Image; Image.fromarray((a[::-1] * 255 + .5).astype(np.uint8)).save(chemin); print('échelles', ech_)
def ombre():
    """Une enveloppe qu'on ne voit pas, un peu plus grande que la cabine : elle arrête le soleil aux coins, sauf aux hublots et aux capots."""
    e, vide_ = .022, simple('fantome', (1, 1, 1), 1); zz = sorted({*zp, *[lerp(-2.78, ZF - .02, i / 10) for i in range(11)], ZA + .03})
    def tour(z): s = SH(z) - .035; return [(bord(z, y) + e, y) for y in [lerp(S0 - .05, s, i / 5) for i in range(6)]] + [(paroi(z, 0)[0] + e, s + .02)] + [(x + e, y) for x, y in [paroi(z, u) for u in (U0, U1, 1)]] + [(x, plaf(z, x) + e) for x in (min(.27, paroi(z, 1)[0]), 0)]
    def plein(i, j): z = (zz[i] + zz[i + 1]) / 2; return j == 7 and trou(z) or j == 10 and hp(z, .13)
    L = [nappe('ombre', [[P(s * x, y, z) for x, y in tour(z)] for z in zz], vide_, plein) for s in (1, -1)]
    for z, h in ((ZA + .03, True), (ZF - .02, False)):
        T_ = tour(z); R = [(T_[0][0], S0 - .05), *T_[1:]]
        if h: L += [nappe('bout', [[P(s * min(.285, x), y, z), P(s * x, y, z)] for x, y in R], vide_) for s in (1, -1)] + [nappe('bas', [[P(x, y, z) for x in (-.285, .285)] for y in (S0 - .05, .70)], vide_)]
        else: L.append(nappe('bout', [[P(-x, y, z), P(x, y, z)] for x, y in R], vide_))
    choisir(L); bpy.ops.object.join(); L[0].name = L[0].data.name = 'ombre'; exporter([L[0]], os.path.join(SORTIES, 'ombre.glb'))
if __name__ == '__main__':
    if '--ombre' in sys.argv: ombre(); sys.exit()
    print('fixes', len(fixes), 'triangles', sum(len(p.vertices) - 2 for o in fixes for p in o.data.polygons))
    if VITE and IMG:                                                            # contrôle rapide, avant la cuisson
        sc = bpy.context.scene
        for k in ('rupteur', 'coupe'): [setattr(o, 'hide_render', True) for o in mobiles[k]]
        for x, y, z in plan['plafonniers']: l = bpy.data.lights.new('l', 'AREA'); l.energy = 5; l.size = .08; l.color = (1, .86, .68); o = bpy.data.objects.new('l', l); o.location = P(x, y - .02, z); sc.collection.objects.link(o)
        rendre(IMG, [((.05, 1.27, 1.25), (-.05, .85, -1.4)), ((.80, 1.02, 1.36), (.92, .50, .72)), ((.15, 1.27, -.2), (-.9, .45, .95)), ((0, 1.25, -.9), (0, .6, 1.9)), ((.0, 1.05, .35), (0, 1.0, 1.9))], (760, 480), 20, 16); sys.exit()
    cab = reunir(fixes, 'cabine'); ech = reunir(mobiles['echelle'], 'echelle'); surfs = [reunir([o], o.name) for o in surfs]; eclaircir([cab, ech, *surfs], [cab]); cuire_lumiere([cab, ech, *surfs], 1536, 8 if VITE else 96, os.path.join(SORTIES, 'cabine_lumiere.png'))
    pi = [reunir(mobiles[k], k) for k in ('rupteur', 'coupe')]
    for o in pi: o.data.uv_layers.new(name='lum')
    cab['plan'] = json.dumps({k: [round(x, 4) for x in v] if not isinstance(v[0], list) else [[round(x, 4) for x in q] for q in v] for k, v in plan.items()}); exporter([cab, ech, *surfs, *pi], os.path.join(SORTIES, 'cabine.glb'))
