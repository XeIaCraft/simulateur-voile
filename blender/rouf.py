"""Rouf du croiseur et accastillage du piano. python3 blender/rouf.py [rendu.jpg] -> blender/sorties/rouf.glb
rouf : posé dans le repère du bateau. bloqueurs, levier, renvoi, rail, chariot : à l'origine, le jeu les place."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from coque import *
vide(); GEL, SKID, NOIR, PLEXI = simple('gelcoat', (.76, .745, .70), .24, .3), texture('antiderapant', None, 'antiderapant_relief.png', .5, (.70, .69, .655), .8), simple('noir', (.014, .014, .015), .5), simple('plexi', (.006, .010, .013), .05, 1)
INOX, TOILE, TECK = Matiere('inox', (.76, .765, .77), .16, 1.).m, texture('toile', None, 'toile_relief.png', .85, (.012, .05, .115), .6), texture('teck', 'teck_couleur.png', 'teck_relief.png', .72); ALU = Matiere('alu', (.62, .63, .64), .34, 1.).m
def arc(cx, cy, r, a0, a1, n): return [(cx + r * math.cos(math.radians(lerp(a0, a1, i / n))), cy + r * math.sin(math.radians(lerp(a0, a1, i / n)))) for i in range(n + 1)]
# ---------- la coque du rouf : une demi-section, du pont latéral à l'axe ----------
YB = lambda z: SH(z) + .030                                                     # niveau du pont au pied du rouf
def section_(z):
    w, r, f = cabW(z), RH(z), chute(z); s = SH(z); k = min(1, r / .3); g = lambda y: s + .03 + (y - .03) * 1
    rb, re = .030 * k, .055 * k; pts = [(w + .085, s + .0285), (w + .06, s + .0325)] + [(w + rb - rb * math.sin(a), s + .033 + rb - rb * math.cos(a)) for a in (math.pi / 2 * i / 4 for i in range(5))]
    hx, hy = w - .07 * f, s + r; a0 = math.radians(9)                            # paroi un peu penchée, puis arrondi du toit
    pts += [(lerp(w, hx, t), lerp(s + .033 + rb, hy - re, t)) for t in (.33, .66)]
    pts += [(hx - re + re * math.cos(a), hy - re + re * math.sin(a) + .012 * f * math.sin(a)) for a in (a0 + (math.pi / 2 - .22 - a0) * i / 6 for i in range(7))]
    xi = pts[-1][0]; yi = pts[-1][1]; C = [(w * .80, s + r + .034 * f), (w * .62, s + r + .055 * f), (w * .45, s + r + .0695 * f), (w * .3, s + r + .08 * f), (w * .15, s + r + .087 * f), (0, s + r + .09 * f)]
    return pts + [(x, max(y, yi)) for x, y in C if x < xi - .02]
Zc = [ZR - (ZR - (-1.72)) * i / 26 for i in range(27)] + [-1.72 - (2.80 - 1.72) * i / 14 for i in range(1, 15)]; n0 = len(section_(0))
R = [[P(max(0, x - .005), y - .006, ZR + .014) for x, y in section_(ZR)]] + [[P(x, y, z) for x, y in section_(z)] for z in Zc];   # le premier rang passe sous l'arrondi de la cloison : pas de fente
assert len({len(r) for r in R}) == 1, {len(r) for r in R}
moule = nappe('moule', R, GEL); tourner(moule, lambda f: f.normal.z); toit = Moule(moule, SKID); pieces = [moule]
# raccord avec la plage avant : marge lisse entre les deux antidérapants
ZF = zs - L * .74
def pont_av(x, z): h = H(z); Q = [(1, 0), (.9, .011), (.8, .018), (.65, .027), (.5, .033), (.35, .037), (.2, .04), (0, .043)]; a = x / h; return next(SH(z) + lerp(q0, q1, (p0 - a) / (p0 - p1)) * b for (p0, q0), (p1, q1) in zip(Q, Q[1:]) if a >= p1 - 1e-9)
def pont_lat(x, z): h, w = H(z), cabW(z); m = (h + w) / 2; return SH(z) + (lerp(0, .015, (h - x) / (h - m)) if x > m else lerp(.015, .03, min(1, (m - x) / (m - w - .03))))
pieces.append(nappe('raccord', [[P(x, max(pont_lat(x, z) if z > ZF else 0, pont_av(x, z) if z < ZF + .03 else 0) + e, z) for x in [lerp(H(z) * .94, .3, i / 9) for i in range(10)]] for z, e in ((ZF + .075, -.001), (ZF + .068, .0022), (ZF + .02, .0022), (ZF, .0022), (ZF - .02, .0022), (ZF - .068, .0022), (ZF - .075, -.001))], GEL)); tourner(pieces[-1], lambda f: f.normal.z)

# ouverture de la descente, sous le capot coulissant : le toit est coupé net, puis ouvert
bm = bmesh.new(); bm.from_mesh(moule.data)
for co, no in ((P(.286, 0, 0), P(1, 0, 0)), (P(0, 0, 1.24), P(0, 0, 1))): bmesh.ops.bisect_plane(bm, geom=[*bm.verts, *bm.edges, *bm.faces], plane_co=co, plane_no=no, dist=1e-5)
bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().x < .286 and -f.calc_center_median().y > 1.24], context='FACES'); bm.to_mesh(moule.data); bm.free()

# ---------- hublots : plexiglas fumé collé dans la paroi, joint noir autour ----------
def paroi(z, v, off=0):
    r = RH(z); s = SH(z); w = cabW(z); k = min(1, r / .3); a, c = Vector((w, s + .033 + .03 * k)), Vector((w - .07 * chute(z), s + r - .055 * k)); p = a.lerp(c, v); n = Vector((c.y - a.y, a.x - c.x)).normalized(); return p + n * off, (c - a).length
def hublot(nom, za, zb, v0, v1, off, mat, rr, bord=None, n=20):
    v, f = [], []; m = 6; zz = [za - rr * t for t in (0, .06, .25, .55, 1)]; zz += [lerp(za - rr, zb + rr, i / n) for i in range(1, n)] + [zb + rr * t for t in (1, .55, .25, .06, 0)]
    for z in zz:
        q = min(za - z, z - zb); e = rr - math.sqrt(max(0, rr * rr - (rr - min(q, rr)) ** 2)); h = paroi(z, 0)[1]
        for j in range(m + 1): t = lerp(v0 + e / h, v1 - e / h, j / m); p, _ = paroi(z, t, off + (bord or 0) * math.sin(math.pi * j / m) * min(1, q / .08)); v.append(P(p.x, p.y, z))
    f = [(i * (m + 1) + j, i * (m + 1) + j + 1, (i + 1) * (m + 1) + j + 1, (i + 1) * (m + 1) + j) for i in range(len(zz) - 1) for j in range(m)]; return tourner(objet(nom, maille(nom, v, f), mat, True), lambda q: q.normal.x)
for i, (za, zb) in enumerate(((1.42, .20), (.08, -1.02), (-1.14, -1.62))): v1 = (.86, .86, .82)[i]; pieces += [hublot('joint', za + .014, zb - .014, .16, v1 + .035, .0022, NOIR, .062), hublot('vitre', za, zb, .195, v1, .0040, PLEXI, .05, .0025)]

# ---------- panneaux de pont : cadre alu, plexiglas, deux poignées, charnières ----------
def carre(w, h, r, y, c, n=5):
    return [(sx * (w - r) + r * math.cos(math.radians(a0 + 90 * i / n)), y, c + sy * (h - r) + r * math.sin(math.radians(a0 + 90 * i / n))) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for i in range(n + 1)]
def panneau(zc, w):
    pente = math.atan2(toit.sol(0, zc + w) - toit.sol(0, zc - w), 2 * w); y0 = toit.sol(0, zc); M = Matrix.Translation(P(0, y0, zc)) @ Matrix.Rotation(-pente, 4, 'X'); A = lambda pts: [M @ P(*p) for p in pts]
    o = [anneaux('socle', [A(carre(w + .035, w + .035, .075, -.05, 0)), A(carre(w + .035, w + .035, .075, .004, 0)), A(carre(w + .028, w + .028, .07, .010, 0)), A(carre(w + .01, w + .01, .06, .011, 0))], GEL, 50, (False, True)),
         anneaux('cadre', [A(carre(w, w, .055, .010, 0)), A(carre(w, w, .055, .024, 0)), A(carre(w - .004, w - .004, .052, .029, 0)), A(carre(w - .030, w - .030, .032, .030, 0)), A(carre(w - .033, w - .033, .030, .027, 0))], ALU, 40, (False, False)),
         anneaux('vitre', [A(carre(w - .0325, w - .0325, .030, .024, 0)), A(carre(w - .034, w - .034, .030, .0285, 0)), A(carre(w - .037, w - .037, .030, .0295, 0))], PLEXI, 40, (False, True))]
    for s in (-1, 1): o += [tournee('poignee', [(.019, .029), (.019, .034), (.016, .037), (0, .038)], NOIR, (0, 0, 0), 'y', 14), boite('charniere', s * .13 - .022, s * .13 + .022, .012, .034, -w - .014, -w + .024, ALU, .004, 1)]; o[-2].data.transform(M @ Matrix.Translation(P(s * w * .55, 0, w - .075))); o[-1].data.transform(M)
    return o
centre = panneau(-.55, .27) + panneau(-1.92, .25)

# ---------- antidérapant du toit ----------
main_ = lambda z: cabW(z) * .80
for x0, x1, a, c in ((lambda z: .455, lambda z: main_(z) - .045, .50, .98), (lambda z: .03, lambda z: main_(z) - .045, -.20, .40), (lambda z: .345, lambda z: main_(z) - .045, -.88, -.26), (lambda z: .16, lambda z: main_(z) - .045, -1.60, -.94)): pieces.append(toit.grille('sk', x0, x1, a, c, .035))
HS = .007                                                                       # épaisseur du socle
# socle moulé sous le winch et les bloqueurs
def socle(x0, x1, z0, z1, h, r):
    c = [(p[0] + (x0 + x1) / 2, p[2]) for p in carre((x1 - x0) / 2, (z1 - z0) / 2, r, 0, (z0 + z1) / 2)]; cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; e = lambda k, d: [P(cx + (x - cx) * k, toit.sol(cx + (x - cx) * k, cz + (z - cz) * k) + d, cz + (z - cz) * k) for x, z in c]; return anneaux('socle', [e(1.0, -.002), e(.985, .3 * h), e(.955, .85 * h), e(.92, h)], GEL, 60, (False, True))
pieces += [toit.grille('sk', lambda z: .775, lambda z: cabW(z) - .15, 1.05, 1.80, .035), socle(.505, .735, 1.135, 1.745, HS, .05)]
# ---------- mains courantes en teck ----------
def main_courante(z0, z1, k):
    n = k * 12; v, f, u = [], [], []; pr = 8; lo = 0; arch = lambda t: .030 * min(1, max(0, abs(math.sin(math.pi * t * k))) / .55) ** .7
    for i in range(n + 1):
        t = i / n; z = lerp(z0, z1, t); x = main_(z); y = toit.sol(x, z) - .002; bo = min(1, min(t, 1 - t) * k * 2.2); ht = .058 * (.35 + .65 * math.sqrt(bo)) if bo < 1 else .058; bas = min(arch(t), ht - .02); lo = (z0 - z) / TV
        for j in range(pr): a = 2 * math.pi * (j + .5) / pr; c, s = math.cos(a), math.sin(a); hx = .0115 * math.copysign(abs(c) ** .6, c); hy = lerp(bas, ht, .5 + .5 * math.copysign(abs(s) ** .6, s)); v.append(P(x + hx, y + hy, z)); u.append(((2.2 + .6 * (j / pr)) / 8, lo))
    f = [(i * pr + j, i * pr + (j + 1) % pr, (i + 1) * pr + (j + 1) % pr, (i + 1) * pr + j) for i in range(n) for j in range(pr)] + [tuple(range(pr))[::-1], tuple(range(n * pr, n * pr + pr))]; me = maille('main', v, f); l = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        for li, vi in zip(p.loop_indices, p.vertices): l.data[li].uv = u[vi]
    C = [sum((Vector(q) for q in v[i * pr:i * pr + pr]), Vector()) / pr for i in range(n + 1)]; return tourner(objet('main', me, TECK, True, 60), lambda q: q.normal.dot(q.calc_center_median() - min(C, key=lambda p: (p - q.calc_center_median()).length)))
pieces.append(main_courante(.92, -1.52, 6))
# ---------- capote repliée : toile, plis, sangles, arceaux ----------
import random; al = random.Random(4); C = []; n = 64
for i in range(n + 1): a = math.pi * i / n / 2 + math.pi / 2; x, z = -math.cos(a) * cabW(.80) * .955, .800 - math.sin(a) * .42; C.append((x, z))
C = [(x, z) for x, z in C if x > -1e-6]; v, f, u = [], [], []; K = 18; n = len(C) - 1
for i, (x, z) in enumerate(C):
    t = i / n; q = C[min(i + 1, n)]; o = C[max(i - 1, 0)]; d = Vector((q[0] - o[0], q[1] - o[1])).normalized(); bout = min(1, (1 - t) / .06); r0 = .060 * math.sqrt(max(.02, 1 - (1 - bout) ** 2)); sg = min(abs(t - c) for c in (.0, .36, .72)); r0 *= 1 - .20 * math.exp(-(sg / .022) ** 2); y = (toit.sol(min(x, cabW(z) - .075), z))
    for k in range(K): a = 2 * math.pi * k / K; r = r0 * (1 + .055 * math.sin(3 * a + 11 * t + 1.3 * math.sin(9 * t)) + .04 * math.sin(7 * a - 23 * t) + .03 * math.sin(41 * t + 2 * a)); c, s = math.cos(a), math.sin(a); v.append(P(x - d.y * r * c * 1.12, y + r0 * .82 + r * s * (.80 if s < 0 else .95), z + d.x * r * c * 1.12)); u.append((t * 1.35 / .032, k / K * .4 / .032))
f = [(i * K + k, i * K + (k + 1) % K, (i + 1) * K + (k + 1) % K, (i + 1) * K + k) for i in range(n) for k in range(K)] + [tuple(range(n * K, n * K + K))]; me = maille('capote', v, f); l = me.uv_layers.new(name='UVMap')
for p in me.polygons:
    for li, vi in zip(p.loop_indices, p.vertices): l.data[li].uv = u[vi]
cc = [sum(v[i * K:i * K + K], Vector()) / K for i in range(n + 1)]; pieces.append(tourner(objet('capote', me, TOILE, True, 70), lambda q: q.normal.dot(q.calc_center_median() - min(cc, key=lambda p: (p - q.calc_center_median()).length))))
for c in (.36, .72):                                                             # sangles
    i = int(c * n); w = [cc[i] + (v[i * K + k] - cc[i]) * 1.045 for k in range(K)]; d = (cc[i + 1] - cc[i - 1]).normalized() * .011; pieces.append(anneaux('sangle', [[p - d for p in w], [p + d for p in w]], NOIR, 60, (False, False)))
xe, ze = C[-1]; pieces += [tige('arceau', [(xe - .015, cc[-1].z + .012, ze + .02), (xe + .012, cc[-1].z + .0, ze + .10), (xe + .018, toit.sol(xe - .02, ze + .20) + .02, ze + .20)], .0105, INOX, 10, .04, 4), tournee('pivot', [(.017, -.02), (.017, .012), (.012, .016), (0, .016)], INOX, (xe + .010, toit.sol(xe - .02, ze + .20) + .02, ze + .20), 'x', 14)]
# ---------- sacs à bouts sur la cloison ----------
def sac(xc, l, y0, y1):
    v, u = [], []; n, m = 14, 9
    for i in range(n + 1):
        for j in range(m + 1): s, t = i / n, j / m; bo = math.sin(math.pi * s) ** .55; g = (.018 + .062 * math.sin(math.pi * min(1, .18 + t * .62)) ** .8) * bo * (1 + .07 * math.sin(9 * s + 5 * t)) if 0 < i < n else 0; v.append(P(xc + (s - .5) * l * (1 - .05 * (1 - t)), lerp(y0, y1, t) + .012 * math.sin(math.pi * s) * (t - .5), Z1 + .003 + (g if j else .1 * g))); u.append((s * l / .032, t * (y1 - y0) / .032))
    f = [(i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1) for i in range(n) for j in range(m)]; me = maille('sac', v, f); q = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        for li, vi in zip(p.loop_indices, p.vertices): q.data[li].uv = u[vi]
    o = tourner(objet('sac', me, TOILE, True, 70), lambda f: -f.normal.y); haut_ = [v[i * (m + 1) + m] for i in range(n + 1)]; g = objet('ourlet', tube('ourlet', haut_, .0065, 7, .032), TOILE); tourner(g, lambda q: q.normal.dot(q.calc_center_median() - min(haut_, key=lambda p: (p - q.calc_center_median()).length)))
    d = maille('fond', [P(xc + sx * l * .47, y, Z1 + .0015) for y in (y0 + .02, y1 + .012) for sx in (-1, 1)], [(0, 1, 3, 2)]); q = d.uv_layers.new(name='UVMap')
    for li, uv in zip(d.polygons[0].loop_indices, ((0, 0), (l, 0), (l, y1 - y0), (0, y1 - y0))): q.data[li].uv = (uv[0] / .032, uv[1] / .032)
    return [o, g, tourner(objet('fond', d, TOILE), lambda f: -f.normal.y)]
pieces += sac(.655, .34, 1.11, 1.36)

# ---------- bloqueurs : quatre côte à côte ; le levier est à part, son axe à l'avant ----------
PAS = .047
def profil_x(nom, pr, x0, x1, mat, r=.003):
    v = [P(x, y, z) for x in (x0, x1) for z, y in pr]; m = len(pr); o = objet(nom, maille(nom, v, [tuple(range(m))[::-1], tuple(range(m, 2 * m))] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)]), mat, True, 40); tourner(o, lambda f: f.normal.dot(f.calc_center_median() - sum(v, Vector()) / len(v)))
    if r: bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r, segments=2, profile=.5, affect='EDGES', clamp_overlap=True); bm.to_mesh(o.data); bm.free(); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.set_sharp_from_angle(angle=math.radians(40))
    return o
corps = [(-.098, 0), (-.098, .018), (-.090, .036), (-.066, .050), (-.030, .052), (.030, .046), (.074, .040), (.094, .026), (.098, .012), (.098, 0)]; bl = []
for i in range(4):
    x = (i - 1.5) * PAS; bl += [profil_x('corps', corps, x - .0205, x + .0205, NOIR), tournee('axe', [(.0075, -.0218), (.0075, .0218)], INOX, (x, .043, -.060), 'x', 10)]
    for z, y in ((-.0975, .022), (.0965, .020)): bl.append(tournee('oeil', [(.0085, -.0035), (.0125, -.002), (.0130, .001), (.0105, .003), (.0075, .001)], INOX, (x, y, z), 'z', 14))
bl += [profil_x('flasque', [(z, y + .0015) for z, y in corps], x - .0014, x + .0014, INOX, 0) for x in ((i - 2) * PAS for i in range(5))]; bl.append(boite('semelle', -2 * PAS - .012, 2 * PAS + .012, -.004, .0045, -.108, .108, NOIR, .003, 1)); bloqueurs = assembler(bl, 'bloqueurs')
lv = [profil_x('levier', [(-.012, -.004), (-.014, .006), (-.004, .0145), (.030, .0165), (.090, .0135), (.128, .0125), (.146, .016), (.149, .0125), (.140, .006), (.120, .0035), (.030, .002), (.006, -.006)], -.0155, .0155, NOIR, .0025), boite('etiquette', -.0105, .0105, .0135, .0158, .036, .092, simple('etiquette', (.8, .8, .8), .5), .001, 1)]; levier = assembler(lv, 'levier')
# ---------- renvoi plat à quatre réas ----------
rv = [profil_x('bas', [(-.030, 0), (-.030, .003), (.030, .003), (.030, 0)], -.088, .088, INOX, .001), profil_x('dessus', [(-.026, .0235), (-.030, .021), (-.026, .0265), (.026, .0265), (.030, .021), (.026, .0235)], -.088, .088, INOX, 0)]
for i in range(4): x = (i - 1.5) * .038; rv += [tournee('rea', [(.0165, .004), (.0165, .0065), (.0125, .010), (.0125, .015), (.0165, .0185), (.0165, .0225)], NOIR, (x, 0, 0), 'y', 16), tournee('tete', [(.0062, .026), (.0062, .029), (.0045, .030), (0, .030)], INOX, (x, 0, 0), 'y', 8)]
renvoi = assembler(rv, 'renvoi')
# ---------- rail d'écoute : profil en I percé, butées, pieds ; et son chariot ----------
LR = .70; pr = [(-.016, 0), (-.016, .004), (-.006, .007), (-.006, .015), (-.0155, .019), (-.0155, .026), (-.013, .028), (.013, .028), (.0155, .026), (.0155, .019), (.006, .015), (.006, .007), (.016, .004), (.016, 0)]; rl = [profil_x('rail', pr, -LR, LR, NOIR, 0)]
for i in range(27): x = (i - 13) * .05; rl.append(tournee('trou', [(.0045, .0282), (0, .0284)], NOIR, (x, 0, 0), 'y', 8))
for s in (-1, 1): rl += [boite('butee', *sorted((s * (LR - .035), s * (LR + .006))), -.002, .040, -.024, .024, NOIR, .005, 2), profil_x('pied', [(-.030, -.135), (-.022, -.02), (-.018, 0), (.018, 0), (.022, -.02), (.030, -.135)], *sorted((s * .607, s * .633)), ALU, .003), boite('cale', *sorted((s * .59, s * .65)), -.139, -.128, -.045, .045, ALU, .003, 1)]
rail = assembler(rl, 'rail')
ch = [boite('corps', -.060, .060, .012, .038, -.034, .034, ALU, .006, 2)] + [tournee('galet', [(.0085, -.012), (.0085, .012)], NOIR, (x, .014, z), 'x', 12) for x in (-.04, 0, .04) for z in (-.026, .026)]
for s in (-1, 1): ch.append(boite('joue', *sorted((s * .017, s * .020)), .036, .098, -.020, .020, INOX, .001, 1))
ch += [tournee('rea', [(.030, -.0145), (.030, -.012), (.023, -.006), (.023, .006), (.030, .012), (.030, .0145)], NOIR, (0, .078, 0), 'x', 24), tournee('axe', [(.007, -.024), (.007, .024)], INOX, (0, .078, 0), 'x', 10)]; chariot = assembler(ch, 'chariot')

# ---------- en place : le matériel d'un bord, le miroir fait l'autre ----------
def poser(o, x, y, z, rz=0, rx=0): o.data.transform(Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(rz, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X')); return o
ZB, ZV, XV = 1.28, -.62, .56; devers = lambda x, z: math.atan2(toit.sol(x - .08, z) - toit.sol(x + .08, z), .16); rb, rv_ = devers(.62, ZB), devers(XV, ZV); YB_ = toit.sol(.62, ZB) + HS + .004
pieces += [poser(bloqueurs, .62, YB_, ZB, rb), poser(renvoi, XV, toit.sol(XV, ZV) + .003, ZV, rv_)]
# pied de mât : une plaque et quatre poulies debout par bord
XM, ZP = .145, ZM + .19; YP = toit.sol(XM, ZP); pm = [boite('plaque', -.075, .075, -.004, .003, -.030, .030, INOX, .002, 1)]
for i in range(4):
    x = (i - 1.5) * .034; pm += [tournee('rea', [(.021, -.0075), (.021, -.006), (.016, -.002), (.016, .002), (.021, .006), (.021, .0075)], NOIR, (x, .030, 0), 'x', 18), tournee('axe', [(.0055, -.0125), (.0055, .0125)], INOX, (x, .030, 0), 'x', 8)]
    pm += [profil_x('joue', [(-.017, 0), (-.020, .030), (-.013, .046), (0, .051), (.013, .046), (.020, .030), (.017, 0)], x + s * .0095 - .0012, x + s * .0095 + .0012, INOX, 0) for s in (-1, 1)]
pieces.append(poser(assembler(pm, 'pied'), XM, YP + .001, ZP, devers(XM, ZP)))
centre.append(tournee('jupe', [(.168, -.035), (.168, .010), (.160, .018), (.140, .024), (.128, .040), (.122, .062), (.118, .066), (.100, .066)], NOIR, (0, toit.sol(0, ZM), ZM), 'y', 36))   # jupe d'étanchéité autour du mât
YR = toit.sol(.62, 1.10) + .138; centre.append(poser(rail, 0, YR, 1.10))
# ---------- instruments : trois écrans sur un arceau, au-dessus de la descente ----------
ZI, XI, INC = 1.80, .43, math.radians(16); YI = toit.sol(0, ZI) + .185; LE, HE, PE = .172, .1376, .203; po = [boite('coque', -.322, .322, -.092, .092, -.040, .004, GEL, .018, 3, 4)]
for i in (-1, 0, 1):
    x = i * PE; cad = lambda w, h, r, z: [P(px + x, pz, z) for px, _, pz in carre(w, h, r, 0, 0)]
    po += [anneaux('boitier', [cad(.0965, .083, .012, .002), cad(.0965, .083, .012, .014), cad(.0935, .080, .010, .018), cad(LE / 2 + .001, HE / 2 + .001, .003, .0185), cad(LE / 2, HE / 2, .003, .0165)], NOIR, 40, (False, False)), anneaux('fond', [cad(LE / 2, HE / 2, .003, .0165), cad(LE / 2 - .002, HE / 2 - .002, .003, .0160)], PLEXI, 40, (False, True))]
I_ = Matrix.Translation(P(0, YI, ZI)) @ Matrix.Rotation(-INC, 4, 'X'); pod = assembler(po, 'pod'); pod.data.transform(I_); centre.append(pod); yh = YI + .055; zh = ZI - .055
centre.append(tige('arceau', [(-XI, toit.sol(XI, ZI) - .002, ZI - .03), (-XI + .012, yh, zh), (XI - .012, yh, zh), (XI, toit.sol(XI, ZI) - .002, ZI - .03)], .0125, INOX, coins=.06, n=8))
for s in (-1, 1): centre += [tournee('pied', [(.030, 0), (.030, .004), (.027, .007), (.017, .009), (.016, .020), (.0125, .022)], INOX, (s * XI, toit.sol(XI, ZI) - .001, ZI - .03), n=20)] + [boite('bride', *sorted((s * .20, s * .235)), yh - .020, yh + .020, zh - .018, zh + .030, NOIR, .005, 2)]
# l'ombre des creux : la coque du rouf ne reçoit que la sienne (ses grandes faces étaleraient celle des petites pièces)
def miroir(o): m = o.modifiers.new('m', 'MIRROR'); m.use_axis = (True, False, False); m.use_bisect_axis = (True, False, False); m.use_clip = True; m.merge_threshold = 2e-4; choisir([o]); bpy.ops.object.modifier_apply(modifier='m'); return o
tri = [[], [], []]
for o in pieces: tri[{'moule': 0, 'raccord': 0, 'sk': 1, 'socle': 1}.get(o.name.split('.')[0], 2)].append(o)
fond, plaques = [miroir(assembler(q, n, 0)) for q, n in zip(tri, ('coque', 'plaques'))]; reste = assembler([miroir(assembler(tri[2], 'reste')), *centre], 'reste')
ombrer(fond, .5, mini=.35); ombrer(plaques, .5, mini=.35, autres=[fond]); ombrer(reste, .4, autres=[fond]); rouf = assembler([fond, plaques, reste], 'rouf', 0)
rouf['piano'] = [.62, YB_, ZB, rb, PAS, XV, ZV, .038, XM, ZP, .034, .030]           # le jeu y pose leviers et bouts
rouf['ecrans'] = [YI, ZI, INC, .0172, PE, LE, HE]; rouf['rail'] = [YR, 1.10, .078]; rouf['sac'] = [.655, 1.36, Z1 + .028]
ombrer(levier, .05, mini=.45); ombrer(chariot, .06, mini=.35); exporter([rouf, levier, chariot], os.path.join(SORTIES, 'rouf.glb'))
for o in (rouf, levier, chariot): print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), 'triangles')
if len(sys.argv) > 1:
    copie = lambda o, x, y, z, rx=0, rz=0: (lambda q: (bpy.context.scene.collection.objects.link(q), setattr(q, 'matrix_world', Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(rz, 4, 'Y') @ Matrix.Rotation(rx, 4, 'X'))))(o.copy())
    for s in (-1, 1):
        for i in range(4): d = (i - 1.5) * PAS; copie(levier, s * .62 + d, YB_ + .043 - d * s * math.tan(rb), ZB - .060, 0, s * rb)
    copie(chariot, .1, YR, 1.10)
    for o in (levier, chariot): o.hide_render = True
    V = [((-.2, 2.9, 2.9), (.1, 1.4, -.2)), ((-2.6, 2.1, .9), (-.5, 1.3, -.2)), ((-.25, 2.15, 1.95), (-.62, 1.62, 1.0)), ((-.25, 1.95, 2.9), (-.4, 1.55, 1.5)), ((.05, 2.15, -.35), (-.35, 1.6, -1.0)), ((.1, 1.9, 2.75), (.0, 1.75, 1.8))]; rendre(sys.argv[1], V[int(sys.argv[2]):int(sys.argv[3])] if len(sys.argv) > 3 else V)
