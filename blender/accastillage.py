"""Matières et accastillage communs aux bateaux modelés par script (dériveur, quillard, ketch, goélette).
pieces : ce qui est sur l'axe ou d'un seul bord. demi : à tribord, recopié à bâbord par finir()."""
import random
from outils import *
vide(); INOX, ALU, NOIR, GEL, SKID, TOILE, BOSSE, ROUGE = Matiere('inox', (.76, .765, .77), .16, 1.).m, Matiere('alu', (.62, .63, .64), .34, 1.).m, simple('noir', (.014, .014, .015), .5), simple('gelcoat', (.76, .745, .70), .24, .3), texture('antiderapant', None, 'antiderapant_relief.png', .58, (.62, .60, .55), .7), simple('toile', (.02, .07, .17), .9), simple('bosse', (.03, .15, .32), .85), simple('rouge', (.46, .02, .015), .3); TECK = texture('teck', 'teck_couleur.png', 'teck_relief.png', .72)
PLEXI = simple('plexi', (.006, .010, .013), .05, 1)
pieces, demi = [], []; add, ad = pieces.append, demi.append; TU = 8 * LAT
def lis(a, c, x): t = min(1, max(0, (x - a) / (c - a))); return t * t * (3 - 2 * t)
def rond(d, r): return r - math.sqrt(max(0, r * r - (r - min(max(d, 0), r)) ** 2))
vers = lambda a, c, p: pas(c, a, p)[::-1]                                      # de l'arrière vers l'avant
def poser(o, a, d): o.data.transform(Matrix.Translation(P(*a)) @ P(*d).to_track_quat('Z', 'Y').to_matrix().to_4x4()); return o   # pièce tournée autour de y, dressée vers d
def poulie(c, r=.028, axe='x', k=1., st=NOIR, cible=None):
    """Poulie à billes : réa cannelé, deux joues ajourées, axe inox."""
    cible = add if cible is None else cible; x, y, z = c
    cible(tournee('rea', [(r, -.0085 * k), (r, -.0065 * k), (r * .80, -.003 * k), (r * .80, .003 * k), (r, .0065 * k), (r, .0085 * k)], st, c, axe, 18)); i = 'xyz'.index(axe)
    for s in (-1, 1): q = list(c); q[i] += s * .0115 * k; cible(tournee('joue', [(r * 1.10, -.0014), (r * 1.10, .0014), (r * .5, .0024 * (1 if s > 0 else 1)), (r * .22, .0024)] if s > 0 else [(r * .22, -.0024), (r * .5, -.0024), (r * 1.10, -.0014), (r * 1.10, .0014)], st, tuple(q), axe, 18)); q[i] += s * .0026 * k; cible(tournee('tete', [(.0075, -.001), (.0075, .001), (.004, .0022), (0, .0024)][::1] if s > 0 else [(0, -.0024), (.004, -.0022), (.0075, -.001), (.0075, .001)], INOX, tuple(q), axe, 8))
def coinceur(x, y, z, axe_z=True, cible=ad, k=1.):
    """Coinceur à cames : semelle, deux cames dentées, pontet."""
    d = (lambda a, c: (a, c)) if axe_z else (lambda a, c: (c, a)); f = lambda n, a0, a1, y0, y1, c0, c1, m_, r: cible(boite(n, *((x + a0 * k, x + a1 * k, y + y0 * k, y + y1 * k, z + c0 * k, z + c1 * k) if axe_z else (x + c0 * k, x + c1 * k, y + y0 * k, y + y1 * k, z + a0 * k, z + a1 * k)), m_, r * k, 1))
    f('semelle', -.034, .034, 0, .007, -.014, .014, NOIR, .003)
    for s in (-1, 1): ox, oz = d(s * .017 * k, 0); cible(tournee('came', [(.013 * k, .007 * k), (.0145 * k, .010 * k), (.012 * k, .013 * k), (.0145 * k, .016 * k), (.012 * k, .019 * k), (.0135 * k, .022 * k), (.006 * k, .024 * k), (0, .025 * k)], NOIR, (x + ox, y, z + oz), 'y', 9, 60))
def sangle(P_, l, mat=TOILE, cible=ad, ep=.0035):
    C = [Vector(p) for p in P_]; R = []
    for i, p in enumerate(C): t = (C[min(i + 1, len(C) - 1)] - C[max(0, i - 1)]).normalized(); w = Vector((1, 0, 0)); n = t.cross(w).normalized(); n = n if n.y > 0 else -n; R.append([P(*(p + w * (u * l / 2) + n * v * ep)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    cible(anneaux('sangle', R, mat, 50))
def trappe(c, n, r=.072):
    o = [tournee('collet', [(r + .012, 0), (r + .012, .004), (r + .008, .007), (r, .007), (r - .002, .0035)], GEL, (0, 0, 0), 'y', 24), tournee('bouchon', [(r - .002, .003), (r - .004, .006), (r * .62, .006), (r * .58, .0035), (0, .0035)], NOIR, (0, 0, 0), 'y', 24), boite('poignee', -r * .5, r * .5, .003, .008, -.007, .007, NOIR, .002, 1)]
    for q in o: q.data.transform(Matrix.Translation(P(*c)) @ P(*n).to_track_quat('Z', 'Y').to_matrix().to_4x4()); ad(q)
def pontet(p, l=.045, h=.016, mat=INOX, cible=ad): x, y, z = p; cible(tige('pontet', [(x, y - .002, z - l / 2), (x, y + h, z - l / 2 + .006), (x, y + h, z + l / 2 - .006), (x, y - .002, z + l / 2)], .003, mat, 6, .007, 3))
def taquet(p, l=.10, k=.62, cible=ad, mat=NOIR):
    x, y, z = p; pf = [(.0035, -l / 2), (.0085, -l * .30), (.0125, 0), (.0085, l * .30), (.0035, l / 2)]
    cible(anneaux('taquet', [[P(x + r * k * 1.15 * math.cos(2 * math.pi * i / 6), y + (.030 + .02 * (h / l * 2) ** 2 + r * math.sin(2 * math.pi * i / 6)) * k, z + h) for i in range(6)] for r, h in pf], mat, 60)); cible(boite('pied', x - .008, x + .008, y, y + .024 * k, z - .018, z + .018, mat, .003, 1))
def lattes(plaque, nom, x_int, x_ext, z0, z1, d=0):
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
def bois(nom, R, mat, u0=.16, fermer=True):
    """Tringle de bois : sections fermées le long du fil, veinée en long."""
    o = anneaux(nom, R, mat, 45, (fermer, fermer)); n = len(R[0]); C = [sum(r, Vector()) / n for r in R]; L_ = [0]
    for p, q in zip(C, C[1:]): L_.append(L_[-1] + (q - p).length)
    l = o.data.uv_layers.new(name='UVMap')
    for p in o.data.polygons:
        for li, vi in zip(p.loop_indices, p.vertices): k = vi % n; l.data[li].uv = ((u0 + .5 * min(k, n - k) / n) / 8, L_[min(vi // n, len(L_) - 1)] / TV)
    return o
def ridoir(a, c, l=.24, r=.008, cible=ad):
    """Ridoir à cage entre la cadène a et le hauban qui part vers c."""
    a, c = Vector(a), Vector(c); cible(poser(tournee('ridoir', [(r * .55, 0), (r * .55, l * .16), (r * 1.3, l * .17), (r * 1.3, l * .27), (r, l * .29), (r, l * .72), (r * 1.3, l * .74), (r * 1.3, l * .84), (r * .55, l * .85), (r * .55, l)], INOX, (0, 0, 0), 'y', 8), a, (c - a).normalized()))
def cadene(x, y, z, k=1., cible=ad): cible(boite('cadene', x - .003 * k, x + .003 * k, y - .02, y + .05 * k, z - .012 * k, z + .012 * k, INOX, .001, 1)); cible(boite('platine', x - .018 * k, x + .018 * k, y - .002, y + .005, z - .038 * k, z + .038 * k, INOX, .002, 1))
RAIL = [(-.016, 0), (-.016, .003), (-.006, .006), (-.006, .013), (-.0155, .016), (-.0155, .023), (-.013, .025), (.013, .025), (.0155, .023), (.0155, .016), (.006, .013), (.006, .006), (.016, .003), (.016, 0)]
def rail_long(xr, yr, z0, z1, n=8, cible=ad):
    zz = [lerp(z0, z1, i / n) for i in range(n + 1)]; cible(anneaux('rail', [[P(xr(z) + dx, yr(z) + dy, z) for dx, dy in RAIL] for z in zz], NOIR, 40))
    for z in (z0, z1): cible(boite('butee', xr(z) - .021, xr(z) + .021, yr(z), yr(z) + .033, z - .016, z + .016, NOIR, .004, 1))
def avale(x, y, z, cible=ad, k=1.):
    """Chariot de foc et sa poulie."""
    cible(boite('chariot', x - .030, x + .030, y + .010, y + .034, z - .068, z + .068, ALU, .006, 2)); poulie((x, y + .034 + .032 * k, z), .026 * k, 'x', 1.2, NOIR, cible); cible(tournee('piton', [(.007, .034), (.007, .052), (.010, .053), (.010, .060), (0, .061)], INOX, (x, y, z + .050), 'y', 8))
def capot(x0, x1, z0, z1, y, cible=add, ep=.030):
    """Panneau de pont : cadre d'aluminium, vitre fumée, charnières et poignées. y(x, z) : le pont."""
    xm, zm = (x0 + x1) / 2, (z0 + z1) / 2; h = min(y(x, z) for x in (x0, x1) for z in (z0, z1)); t = max(y(x, z) for x in (x0, xm, x1) for z in (z0, z1)) + ep
    cible(boite('embase', x0 - .018, x1 + .018, h - .01, t - ep * .55, z0 - .018, z1 + .018, GEL, .012, 2)); co_ = [P(x0, t - .004, z0), P(x1, t - .004, z0), P(x1, t - .004, z1), P(x0, t - .004, z1)]; cible(boite('chassis', x0, x1, t - ep * .6, t - .005, z0, z1, ALU, .004, 1)); cible(cadre('cadre', co_, .024, .008, .045, ALU, normale=Vector((0, 0, 1)))); cible(boite('vitre', x0 + .004, x1 - .004, t - .010, t - .0015, z0 + .004, z1 - .004, PLEXI, .003, 1))
    for x in (lerp(x0, x1, .22), lerp(x0, x1, .78)): cible(boite('charniere', x - .022, x + .022, t - .012, t + .008, z0 - .026, z0 + .004, ALU, .004, 1)); cible(tournee('poignee', [(.017, -.001), (.017, .006), (.012, .009), (0, .009)], NOIR, (x, t, z1 - .055), 'y', 12))
def contour(w, zf, za, rf, ra, bouts_, ns=14, nc=6):
    """Demi-contour vu de dessus, de l'axe avant à l'axe arrière. bouts_ : abscisses fixes le long des petits côtés."""
    xf, xa = w(zf + rf) - rf, w(za - ra) - ra; kf = min(1, (xf - .02) / max(bouts_[-1], .01)); o = [(x * kf, zf) for x in bouts_] + [(xf + rf * math.sin(i / nc * math.pi / 2), zf + rf * (1 - math.cos(i / nc * math.pi / 2))) for i in range(nc)]
    o += [(w(z), z) for z in (lerp(zf + rf, za - ra, i / ns) for i in range(ns + 1))]; return o + [(xa + ra * math.cos(i / nc * math.pi / 2), za - ra + ra * math.sin(i / nc * math.pi / 2)) for i in range(1, nc + 1)] + [(x, za) for x in bouts_[::-1]]
def nappe_uv(nom, R, mat, U=None, trou=None):
    o = nappe(nom, R, mat, trou)
    if U: l = o.data.uv_layers.new(name='UVMap'); u = [q for r in U for q in r]; [l.data.__getitem__(li).__setattr__('uv', u[vi]) for p in o.data.polygons for li, vi in zip(p.loop_indices, p.vertices)]
    return o
def long_de(R): return [[sum((r[i] - r[i - 1]).length for i in range(1, j + 1)) for j in range(len(r))] for r in R]
def add_(o, juste): tourner(o, juste); ad(o); return o
def filet(C, r, mat, K=6):
    o = objet('filet', tube('filet', C_ := [P(*c) for c in C], r, K, .1), mat, True, 60); l = o.data.uv_layers.get('UVMap') or o.data.uv_layers.new(name='UVMap'); return tourner(o, lambda q: q.normal.dot(q.calc_center_median() - min(C_, key=lambda p: (p - q.calc_center_median()).length)))
def maillon(c, d, roul, l=.030, w=.015, r=.0055):
    d = d.normalized(); u = d.cross(Vector((0, 1, 0))).normalized(); u = u * math.cos(roul) + d.cross(u) * math.sin(roul); n = d.cross(u); R = []
    for i in range(11): a = 2 * math.pi * (i % 10) / 10; q = c + d * (l * math.cos(a)) + u * (w * math.sin(a)); t = (d * math.cos(a) / l + u * math.sin(a) / w).normalized(); R.append([P(*(q + t * (r * math.cos(e)) + n * (r * math.sin(e)))) for e in [math.pi / 2 * j for j in range(4)]])
    return anneaux('maillon', R, ALU, 80, (False, False))
def finir():
    """Recopie à bâbord les pièces de tribord. Rend toutes les pièces."""
    out = list(pieces)
    for o in demi: q = o.copy(); q.data = o.data.copy(); bpy.context.scene.collection.objects.link(q); q.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))); q.data.flip_normals(); out += [o, q]
    return out
def fondre(objs):
    """Une seule surface avec toutes ces pièces, pour y poser teck et antidérapant."""
    v, f = [], []
    for o in objs: k = len(v); v += [q.co.copy() for q in o.data.vertices]; f += [tuple(k + a for a in p.vertices) for p in o.data.polygons]
    return objet('tout', maille('tout', v, f), GEL)
