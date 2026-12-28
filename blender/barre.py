"""Poste de barre : console, arceau, boîtier du traceur, table repliée, roue, manette. python3 blender/barre.py [rendu.jpg] -> blender/sorties/barre.glb
Origine : plancher du cockpit, au droit de l'axe de barre (b.wz). La roue et la manette ont leur origine sur leur axe."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils import *
vide(); GEL, NOIR, TECK = simple('gelcoat', (.76, .745, .70), .24, .3), simple('noir', (.014, .014, .015), .5), texture('teck', 'teck_couleur.png', 'teck_relief.png', .72)
CUIR, CORDE = texture('cuir', 'cuir_couleur.png', 'cuir_relief.png', .5), simple('corde', (.62, .58, .48), .85); i_ = Matiere('inox', (.76, .765, .77), .16, 1.); INOX = i_.m; ROUGE = simple('rouge', (.45, .025, .015), .35, .4)
def anneaux(nom, R, mat, angle=40, fermer=(True, True)):
    n = len(R[0]); v = [p for r in R for p in r]; f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(R) - 1) for k in range(n)]
    if fermer[0]: f.append(tuple(range(n))[::-1])
    if fermer[1]: f.append(tuple((len(R) - 1) * n + k for k in range(n)))
    o = objet(nom, maille(nom, v, f), mat, True, angle); c = sum(v, Vector()) / len(v); return tourner(o, lambda q: q.normal.dot(q.calc_center_median() - c))
def tournee(nom, prof, mat, o, axe='y', n=24, angle=35):
    """Pièce tournée autour de l'axe y (vertical) ou z (longitudinal) ou x du jeu, centrée en o. prof : (rayon, position sur l'axe)."""
    def pt(r, h, a): c, s = r * math.cos(a), r * math.sin(a); return P(*(Vector(o) + Vector({'y': (c, h, s), 'z': (c, s, h), 'x': (h, c, s)}[axe])))
    return anneaux(nom, [[pt(max(r, 1e-4), h, 2 * math.pi * k / n) for k in range(n)] for r, h in prof], mat, angle)
def coude(pts, r, n=6):
    pts = [Vector(p) for p in pts]; out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        u, w = (a - b).normalized(), (c - b).normalized(); t = math.tan((math.pi - u.angle(w)) / 2) * r; p, q = b + u * t, b + w * t; m = b + (u + w).normalized() * (r / math.sin(u.angle(w) / 2)); e0, e1 = p - m, q - m; an = e0.angle(e1)
        out += [m + (e0 * math.sin((1 - i / n) * an) + e1 * math.sin(i / n * an)) / math.sin(an) for i in range(n + 1)]
    return out + [pts[-1]]
def tige(nom, pts, r, mat=INOX, K=12, coins=.06, n=6): C = [P(*p) for p in (coude(pts, coins, n) if len(pts) > 2 else pts)]; o = objet(nom, tube(nom, C, r, K, .1), mat, True, 50); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); b.to_mesh(o.data); b.free(); return tourner(o, lambda q: q.normal.dot(q.calc_center_median() - min(C, key=lambda p: (p - q.calc_center_median()).length)))

# ---------- console moulée ----------
def sec(y, a, b, zc, e=.62, K=40): return [P(math.copysign(abs(math.cos(t)) ** e, math.cos(t)) * a, y, zc + math.copysign(abs(math.sin(t)) ** e, math.sin(t)) * b) for t in (2 * math.pi * k / K for k in range(K))]
Z = -.10; S = [(0, .178, .198), (.010, .178, .198), (.016, .172, .192), (.018, .150, .168), (.026, .141, .159), (.05, .134, .150), (.20, .118, .130), (.45, .104, .114), (.66, .100, .108), (.76, .106, .112), (.84, .128, .122), (.90, .150, .131), (.955, .158, .135), (.985, .154, .131), (.998, .143, .120), (1.003, .126, .103)]
poste = [anneaux('console', [sec(y, a, b, Z) for y, a, b in S], GEL, 60)]
for sx in (-1, 1):
    for sz in (-1, 1): poste.append(tournee('vis', [(0, .0135), (.0075, .0135), (.010, .010)], INOX, (sx * .135, 0, Z + sz * .165), n=10))
poste += [tournee('palier', [(.049, .005), (.049, .040), (.045, .047), (.034, .050), (.031, .056), (.031, .085), (0, .085)], GEL, (0, .945, 0), 'z', 28), tournee('frein', [(.013, 0), (.013, .022), (.024, .024), (.026, .030), (.026, .044), (.022, .050), (0, .050)], NOIR, (-.146, .88, Z), 'x', 14)]
poste[-1].data.transform(Matrix.Translation(P(-.10, .88, Z)) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation(-P(-.10, .88, Z))); tourner(poste[-1], lambda f: f.normal.dot(f.calc_center_median() - P(-.08, .88, Z)))
# habitacle du compas : cuvette et lunette ; la rose et la verrine sont dans le jeu
poste.append(tournee('habitacle', [(.090, .996), (.104, 1.000), (.113, 1.012), (.117, 1.035), (.117, 1.078), (.113, 1.094), (.106, 1.101), (.098, 1.102), (.0945, 1.098), (.093, 1.085), (0, 1.080)], NOIR, (0, 0, -.06), 'y', 36))
poste.append(tournee('jonc', [(.1172, 1.070), (.1192, 1.073), (.1192, 1.079), (.1172, 1.082)], INOX, (0, 0, -.06), 'y', 36))
# arceau en inox, pieds et brides
A = -.315; poste.append(tige('arceau', [(-.185, .004, A), (-.185, 1.185, A + .03), (.185, 1.185, A + .03), (.185, .004, A)], .0145, coins=.085, n=8))
for s in (-1, 1): poste += [tournee('pied', [(.034, 0), (.034, .005), (.031, .008), (.019, .010), (.018, .024), (.0145, .026)], INOX, (s * .185, 0, A), n=20), tige('bride', [(s * .10, .80, Z - .06), (s * .185, .80, A + .02)], .008, K=8)]
# boîtier du traceur, incliné comme l'écran du jeu
inc = Matrix.Translation(P(0, 1.30, -.16)) @ Matrix.Rotation(-.42, 4, 'X')
def cadre_(w, h, r, z, n=5): return [inc @ P(sx * (w - r) + r * math.cos(math.radians(a0 + 90 * i / n)), sy * (h - r) + r * math.sin(math.radians(a0 + 90 * i / n)), z) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for i in range(n + 1)]
poste.append(anneaux('boitier', [cadre_(.1695, .127, .003, -.004), cadre_(.172, .1295, .004, .0065), cadre_(.176, .1335, .007, .010), cadre_(.194, .152, .020, .010), cadre_(.199, .157, .024, .006), cadre_(.201, .159, .026, -.004), cadre_(.199, .157, .026, -.022), cadre_(.180, .138, .030, -.046), cadre_(.120, .09, .03, -.066)], NOIR, 35, (False, True)))
b_ = inc @ P(0, 0, -.06); poste.append(tige('rotule', [(0, b_.z - .03, -b_.y), (0, 1.185, A + .03)], .013, NOIR, 10))
poste.append(tournee('collier', [(.0148, -.035), (.021, -.033), (.021, .033), (.0148, .035)], NOIR, (0, 1.185, A + .03), 'x', 16))

# ---------- table repliée ----------
T0, T1 = -.345, -1.02; table = []
for s in (-1, 1): table.append(boite('volet', *sorted((s * .066, s * .088)), .315, .700, T1, T0, TECK, .005, 2, 0))
for o in table:                                                                 # lattes en long sur chaque volet
    l = o.data.uv_layers['UVMap']
    for p in o.data.polygons:
        for li, vi in zip(p.loop_indices, p.vertices): q = o.data.vertices[vi].co; l.data[li].uv = ((q.z - .315 + (0 if abs(p.normal.x) > .5 else .02)) / (8 * LAT) + (.0 if q.x > 0 else .375), q.y / TV)
ame = boite('ame', -.063, .063, .700, .722, T1, T0, TECK, .006, 2, 3)
for p in ame.data.polygons:
    for li, vi in zip(p.loop_indices, p.vertices): q = ame.data.vertices[vi].co; ame.data.uv_layers['UVMap'].data[li].uv = ((q.x + .072) / (8 * LAT) + .25, q.y / TV)
table += [ame, tige('jambe', [(0, .004, T1 + .09), (.0015, .70, T1 + .09)], .019, K=14), tournee('semelle', [(.048, 0), (.048, .005), (.044, .009), (.024, .011), (.022, .022), (.019, .024)], INOX, (0, 0, T1 + .09), n=20)]
for z in (T1 + .12, T0 - .10): table += [tige('charniere', [(-.0945, .7015, z - .03), (-.0945 + .189, .7015, z - .03)], .004, K=6)]

# ---------- roue : jante gainée de cuir, six rayons, moyeu ----------
RR, r0, N, K = .5, .0165, 76, 10; v, u, f = [], [], []
for i in range(N + 1):
    a = 2 * math.pi * i / N
    for k in range(K + 1): t = 2 * math.pi * k / K; q = RR - r0 * math.cos(t); v.append(P(q * math.sin(a), q * math.cos(a), r0 * math.sin(t))); u.append((RR * a / .0982, k / K + .5))
f = [(i * (K + 1) + k, i * (K + 1) + k + 1, (i + 1) * (K + 1) + k + 1, (i + 1) * (K + 1) + k) for i in range(N) for k in range(K)]; me = maille('jante', v, f); l = me.uv_layers.new(name='UVMap')
for p in me.polygons:
    for li, vi in zip(p.loop_indices, p.vertices): l.data[li].uv = u[vi]
jante = objet('jante', me, CUIR); roue = [tourner(jante, lambda q: q.normal.dot(q.calc_center_median() - q.calc_center_median().normalized() * RR))]; b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6); b.to_mesh(me); b.free()
for i in range(6):
    a = 2 * math.pi * (i + .5) / 6; d = lambda r, z: (r * math.sin(a), r * math.cos(a), z); C = lissage([P(*d(r, z)) for r, z in ((.040, -.030), (.10, -.036), (.22, -.034), (.36, -.018), (.486, 0))], 9); roue.append(tourner(objet('rayon', tube('rayon', C, .0062, 8, .1), INOX), lambda q, C=C: q.normal.dot(q.calc_center_median() - min(C, key=lambda p: (p - q.calc_center_median()).length)))); roue.append(tourner(objet('embout', tube('embout', C[-2:], .0092, 10, .1), INOX), lambda q, C=C: q.normal.dot(q.calc_center_median() - min(C[-2:], key=lambda p: (p - q.calc_center_median()).length))))
roue.append(tournee('moyeu', [(0, .022), (.012, .022), (.015, .019), (.016, .006), (.021, .004), (.030, .001), (.046, -.012), (.054, -.022), (.055, -.040), (.050, -.047), (.024, -.050), (.021, -.055), (.021, -.080)], INOX, (0, 0, 0), 'z', 28))
for j in range(5):                                                              # repère de barre à zéro : une surliure en haut de la jante
    a = (j - 2) * .0074 / RR; c = Vector((RR * math.sin(a), RR * math.cos(a), 0)); e = Vector((c.x, c.y, 0)).normalized(); C = [P(*(c + e * (.0182 * math.cos(t)) + Vector((0, 0, .0182 * math.sin(t))))) for t in (2 * math.pi * k / 11 for k in range(12))]; roue.append(tourner(objet('surliure', tube('surliure', C, .0037, 5, .0232), CORDE), lambda q, C=C: q.normal.dot(q.calc_center_median() - min(C, key=lambda p: (p - q.calc_center_median()).length))))
# ---------- manette des gaz : axe en x ----------
manette = [tournee('embase', [(.046, -.012), (.046, .006), (.042, .012), (.026, .015), (.024, .030), (.020, .034), (0, .034)], INOX, (0, 0, 0), 'x', 24), tige('levier', [(.024, 0, 0), (.030, .06, 0), (.046, .185, 0)], .0068, K=10, coins=.05), tournee('pommeau', [(.010, -.024), (.015, -.021), (.0215, -.008), (.0235, .004), (.0215, .016), (.014, .0245), (0, .027)], ROUGE, (.0475, .20, 0), 'y', 18)]

poste, table, roue, manette = (assembler(p, n) for p, n in ((poste, 'poste'), (table, 'table'), (roue, 'roue'), (manette, 'manette')))
bas = objet('sol', maille('sol', [P(-.47, 0, -1.6), P(.47, 0, -1.6), P(.47, 0, .7), P(-.47, 0, .7)], [(0, 1, 2, 3)]), GEL, False)
ombrer(poste, .5, autres=[bas, table]); ombrer(table, .5, autres=[bas, poste]); ombrer(roue, .12, mini=.3); ombrer(manette, .12, mini=.3)
exporter([poste, table, roue, manette], os.path.join(SORTIES, 'barre.glb'))
for o in (poste, table, roue, manette): print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), 'triangles')
if len(sys.argv) > 1:
    roue.location = P(0, .945, .16); manette.location = P(.158, .86, Z); rendre(sys.argv[1], [((.35, 1.62, 1.0), (0, .95, -.1)), ((.95, 1.25, .75), (0, .75, -.25)), ((-.9, 1.3, -1.2), (0, .7, -.3)), ((.22, 1.58, .42), (.05, 1.02, -.1))], focale=26)
