"""Cockpit du croiseur. python3 blender/cockpit.py [rendu.jpg] -> blender/sorties/cockpit.glb

Les formules de coque et de pont sont celles de src/phys.js et src/scene.js (deckProf) : le jeu y pose ses pièces. Si
l'une change, l'autre aussi. Matières reconnues par le jeu : gelcoat, antiderapant, teck, noir, plexi. L'ombre des creux
(occlusion) est cuite dans la couleur des sommets ; les textures se répètent, en mètres.
"""
import sys, os, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from coque import *
ICI = os.path.dirname(os.path.abspath(__file__)); SORTIE = os.path.join(ICI, 'sorties'); vide()
# ---------- matières de rendu (le jeu a les siennes, du même nom) ----------
GEL, SKID = simple('gelcoat', (.76, .745, .70), .24, .3), texture('antiderapant', None, 'antiderapant_relief.png', .5, (.70, .69, .655), .8)
TECK, NOIR, PLEXI = texture('teck', 'teck_couleur.png', 'teck_relief.png', .72), simple('noir', (.012, .012, .013), .55), simple('plexi', (.006, .010, .013), .05, 1)
TOILE = simple('toile', (.03, .07, .16), .9)

# ---------- une demi-section : (distance au livet, hauteur) ----------
def arc(cx, cy, r, a0, a1, n): return [(cx + r * math.cos(math.radians(lerp(a0, a1, i / n))), cy + r * math.sin(math.radians(lerp(a0, a1, i / n)))) for i in range(n + 1)]
def section_z(z):
    s, d, h = SH(z), cote(z), haut(z); rb, rt = .022 * min(1, h / .16), min(.032, h * .38); yb = s + .019
    return ([(0, s), (.05, s + .003), (d - rb - .02, s + .018)] + arc(d - rb, yb + rb, rb, -90, 0, 3) + arc(d + .014 + rt, s + h - rt, rt, 180, 90, 4)
            + arc(.68 - .036, s + h - min(.036, h * .4), min(.036, h * .4), 90, 0, 4) + [(lerp(.68, .71, .30), lerp(s + h, SE, .34)), (lerp(.68, .71, .75), lerp(s + h, SE, .75))] + arc(.71 + .03, SE + .03, .03, 180, 270, 4)
            + arc(1.128, SE - .008 - .032, .032, 90, 0, 4) + arc(1.178 + .03, FL + .03, .03, 180, 270, 4) + [(9, FL)])
def arriere(d):                                                                 # où passe la même ligne en travers de l'arrière
    K = [(0, zs), (.05, zs - .05), (.36, 4.62), (.42, 4.575), (.47, 4.54), (.645, 4.47), (.68, 4.44), (.71, 4.43), (.74, 4.40), (1.128, 4.385), (1.16, 4.355), (1.178, 4.35), (1.208, 4.32)]
    for (p, q), (r, s) in zip(K, K[1:]):
        if d <= r: return lerp(q, s, (d - p) / (r - p))
    return 4.1
def rayon(d): return .02 if d < .01 else .08 if d < .06 else lerp(.28, .20, min(1, max(0, (d - .4) / .3))) if d < .72 else lerp(.19, .12, min(1, (d - .72) / .48))
FEN = (2.14, 2.66)                                                              # vide-poches
Zc = sorted({Z1, 1.925, 1.96, *[2.0 + .085 * i for i in range(23)], *FEN, 3.02, 3.95}); NS = len(section_z(3)); JF = [i for i, (d, y) in enumerate(section_z(2.4)) if abs(d - .689) < 1e-6 or abs(d - .7025) < 1e-6]
rangs = [[P(max(0, H(Z1) - d), y, Z1 - .012) for d, y in section_z(Z1)]]                    # passe derrière la cloison : pas de fente
for z in Zc: rangs.append([P(max(0, H(z) - d), y, z) for d, y in section_z(z)])
nc, na, colonnes = 9, 6, []
for j in range(NS):
    d = section_z(3.95)[j][0]; za, r = arriere(d), rayon(d); c = []
    if d > 2: colonnes.append([P(0, FL, lerp(3.95, 4.1, min(1, i / 5))) for i in range(1, 3 + nc + na + 1)]); continue
    zf = za - r; xs = lambda z: H(z) - d
    for i in range(1, 4): z = lerp(3.95, zf, i / 3); c.append((xs(z), z))
    for i in range(1, nc + 1): a = i / nc * math.pi / 2; c.append((xs(zf) - r + r * math.cos(a), zf + r * math.sin(a)))
    for i in range(1, na + 1): c.append(((xs(zf) - r) * (1 - i / na), za))
    colonnes.append([P(x, section_z(min(z, 4.62) if j else z)[j][1] if j < 3 else section_z(z)[j][1], z) for x, z in c])
for i in range(3 + nc + na): rangs.append([colonnes[j][i] for j in range(NS)])
i0, i1 = Zc.index(FEN[0]) + 1, Zc.index(FEN[1]) + 1; moule = nappe('moule', rangs, GEL, lambda i, j: i0 <= i < i1 and j == JF[0]); pieces = [moule]

pieces.append(nappe('raccord', [[P(H(z) - d, y, z) for d, y in ((0, SH(z)), (.05, SH(z) + .003), (.42, SH(z) + .014), (.62, SH(z) + .016))] for z in (ZR - .012, (ZR + Z1) / 2, Z1 + .001)], GEL))

# ---------- vide-poches dans l'hiloire ----------
def coin(z, k): d, y = section_z(z)[JF[k]]; return H(z) - d, y
Q = [(FEN[0], 0), (FEN[1], 0), (FEN[1], 1), (FEN[0], 1)]; dev = [P(*coin(z, k), z) for z, k in Q]; fond = [P(coin(z, k)[0] + .13, coin(z, k)[1] + (.004 if k else -.03), z) for z, k in Q]
pieces.append(objet('poche', maille('poche', dev + fond, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]), GEL, False)); m = bmesh.new(); m.from_mesh(pieces[-1].data); bmesh.ops.subdivide_edges(m, edges=m.edges, cuts=4, use_grid_fill=True); m.to_mesh(pieces[-1].data); m.free(); poche = pieces[-1]
def cadre(nom, coins, larg, ep, rr, mat, n=6, normale=None):
    """Encadrement arrondi autour de quatre coins (sens constant)."""
    c = sum(coins, Vector()) / 4; ux = ((coins[1] - coins[0]) + (coins[2] - coins[3])).normalized(); uy = ((coins[3] - coins[0]) + (coins[2] - coins[1])); uy = (uy - ux * uy.dot(ux)).normalized(); nn = normale or ux.cross(uy); w = (coins[1] - coins[0]).length / 2; h = (coins[3] - coins[0]).length / 2; prof = [(-.012, 0), (.0, 0), (.0, ep * .6), (.004, ep), (larg - .004, ep), (larg, ep * .6), (larg, -.002)]
    v, f = [], []; tours = 0
    for q, (sx, sy, a0) in enumerate([(1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)]):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n); tours += 1
            for o, e in prof: r = rr + o; v.append(c + ux * (sx * (w - rr) + r * math.cos(a)) + uy * (sy * (h - rr) + r * math.sin(a)) + nn * e)
    m = len(prof)
    for i in range(tours):
        for j in range(m - 1): a0, b0 = i * m + j, (i + 1) % tours * m + j; f.append((a0, b0, b0 + 1, a0 + 1))
    # coins droits du trou, bouchés derrière l'arrondi
    for q, (sx, sy, a0) in enumerate([(1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)]):
        k = len(v); v.append(c + ux * sx * w + uy * sy * h); base = q * (n + 1)
        for i in range(n): f.append((k, (base + i) * m + 1, (base + i + 1) * m + 1))
    return objet(nom, maille(nom, v, f), mat, True, 40)
pieces.append(cadre('cadre', [dev[0], dev[1], dev[2], dev[3]], .016, .005, .035, GEL, normale=(dev[3] - dev[0]).cross(dev[1] - dev[0]).normalized()))

cp = sum(dev + fond, Vector()) / 8; tourner(poche, lambda f: (cp - f.calc_center_median()).dot(f.normal)); tourner(pieces[-1], lambda f: f.normal.dot(P(-1, .2, 0)))

# ---------- posé sur le moule : teck et antidérapant ----------
mo_ = Moule(moule, SKID); sol, plaque, grille = mo_.sol, mo_.plaque, mo_.grille
TU = 8 * LAT
def lattes(nom, x_int, x_ext, z0, z1, d=0):
    """Tapis de teck : lattes en long, latte de rive tout autour. x_int, x_ext : bords selon z."""
    out, dec = [], random.Random(nom); o1, o2, o3 = dec.randrange(8) * LAT, dec.random(), dec.randrange(8) * LAT; zz = pas(z0 + LAT, z1 - LAT)
    n = lambda z: [x_int(z), *[lerp(x_int(z) + LAT * d, x_ext(z) - LAT, i / 6) for i in range(7)]]
    R = [[(lerp(x_int(z) + (LAT if d else 0), x_ext(z) - LAT, i / 6), z) for i in range(7)] for z in zz]; ref = x_int if d else (lambda z: 0)
    out.append(plaque(nom + 'c', R, [[((x - (ref(z) if d else 0)) / TU + (1 / 8 if d else 0) * 0 + o1 / TU, -z / TV + o2) for x, z in r] for r in R], .008, TECK))
    zb = pas(z0, z1)
    for k, (p, q) in enumerate([(lambda z: x_ext(z) - LAT, x_ext)] + ([(x_int, lambda z: x_int(z) + LAT)] if d else [])):
        R = [[(p(z), z), (q(z), z)] for z in zb]; out.append(plaque(nom + f'r{k}', R, [[((o3 + k * 2 * LAT) / TU, -z / TV + o2 + .3), ((o3 + k * 2 * LAT + LAT) / TU, -z / TV + o2 + .3)] for z in zb], .0082, TECK))
    for k, (za, zb_) in enumerate([(z0, z0 + LAT), (z1 - LAT, z1)]):
        xs = [lerp(x_int(za) + (LAT if d else 0), x_ext(za) - LAT, i / 6) for i in range(7)]; R = [[(x, z) for x in xs] for z in (za, zb_)]; out.append(plaque(nom + f't{k}', R, [[((o3 + (3 + k) * LAT + (LAT if z == zb_ else 0)) / TU, x / TV + .1 * k) for x in xs] for z in (za, zb_)], .0082, TECK))
    return out
banc_i, banc_e = lambda z: H(z) - 1.112, lambda z: H(z) - .776
# coffres : le banc se lève par morceaux, avec un joint noir entre deux
for k, (a, c) in enumerate([(1.945, 2.84), (2.848, 3.70), (3.708, 4.10)]): pieces += lattes(f'banc{k}', banc_i, banc_e, a, c, 1)
fond_e = lambda z: H(z) - 1.238 - .05 * lis(4.05, 4.24, z) ** 2; pieces += lattes('fond', lambda z: 0, fond_e, 1.94, 4.22)
ext, int_ = lambda z: H(z) - .085, lambda z: H(z) - cote(z) + .055
for k, (a, c) in enumerate([(1.93, 2.66), (2.70, 3.44), (3.48, 4.18)]): pieces.append(grille(f'pl{k}', int_, ext, a, c))
pieces.append(grille('pa', lambda z: .03, lambda z: H(z) - .10, 4.67, 4.94))
for k, (a, c) in enumerate([(2.30, 2.83), (3.21, 3.86)]): pieces.append(grille(f'hi{k}', lambda z: H(z) - .628, lambda z: H(z) - cote(z) - .062, a, c, .025))

# ---------- cloison de descente ----------
s1 = SH(Z1); cab = min(H(Z1) / .985 - .42, b * .66); toit = [(0, .59), (cab * .3, .58), (cab * .62, .555), (cab - .07, .5), (cab, .03)]; WO, SEUIL = .30, .86
def ytoit(x):
    for (p, q), (r, s) in zip(toit, toit[1:]):
        if x <= r: return s1 + lerp(q, s, (x - p) / (r - p))
    return s1 + .03
bas = [(H(Z1) - d if d < 9 else 0, y) for d, y in section_z(Z1)]
bas = sorted({(round(x, 5), round(max(yy for xx, yy in bas if abs(xx - x) < 1e-6), 5)) for x, _ in bas if x < cab - .005})
def ybas(x):
    for (p, q), (r, s) in zip(bas, bas[1:]):
        if x <= r: return lerp(q, s, (x - p) / max(1e-6, r - p))
    return bas[-1][1]
xsb = sorted({0., .15, WO, *[x for x, _ in bas], *[cab * k for k in (.3, .45, .62, .8)], cab - .07, cab - .035, cab - .002}); xsb = [x for i, x in enumerate(xsb) if x == WO or not any(abs(x - y) < .004 for y in xsb[:i] + ([WO] if x < WO else []))]; LINT = lambda x: ytoit(x) - .05
niv = lambda x: [ybas(x) - .012, *[max(ybas(x) + .002 * i, y) for i, y in enumerate((.60, .70, .78, SEUIL))], *[max(ybas(x) + .01, lerp(SEUIL, LINT(x), i / 3)) for i in (1, 2, 3)], ytoit(x) - .022]
grille_ = [[P(x, min(y, ytoit(x) - .022), Z1) for y in niv(x)] for x in xsb]; pieces.append(nappe('mur', grille_, GEL, lambda i, j: xsb[i] < WO - 1e-6 and j >= 4))   # ouverte jusqu'en haut : le capot la coiffe
R = [[P(x, ytoit(x) - .022 + .022 * math.sin(a), Z1 - (Z1 - ZR) * (1 - math.cos(a))) for x in xsb] for a in [math.pi / 2 * i / 4 for i in range(5)]]; pieces.append(nappe('arrondi', [list(r) for r in R], GEL, lambda i, j: xsb[j] < WO - 1e-6))
# encadrement en teck, panneau du bas en plexi fumé, intérieur et échelle
def barre(nom, a, c, l, e, mat, u=0):
    """Tasseau aux arêtes cassées, de a à c. l : largeur en travers, e : épaisseur vers l'arrière."""
    d = (c - a).normalized(); n = Vector((0, -1, 0)); t = d.cross(n).normalized(); r = min(.004, e * .4); pr = [(-l / 2, 0), (-l / 2, e - r), (-l / 2 + r, e), (l / 2 - r, e), (l / 2, e - r), (l / 2, 0)]; v = [p + t * x + n * y for p in (a, c) for x, y in pr]; m = len(pr)
    f = [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)] + [tuple(range(m))[::-1], tuple(range(m, 2 * m))]; me = maille(nom, v, f); lu = me.uv_layers.new(name='UVMap'); g = (c - a).length
    for p in me.polygons:
        for li, vi in zip(p.loop_indices, p.vertices): x = v[vi]; lu.data[li].uv = ((u + .16 + .68 * ((x - a).dot(t) / l + .5)) / 8, (x - a).dot(d) / TV + u * .13)
    return tourner(objet(nom, me, mat, True, 30), lambda f: -f.normal.y)
zf = Z1 + .001; yl = LINT(WO); pieces += [barre('mont', P(WO + .012, SEUIL - .03, zf), P(WO + .012, yl + .034, zf), .042, .018, TECK, 1), barre('seuil', P(-.02, SEUIL - .012, zf), P(WO + .033, SEUIL - .012, zf), .046, .024, TECK, 3)]
# ce qui s'ouvre : deux panneaux de descente qui se tirent vers le haut, un capot qui coulisse vers l'avant
HP = (yt0 := s1 + .588) - SEUIL + .006; panneaux = [boite('panneau_b', -.06, WO - .004, SEUIL - .008, SEUIL + HP / 2 - .002, Z1 - .020, Z1 - .008, TECK, .003, 1, 3), boite('panneau_h', -.06, WO - .004, SEUIL + HP / 2, SEUIL + HP - .004, Z1 - .020, Z1 - .008, PLEXI, .003, 1)]
vieux = []                                                                      # l'intérieur simple, vu de loin seulement
# l'intérieur s'évase derrière la cloison : une paroi vue par la tranche percerait en pointillés
inter = objet('inter', maille('inter', [P(x, y, z) for z, l, h in ((Z1 - .012, WO + .02, LINT(0) + .02), (Z1 - .35, .98, 1.47), (Z1 - 2.45, .98, 1.47)) for x, y in ((0, -.35), (l, -.35), (l, h), (0, h))], [(k + i, k + 4 + i, k + 5 + i, k + 1 + i) for k in (0, 4) for i in range(3)] + [(9, 8, 11, 10)]), GEL, False); m = bmesh.new(); m.from_mesh(inter.data); bmesh.ops.subdivide_edges(m, edges=m.edges, cuts=3, use_grid_fill=True); m.to_mesh(inter.data); m.free(); tourner(inter, lambda f: (P(.1, .6, Z1 - .7) - f.calc_center_median()).dot(f.normal)); vieux.append(inter)
# ce qu'on aperçoit d'en haut : plancher, banquettes, table à abattants, équipets, cloison et sa porte
zi = lambda q: Z1 - q
vieux += [boite('sol', -.06, .44, -.36, -.335, zi(2.42), zi(.03), TECK, .003, 1), boite('caisson', .43, .97, -.35, .04, zi(2.42), zi(.75), TECK, .006, 1, 5), boite('assise', .41, .96, .04, .17, zi(2.40), zi(.77), TOILE, .035, 3), boite('dossier', .84, .965, .19, .60, zi(2.40), zi(.77), TOILE, .035, 3),
           boite('table', -.06, .25, .30, .325, zi(2.05), zi(1.15), TECK, .010, 2, 1), boite('rebord', .238, .25, .322, .345, zi(2.03), zi(1.17), TECK, .004, 1, 1), boite('pied', -.06, .05, -.34, .30, zi(1.64), zi(1.56), TECK, .006, 1, 3), boite('equipet', .80, .97, .78, 1.16, zi(2.42), zi(.40), GEL, .012, 2), boite('lisse', .775, .80, .75, .785, zi(2.42), zi(.38), TECK, .006, 1, 2),
           boite('cloison', .27, .98, -.35, 1.47, zi(2.44), zi(2.40), TECK, .004, 1, 6), boite('porte', -.06, .255, -.31, 1.38, zi(2.445), zi(2.42), TECK, .006, 1, 4), boite('bati', .245, .29, -.33, 1.42, zi(2.43), zi(2.38), TECK, .005, 1, 2), boite('meuble', .46, .97, -.35, .52, zi(.73), zi(.06), TECK, .006, 1, 7), boite('plan', .44, .97, .52, .555, zi(.75), zi(.05), GEL, .010, 2)]
for k in range(4): vieux.append(boite(f'marche{k}', -.06, .23, .52 - .26 * k, .55 - .26 * k, Z1 - .24 - .09 * k, Z1 - .06 - .09 * k, TECK, .004, 1, k))

# ---------- capot coulissant ----------
z_ = lambda q: Z1 - q; yt = s1 + .59
capot = [boite('capot', -.06, .345, yt + .004, yt + .052, z_(.70), z_(-.022), GEL, .016, 3), boite('vitre', -.06, .285, yt + .046, yt + .0565, z_(.62), z_(.07), PLEXI, .004, 1), boite('poignee_c', -.06, .07, yt + .012, yt + .034, z_(-.022), z_(-.048), TECK, .006, 2, 2)]
pieces += [boite('garage', -.06, .40, yt - .02, yt + .075, z_(1.42), z_(.72), GEL, .024, 3), boite('rail', .352, .378, yt - .04, yt + .022, z_(.74), z_(.0), TECK, .004, 1, 4)]
# ---------- liston en teck, de l'arrière à l'étrave ----------
zz = [zs - .002 - L * .965 * i / 64 for i in range(65)]; pr = [(.004, -.012), (.004, .024), (.0, .034), (-.008, .040), (-.026, .040), (-.034, .034), (-.038, .024), (-.038, -.004)]
v, u, f = [], [], []; lo = 0
for i, z in enumerate(zz):
    if i: lo += math.hypot(H(z) - H(zz[i - 1]), z - zz[i - 1])
    for j, (d, y) in enumerate(pr): v.append(P(H(z) + d, SH(z) + y, z)); u.append(((5.16 + .68 * j / 7) / 8, lo / TV))
for i in range(64): f += [(i * 8 + j, i * 8 + j + 1, i * 8 + 9 + j, i * 8 + 8 + j) for j in range(7)]
f.append(tuple(range(8))); me = maille('liston', v, f); lu = me.uv_layers.new(name='UVMap')
for p in me.polygons:
    for li, vi in zip(p.loop_indices, p.vertices): lu.data[li].uv = u[vi]
pieces.append(tourner(objet('liston', me, TECK, True, 50), lambda f: f.normal.z))

# ---------- assemblage : symétrie, normales, occlusion par sommet, export ----------
tourner(moule, lambda f: f.normal.z)
for o in pieces:
    if o.name.startswith(('mur', 'arrondi', 'raccord')): tourner(o, lambda f: f.normal.dot(P(0, .5, 1)))
def monter(L, nom):
    """Assemble, complète l'autre bord, adoucit les normales."""
    for o in L:
        if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
    choisir(L); bpy.ops.object.join(); ck = L[0]; ck.name = ck.data.name = nom
    m = ck.modifiers.new('miroir', 'MIRROR'); m.use_axis = (True, False, False); m.use_bisect_axis = (True, False, False); m.use_clip = True; m.merge_threshold = 2e-4; choisir([ck]); bpy.ops.object.modifier_apply(modifier='miroir')
    bm = bmesh.new(); bm.from_mesh(ck.data); bmesh.ops.triangulate(bm, faces=[p for p in bm.faces if len(p.verts) > 4]); bm.to_mesh(ck.data); bm.free()
    w = ck.modifiers.new('n', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.weight = 60; bpy.ops.object.modifier_apply(modifier='n'); return ck
ck, vx, cp_, pn = monter(pieces, 'cockpit'), monter(vieux, 'interieur'), monter(capot, 'capot'), monter(panneaux, 'panneaux'); ombrer(ck, mini=0); at = ck.data.color_attributes['Col']
for q, v in zip(at.data, ck.data.vertices):
    x, y, z = abs(v.co.x), v.co.z, -v.co.y; a = max(.45 if FEN[0] - .01 < z < FEN[1] + .01 and H(z) - x < .688 and SE < y < SH(z) + haut(z) - .02 and H(z) - x > .45 else .16, q.color[0]); q.color = (a, a, a, 1)
ombrer(vx, mini=0, autres=[ck])
for q, v in zip(vx.data.color_attributes['Col'].data, vx.data.vertices): y, z = v.co.z, -v.co.y; a = max(q.color[0], .34) * .62 * max(.38, 1 - (Z1 - z) / 3.2) * min(1, .55 + max(0, y) * .4); q.color = (a, a, a, 1)   # la lumière n'entre que par la descente
ombrer(cp_, mini=.5, autres=[ck]); ombrer(pn, mini=.5, autres=[ck])
print('sommets', len(ck.data.vertices), 'faces', len(ck.data.polygons)); exporter([ck, vx, cp_, pn], os.path.join(SORTIE, 'cockpit.glb'))

if len(sys.argv) > 1: rendre(sys.argv[1], [((.55, 2.35, 4.75), (-.25, .85, 2.3)), ((-1.9, 2.3, 4.6), (.1, .9, 2.6)), ((.05, 1.75, 3.5), (-.1, 1.1, 1.9)), ((.1, 2.9, 2.9), (0, 1.1, 1.3))])
