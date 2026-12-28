"""Cockpit du croiseur. python3 blender/cockpit.py [rendu.jpg] -> blender/sorties/cockpit.glb

Les formules de coque et de pont sont celles de src/phys.js et src/scene.js (deckProf) : le jeu y pose ses pièces. Si
l'une change, l'autre aussi. Matières reconnues par le jeu : gelcoat, antiderapant, teck, noir, plexi. L'ombre des creux
(occlusion) est cuite dans la couleur des sommets ; les textures se répètent, en mètres.
"""
import sys, os, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils import *
from mathutils.bvhtree import BVHTree
ICI = os.path.dirname(os.path.abspath(__file__)); SORTIE = os.path.join(ICI, 'sorties'); vide()
b, trr, L, zs, fb0, fb1, SE, FL, CB = 1.72, .16, 10.4, 10.4 * .484, 1.02, 1.32, .93, .52, .5
Z1, ZR = zs - L * .3, zs - L * .3035                                            # cloison de descente, début du rouf
lerp = lambda p, q, t: p + (q - p) * t
def lis(a, c, x): t = min(1, max(0, (x - a) / (c - a))); return t * t * (3 - 2 * t)
T = lambda z: (zs - z) / L
def H(z): t = T(z); return .985 * b * ((1 - ((t - .38) / .62) ** 2.2) ** .8 if t > .38 else 1 - trr * ((.38 - t) / .38) ** 2)
def SH(z): return fb0 + (fb1 - fb0) * T(z) ** 2
def cote(z): return .42 + .165 * (1 - lis(1.93, 2.42, z)) - .04 * math.exp(-((z - 3.02) / .17) ** 4)   # pont latéral : l'hiloire naît du rouf, s'élargit sous le winch
def haut(z): return .24 * (1 - .74 * lis(3.62, 4.42, z))                        # et s'abaisse vers l'arrière
P = lambda x, y, z: Vector((x, -z, y))                                          # repère du jeu -> Blender

# ---------- matières de rendu (le jeu a les siennes, du même nom) ----------
def simple(nom, c, r, coat=0): m = Matiere(nom, c, r); m.mettre('Coat Weight', coat); return m.m
def texture(nom, coul, rel, rug, c=(.8, .8, .8), force=1.):
    m = Matiere(nom, c, rug); nt = m.nt; uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'
    def im(f, data): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(SORTIE, f)); t.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; nt.links.new(uv.outputs[0], t.inputs[0]); return t.outputs[0]
    if coul: m.mettre('Base Color', im(coul, False))
    n = nt.nodes.new('ShaderNodeNormalMap'); n.inputs['Strength'].default_value = force; nt.links.new(im(rel, True), n.inputs['Color']); m.mettre('Normal', n.outputs[0]); return m.m
GEL, SKID = simple('gelcoat', (.76, .745, .70), .24, .3), texture('antiderapant', None, 'antiderapant_relief.png', .5, (.70, .69, .655), .8)
TECK, NOIR, PLEXI = texture('teck', 'teck_couleur.png', 'teck_relief.png', .72), simple('noir', (.012, .012, .013), .55), simple('plexi', (.006, .010, .013), .05, 1)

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
def nappe(nom, R, mat, trou=None):
    f = []; n = len(R[0])
    for i in range(len(R) - 1):
        for j in range(n - 1):
            if trou and trou(i, j): continue
            f.append((i * n + j, i * n + j + 1, i * n + n + j + 1, i * n + n + j))
    return objet(nom, maille(nom, [p for r in R for p in r], f), mat)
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

def tourner(o, juste):
    """Met toutes les faces du même côté, puis les retourne si la face témoin n'est pas du bon. juste(face) -> positif quand elle l'est."""
    m = bmesh.new(); m.from_mesh(o.data); bmesh.ops.recalc_face_normals(m, faces=m.faces)
    if sum(juste(f) * f.calc_area() for f in m.faces) < 0: bmesh.ops.reverse_faces(m, faces=m.faces)
    m.to_mesh(o.data); m.free(); return o
cp = sum(dev + fond, Vector()) / 8; tourner(poche, lambda f: (cp - f.calc_center_median()).dot(f.normal)); tourner(pieces[-1], lambda f: f.normal.dot(P(-1, .2, 0)))

# ---------- posé sur le moule : teck et antidérapant ----------
def souder(o, d=1e-5): m = bmesh.new(); m.from_mesh(o.data); bmesh.ops.remove_doubles(m, verts=m.verts, dist=d); bmesh.ops.dissolve_degenerate(m, dist=1e-6, edges=m.edges); m.to_mesh(o.data); m.free()
souder(moule); arbre = BVHTree.FromPolygons([v.co for v in moule.data.vertices], [p.vertices for p in moule.data.polygons])
def sol(x, z): h = arbre.ray_cast(P(x, 3, z), Vector((0, 0, -1)))[0]; return h.z if h else 0
def plaque(nom, rangees, uvs, ep, mat, jupe=True):
    """Grille de points (x, z) posée sur le moule, épaisse de ep, bords rabattus."""
    n, m = len(rangees), len(rangees[0]); v = [P(x, sol(x, z) + ep, z) for r in rangees for x, z in r]; f = []; u = [q for r in uvs for q in r]
    for i in range(n - 1):
        for j in range(m - 1): f.append((i * m + j, i * m + j + 1, i * m + m + j + 1, i * m + m + j))
    if jupe:
        tour_ = [j for j in range(m)] + [i * m + m - 1 for i in range(1, n)] + [(n - 1) * m + j for j in range(m - 2, -1, -1)] + [i * m for i in range(n - 2, 0, -1)]; k = len(v)
        for q in tour_: v.append(v[q] - Vector((0, 0, ep + .001))); u.append(u[q])
        for a in range(len(tour_)): c = (a + 1) % len(tour_); f.append((tour_[a], k + a, k + c, tour_[c]))
    me = maille(nom, v, f); l = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        for li, vi in zip(p.loop_indices, p.vertices): l.data[li].uv = u[vi]
    return tourner(objet(nom, me, mat, True, 35), lambda f: f.normal.z)
LAT = .048; TU, TV = 8 * LAT, 1.536; pas = lambda a, c, p=.09: [lerp(a, c, i / max(1, round((c - a) / p))) for i in range(max(1, round((c - a) / p)) + 1)]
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
def grille(nom, x0, x1, z0, z1, rr=.03, ep=.0016, mat=SKID):
    """Plaque d'antidérapant à coins arrondis. x0, x1 : bords selon z."""
    zz = [z0, z0 + rr * .08, z0 + rr * .3, z0 + rr * .6, z0 + rr, *pas(z0 + rr, z1 - rr)[1:-1], z1 - rr, z1 - rr * .6, z1 - rr * .3, z1 - rr * .08, z1]; R = []
    for z in zz: q = min(z - z0, z1 - z); e = rr - math.sqrt(max(0, rr * rr - (rr - min(q, rr)) ** 2)); a, c = x0(z) + e, x1(z) - e; R.append([(lerp(a, c, i / 5), z) for i in range(6)])
    return plaque(nom, R, [[(x / LAT, -z / LAT) for x, z in r] for r in R], ep, mat, False)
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
grille_ = [[P(x, min(y, ytoit(x) - .022), Z1) for y in niv(x)] for x in xsb]; pieces.append(nappe('mur', grille_, GEL, lambda i, j: xsb[i] < WO - 1e-6 and 4 <= j < 7))
R = [[P(x, ytoit(x) - .022 + .022 * math.sin(a), Z1 - (Z1 - ZR) * (1 - math.cos(a))) for x in xsb] for a in [math.pi / 2 * i / 4 for i in range(5)]]; pieces.append(nappe('arrondi', [list(r) for r in R], GEL))
# encadrement en teck, panneau du bas en plexi fumé, intérieur et échelle
def barre(nom, a, c, l, e, mat, u=0):
    """Tasseau aux arêtes cassées, de a à c. l : largeur en travers, e : épaisseur vers l'arrière."""
    d = (c - a).normalized(); n = Vector((0, -1, 0)); t = d.cross(n).normalized(); r = min(.004, e * .4); pr = [(-l / 2, 0), (-l / 2, e - r), (-l / 2 + r, e), (l / 2 - r, e), (l / 2, e - r), (l / 2, 0)]; v = [p + t * x + n * y for p in (a, c) for x, y in pr]; m = len(pr)
    f = [(i, i + 1, m + i + 1, m + i) for i in range(m - 1)] + [tuple(range(m))[::-1], tuple(range(m, 2 * m))]; me = maille(nom, v, f); lu = me.uv_layers.new(name='UVMap'); g = (c - a).length
    for p in me.polygons:
        for li, vi in zip(p.loop_indices, p.vertices): x = v[vi]; lu.data[li].uv = ((u + .16 + .68 * ((x - a).dot(t) / l + .5)) / 8, (x - a).dot(d) / TV + u * .13)
    return tourner(objet(nom, me, mat, True, 30), lambda f: -f.normal.y)
zf = Z1 + .001; yl = LINT(WO); pieces += [barre('mont', P(WO + .012, SEUIL - .03, zf), P(WO + .012, yl + .02, zf), .042, .018, TECK, 1), barre('seuil', P(-.02, SEUIL - .012, zf), P(WO + .033, SEUIL - .012, zf), .046, .024, TECK, 3), barre('lint', P(-.02, yl + .008, zf), P(WO + .033, yl + .008, zf), .040, .020, TECK, 5)]
def boite(nom, x0, x1, y0, y1, z0, z1, mat, r=.006, seg=2, u=2):
    v = [P(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; me = maille(nom, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); o = objet(nom, me, mat, True, 40)
    tourner(o, lambda f: f.normal.dot(f.calc_center_median() - P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)))
    if r: bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.bevel(bm, geom=[e for e in bm.edges], offset=r, segments=seg, profile=.5, affect='EDGES'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(40))
    lu = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        for li, vi in zip(p.loop_indices, p.vertices): q = me.vertices[vi].co; e = (-q.y - z0) / (z1 - z0) if x1 - x0 > .1 else (q.z - y0) / (y1 - y0) * .5 + (q.x - x0) / (x1 - x0) * .5; lu.data[li].uv = ((u + .16 + .68 * min(1, max(0, e))) / 8, (q.x if x1 - x0 > .1 else q.y) / TV)
    return o
pieces += [boite('planche', -.06, WO - .006, SEUIL - .01, SEUIL + .27, Z1 - .022, Z1 - .010, PLEXI, .003, 1)]
# l'intérieur s'évase derrière la cloison : une paroi vue par la tranche percerait en pointillés
inter = objet('inter', maille('inter', [P(x, y, z) for z, l, h in ((Z1 - .012, WO + .02, LINT(0) + .02), (Z1 - .35, .62, 1.5), (Z1 - 1.5, .62, 1.5)) for x, y in ((0, -.35), (l, -.35), (l, h), (0, h))], [(k + i, k + 4 + i, k + 5 + i, k + 1 + i) for k in (0, 4) for i in range(3)] + [(9, 8, 11, 10)]), GEL, False); m = bmesh.new(); m.from_mesh(inter.data); bmesh.ops.subdivide_edges(m, edges=m.edges, cuts=3, use_grid_fill=True); m.to_mesh(inter.data); m.free(); tourner(inter, lambda f: (P(.1, .6, Z1 - .7) - f.calc_center_median()).dot(f.normal)); pieces.append(inter)
for k in range(4): pieces.append(boite(f'marche{k}', -.06, .23, .52 - .26 * k, .55 - .26 * k, Z1 - .24 - .09 * k, Z1 - .06 - .09 * k, TECK, .004, 1, k))

# ---------- capot coulissant ----------
z_ = lambda q: Z1 - q; yt = s1 + .59
pieces += [boite('capot', -.06, .345, yt + .004, yt + .052, z_(.76), z_(-.022), GEL, .016, 3), boite('vitre', -.06, .285, yt + .046, yt + .0565, z_(.66), z_(.07), PLEXI, .004, 1), boite('garage', -.06, .40, yt - .02, yt + .075, z_(1.42), z_(.72), GEL, .024, 3), boite('rail', .352, .378, yt - .04, yt + .022, z_(.74), z_(.0), TECK, .004, 1, 4)]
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
for o in pieces:
    if not o.data.uv_layers: l = o.data.uv_layers.new(name='UVMap')
tourner(moule, lambda f: f.normal.z)
for o in pieces:
    if o.name.startswith(('mur', 'arrondi', 'raccord')): tourner(o, lambda f: f.normal.dot(P(0, .5, 1)))
choisir(pieces); bpy.ops.object.join(); ck = pieces[0]; ck.name = ck.data.name = 'cockpit'
m = ck.modifiers.new('miroir', 'MIRROR'); m.use_axis = (True, False, False); m.use_bisect_axis = (True, False, False); m.use_clip = True; m.merge_threshold = 2e-4; choisir([ck]); bpy.ops.object.modifier_apply(modifier='miroir')
bm = bmesh.new(); bm.from_mesh(ck.data); bmesh.ops.triangulate(bm, faces=[p for p in bm.faces if len(p.verts) > 4]); bm.to_mesh(ck.data); bm.free()
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.object.mode_set(mode='OBJECT')
w = ck.modifiers.new('n', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.weight = 60; bpy.ops.object.modifier_apply(modifier='n')
sc = cycles(48); mo = bpy.data.worlds.new('m'); sc.world = mo; mo.light_settings.distance = .7; at = ck.data.color_attributes.new('Col', 'BYTE_COLOR', 'POINT'); ck.data.color_attributes.active_color = at; ck.data.attributes.active_color_name = 'Col'; sc.render.bake.target = 'VERTEX_COLORS'; sc.render.bake.use_selected_to_active = False
choisir([ck]); bpy.ops.object.bake(type='AO')
for q, v in zip(at.data, ck.data.vertices):
    x, y, z = abs(v.co.x), v.co.z, -v.co.y; a = q.color[0]
    if z < Z1 - .003 and x < .63 and y < s1 + .53: a *= .5 * max(.12, 1 - (Z1 - z) / 1.7) * min(1, .45 + max(0, y) * .5)   # l'intérieur : la lumière n'entre que par la descente
    else: a = max(.45 if FEN[0] - .01 < z < FEN[1] + .01 and H(z) - x < .688 and SE < y < SH(z) + haut(z) - .02 and H(z) - x > .45 else .16, a)
    q.color = (a, a, a, 1)
print('sommets', len(ck.data.vertices), 'faces', len(ck.data.polygons)); exporter([ck], os.path.join(SORTIE, 'cockpit.glb'))

# ---------- rendu de contrôle ----------
if len(sys.argv) > 1:
    nt = mo.node_tree if mo.use_nodes else (setattr(mo, 'use_nodes', True) or mo.node_tree); ciel = nt.nodes.new('ShaderNodeTexSky'); ciel.sun_elevation = math.radians(42); ciel.sun_rotation = math.radians(230); ciel.sun_intensity = .5; nt.links.new(ciel.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = .12
    co = bpy.data.cameras.new('c'); co.lens = 20; ca = bpy.data.objects.new('c', co); bpy.context.scene.collection.objects.link(ca); sc.camera = ca; vues = [((.55, 2.35, 4.75), (-.25, .85, 2.3)), ((-1.9, 2.3, 4.6), (.1, .9, 2.6)), ((.05, 1.75, 3.5), (-.1, 1.1, 1.9)), ((.2, 1.9, 2.1), (-1.0, 1.1, 3.4))]
    sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 900, 560; sc.view_settings.view_transform = 'AgX'; sc.render.image_settings.file_format = 'JPEG'
    for i, (o, c) in enumerate(vues): ca.location = P(*o); ca.rotation_euler = (P(*c) - P(*o)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = sys.argv[1].replace('.jpg', f'{i}.jpg'); bpy.ops.render.render(write_still=True)
