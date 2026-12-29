"""Navires à moteur : chalutier, remorqueur, pilote, baliseur, chasseur de mines, chaland, ferry, porte-conteneurs, et deux bateaux de port.
Une matière peinte (couleur et ombre des creux dans les sommets) et le verre.  python3 blender/navires.py [nom,nom] [rendu] -> sorties/navires.glb"""
import sys, os, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils import *
import numpy as np
vide(); PIE, SM = [], {}; random.seed(4)
def sens(o, juste):
    """Chaque face est tournée d'après juste(face), sans chercher les voisines : à l'étrave, les deux bords se touchent."""
    m = bmesh.new(); m.from_mesh(o.data); m.normal_update(); [f.normal_flip() for f in m.faces if juste(f) < 0]; m.to_mesh(o.data); m.free(); return o
def co(h):
    if h not in SM: SM[h] = bpy.data.materials.new(h)
    return SM[h]
def aj(o): PIE.append(o); return o
BLC, CRE, NOI, GRI, ACI, VER, ORA, ROU, JAU = '#e9ebe6', '#eee7d4', '#14181b', '#8f989b', '#b5bcbf', 'verre', '#f0601c', '#b9281b', '#e3ab24'
doux = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a)))); born = lambda x, a, b: min(b, max(a, x))
# ---------- coque ----------
class Coque:
    """t : 0 à la poupe, 1 à l'étrave. y : 0 à la flottaison. Vue de dessus au pont et à la flottaison : (début de l'affinement, deux exposants)."""
    def __init__(s, L, B, T, zs, zb, h, c, fond='#7a2a1f', pav=lambda t: 0, dessus=(.45, 2.6, .55), flot=(.3, 2., .9), tr=.06, tf=None, elance=1.2, voute=.5, g=(1., 2.2), n=30, nk=4, yb=.28, filet=None, pont='#6f7a7a', cpav=None, liston=None, bord=.09):
        s.__dict__.update(L=L, B=B, T=T, zs=zs, zb=zb, h=h, pav=pav, dessus=dessus, flot=flot, tr=tr, tf=tr if tf is None else tf, el=elance, vo=voute, g=g); K = 1 / n; ts = [1 - (1 - i * K) ** 1.4 for i in range(n + 1)]; m = []; ep = bord
        for t in ts:
            H, W = h(t), pav(t); Y = [-T, -.86 * T, -.55 * T, -.2 * T, 0, yb] + ([yb + filet[1]] if filet else []); y0 = Y[-1]; Y += [y0 + (H - y0) * k / nk for k in range(1, nk + 1)] + ([H + W] if W else []); m.append([s.p(t, y) for y in Y])
        nr = len(m[0]); V, F, M = [], [], []; bas = 5; hau = nr - (2 if pav(.5) else 1); teinte = lambda j: 0 if j < bas else 1 if filet and j == bas else 3 if j >= hau else 2
        for r in m: V += [P(x, y, z) for x, y, z in r[::-1]] + [P(-x, y, z) for x, y, z in r[1:]]
        w = 2 * nr - 1; rg = lambda j: teinte(nr - 2 - j if j < nr - 1 else j - nr + 1)
        for i in range(n):
            for j in range(w - 1): F.append((i * w + j, i * w + j + 1, i * w + w + j + 1, i * w + w + j)); M.append(rg(j))
        for j in range(nr - 1): F.append((j, w - 1 - j, w - 2 - j, j + 1) if j < nr - 2 else (j, w - 1 - j, j + 1)); M.append(rg(j))
        o = objet('coque', maille('coque', V, F), None, True, 32)
        for q in (fond, filet[0] if filet else c, c, cpav or c): o.data.materials.append(co(q))
        o.data.polygons.foreach_set('material_index', M); sens(o, lambda f: f.normal.dot(f.calc_center_median() - Vector((0, f.calc_center_median().y * .9, h(.5) * .4)))); aj(o)
        D = [[P(s.x(t, h(t), ep) * u, h(t) + .05 * B * (1 - u * u) * .4, s.p(t, h(t))[2] + ep * 1.6 * t ** 6) for u in (-1, -.6, 0, .6, 1)] for t in ts]; aj(sens(nappe('pont', D, co(pont)), lambda f: f.normal.z))
        if pav(.5):
            for q in (-1, 1):
                R = [[P(q * s.x(t, h(t), ep), h(t) - .02, s.p(t, h(t))[2] + ep * 1.6 * t ** 6), P(q * s.x(t, h(t) + pav(t), ep), h(t) + pav(t), s.p(t, h(t) + pav(t))[2] + ep * 1.6 * t ** 6)] for t in ts]; aj(sens(nappe('pavois', R, co(cpav or c)), lambda f: -q * f.normal.x))
                aj(tub([(q * (s.x(t, h(t) + pav(t), ep * .5)), h(t) + pav(t), s.p(t, h(t) + pav(t))[2]) for t in ts], ep * .75, liston or c, 6))
            R = [[P(u * s.x(0, h(0) + (pav(0) if k else -.02), ep), h(0) + (pav(0) if k else -.02), zs - ep) for u in (-1, 1)] for k in (0, 1)]; aj(sens(nappe('tableau', R, co(cpav or c)), lambda f: f.normal.y)); aj(tub([(u * s.x(0, h(0) + pav(0)), h(0) + pav(0), zs - ep * .4) for u in (-1, 0, 1)], ep * .75, liston or c, 6))
        s.ts = ts
    def f(s, t, q, tr): t0, e, p = q; return max(0, 1 - ((t - t0) / (1 - t0)) ** e) ** p if t > t0 else 1 - tr * ((t0 - t) / t0) ** 2
    def x(s, t, y, ep=0):
        H = s.h(t); bw, bd = s.B * .985 * s.f(t, s.flot, s.tf), s.B * s.f(t, s.dessus, s.tr)
        if y <= 0: m = lerp(1.5, 4.5, doux(1, .62, t)) if t > .4 else lerp(1.7, 4.5, doux(0, .3, t)); r = bw * max(0, 1 - (-y / s.T) ** m) ** (1 / m)
        else: k = y / H; r = bw + (bd - bw) * min(k, 1) ** lerp(s.g[0], s.g[1], doux(.55, .95, t)) + max(0, k - 1) * (bd - bw) * .25
        return max(0, r - ep)
    def p(s, t, y):
        yt = s.h(1) + s.pav(1); b = s.zb + s.el * (1 - y / yt) if y > 0 else s.zb + s.el + (-y / s.T) ** 1.6 * s.L * .05; a = s.zs - s.vo * (1 - y / (s.h(0) + s.pav(0))) if y > 0 else s.zs - s.vo - (-y / s.T) ** .9 * s.L * .13; return (s.x(t, y), y, lerp(a, b, t))
    def tz(s, z, y):
        a, b = 0, 1
        for _ in range(30): m = (a + b) / 2; a, b = (m, b) if s.p(m, y)[2] > z else (a, m)
        return a
    def bord(s, z, y): return s.x(s.tz(z, y), y)
    def hz(s, z): return s.h(s.tz(z, 1.5))
    def ligne(s, y, r, c, t0=0, t1=1, K=6, e=.35):                                 # bourrelet le long de la coque
        for q in (-1, 1): aj(tub([(q * (a[0] + r * e), a[1], a[2]) for a in [s.p(t, y(t) if callable(y) else y) for t in s.ts if t0 <= t <= t1]], r, c, K))
    def filiere(s, z0, z1, h=1., n=2, c=BLC, r=.024, e=.12, pas_=1.5):
        k = max(1, round((z1 - z0) / pas_)); Z = [lerp(z0, z1, i / k) for i in range(k + 1)]
        for q in (-1, 1):
            Q = [(q * (s.bord(z, s.hz(z)) - e), s.hz(z), z) for z in Z]
            for x, y, z in Q: aj(tub([(x, y, z), (x, y + h, z)], r, c, 5))
            for i in range(1, n + 1): aj(tub([(x, y + h * i / n, z) for x, y, z in Q], r * (1 if i == n else .6), c, 5))
    def texte(s, t, z, y, taille, c, deux=True):                                   # peint sur la coque, des deux bords
        for q in ((-1, 1) if deux else (1,)):
            o = lettres(t, taille); v = o.data.vertices; larg = max(a.co.x for a in v)
            for a in v: zz, yy = z + (a.co.x - larg / 2) * -q, y + a.co.y; a.co = P(q * (s.bord(zz, yy) + .012 + s.B * .009), yy, zz)
            tourner(o, lambda f: f.normal.x * q); o.data.materials.append(co(c)); aj(o)
def lettres(t, taille):
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = t; cu.size = taille * 1.4; cu.resolution_u = 2; o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o); choisir([o]); bpy.ops.object.convert(target='MESH'); o = bpy.context.view_layer.objects.active; o.data.materials.clear(); return o
def tub(pts, r, c, K=6):
    """Tube fermé aux bouts, dans n'importe quelle direction."""
    C = [Vector(P(*p)) for p in pts]; n = None; v, f = [], []; m = len(C)
    for i, p in enumerate(C):
        t = (C[min(i + 1, m - 1)] - C[max(i - 1, 0)]).normalized()
        if n is None: a = Vector((1, 0, 0)) if abs(t.x) < .8 else Vector((0, 0, 1)); n = (a - t * a.dot(t)).normalized()
        else: n = (n - t * n.dot(t)).normalized()
        b = t.cross(n); v += [p + (n * math.cos(2 * math.pi * k / K) + b * math.sin(2 * math.pi * k / K)) * r for k in range(K)]
    for i in range(m - 1): f += [(i * K + k, i * K + (k + 1) % K, i * K + K + (k + 1) % K, i * K + K + k) for k in range(K)]
    if (C[0] - C[-1]).length > r: f += [tuple(range(K))[::-1], tuple((m - 1) * K + k for k in range(K))]
    return objet('tube', maille('tube', v, f), co(c), True, 60)
def T_(pts, r, c, K=6): return aj(tub(pts, r, c, K))
def B_(x0, x1, y0, y1, z0, z1, c, r=.03, s=1): o = boite('b', x0, x1, y0, y1, z0, z1, co(c), min(r, (x1 - x0) * .3, (y1 - y0) * .3, (z1 - z0) * .3), s); return aj(o)
def C_(o, r, h, c, axe='y', n=14, r2=None, cas=.06): r2 = r if r2 is None else r2; k = min(cas, h * .3, r * .3); return aj(tournee('c', [(0, 0), (r - k, 0), (r, k), (r2, h - k), (r2 - k, h), (0, h)], co(c), o, axe, n))
def S_(o, r, c, n=12, e=(1, 1, 1)): q = aj(tournee('s', [(r * math.sin(math.pi * k / 7), -r * math.cos(math.pi * k / 7)) for k in range(8)], co(c), (0, 0, 0), 'y', n)); q.data.transform(Matrix.Translation(P(*o)) @ Matrix.Diagonal((e[0], e[2], e[1], 1))); return q
def tore(o, R, r, c, axe='x', n=16, K=6):
    f = {'x': lambda a: (o[0], o[1] + R * math.sin(a), o[2] + R * math.cos(a)), 'z': lambda a: (o[0] + R * math.cos(a), o[1] + R * math.sin(a), o[2]), 'y': lambda a: (o[0] + R * math.cos(a), o[1], o[2] + R * math.sin(a))}[axe]
    return aj(tub([f(2 * math.pi * i / n) for i in range(n + 1)], r, c, K))
# ---------- superstructures ----------
def contour(z0, z1, w0, w1, r=.25, n=3):
    C = [(w0, z0), (w1, z1), (-w1, z1), (-w0, z0)]; out = []
    for i in range(4):
        a, b, c = (Vector(C[(i + k) % 4]) for k in (-1, 0, 1)); d = min(r, (a - b).length * .4, (c - b).length * .4); p, q = b + (a - b).normalized() * d, b + (c - b).normalized() * d
        out += [tuple(p.lerp(b, t).lerp(b.lerp(q, t), t)) for t in [k / n for k in range(n + 1)]]
    return out
def anneau(L, y): return [P(x, y, z) for x, z in L]
def rect(A, B, C, D, u0, u1, v0, v1, r, d, n=3):                                   # rectangle arrondi sur un mur A B (bas) D C (haut), décalé de d
    A, B, C, D = map(Vector, (A, B, C, D)); no = (B - A).cross(D - A).normalized(); q = lambda u, v: A.lerp(B, u).lerp(D.lerp(C, u), v) + no * d; lu, lv = (B - A).length, (D - A).length; ru, rv = r / lu, r / lv; out = []
    for cu, cv, a0 in ((u1 - ru, v1 - rv, 0), (u0 + ru, v1 - rv, 90), (u0 + ru, v0 + rv, 180), (u1 - ru, v0 + rv, 270)):
        for k in range(n + 1): a = math.radians(a0 + 90 * k / n); out.append(q(cu + ru * math.cos(a), cv + rv * math.sin(a)))
    return out
def vitre(A, B, C, D, u0, u1, v0, v1, cadre='#20262a', r=.07, e=.05, verre=VER):
    """A, B, C, D : coins du mur vus du dehors, bas gauche, bas droite, haut droite, haut gauche."""
    lu, lv = (Vector(B) - Vector(A)).length, (Vector(D) - Vector(A)).length; x, y = e / lu, e / lv; R = [rect(A, B, C, D, u0 - x, u1 + x, v0 - y, v1 + y, r + e, 0), rect(A, B, C, D, u0 - x, u1 + x, v0 - y, v1 + y, r + e, .035), rect(A, B, C, D, u0, u1, v0, v1, r, .035), rect(A, B, C, D, u0, u1, v0, v1, r, .012)]
    n = len(R[0]); v = [P(*p) for q in R for p in q]; no = (P(*B) - P(*A)).cross(P(*D) - P(*A)); f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(3) for k in range(n)]
    o = objet('cadre', maille('cadre', v, f), co(cadre), True, 30); m = o.data; aj(tourner(o, lambda q: q.normal.dot(no) if q.normal.dot(no) > 1e-3 else 0)); g = objet('vitre', maille('vitre', v[-n:], [tuple(range(n))]), co(verre), False); aj(sens(g, lambda q: q.normal.dot(no)))
def maison(z0, z1, w0, w1, y0, y1, c, d=(0, 0, 0), fen=(0, 0, 0), v=(.45, .82), toit=None, deb=.12, rc=.22, cadre='#20262a', m=.1, porte=None):
    """Bloc à coins ronds. d : déport du haut (avant, arrière, côtés). fen : nombre de vitres (avant, arrière, côtés)."""
    a, b = (z0, z1, w0, w1), (z0 + d[0], z1 + d[1], w0 + d[2], w1 + d[2]); e = .04; H = contour(*b, rc); H2 = contour(b[0] + e, b[1] - e, b[2] - e, b[3] - e, rc); aj(anneaux('maison', [anneau(contour(*a, rc), y0), anneau(H, y1 - e), anneau(H2, y1)], co(c), 30, (False, True)))
    if toit: q = [contour(b[0] - k, b[1] + k, b[2] + k, b[3] + k, rc + .1) for k in (deb - .04, deb, deb, deb - .06)]; aj(anneaux('toit', [anneau(l, y1 + h) for l, h in zip(q, (-.02, .03, .1, .15))], co(toit), 30))
    mur = {'av': ((a[2], y0, a[0]), (-a[2], y0, a[0]), (-b[2], y1, b[0]), (b[2], y1, b[0])), 'ar': ((-a[3], y0, a[1]), (a[3], y0, a[1]), (b[3], y1, b[1]), (-b[3], y1, b[1])), 't': ((a[3], y0, a[1]), (a[2], y0, a[0]), (b[2], y1, b[0]), (b[3], y1, b[1])), 'b': ((-a[2], y0, a[0]), (-a[3], y0, a[1]), (-b[3], y1, b[1]), (-b[2], y1, b[0]))}
    for k, n in (('av', fen[0]), ('ar', fen[1]), ('t', fen[2]), ('b', fen[2])):
        l = (Vector(mur[k][0]) - Vector(mur[k][1])).length; bd = (rc + .08) / l; g = m / l
        for i in range(n): u0 = bd + (1 - 2 * bd + g) * i / n; vitre(*mur[k], u0, u0 + (1 - 2 * bd + g) / n - g, *v, cadre)
    return mur
def porte(mur, u, larg=.75, haut=1.85, c='#c9cdc8', hublot=True, bas=.12):
    A, B, C, D = map(Vector, mur); lu, lv = (B - A).length, (D - A).length; q = [rect(A, B, C, D, u - larg / 2 / lu + k / lu, u + larg / 2 / lu - k / lu, bas / lv + k / lv, (bas + haut) / lv - k / lv, .12, h) for k, h in ((0, 0), (0, .04), (.03, .05))]; no = (P(*B) - P(*A)).cross(P(*D) - P(*A)); aj(tourner(anneaux('porte', [[P(*p) for p in l] for l in q], co(c), 30, (False, True)), lambda f: f.normal.dot(no)))
    if hublot: vitre(A, B, C, D, u - .17 / lu, u + .17 / lu, (bas + haut * .62) / lv, (bas + haut * .62 + .34) / lv, '#3a4246', .15, .04)
    n = (Vector(B) - Vector(A)).cross(Vector(D) - Vector(A)).normalized(); p = A.lerp(B, u + larg * .36 / lu) + Vector((0, bas + haut * .5, 0)) + n * .1; T_([p - Vector((0, .1, 0)), p + Vector((0, .1, 0))], .018, '#7e8689', 5)
# ---------- apparaux ----------
def rambarde(Q, h=1., n=3, c=BLC, r=.024, pas_=1.4, ferme=False):
    Q = [Vector(q) for q in Q] + ([Vector(Q[0])] if ferme else []); L = [Q[0]]
    for a, b in zip(Q, Q[1:]): k = max(1, round((b - a).length / pas_)); L += [a.lerp(b, i / k) for i in range(1, k + 1)]
    for p in L[:-1] if ferme else L: T_([p, p + Vector((0, h, 0))], r, c, 5)
    for i in range(1, n + 1): T_([p + Vector((0, h * i / n, 0)) for p in L], r * (1 if i == n else .6), c, 5)
def radar(x, y, z, l=1.3, h=.25): C_((x, y, z), .06, h, BLC, n=8); B_(x - .17, x + .17, y + h, y + h + .2, z - .17, z + .17, BLC, .04, 2); B_(x - l / 2, x + l / 2, y + h + .22, y + h + .33, z - .07, z + .07, BLC, .03, 2)
def antenne(x, y, z, h, c=BLC): C_((x, y, z), .03, .25, '#5b6468', n=6); T_([(x, y + .2, z), (x, y + h, z)], .012, c, 4)
def dome(x, y, z, r): C_((x, y, z), r * .8, r * .7, BLC, n=14); S_((x, y + r * .9, z), r, BLC, 14)
def feu(x, y, z, c='#dfe7e6'): C_((x, y, z), .11, .06, NOI, n=8); C_((x, y + .06, z), .085, .16, c, n=8, cas=.02); C_((x, y + .22, z), .11, .05, NOI, n=8)
def canot(x, y, z, r=.3, l=1.15):                                                # radeau de survie dans son conteneur
    C_((x, y + r + .12, z - l / 2), r, l, BLC, 'z', 14, cas=.1)
    for k in (-.3, .3): tore((x, y + r + .12, z + k * l), r + .005, .022, '#4c565b', 'z', 14, 4)
    for k in (-.3, .3): B_(x - r, x + r, y, y + .16, z + k * l - .06, z + k * l + .06, '#5b6468', .01)
def couronne(x, y, z, axe='x'): tore((x, y, z), .3, .075, ORA, axe, 18, 7)
def bitte(x, y, z, r=.09, h=.42, e=.36, axe='z'):
    for k in (-1, 1): dx, dz = (0, k * e / 2) if axe == 'z' else (k * e / 2, 0); C_((x + dx, y, z + dz), r, h, '#2c3336', n=10); C_((x + dx, y + h - .05, z + dz), r * 1.35, .07, '#2c3336', n=10)
    a = e / 2 + .16; B_(x - (.13 if axe == 'z' else a), x + (.13 if axe == 'z' else a), y - .01, y + .04, z - (a if axe == 'z' else .13), z + (a if axe == 'z' else .13), '#2c3336', .01)
def treuil(x, y, z, l, r, c='#3f7d63', cable='#5d5a50', plein=.62):
    C_((x - l / 2, y + r, z), r * plein, l, cable, 'x', 16, cas=.01)
    for k in range(int(l / .09)): tore((x - l / 2 + .045 + k * .09, y + r, z), r * plein, .03, cable, 'x', 14, 4)
    for q in (-l / 2 - .05, l / 2): C_((x + q, y + r, z), r, .05, c, 'x', 18, cas=.01)
    for q in (-l / 2 - .17, l / 2 + .06): B_(x + q, x + q + .11, y, y + r * 1.15, z - r * .55, z + r * .55, c, .02)
    B_(x + l / 2 + .18, x + l / 2 + .55, y + r * .5, y + r * 1.35, z - .2, z + .2, c, .04)
def ancre(x, y, z, s, q=1): T_([(x, y + .45 * s, z), (x, y - .35 * s, z - .1 * s)], .06 * s, '#2c3336', 6); T_([(x + .03, y - .3 * s, z - .42 * s), (x, y - .42 * s, z - .1 * s), (x + .03, y - .3 * s, z + .22 * s)], .075 * s, '#2c3336', 6); C_((x - .04, y + .5 * s, z), .19 * s, .08, '#59636a', 'x', 12)
def pneu(x, y, z, R=.42, r=.16, axe='x'): tore((x, y, z), R, r, '#191b1c', axe, 14, 7)
def caisses(x, y, z, nx, ny, nz, C=('#2f6fae', '#d8dcd9', '#d9862c')):
    for i in range(nx):
        for k in range(nz):
            for j in range(max(0, ny - (i + 2 * k) % 3)): B_(x + i * .62, x + i * .62 + .56, y + j * .3, y + j * .3 + .27, z + k * .86, z + k * .86 + .8, C[(i + j * 2 + k) % len(C)], .02)
def cheminee(x, y, z, r, h, c, c2=NOI, e=1.): o = aj(tournee('ch', [(r, 0), (r * .94, h * .72)], co(c), (0, 0, 0), 'y', 18)); a = aj(tournee('ch', [(r * .95, h * .72), (r * .92, h), (r * .8, h), (r * .78, h * .85)], co(c2), (0, 0, 0), 'y', 18)); [q.data.transform(Matrix.Translation(P(x, y, z)) @ Matrix.Diagonal((1, e, 1, 1))) for q in (o, a)]; [T_([(x + k * r * .35, y + h * .8, z), (x + k * r * .35, y + h * 1.12, z + .12)], r * .16, '#3a3f42', 8) for k in (-1, 1)]
def mat(x, y0, y1, z, r=.09, c=BLC, verg=0, yv=0): C_((x, y0, z), r, y1 - y0, c, n=10, r2=r * .55); verg and T_([(x - verg, yv, z), (x + verg, yv, z)], .045, c, 6)
def treillis(a, b, l, c, r=.05, n=10, l2=None):                                   # flèche de grue en treillis, du point a au point b
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); u = d.cross(Vector((0, 1, 0))).normalized(); w = u.cross(d); l2 = l * .4 if l2 is None else l2; K = [(1, 1), (1, -1), (-1, -1), (-1, 1)]; pt = lambda t, k: a.lerp(b, t) + (u * K[k][0] + w * K[k][1]) * lerp(l, l2, t) / 2
    for k in range(4): T_([pt(0, k), pt(1, k)], r, c, 5)
    for i in range(n):
        for k in range(4): T_([pt(i / n, k), pt((i + 1) / n, (k + 1) % 4 if i % 2 else (k + 3) % 4)], r * .5, c, 4)
def grille(x0, x1, y, z0, z1, c='#5d666a', n=6): [B_(x0, x1, y, y + .03, lerp(z0, z1, k / n), lerp(z0, z1, k / n) + .06, c, .005) for k in range(n)]
# ================= les navires =================
def chalutier():
    """Chalutier de 21 m : étrave haute, timonerie avancée, portique et enrouleur de chalut à l'arrière."""
    B = '#1f4f7a'; h = lambda t: 1.55 + .35 * max(0, (.35 - t) / .35) ** 2 + 1.75 * max(0, (t - .35) / .65) ** 2.1
    c = Coque(21, 3.25, 2.3, 10.5, -10.5, h, B, '#74281e', lambda t: .95 + .35 * doux(.7, 1, t), (.5, 2.7, .52), (.35, 2.1, .85), .1, .25, 1.9, .5, filet=('#e9ebe6', .12), pont='#7d4335', cpav=B, liston='#e9ebe6')
    c.ligne(lambda t: h(t) - .12, .085, NOI); c.ligne(lambda t: h(t) * .55 + .1, .06, NOI, 0, .8); c.texte('ESTEREL', -8, 3.25, .42, '#f2f3ee'); c.texte('PA 214507', -5.2, 1.42, .5, '#f2f3ee'); d = c.hz
    m = maison(-6.6, .6, 1.75, 2.2, 1.45, 4.05, BLC, (0, 0, -.05), (0, 0, 0), toit=BLC, deb=.1); [porte(m[k], u) for k, u in (('t', .16), ('b', .84), ('ar', .25))]; [vitre(*m[k], u - .035, u + .035, .52, .52 + .12, '#3a4246', .15) for k in ('t', 'b') for u in (.4, .55, .7)]
    w = maison(-6.1, -2.3, 1.62, 1.85, 4.15, 6.35, BLC, (-.42, 0, -.12), (3, 2, 3), (.42, .86), toit='#d8dcd6', deb=.24); rambarde([(1.95, 4.2, .4), (1.95, 4.2, -2.1)]); rambarde([(-1.95, 4.2, .4), (-1.95, 4.2, -2.1)]); rambarde([(-1.95, 4.2, .4), (1.95, 4.2, .4)])
    mat(0, 6.5, 11.35, -2.4, .1, BLC, 1.1, 9.6); T_([(0, 6.6, -3.6), (0, 9.4, -2.45)], .035, BLC, 5); [feu(0, y, -2.62) for y in (11.0, 10.1, 9.2)]; B_(-.35, .35, 8.35, 8.42, -3.05, -2.3, BLC); radar(0, 8.42, -2.85, 1.5); radar(.95, 6.5, -4.6, 1.1); dome(-1.05, 6.5, -4.3, .3); [antenne(x, 6.5, z, k) for x, z, k in ((1.5, -2.6, 3.1), (-1.5, -2.7, 2.6), (1.6, -5.4, 1.6))]; canot(1.15, 6.5, -3.4, .28); [feu(q * 1.95, 5.15, -5.4, c_) for q, c_ in ((1, '#1f8a55'), (-1, ROU))]
    cheminee(-1.35, 4.15, -.5, .32, 2.5, B); C_((1.4, 4.15, -.6), .2, .55, BLC); tore((1.4, 4.75, -.72), .16, .1, BLC, 'x', 10); couronne(2.24, 3, -1.2); couronne(-2.24, 3, -1.2)
    for q in (-1, 1):
        T_([(q * 2.55, 1.7, 8.7), (q * 2.2, 5.2, 8.45), (q * 1.95, 7.2, 8.3)], .15, JAU, 10); T_([(q * 2.45, 1.7, 6.6), (q * 2.0, 6.6, 8.2)], .075, JAU, 8)
        B_(q * 2.05 - .13, q * 2.05 + .13, 6.35, 6.85, 8.5, 8.8, '#4b555a', .03); T_([(q * .75, 2.2, 1.9), (q * 1.6, 6.3, 8.2), (q * 2.05, 6.4, 8.65), (q * 3.0, 3.7, 9.3)], .02, '#4a4a46', 4)
        o = B_(-.05, .05, 0, 1.75, -.95, .95, '#7b5b45', .03); o.data.transform(Matrix.Translation(P(q * 3.02, 1.85, 9.0)) @ Matrix.Rotation(q * .12, 4, 'Y'))
        for z in (-.55, 0, .55): T_([(q * 3.02 + q * .07, 2.0, 9.0 + z), (q * 3.12, 3.5, 9.0 + z)], .045, '#5a463a', 5)
        treuil(q * .85, d(1.9), 1.9, .85, .52); bitte(q * 2.6, d(5), 5); bitte(q * 1.5, d(-8), -8); T_([(q * .3, d(2.6) + .3, 2.6), (q * 1.1, d(3) + .5, 3.2)], .03, '#4a4a46', 5)
    T_([(-1.95, 7.2, 8.3), (1.95, 7.2, 8.3)], .15, JAU, 10); T_([(-2.2, 5.3, 8.42), (2.2, 5.3, 8.42)], .08, JAU, 8); [feu(x, 7.35, 8.3) for x in (-1.2, 1.2)]
    y = d(6) + .05                                                              # enrouleur, chalut vert roulé, flotteurs
    for i in range(16): x = -1.25 + i * 2.5 / 15; tore((x, y + .95, 6), .62 + .1 * random.random(), .13, ('#2f7a58', '#286a4c', '#38866a')[i % 3], 'x', 16, 6)
    C_((-1.35, y + .95, 6), .6, 2.7, '#2b6a4e', 'x', 14)
    for q in (-1, 1): C_((q * 1.42 - .03, y + .95, 6), 1.02, .06, '#8b9497', 'x', 22, cas=.01); B_(q * 1.62 - .09, q * 1.62 + .09, y - .1, y + 1.2, 5.75, 6.25, '#8b9497')
    for i in range(9): a = i * 1.1; S_((-1.1 + i * .27, y + .95 + .78 * math.sin(a), 6 + .78 * math.cos(a)), .1, ORA if i % 2 else JAU, 8)
    B_(-.8, .8, d(3.8), d(3.8) + .55, 3.4, 4.6, GRI, .05); caisses(-1.9, d(3.6) + .05, 3.3, 1, 5, 2); caisses(1.35, d(3.6) + .05, 3.6, 1, 3, 2); treuil(0, d(-7.7), -7.7, .7, .33, '#59636a'); [ancre(q * (c.bord(-9, 2.7) + .06), 2.7, -9, 1) for q in (-1, 1)]; [pneu(q * (c.bord(z, 1) + .08), 1.0, z) for q in (-1, 1) for z in (-1.5, 1.5, 4.5)]
def remorqueur():
    """Remorqueur de 27 m : avant haut et rond bordé de défenses, plage arrière basse pour le croc et le treuil."""
    B = '#1a2b33'; h = lambda t: 1.35 + 2.55 * doux(.42, 1.02, t) + .25 * max(0, (.3 - t) / .3)
    c = Coque(27, 4.6, 3.2, 13.2, -13.4, h, B, '#74281e', lambda t: .85 + .1 * t, (.55, 3.2, .5), (.4, 2.5, .7), .16, .3, 1.3, .9, filet=('#e9ebe6', .13), pont='#40604f', cpav=B, liston='#8d989c')
    c.ligne(lambda t: h(t) + .05, .2, '#191b1c', 0, 1, 8); c.ligne(lambda t: h(t) * .55, .13, '#191b1c', 0, .86, 8); d = c.hz; c.texte('VAILLANT', -8.2, 2.1, .6, '#f2f3ee'); [pneu(q * (c.bord(z, 1.1) + .16), 1.05, z, .5, .19) for q in (-1, 1) for z in (-6.5, -4, -1.5, 1, 3.5, 6, 8.5, 11)]; [tore((0, y, c.p(1, y)[2] - .05), .55, .3, '#191b1c', 'y', 14, 8) for y in (2.4, 3.2, 4.0)]
    m = maison(-8.4, 1.6, 2.6, 3.1, 1.15, 4.9, CRE, (.1, 0, -.05), toit=CRE, deb=.12, rc=.5); [porte(m[k], u) for k, u in (('t', .1), ('b', .9), ('ar', .3))]; [vitre(*m[k], u - .03, u + .03, .62, .72, '#3a4246', .17) for k in ('t', 'b') for u in (.3, .42, .54, .66, .8)]
    q2 = maison(-7.4, -.6, 2.1, 2.5, 5.0, 7.6, CRE, (.05, 0, -.05), (2, 1, 2), (.42, .74), CRE, .5, rc=.5); w = maison(-6.7, -2.4, 1.75, 1.95, 7.7, 10.1, CRE, (-.45, .2, .1), (3, 3, 3), (.36, .88), '#b9421f', .3, rc=.35)
    rambarde([(-2.8, 5.02, 1.4), (2.8, 5.02, 1.4), (2.8, 5.02, -.4)]); rambarde([(-2.8, 5.02, 1.4), (-2.8, 5.02, -.4)]); rambarde([(-2.5, 7.75, -.2), (2.5, 7.75, -.2), (2.5, 7.75, -7)]); rambarde([(-2.5, 7.75, -.2), (-2.5, 7.75, -7)])
    for q in (-1, 1): cheminee(q * 1.75, 5.0, .55, .55, 4.1, '#b9421f', NOI, 1.25); feu(q * 2.5, 8.2, -5, '#1f8a55' if q > 0 else ROU); couronne(q * 3.13, 3.4, -1.4); couronne(q * 2.55, 8.3, -3.2); canot(q * 2.1, 7.7, -1.3, .32, 1.2); bitte(q * 2.6, d(8.5), 8.5, .15, .65, .8); bitte(q * 1.6, d(-10.6), -10.6, .14, .6, .7, 'x'); ancre(q * (c.bord(-11.6, 2.9) + .1), 2.9, -11.6, 1.25)
    mat(0, 10.2, 15.2, -3.6, .15, '#59636a', 1.5, 12.7); [T_([(q * .9, 10.2, -2.6), (0, 13, -3.55)], .06, '#59636a', 6) for q in (-1, 1)]; [feu(0, y, -3.85) for y in (14.9, 13.7, 12.5)]; B_(-.5, .5, 11.5, 11.58, -4.6, -3.5, '#59636a'); radar(0, 11.58, -4.3, 2.1, .3); radar(1.1, 10.25, -5.2, 1.3); dome(-1.1, 10.25, -4.8, .42); [antenne(x, 10.25, -2.6, k) for x, k in ((1.6, 3.4), (-1.6, 2.7))]
    for q in (-1, 1): C_((q * 1.5, 7.72, -6.95), .12, .5, ROU); T_([(q * 1.5, 8.2, -6.8), (q * 1.5, 8.55, -7.9)], .1, ROU, 8)
    treuil(0, d(3.4), 3.6, 1.9, .95, '#3a5a63', '#c8bfa4', .75); B_(-.35, .35, d(6), d(6) + 1.1, 5.7, 6.5, '#59636a', .08); T_([(0, d(6) + .95, 6.5), (0, d(6) + .8, 7.1), (0, d(6) + 1.05, 7.25)], .1, JAU, 8); T_([(-3.9, d(9.6) + .5, 9.6), (-3.2, d(9.6) + 1.6, 9.6), (3.2, d(9.6) + 1.6, 9.6), (3.9, d(9.6) + .5, 9.6)], .13, JAU, 10); T_([(0, d(3.4) + 1.2, 4.3), (0, d(9.6) + 1.78, 9.6), (0, 2.6, 13.1)], .06, '#cfc6ab', 6); treuil(0, d(-10), -9.8, 1.6, .6, '#3a5a63', '#c8bfa4')
def pilote():
    """Pilotine de 13,4 m : carène en V, timonerie orange, ceinture de défense tout autour."""
    h = lambda t: 1.15 + .75 * max(0, (t - .3) / .7) ** 1.7
    c = Coque(13.4, 2.1, .85, 6.6, -6.8, h, NOI, '#74281e', lambda t: 0, (.5, 2.4, .62), (.35, 1.8, .95), .05, .1, 1.7, .1, pont='#58666a', yb=.18, n=26)
    c.ligne(lambda t: h(t) - .05, .13, '#2a2d2f', 0, 1, 8, .5); c.texte('PILOTE', -.6, .36, .6, '#f4f4ef'); d = c.hz; O = '#ef5d1b'
    m = maison(-2.7, 2.2, 1.3, 1.45, 1.1, 2.3, O, (.15, 0, -.05), rc=.25); w = maison(-2.5, 1.7, 1.2, 1.36, 2.25, 3.75, O, (.75, -.1, -.2), (3, 2, 3), (.2, .84), '#f4f4ef', .1, rc=.2); porte(m['ar'], .5, .7, 1.1, O, False, .05)
    rambarde([(1.02, 3.9, -1.2), (1.02, 3.9, 1.4)], .35, 1, '#e9ecea'); rambarde([(-1.02, 3.9, -1.2), (-1.02, 3.9, 1.4)], .35, 1, '#e9ecea'); [T_([(q * (c.bord(z0, d(z0)) - .32), d(z0) + 1.0, z0) for z0 in (-5.4, -4, -2.6, -1, 1, 2.6)], .028, '#e9ecea', 6) for q in (-1, 1)]; [T_([(q * (c.bord(z0, d(z0)) - .32), d(z0) + k, z0) for k in (0, 1.0)], .026, '#e9ecea', 6) for q in (-1, 1) for z0 in (-5.4, -4, -2.6, -1, 1, 2.6)]; T_([(-1.0, d(-5.4) + 1.0, -5.4), (0, d(-5.8) + 1.0, -6.1), (1.0, d(-5.4) + 1.0, -5.4)], .028, '#e9ecea', 6)
    mat(0, 3.85, 6.5, 0, .07, '#e9ecea', .55, 5.5); [feu(0, y, -.15) for y in (6.2, 5.55)]; radar(0, 4.75, -.35, 1.1, .12); B_(-.25, .25, 4.7, 4.76, -.55, .05, '#e9ecea'); [antenne(x, 3.88, .9, k) for x, k in ((.8, 2.6), (-.8, 2.2))]; [feu(q * 1.18, 3.1, -1.5, '#1f8a55' if q > 0 else ROU) for q in (-1, 1)]; C_((.75, 3.88, -.9), .1, .2, NOI); S_((.75, 4.2, -.9), .16, ACI, 10); S_((-.75, 4.2, -.9), .16, ACI, 10); C_((-.75, 3.88, -.9), .1, .2, NOI)
    B_(-1.1, 1.1, d(3.6), d(3.6) + .5, 3.1, 4.6, '#d9dcd8', .06); T_([(-1.6, d(6.2), 6.3), (-1.6, d(6.2) + .95, 6.3), (1.6, d(6.2) + .95, 6.3), (1.6, d(6.2), 6.3)], .03, '#e9ecea', 6); couronne(1.0, 2.0, 2.28, 'z'); [bitte(q * 1.5, d(5), 5, .06, .25, .25) for q in (-1, 1)]; bitte(0, d(-5), -5, .07, .28, .28, 'x'); B_(-.45, .45, d(-3.6) + .02, d(-3.6) + .12, -4.1, -3.3, '#d9dcd8', .03)
def bouee(x, y, z, k):
    a, b = {'bab': (ROU, ROU), 'tri': ('#0e8b54', '#0e8b54'), 'N': (JAU, NOI)}[k]; C_((x, y, z), 1.05, 1.0, a, n=18); C_((x, y + 1, z), .55, 2.2, b, n=12, r2=.32); C_((x, y + 3.2, z), .13, .35, '#dfe7e6', n=8)
    if k == 'N': [C_((x, y + 3.75 + i * .85, z), .4, .75, NOI, r2=.03, n=12, cas=.005) for i in (0, 1)]
    elif k == 'bab': C_((x, y + 3.7, z), .32, .7, a, n=12)
    else: C_((x, y + 3.7, z), .42, .85, a, r2=.03, n=12, cas=.005)
def baliseur():
    """Baliseur de 48 m : château à l'arrière, pont de travail et grue devant, bouées à poser."""
    B = '#1d3f63'; h = lambda t: 2.7 + 2.6 * doux(.62, 1.0, t) + .3 * max(0, (.3 - t) / .3)
    c = Coque(48, 5.4, 3, 23.4, -24.6, h, B, '#74281e', lambda t: .5 + .6 * doux(.6, .8, t), (.5, 2.9, .55), (.38, 2.1, .85), .08, .2, 2.6, 1., filet=('#e9ebe6', .16), pont='#40604f', cpav=B, liston='#e9ebe6', bord=.12, yb=.35)
    c.ligne(lambda t: min(h(t), 2.7) - .15, .14, '#2a2d2f', 0, .8); c.texte('BALISEUR', -3, 1.35, 1.1, '#f2f3ee'); c.texte('ARMORIC', -18.4, 4.6, .6, '#f2f3ee'); d = c.hz
    m = maison(5.4, 19.5, 4.5, 4.5, 2.6, 5.4, BLC, toit=BLC, deb=.35, rc=.4); [porte(m[k], u, .85) for k, u in (('t', .12), ('b', .88), ('av', .2), ('av', .8))]; [vitre(*m[k], u - .018, u + .018, .5, .66, '#3a4246', .2) for k in ('t', 'b') for u in (.25, .35, .45, .55, .65, .75, .85)]
    m = maison(5.4, 17.5, 4.1, 4.1, 5.5, 8.1, BLC, fen=(0, 2, 7), v=(.42, .74), toit=BLC, deb=.35, rc=.4); w = maison(5.0, 11.6, 4.3, 3.6, 8.2, 10.8, BLC, (-.5, .1, -.1), (5, 3, 4), (.4, .86), '#d8dcd6', .3, rc=.4); rambarde([(4.8, 5.55, 5.6), (4.8, 5.55, 19.4), (-4.8, 5.55, 19.4), (-4.8, 5.55, 5.6)]); rambarde([(4.4, 8.25, 11.8), (4.4, 8.25, 17.5), (-4.4, 8.25, 17.5), (-4.4, 8.25, 11.8)])
    cheminee(0, 8.2, 14.4, 1.15, 4.4, JAU, NOI, 1.3); mat(0, 10.9, 19.9, 6.6, .22, BLC, 3.6, 19.2); [T_([(q * 1.4, 10.9, 8.2), (0, 16, 6.7)], .08, BLC, 6) for q in (-1, 1)]; [feu(0, y, 6.3) for y in (19.6, 17.5, 15.4)]; B_(-.7, .7, 13.2, 13.3, 5.2, 6.6, BLC); radar(0, 13.3, 5.6, 2.6, .35); radar(1.8, 10.95, 6.2, 1.6); dome(-2.2, 10.95, 9.5, .7); dome(2.4, 10.95, 10, .5); [antenne(q * 3.2, 10.95, 8, 4) for q in (-1, 1)]
    C_((0, d(1.5), 1.5), .95, 1.2, '#59636a', n=20); C_((0, d(1.5) + 1.2, 1.5), .75, 5.6, JAU, n=18, r2=.6); B_(-.9, .9, 9.4, 11.0, .9, 3.0, JAU, .1); vitre((-.9, 9.4, .9), (-.9, 9.4, 2.2), (-.9, 10.9, 2.2), (-.9, 10.9, .9), .1, .9, .3, .9); treillis((0, 10.3, .8), (1.2, 12.6, -15.2), 1.1, JAU, .07, 14); T_([(0, 12.6, 2.6), (1.2, 12.9, -15)], .03, '#3a3f42', 4); T_([(0, 11, 2.6), (0, 12.6, 2.6)], .09, JAU, 6); T_([(1.2, 12.5, -15), (1.2, 8.0, -15)], .025, '#3a3f42', 4); B_(1.0, 1.4, 7.2, 8.0, -15.2, -14.8, JAU, .05)
    for x, z, k in ((-2.4, -9.6, 'bab'), (2.3, -6.4, 'tri'), (-2.2, -4.2, 'N')): bouee(x, d(z) + .06, z, k)
    for i in range(7): B_(2.1 + .15 * (i % 2), 3.3 + .15 * (i % 2), d(-11), d(-11) + .8, -11.8 + i * .05, -10.7 + i * .05, '#8c8a82', .06) if i == 0 else None
    for i in range(10): tore((-2.6 + .3 * math.cos(i * 2.4), d(-1.2) + .14 + i * .06, -1.2 + .3 * math.sin(i * 2.4)), .55, .06, '#5b4b40', 'y', 12, 5)
    for q in (-1, 1): treuil(q * 1.6, d(-17.6), -17.4, 1.1, .6, '#59636a', '#5b4b40'); ancre(q * (c.bord(-20.6, 3.9) + .1), 3.9, -20.6, 1.7); [bitte(q * (c.bord(z, d(z)) - .8), d(z), z, .15, .55, .75) for z in (-14, 3, 21)]; couronne(q * 4.55, 4.2, 9); canot(q * 3.6, 8.2, 13.6, .36, 1.4); feu(q * 4.3, 9.2, 6.2, '#1f8a55' if q > 0 else ROU)
    o = Coque(5.2, .95, .3, 0, 0, lambda t: .55 + .2 * t, ORA, ORA, lambda t: 0, tr=.05, elance=.6, pont='#3a4246', n=12, nk=2, yb=.1, bord=.03) if 0 else None
    for q in (-1, 1): C_((q * 4.9, 6.9, 15.2), .62, 4.4, ORA, 'z', 14, cas=.35); B_(q * 4.9 - .35, q * 4.9 + .35, 7.35, 7.75, 16.0, 18.9, ORA, .1); [T_([(q * 4.3, 5.6, z), (q * 4.4, 8.6, z), (q * 5.0, 8.6, z), (q * 5.0, 7.6, z)], .08, BLC, 6) for z in (15.7, 19.1)]
def chasseur():
    """Chasseur de mines de 51 m : gris, mât sur la passerelle, plage arrière pour les robots et la grue."""
    G, G2 = '#87949a', '#7b888e'; h = lambda t: 2.5 + 2.6 * doux(.5, 1.0, t)
    c = Coque(51, 4.5, 2.8, 24.8, -26.2, h, G, '#2f383d', lambda t: .05 + .85 * doux(.55, .7, t), (.5, 2.6, .6), (.36, 2, .9), .06, .2, 3.2, .6, pont='#59656a', cpav=G, liston=G2, bord=.12, yb=.35)
    c.texte('M 900', -15, 1.7, 1.5, '#e4e7e4'); d = c.hz; m = maison(-10.5, 9, 3.4, 3.7, 2.5, 5.6, G, (.4, 0, -.2), rc=.5); [porte(m[k], u, .85, c='#75828a') for k, u in (('t', .25), ('b', .75), ('t', .7), ('b', .3), ('ar', .3))]; m = maison(-9.4, 3, 3.0, 3.3, 5.6, 8.2, G, (.4, 0, -.2), rc=.5); w = maison(-8.6, -1.8, 2.9, 3.0, 8.2, 10.8, G, (.5, 0, -.1), (5, 2, 5), (.46, .84), G2, .15, rc=.45)
    rambarde([(3.4, 5.65, 3.2), (3.4, 5.65, 8.8), (-3.4, 5.65, 8.8), (-3.4, 5.65, 3.2)], c=G2); rambarde([(3.0, 8.25, -1.6), (3.0, 8.25, 2.8), (-3.0, 8.25, 2.8), (-3.0, 8.25, -1.6)], c=G2); c.filiere(10, 23.5, 1, 3, G2)
    o = [C_((0, 10.9, -2), .9, 5.2, G, n=6, r2=.35)]; mat(0, 16, 19, -2, .16, G); T_([(-4.2, 15.4, -2), (4.2, 15.4, -2)], .09, G, 6); T_([(-2.2, 17.4, -2), (2.2, 17.4, -2)], .06, G, 5); [T_([(q * 3, 15.4, -2), (q * .5, 13.6, -2)], .05, G, 5) for q in (-1, 1)]; [feu(x, 15.5, -2.1) for x in (-4.1, 4.1)]; feu(0, 19, -2); feu(0, 14.5, -2.9); radar(0, 14, -3, 2.2, .3); B_(-.5, .5, 13.9, 14, -3.6, -2, G); dome(-2.1, 10.95, -3, .75); dome(2.1, 10.95, -3, .55); [antenne(q * 2.7, 10.9, -5, 5, G2) for q in (-1, 1)]
    a = maison(3.6, 7.2, 1.3, 1.5, 5.6, 9.2, G, (.4, -.4, -.3), rc=.4); C_((0, 9.2, 5.4), .75, .6, NOI, n=16); C_((0, d(-17), -17), 1.0, .5, G2, n=18); B_(-.65, .65, d(-17) + .5, d(-17) + 1.7, -17.9, -16.3, G, .25, 2); T_([(0, d(-17) + 1.25, -17.8), (0, d(-17) + 1.5, -20.6)], .07, '#3f494e', 8)
    for q in (-1, 1): C_((q * 1.6, d(15) + .7, 13), .38, 3.4, JAU, 'z', 14, cas=.3); [B_(q * 1.6 - .4, q * 1.6 + .4, d(15), d(15) + .4, z, z + .2, NOI, .02) for z in (13.5, 15.5)]; canot(q * 3.05, 5.62, 4.6, .36, 1.4); couronne(q * 3.6, 4.2, 2, 'x'); treuil(q * 1.2, d(-21), -20.9, .9, .45, G2, '#4f5a5f'); ancre(q * (c.bord(-22.4, 3.6) + .08), 3.6, -22.4, 1.6); feu(q * 3.4, 9.2, -6.2, '#1f8a55' if q > 0 else ROU)
    C_((2.6, d(19), 19), .5, 2.6, G2, n=14); T_([(2.6, d(19) + 2.5, 19), (1.2, d(19) + 5.2, 21.2), (0, d(19) + 4.4, 24)], .2, G2, 8); treuil(-1.6, d(20.5), 20.5, 1.7, .8, G2, '#c9762a')
    C_((q * 0 - 3.1, 6.6, 6), .55, 3.6, '#3f494e', 'z', 12, cas=.3)
def chaland():
    """Chaland de 40 m chargé de sable, deux petits mâts pour ses feux."""
    h = lambda t: 1.75; c = Coque(40, 6.2, 1.4, 20, -20, h, '#6b3b2b', '#3a2a24', lambda t: 0, (.9, 3, .2), (.82, 1.6, .35), .02, .06, 1.8, 1.8, g=(1, 1.4), n=26, pont='#5f5148', yb=.3)
    c.ligne(1.62, .16, '#241f1d', 0, 1, 6); B_(-5.0, 5.0, 1.7, 2.95, 15.2, 15.45, '#6b3b2b'); B_(-5.0, 5.0, 1.7, 2.95, -15.45, -15.2, '#6b3b2b'); [B_(q * 5 - .12, q * 5 + .12, 1.7, 2.95, -15.4, 15.4, '#6b3b2b') for q in (-1, 1)]; [B_(q * 5.12 - .08, q * 5.12 + .08, 1.7, 2.9, z - .06, z + .06, '#54301f', .01) for q in (-1, 1) for z in range(-14, 15, 2)]
    R = []
    for i in range(41):                                                          # le tas de sable, trois cônes qui se rejoignent
        z = -15.1 + i * 30.2 / 40; r = []
        for j in range(17): x = -4.85 + j * 9.7 / 16; y = max(3.9 - .55 * math.hypot(x * 1.15, z - k) + .25 * math.sin(k) for k in (-10, -3.4, 3.2, 9.8)); r.append(P(x, max(2.2, y + .09 * random.random()), z))
        R.append(r)
    aj(sens(nappe('sable', R, co('#b39a6c')), lambda f: f.normal.z)); [mat(0, 1.8, y, z, .1, BLC) for y, z in ((6.2, -17.6), (6.9, 16.6))]; [feu(0, y, z) for y, z in ((6.2, -17.6), (6.9, 16.6))]
    for q in (-1, 1): [bitte(q * 5.2, 1.75, z, .16, .6, .8) for z in (-17.4, 0, 17.4)]; [pneu(q * 6.32, .95, z, .5, .19) for z in range(-12, 13, 4)]
    T_([(-3.4, 1.9, -18.6), (0, 1.5, -20.6), (3.4, 1.9, -18.6)], .06, '#cfc6ab', 6)
def ferry():
    """Transbordeur de 62 m : garage dans la coque, deux étages de salons, passerelle avancée."""
    B = '#1d3f63'; h = lambda t: 4.3 + 2.4 * doux(.6, 1.02, t); c = Coque(62, 6.6, 2.8, 30.4, -32, h, B, '#74281e', lambda t: .9 * doux(.66, .74, t) + .02, (.52, 2.8, .58), (.4, 2.1, .88), .05, .16, 3.4, .5, filet=('#e9ebe6', .2), pont='#40604f', cpav=BLC, liston=BLC, bord=.12, yb=.4)
    c.ligne(lambda t: 3.9, .16, '#e9ebe6', 0, .7); c.texte('LIGNE DES ILES', 4, 1.6, 1.7, '#f2f3ee'); c.texte('ENEZ GWENN', -25, 4.9, .75, '#f2f3ee'); d = c.hz; vitre((-4.4, .8, 30.02), (4.4, .8, 30.02), (4.4, 4, 30.4), (-4.4, 4, 30.4), .04, .96, .05, .95, '#59636a', .1, .12, '#7f8b90')
    m = maison(-15, 25.5, 5.9, 5.9, 4.25, 7.1, BLC, fen=(4, 4, 16), v=(.38, .74), toit=BLC, deb=.3, rc=.6, m=.35); m = maison(-14, 21, 5.5, 5.5, 7.2, 10.0, BLC, fen=(4, 4, 14), v=(.38, .74), toit='#40604f', deb=.35, rc=.6, m=.35); m2 = maison(-15, -5, 5.3, 5.0, 10.1, 13.0, BLC, (-.6, 0, 0), (7, 3, 5), (.4, .82), '#d8dcd6', .3, rc=.5); [B_(q * 5.9 - .9, q * 5.9 + .9, 10.6, 12.95, -14.6, -12.4, BLC, .1) for q in (-1, 1)]
    for q in (-1, 1): vitre(*[(q * 6.82, y, z) for y, z in (((10.7, -14.5 if q < 0 else -12.5)), (10.7, -12.5 if q < 0 else -14.5), (12.9, -12.5 if q < 0 else -14.5), (12.9, -14.5 if q < 0 else -12.5))], .1, .9, .42, .86); feu(q * 6.9, 11.2, -13.4, '#1f8a55' if q > 0 else ROU)
    rambarde([(5.8, 10.15, -4.6), (5.8, 10.15, 21), (-5.8, 10.15, 21), (-5.8, 10.15, -4.6)], 1.05, 3, pas_=2.2); rambarde([(6.1, 7.25, 21.4), (6.1, 7.25, 25.4), (-6.1, 7.25, 25.4), (-6.1, 7.25, 21.4)], 1.05, 3, pas_=2)
    cheminee(0, 10.1, 12, 1.7, 5.4, '#c8371f', NOI, 1.6); mat(0, 13.1, 19.1, -9, .2, BLC, 2.4, 17.2); [feu(0, y, -9.3) for y in (19.0, 16.4)]; radar(0, 15, -9.8, 2.6, .3); B_(-.6, .6, 14.9, 15, -10.4, -8.9, BLC); radar(2.6, 13.15, -12, 1.6); dome(-2.6, 13.15, -8, .75); dome(2.8, 13.15, -7.4, .5); [antenne(q * 4.4, 13.15, -7, 4.2) for q in (-1, 1)]; mat(0, d(-28) + .1, 9.6, -28, .14, BLC); feu(0, 9.6, -28); mat(0, 10.1, 12.9, 20.6, .1, BLC)
    for q in (-1, 1):
        for z in (0, 7.4): C_((q * 6.45, 11.35, z), .85, 5.6, ORA, 'z', 16, cas=.5); B_(q * 6.45 - .5, q * 6.45 + .5, 12.0, 12.5, z + 1, z + 4.6, ORA, .15); [T_([(q * 5.5, 10.1, zz), (q * 5.6, 13.2, zz), (q * 6.5, 13.2, zz), (q * 6.5, 12.3, zz)], .1, BLC, 6) for zz in (z + .6, z + 5)]
        [canot(q * 4.9, 10.15, z, .38, 1.5) for z in (15, 17, 19)]; treuil(q * 1.9, d(-24.6), -24.4, 1.3, .65, '#59636a', '#5b4b40'); ancre(q * (c.bord(-27, 4.6) + .1), 4.6, -27, 2); bitte(q * 3.4, d(-21), -21, .18, .7, .9); [B_(q * k * 1.6 - .7, q * k * 1.6 + .7, 10.15, 10.55, z, z + .5, '#c9a36a', .03) for k in (1, 2) for z in range(-3, 11, 2)]
def cargo():
    """Porte-conteneurs de 172 m."""
    B = '#2a3a48'; h = lambda t: 8.6 + 3.6 * doux(.86, .95, t); c = Coque(172, 13.5, 7, 84, -86, h, B, '#8a3524', lambda t: .1 + 1.2 * doux(.87, .93, t), (.8, 2.4, .6), (.7, 1.9, .85), .1, .35, 9, 5, g=(1.3, 2.4), n=40, nk=5, pont='#7a3a2a', cpav=B, liston=B, bord=.25, yb=2.2)
    c.texte('ATLAS', -67, 9.4, 1.6, '#e9ebe6'); c.texte('ATLAS', -8, 3.9, 4.6, '#e9ebe6'); d = c.hz; C1 = ['#8f3326', '#2b567e', '#bfc3c0', '#38705a', '#c07a28', '#6f7a80', '#7c2a35', '#d9d7cf', '#26445c']
    for i in range(10):
        z = -68 + i * 12.95; larg = min(5, 1 + int(c.bord(z - 3, 8.5) // 2.5)); B_(-larg * 2.5, larg * 2.5, 8.6, 10.2, z, z + 12.4, '#7a3a2a', .1); T_([(-larg * 2.5, 10.2, z - .3), (-larg * 2.5, 17.5, z - .3), (larg * 2.5, 17.5, z - .3), (larg * 2.5, 10.2, z - .3)], .25, '#7a3a2a', 4)
        for j in range(larg * 2):
            x = (j - larg) * 2.5 + .04
            for k in range(1 + (i * 7 + j * 5 + i * j) % 4 + (1 if 2 < i < 8 else 0)):
                C = C1[(i * 5 + j * 3 + k * 7) % 9]; B_(x, x + 2.42, 10.25 + k * 2.62, 12.8 + k * 2.62, z + .1, z + 12.3, C, 0)
                if j in (0, larg * 2 - 1): xx = x if j == 0 else x + 2.42; [B_(xx - .05, xx + .05, 10.45 + k * 2.62, 12.6 + k * 2.62, zz, zz + .3, C, .0) for zz in [z + .9 + 1.2 * n for n in range(10)]]
    m = maison(63, 75, 10.5, 10.5, 8.6, 26, '#e6e4da', rc=.5)
    for n in range(5): [vitre(*m[k], (i + .3) / nb, (i + .7) / nb, .1 + n * .16, .17 + n * .16, '#5b6468', .1, .06) for k, nb in (('av', 9), ('ar', 9), ('t', 5), ('b', 5)) for i in range(nb)]; T_([(q * 10.62, 9.3 + n * 3, 63.3) for q in (-1, 1)], .1, '#c9c6ba', 4)
    maison(61, 69, 10.5, 9.5, 26, 29.6, '#e6e4da', (-.5, 0, 0), (12, 6, 5), (.42, .84), '#d8d5c9', .4, rc=.5); [B_(q * 11.9 - 1.8, q * 11.9 + 1.8, 25.8, 27.2, 61.2, 64, '#e6e4da', .1) for q in (-1, 1)]; cheminee(0, 24, 74, 3, 11, '#2b567e', NOI, 1.2); mat(0, 29.7, 38, 64, .35, '#e6e4da', 3.6, 35); radar(0, 32.5, 63, 4.5, .4); radar(3, 29.7, 63.5, 3, .5); dome(-4, 29.7, 66, 1.3); dome(5, 29.7, 67, .9); mat(0, 12, 28.6, -78, .4, '#e6e4da', 1.4, 25); [feu(0, y, z) for y, z in ((28.4, -78.5), (38, 63.6))]
    for q in (-1, 1): C_((q * 11.6, 17.4, 70), 1.4, 7.4, ORA, 'z', 16, cas=.8); treuil(q * 3.4, d(-76), -75.6, 2.4, 1.2, '#59636a', '#5b4b40'); ancre(q * (c.bord(-77, 8) + .1), 7.6, -77, 4); [bitte(q * 9, 8.7, z, .3, 1.1, 1.6) for z in (58, 80)]; c.filiere(-62, 58, 1.1, 2, '#c9c6ba', .05, .25, 5) if q > 0 else None
# ----- bateaux de port : la coque prend la couleur de chaque bateau, la toile aussi -----
def timonier():
    """Pêche-promenade de 8,6 m : timonerie à pare-brise inversé, hors-bord."""
    h = lambda t: .8 + .6 * max(0, (t - .25) / .75) ** 1.7; c = Coque(8.6, 1.45, .42, 4.15, -4.45, h, '#ffffff', '#17355c', lambda t: .22 * doux(.02, .1, t) + .001, (.5, 2.4, .62), (.35, 1.8, .95), .05, .1, 1.25, .05, n=22, nk=3, yb=.1, pont='#c9c6bb', cpav='#ffffff', liston='#f2f0e9', bord=.07)
    c.ligne(lambda t: h(t) - .05, .035, '#3a4348', 0, 1, 6, .5); d = c.hz; G = '#f3f1ea'
    B_(-1.0, 1.0, .6, 1.5, -1.75, 1.35, G, .08, 2); w = maison(-1.75, 1.4, .98, 1.02, 1.45, 2.72, G, (-.32, .12, -.1), (2, 2, 2), (.12, .82), G, .14, rc=.12, m=.05); aj(tourner(anneaux('rouf', [anneau(contour(-3.35, -1.6, .42, .95, .3), .95), anneau(contour(-3.2, -1.6, .38, .85, .3), 1.62), anneau(contour(-3.1, -1.6, .3, .78, .3), 1.68)], co(G), 40, (False, True)), lambda f: f.normal.dot(f.calc_center_median() - P(0, .9, -2.3)))); B_(-.27, .27, 1.66, 1.71, -2.75, -2.2, VER, .02); [vitre((q * .62, 1.05, -2.9 if q < 0 else -1.85), (q * .9, 1.05, -1.85 if q < 0 else -2.9), (q * .84, 1.6, -1.85 if q < 0 else -2.9), (q * .56, 1.6, -2.9 if q < 0 else -1.85), .15, .85, .35, .8) for q in ()]
    T_([(-(c.bord(-1.2, d(-1.2)) - .1), d(-1.2) + .75, -1.2), *[(-(c.bord(z, d(z)) - .1), d(z) + .72, z) for z in (-2.2, -3.2)], (-.25, d(-4) + .72, -4.25), (.25, d(-4) + .72, -4.25), *[((c.bord(z, d(z)) - .1), d(z) + .72, z) for z in (-3.2, -2.2)], ((c.bord(-1.2, d(-1.2)) - .1), d(-1.2) + .75, -1.2)], .017, ACI, 6)
    for q in (-1, 1): [T_([(q * (c.bord(z, d(z)) - .1), d(z) + k, z) for k in (0, .72)], .014, ACI, 5) for z in (-1.2, -2.2, -3.2)]; T_([(q * .8, 2.86, -1.2), (q * .8, 2.94, -1.1), (q * .8, 2.94, 1.1), (q * .8, 2.86, 1.2)], .014, ACI, 5); [C_((q * .72 + k * .16 * -q, 2.86, 1.42), .025, .5, '#59636a', n=6) for k in (0, 1, 2)]; bitte(q * 1.05, d(3.5) + .1, 3.5, .025, .09, .12); C_((q * (c.bord(1.2, .6) + .11), .3, 1.2), .1, .55, '#24425f', n=10); T_([(q * (c.bord(1.2, .6) + .11), .85, 1.2), (q * (c.bord(1.2, 1) + .0), 1.15, 1.2)], .01, '#d8d3c2', 4)
    antenne(.4, 2.86, .4, 1.7); radar(-.3, 2.86, .2, .5, .1); feu(0, 2.86, -.3); B_(-1.15, 1.15, .78, 1.05, 3.55, 4.05, G, .05); B_(-.95, -.35, .8, 1.25, 1.5, 2.2, '#e4e1d8', .06); C_((0, d(-3.9) + .02, -3.8), .1, .12, ACI, n=10); T_([(0, d(-4.2) + .05, -4.0), (0, d(-4.3) + .02, -4.75)], .03, ACI, 6); moteur(0, 4.3, 1.0)
def moteur(x, z, k=1.):
    """Hors-bord : capot rond, embase, plaque."""
    aj(anneaux('capot', [[P(x + kx * k * .2 * r, .78 + y * k, z + .28 + kz * k * .3 * r) for kx, kz in [(math.copysign(abs(math.cos(a)) ** .75, math.cos(a)), math.copysign(abs(math.sin(a)) ** .75, math.sin(a))) for a in [2 * math.pi * i / 16 for i in range(16)]]] for r, y in ((.72, 0), (1, .06), (1.03, .3), (.98, .5), (.8, .62), (.45, .68))], co('#1b1d1f'), 40)); B_(x - .21 * k, x + .21 * k, .78 + .17 * k, .78 + .2 * k, z + .02, z + .55, '#c9ced0', .01); B_(x - .07, x + .07, -.35, .8, z + .16, z + .42, '#23272a', .03); B_(x - .16, x + .16, .55, .95, z - .1, z + .16, '#23272a', .03); B_(x - .14, x + .14, .02, .05, z + .1, z + .6, '#23272a', .01); C_((x, -.3, z + .12), .07, .5, '#23272a', 'z', 10)
def ouvert():
    """Coque ouverte de 6,8 m : console, arceau, banquettes, hors-bord."""
    h = lambda t: .72 + .42 * max(0, (t - .3) / .7) ** 1.7; c = Coque(8.0, 1.35, .4, 3.95, -4.05, h, '#ffffff', '#17355c', lambda t: .2 * doux(.02, .1, t) + .001, (.5, 2.4, .6), (.35, 1.8, .95), .05, .1, 1.15, .05, n=22, nk=3, yb=.1, pont='#d6d2c6', cpav='#f3f1ea', liston='#f2f0e9', bord=.17)
    c.ligne(lambda t: h(t) - .02, .035, '#3a4348', 0, 1, 6, .5); d = c.hz; G = '#f3f1ea'; m = maison(-.6, .45, .4, .42, .72, 1.72, G, (.2, -.05, -.04), rc=.1); aj(tourner(anneaux('pb', [[P(x, y, z) for x, y, z in ((-.4, 1.68, -.42), (-.36, 2.1, -.2), (.36, 2.1, -.2), (.4, 1.68, -.42), (.38, 1.66, -.4), (.34, 2.08, -.18), (-.34, 2.08, -.18), (-.38, 1.66, -.4))][:4]] * 1, co(VER), 30, (True, False)), lambda f: -f.normal.y)) if 0 else vitre((.4, 1.66, -.42), (-.4, 1.66, -.42), (-.36, 2.12, -.2), (.36, 2.12, -.2), .04, .96, .04, .96, ACI, .08, .02)
    tore((0, 1.62, .55), .17, .018, '#23272a', 'z', 16, 6); B_(-.45, .45, .74, 1.2, 1.0, 1.5, G, .05, 2); B_(-.44, .44, 1.2, 1.32, .98, 1.52, 'toile', .05, 2); T_([(-.44, 1.3, 1.5), (-.42, 1.75, 1.6), (.42, 1.75, 1.6), (.44, 1.3, 1.5)], .02, ACI, 6); B_(-.38, .38, 1.5, 1.75, 1.55, 1.63, 'toile', .03, 2); B_(-1.05, 1.05, .74, 1.05, 3.05, 3.55, G, .05, 2); B_(-1.0, 1.0, 1.05, 1.14, 3.08, 3.5, 'toile', .04, 2); aj(anneaux('bain', [anneau(contour(-2.9, -1.3, .45, .95, .2), .8), anneau(contour(-2.9, -1.3, .45, .95, .2), 1.05), anneau(contour(-2.85, -1.35, .4, .9, .2), 1.12)], co('toile'), 40, (False, True)))
    for q in (-1, 1): T_([(q * .95, .8, 2.7), (q * .9, 2.2, 2.95), (q * .75, 2.35, 3.0), (0, 2.38, 3.0)], .032, ACI, 8); T_([(q * (c.bord(z, d(z)) - .1), d(z) + .42 + .05 * (z < -2), z) for z in (-.8, -1.8, -2.8, -3.5)], .016, ACI, 6); [T_([(q * (c.bord(z, d(z)) - .1), d(z) + k, z) for k in (.1, .45)], .013, ACI, 5) for z in (-.8, -1.8, -2.8, -3.5)]; bitte(q * 1.05, d(3.2) + .2, 3.3, .025, .09, .12)
    feu(0, 2.4, 3.0); antenne(.5, 2.36, 3.0, 1.3); moteur(0, 4.05, 1.05); T_([(0, d(-3.9) + .2, -3.6), (0, d(-4) + .2, -4.35)], .03, ACI, 6)
# ================= fabrication =================
def sortir(nom, dist, ech=40):
    PIE.clear(); globals()[nom](); verre = [o for o in PIE if o.data.materials[0].name == VER]; reste = [o for o in PIE if o not in verre]; toi = [o for o in reste if o.data.materials[0].name == 'toile']; reste = [o for o in reste if o not in toi]; S_out = []
    for suf, L in (('', reste), ('_toile', toi), ('_verre', verre)):
        if not L: continue
        o = assembler(L, nom + suf, 0); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.triangulate(b, faces=b.faces); b.to_mesh(o.data); b.free(); S_out.append(o)
    for o in list(S_out):
        if o.name.endswith('_verre'): o.data.materials.clear(); o.data.materials.append(co(VER)); continue
        ombrer(o, dist, ech, .12, [x for x in S_out if x is not o]); me = o.data; ao = [q.color[0] for q in me.color_attributes['Col'].data]; n = me.color_attributes.new('Loin', 'BYTE_COLOR', 'CORNER'); lin = lambda h: [((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (1, 3, 5)]; noms = [m.name for m in me.materials]; T0 = {k: lin(k) if k[0] == '#' else (1, 1, 1) for k in noms}
        for p in me.polygons:
            k = T0[noms[p.material_index]]
            for li in p.loop_indices: a = .38 + .62 * min(1, ao[me.loops[li].vertex_index] * 1.25); n.data[li].color = (k[0] * a, k[1] * a, k[2] * a, 1)
        me.color_attributes.remove(me.color_attributes['Col']); at = me.attributes.new('co', 'INT', 'FACE'); at.data.foreach_set('value', [noms.index('#ffffff') == p.material_index if '#ffffff' in noms else 0 for p in me.polygons]); BLANC = noms.index('#ffffff') if '#ffffff' in noms else -1
        if BLANC >= 0:                                                             # la coque blanche d'un bateau de port devient une pièce à part, teintée par le jeu
            choisir([o]); me.attributes.remove(me.attributes['co']); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT'); o.active_material_index = BLANC; bpy.ops.object.material_slot_select(); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT'); q = [x for x in bpy.context.selected_objects if x is not o][0]; q.name = q.data.name = nom + '_coque'; S_out.append(q)
        else: me.attributes.remove(me.attributes['co'])
    for o in S_out:
        if not o.name.endswith('_verre'): o.data.materials.clear(); o.data.materials.append(co('peint')); o.data.attributes.active_color_name = o.data.attributes.default_color_name = 'Loin'
        while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
    print(nom, {o.name: len(o.data.polygons) for o in S_out}, flush=True); return S_out
def lointain(nom, L, cible):
    """Une seule pièce légère, vitres comprises, sans les petites pièces ni les tubes fins : pour le lointain et le reflet."""
    C = []
    for o in L:
        q = o.copy(); q.data = o.data.copy(); bpy.context.scene.collection.objects.link(q); C.append(q); me = q.data
        if o.name.endswith('_verre'): n = me.color_attributes.new('Loin', 'BYTE_COLOR', 'CORNER'); [setattr(x, 'color', (.012, .02, .025, 1)) for x in n.data]; me.materials.clear(); me.materials.append(co('peint'))
        me.attributes.active_color_name = me.attributes.default_color_name = 'Loin'
    choisir(C); bpy.ops.object.join(); o = C[0]; o.name = o.data.name = nom + '_loin'; me = o.data; b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-4); vus, jeter = set(), []; lg = max(v.co.y for v in b.verts) - min(v.co.y for v in b.verts)
    for v0 in b.verts:
        if v0 in vus: continue
        pile, ile = [v0], []; vus.add(v0)
        while pile:
            v = pile.pop(); ile.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w not in vus: vus.add(w); pile.append(w)
        d = sorted(max(v.co[k] for v in ile) - min(v.co[k] for v in ile) for k in range(3))
        if d[2] < max(.45, min(1.3, lg * .05)) or d[1] < max(.07, lg * .0065): jeter += ile
    bmesh.ops.delete(b, geom=jeter, context='VERTS'); b.to_mesh(me); b.free(); n = len(me.polygons)
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, cible / n); m.use_collapse_triangulate = True; choisir([o]); bpy.ops.object.modifier_apply(modifier='d'); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.set_sharp_from_angle(angle=math.radians(34)); print(o.name, n, '->', len(o.data.polygons), flush=True); return o
LOINS = dict(chalutier=3000, remorqueur=3600, pilote=1800, baliseur=3800, chasseur=2800, chaland=1200, ferry=3400, cargo=5200, timonier=1300, ouvert=1100)
TOUS = dict(chalutier=1.2, remorqueur=1.5, pilote=.8, baliseur=2, chasseur=2, chaland=1.5, ferry=2, cargo=5, timonier=.6, ouvert=.6)
if __name__ == '__main__':
    quoi = [a for a in sys.argv[1:] if a != 'rendu']; noms = quoi[0].split(',') if quoi else list(TOUS); fait = []
    for n in noms:
        L = sortir(n, TOUS[n], 24 if 'rendu' in sys.argv else 48); fait += L
        if 'rendu' not in sys.argv: fait.append(lointain(n, [o for o in L if not (n in ('timonier', 'ouvert') and o.name.endswith(('_coque', '_toile')))], LOINS[n]))
        if 'rendu' in sys.argv:
            for o in bpy.context.scene.objects: o.hide_render = o not in L
            for m, c, r in ((co('peint'), None, .45), (co(VER), (.012, .02, .025, 1), .06)):
                m.use_nodes = True; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value = r
                if c: b.inputs['Base Color'].default_value = c
                elif not b.inputs['Base Color'].links: a = m.node_tree.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Loin'; m.node_tree.links.new(a.outputs[0], b.inputs['Base Color'])
            l = {'chalutier': 21, 'remorqueur': 27, 'pilote': 13.4, 'baliseur': 48, 'chasseur': 51, 'chaland': 40, 'ferry': 62, 'cargo': 172}.get(n, 8.6); rendre(f'/tmp/claude-0/s/646090109150/scratchpad/nv-{n}-.jpg', [((l * .75, l * .22, -l * .62), (0, l * .1, -l * .02)), ((-l * .62, l * .33, l * .72), (0, l * .1, l * .05))], (900, 560), 20, 34)
    if not quoi or 'rendu' not in sys.argv:
        for o in fait: o.hide_render = False
        exporter(fait, os.path.join(SORTIES, ('navires' if not quoi else 'essai') + '.glb'))                                # le jeu met ses matières par leur nom
