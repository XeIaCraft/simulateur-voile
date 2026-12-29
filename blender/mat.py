"""Mâts, bômes et barres de flèche, avec leurs ferrures. python3 blender/mat.py bateau [rendu.jpg [premier dernier]] -> blender/sorties/mat_<bateau>.glb
espar : ce qui se voit de partout. ferrures : ce qui ne se voit que de près. bome_<voile> : origine au vit-de-mulet, vers l'arrière.
Les cotes viennent de src/phys.js (scratch : z, h, y du mât, haubans) ; v, du centre du mât à l'axe du vit-de-mulet, y est recopié."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from accastillage import *; from mathutils.bvhtree import BVHTree
CUIR = simple('cuir', (.07, .035, .018), .75); VERNIS = simple('vernis', (.55, .25, .09), .2, .5); CARBONE = simple('carbone', (.012, .013, .015), .3, .3); CORDE = simple('corde', (.62, .58, .46), .85)
# mats : z, h, y du pied, A et B (demi-longueur et demi-largeur du profil), v, barres de flèche [y, demi-portée, corde]. bomes : voile, mât, bordure, hauteur, place de l'écoute.
CFG = {
    'deriveur': dict(L=4.2, m=ALU, mats=[(-.62, 6.35, .5, .034, .026, .062, [(2.71, .33, .040)])], bomes=[('gv', 0, 2.3, 1.12, 1.32)], drisses=.36),
    'quillard': dict(L=6.2, m=ALU, mats=[(-.72, 8.75, .75, .055, .038, .090, [(4.26, .475, .062)])], bomes=[('gv', 0, 2.75, 1.6, 2.62)], drisses=.42),
    'croiseur': dict(L=10.4, m=ALU, pont='rouf', mats=[(-1.25, 16.3, 1.75, .095, .0575, .145, [(7.33, .914, .124), (11.515, .737, .108)])], bomes=[('gv', 0, 4.1, 3.15, 2.35)], piano=0, tangon=1),
    'ketch': dict(L=14.2, m=ALU, mats=[(-2.35, 18.6, 2.3, .112, .070, .167, [(8.58, 1.072, .142), (13.29, .865, .124)]), (4.3, 12.7, 1.7, .078, .050, .125, [(5.744, 1.10, .110), (8.778, .887, .096)])], bomes=[('gv', 0, 4.8, 3.8, 2.95), ('art', 1, 2.95, 3.75, 2.3)], piano=0),
    'goelette': dict(L=18.4, m=VERNIS, bois=1, mats=[(-3.9, 17.2, 2.2, .1126, .1126, .175, [(7.718, 1.146, .10), (11.857, .924, .09)]), (1.35, 20.4, 2.0, .1325, .1325, .195, [(8.789, 1.394, .11), (13.88, 1.125, .10)])], bomes=[('gv', 1, 6.9, 3.9, 6.25), ('mis', 0, 4.55, 3.9, 4.05)], piano=1),
    'catamaran': dict(L=14., m=ALU, mats=[(-1.15, 23.4, 3.3, .145, .090, .205, [])], bomes=[('gv', 0, 6.3, 5.3, 5.87)], piano=0),
    'imoca': dict(L=18.28, m=CARBONE, aile=(.15, -.26, .26), mats=[(-.8, 28.2, 1.6, .26, .05, .325, [])], bomes=[('gv', 0, 7.6, 3.05, 7.54)], piano=0),
    'trimaran': dict(L=21.2, m=CARBONE, aile=(.135, -.4455, .2145), tourne=1, mats=[(-1., 29.4, 1.9, .2145, .05, .275, [])], bomes=[('gv', 0, 9.5, 3.45, 9.35)], piano=0),
}
ID = sys.argv[1]; C_ = CFG[ID]; MC = C_['m']; bois, aile = C_.get('bois'), C_.get('aile'); espar, fer = [], []; SORT, HALE, AILES, TAQ, bomes = [], [], [], [], []

def puis(v, e): return math.copysign(abs(v) ** e, v)
def profil(a, b, n=36, e=.86, bas=False):
    """Section fermée (travers, long) d'un espar : ovale plein, gorge de ralingue à l'arrière. Du bord de la gorge à l'autre."""
    g, l, c, p = .0048, .0035, .0105, .021; t0 = math.asin((g / b) ** (1 / e)); L = [(b * puis(math.sin(t), e), a * puis(math.cos(t), e)) for t in [t0 + (2 * math.pi - 2 * t0) * i / n for i in range(n + 1)]]
    return L + [(-g, a - l), (-c, a - l - .003), (-c, a - p), (c, a - p), (c, a - l - .003), (g, a - l)]
def rond_(r, n=28): return [(r * math.sin(2 * math.pi * i / n), r * math.cos(2 * math.pi * i / n)) for i in range(n)]
def uvbois(o, c, ax):
    """Fil du bois en long, sans jamais tomber sur un joint de latte."""
    me = o.data; lu = me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name='UVMap')
    for p_ in me.polygons:
        for li, vi in zip(p_.loop_indices, p_.vertices): q = me.vertices[vi].co; g = Vector((q.x, q.z, -q.y)); d = (g.x - c[0], g[2 if ax == 1 else 1] - c[1]); a = abs(math.atan2(d[0], d[1])) / math.pi; lu.data[li].uv = ((3 + .16 + .68 * a) / 8, g[ax] / TV)
    return o
def larg(m, z):
    """Demi-largeur du mât à z de son axe."""
    A, B = m[3], m[4]
    if aile: u = min(1, max(0, (z - aile[1]) / (aile[2] - aile[1]))); return aile[0] * 1.45 * (math.sqrt(u) - .55 * u - .45 * u * u)
    if bois: return math.sqrt(max(0, A * A - z * z))
    return B * max(0, 1 - (abs(z) / A) ** (2 / .86)) ** .43
def rivets(L, n, r=.0032):
    for p in L: fer.append(poser(tournee('rivet', [(r, 0), (r * .9, r * .35), (r * .5, r * .6), (0, r * .65)], ALU, (0, 0, 0), 'y', 6), p, n))
def plaque(contour, ep, mat_, vers_, x0=0):
    """Tôle découpée, au contour (z, y), épaisse de ep selon x, du côté vers_."""
    return anneaux('tole', [[P(vers_ * (x0 + e), y, z) for z, y in c] for e, c in ((0, contour), (ep * .7, contour), (ep, [(lerp(sum(q[0] for q in contour) / len(contour), z, .985), lerp(sum(q[1] for q in contour) / len(contour), y, .985)) for z, y in contour]))], mat_, 40)
def gelule(z, y, l, h, n=6): r = l / 2; return [(z + r * math.cos(t), y + (h / 2 - r) * (1 if math.sin(t) >= 0 else -1) + r * math.sin(t)) for t in [2 * math.pi * (i + .5) / (4 * n) for i in range(4 * n)]]

bpy.ops.import_scene.gltf(filepath=os.path.join(SORTIES, C_.get('pont', ID) + '.glb')); imp = list(bpy.context.selected_objects); arbres = []
for o in imp:
    if o.type == 'MESH' and (not C_.get('pont') or o.name.startswith(C_['pont'])): M = o.matrix_world; arbres.append(BVHTree.FromPolygons([M @ v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons]))
for o in imp: bpy.data.objects.remove(o, do_unlink=True)
bpy.context.view_layer.update()
def sol_(x, z, y): h = [a.ray_cast(P(x, y, z), Vector((0, 0, -1)))[0] for a in arbres]; h = [q.z for q in h if q]; return max(h) if h else None

for im, m in enumerate(C_['mats']):
    ZM, HM, Y0, A, B, VM, BF = m; k = (A / .095) ** .7 if not aile else 1.25; za = ZM + A; flanc = lambda z: larg(m, z); bo_ = [b for b in C_['bomes'] if b[1] == im]; YB = bo_[0][3]
    hs = sol_(B + .02, ZM, YB - .3); hs = Y0 if hs is None else hs; print('mât', im, 'pied à', round(hs, 3))
    if not aile:
        yb = [q[0] for q in BF]; ys = sorted({round(y, 3) for y in [*pas(hs - .05, YB + 2.1, .15), *pas(YB + 2.1, HM + .1, 1.5), *[y + d for y in yb for d in (-.13, 0, .13)]]}); pf = rond_(A) if bois else profil(A, B)
        co = lambda y: 1 if not bois else 1 - .22 * max(0, (y - HM * .55) / (HM * .45)) ** 1.5; o = anneaux('mat', [[P(x * co(y), y, ZM + z * co(y)) for x, z in pf] for y in ys], MC, 32); espar.append(uvbois(o, (0, ZM), 1) if bois else o)
    # ---------- sorties de drisse : fente cerclée d'inox, réa au fond ; le bout en sort vers le bas ----------
    if C_.get('piano') == im:
        for s in (-1, 1):
            for i in range(4):
                if s < 0 and i in (1, 2): SORT.append([-.030 * k + .040 * k * (i - 1.5), YB - .098 * k, ZM + VM + .050 * k]); continue      # les bosses de ris sortent de la bôme
                j = i if s > 0 or ID != 'croiseur' else 3 - i; z = (-.045, -.016, .013, .042)[j] * min(1.4, A / .095) - (.05 if aile else 0); y = YB + (.36, .02, .54, .19)[i] - (.0 if not aile else .25)
                if C_.get('tourne'): SORT.append([s * .02, hs + .70 + .12 * i, ZM + .02 * (i - 1.5)]); continue
                x = flanc(z); n = Vector((s, 0, 0)); n = Vector((s * x, 0, z)).normalized() if bois else n; L = []
                L += [plaque(gelule(0, 0, .025, .165), .0030, INOX, 1, -.0012), plaque(gelule(0, .004, .0135, .108), .0008, NOIR, 1, .0019), tournee('rea', [(.017, -.0052), (.017, -.004), (.0135, 0), (.017, .004), (.017, .0052)], NOIR, (-.004, .030, 0), 'z', 12)]
                for e in (-.074, .074): L.append(poser(tournee('rivet', [(.0036, 0), (.0032, .0013), (.0018, .0022), (0, .0024)], ALU, (0, 0, 0), 'y', 6), (.0018, e, 0), (1, 0, 0)))
                o = assembler(L, 'sortie', 0); a = math.atan2(-n.z, n.x); o.data.transform(Matrix.Translation(P(s * x, y, ZM + z)) @ Matrix.Rotation(a, 4, 'Z')); fer.append(o); SORT.append([s * x + n.x * .0080, y + .012, ZM + z + n.z * .008])
    if C_.get('drisses'):                                                          # petits bateaux : la drisse descend le long du mât jusqu'à son taquet, le reste est lové dessus
        for s, mt in ((-1, BOSSE), (1, ROUGE)):
            x, yt, ye = s * flanc(0), hs + C_['drisses'], YB - .16; 
            fer += [boite('sortie', *sorted((x - s * .004, x + s * .0022)), ye - .038, ye + .038, ZM - .009, ZM + .009, INOX, .001, 1), boite('fente', *sorted((x, x + s * .0028)), ye - .024, ye + .026, ZM - .0045, ZM + .0045, NOIR, .001, 1)]
            fer.append(anneaux('taquet', [[P(x + s * (.019 + q * .9 * math.cos(2 * math.pi * i / 8) + .008 * (h / .045) ** 2), yt + h, ZM + q * math.sin(2 * math.pi * i / 8)) for i in range(8)] for q, h in ((.0026, -.045), (.0052, -.032), (.0072, -.011), (.0072, .011), (.0052, .032), (.0026, .045))], NOIR, 60)); fer.append(boite('pied', *sorted((x - s * .003, x + s * .018)), yt - .014, yt + .014, ZM - .006, ZM + .006, NOIR, .002, 1))
            c = .0036; fer.append(tige('drisse', [(x + s * .004, ye - .012, ZM), (x + s * .011, ye - .05, ZM), (x + s * .012, yt + .05, ZM + .004), (x + s * .022, yt + .018, ZM + .009), (x + s * .024, yt - .022, ZM - .009), (x + s * .024, yt - .030, ZM + .009), (x + s * .024, yt + .024, ZM - .009), (x + s * .024, yt + .028, ZM + .008), (x + s * .024, yt - .02, ZM - .008)], c, mt, 7, .008, 3))
            for q in range(5): d = (q - 2) * .006; h = .20 + .018 * ((q * 7) % 5); fer.append(tige('glene', [(x + s * (.018 + .002 * q), yt + .012, ZM + d), (x + s * (.034 + .002 * q), yt - .03, ZM - .030 + d), (x + s * (.026 + .002 * q), yt - h * .7, ZM - .046 + d), (x + s * (.018 + .002 * q), yt - h, ZM + d * 2), (x + s * (.026 + .002 * q), yt - h * .7, ZM + .046 + d), (x + s * (.034 + .002 * q), yt - .03, ZM + .030 + d), (x + s * (.018 + .002 * q), yt + .012, ZM + d)], c, mt, 6, .03, 4))
    # ---------- vit-de-mulet : ferrure rivetée, deux oreilles, axe et anneau brisé ----------
    if aile: fer.append(anneaux('selle', [[P(sx * w, y, z) for sx, z in ((-1, za - .10), (1, za - .10), (1, za + .002), (-1, za + .002))] for w, y in ((.030, YB - .20), (.040, YB - .16), (.040, YB + .16), (.030, YB + .20))], MC, 30))
    if bois: fer += [tournee('frette', [(A * .99, y - .022), (A + .006, y - .020), (A + .006, y + .020), (A * .99, y + .022)], INOX, (0, y0, ZM), 'y', 28) for y0 in (YB + .11, YB - .11) for y in (0,)]
    fer += [boite('ferrure', -.036 * k, .036 * k, YB - .125 * k, YB + .125 * k, za - .012, za + .0045, INOX, .003, 1)] + [boite('oreille', -.021 * k, .021 * k, YB + s * .046 * k - .004, YB + s * .046 * k + .004, za, ZM + VM + .019 * k, INOX, .0035, 2) for s in (-1, 1)]
    fer += [tournee('axe', [(0, -.070 * k), (.0060 * k, -.069 * k), (.0060 * k, .055 * k), (.0115 * k, .056 * k), (.0115 * k, .061 * k), (0, .063 * k)], INOX, (0, YB, ZM + VM), 'y', 12), tournee('anneau', [(.009, -.0010), (.0105, 0), (.009, .0010), (.0078, 0), (.009, -.0010)], INOX, (0, YB - .063 * k, ZM + VM + .008), 'x', 10)]; rivets([(sx * .028 * k, YB + sy * k, za + .0045) for sx in (-1, 1) for sy in (-.108, -.075, .075, .108)], (0, 0, 1), .0042 * k)
    # ---------- ancrage du hale-bas, au pied ----------
    YV = Y0 + .16 if ID == 'croiseur' else hs + (.17 if not aile else .24) * k; zv = za if not aile else ZM + A * .82; fer += [boite('ferrure', -.030 * k, .030 * k, YV - .070 * k, YV + .070 * k, zv - .012, zv + .0045, INOX, .003, 1), boite('oreille', -.004, .004, YV - .022 * k, YV + .022 * k, zv, zv + .046 * k, INOX, .003, 2)]; rivets([(sx * .021 * k, YV + sy * k, zv + .0045) for sx in (-1, 1) for sy in (-.056, .056)], (0, 0, 1), .0042 * k); poulie((0, YV, zv + .056 * k), .030 * k, 'x', 1.1 * k, NOIR, fer.append); HALE.append([0, YV, zv + .056 * k])
    # ---------- rail de tangon, son chariot et son anneau ----------
    zf = ZM - A
    if C_.get('tangon'):
        fer += [boite('rail', -.016, .016, 2.55, 5.05, zf - .0135, zf - .0105, ALU, .001, 1), boite('ame', -.007, .007, 2.55, 5.05, zf - .012, zf + .006, ALU, .001, 1)] + [boite('butee', -.019, .019, y - .014, y + .014, zf - .021, zf - .002, NOIR, .004, 1) for y in (2.55, 5.05)]; rivets([(0, y, zf - .0135) for y in pas(2.65, 4.95, .19)], (0, 0, -1), .0034)
        YT = 3.72; fer += [boite('chariot', -.027, .027, YT - .060, YT + .060, zf - .030, zf - .005, ALU, .005, 2), tournee('bouton', [(.0085, 0), (.0085, .016), (.0065, .019), (0, .0195)], NOIR, (0, YT + .040, zf - .049), 'z', 12), tige('anneau', [(0, YT - .030, zf - .026), (0, YT - .036, zf - .058), (0, YT + .012, zf - .072), (0, YT + .018, zf - .026)], .0052, INOX, 8, .016, 4)]
    # ---------- taquets de drisses de pavillon ----------
    if BF and im == 0 and C_['L'] > 8:
        yt = YB - .53; x0, z = flanc(.03), ZM + .03; TAQ = [round(x0 + .02, 4), yt, z]
        for s in (-1, 1):
            fer.append(anneaux('taquet', [[P(s * (x0 + .021 + r * .9 * math.cos(2 * math.pi * i / 8) + .010 * (h / .056) ** 2), yt + h, z + r * math.sin(2 * math.pi * i / 8)) for i in range(8)] for r, h in ((.0030, -.056), (.0062, -.040), (.0085, -.014), (.0085, .014), (.0062, .040), (.0030, .056))], NOIR, 60))
            fer.append(boite('pied', *sorted((s * (x0 - .003), s * (x0 + .020))), yt - .017, yt + .017, z - .0075, z + .0075, NOIR, .003, 1))
    # ---------- pied : jupe du rond du pont au profil du mât, serrée par un collier ; semelle sur les petits, rotule sous un mât-aile ----------
    if aile:
        ct = lambda e, n=40: [(math.copysign(larg(m, z), q) + math.copysign(e, q), ZM + z + (e if abs(math.cos(t_)) > .999 else 0) * -math.cos(t_)) for t_ in [2 * math.pi * (i + .5) / n for i in range(n)] for z, q in [(lerp(aile[1], aile[2], (1 - math.cos(t_)) / 2), math.sin(t_))]]
        fer.append(anneaux('embase', [[P(x, y, z) for x, z in ct(e)] for y, e in ((Y0 - .06, .002), (Y0 - .058, .006), (Y0 + .05, .006), (Y0 + .054, .001))], INOX if ID == 'imoca' else MC, 40)); fer.append(tournee('rotule', [(.150, hs - .01), (.150, hs + .010), (.135, hs + .016), (.070, hs + .022), (.055, lerp(hs, Y0 - .06, .5)), (.070, Y0 - .062), (0, Y0 - .060)], INOX, (0, 0, ZM), 'y', 28))
    elif C_.get('drisses'): fer += [boite('semelle', -A * 1.25, A * 1.25, hs - .004, hs + .006, ZM - A * 1.5, ZM + A * 1.6, INOX, .002, 1), anneaux('sabot', [[P(x * e, y, ZM + z * e) for x, z in rond_(1) for x, z in [(math.copysign(abs(x) ** .86, x) * B, math.copysign(abs(z) ** .86, z) * A)]] for y, e in ((hs + .004, 1.12), (hs + .030, 1.10), (hs + .034, 1.02))], NOIR, 40)]; rivets([(sx * A * .95, hs + .006, ZM + sz * A * 1.3) for sx in (-1, 1) for sz in (-1, 1)], (0, 1, 0), .004)
    else:
        R0, kj, ex = A + .017, A / .095, 1 if bois else .86; tor = lambda k, e=0: [(lerp(R0 * math.cos(t_), (B + e) * puis(math.cos(t_), ex), k), lerp(R0 * math.sin(t_), (A + e) * puis(math.sin(t_), ex), k)) for t_ in [2 * math.pi * i / 40 for i in range(40)]]
        fer.append(anneaux('jupe', [[P(x, hs + y * kj, ZM + z) for x, z in tor(q, .004)] for y, q in ((-.012, 0), (.002, .04), (.016, .22), (.034, .62), (.052, .93), (.066, 1), (.120, 1), (.124, .985))], CUIR if bois else NOIR, 50, (False, False))); fer.append(anneaux('collier', [[P(x, hs + y * kj, ZM + z) for x, z in tor(1, e)] for y, e in ((.082, .004), (.082, .0062), (.096, .0062), (.096, .004))], INOX, 30, (False, False))); fer.append(boite('vis', B + .003, B + .017, hs + .080 * kj, hs + .080 * kj + .018, ZM - .014, ZM + .014, INOX, .002, 1))
    # ---------- barres de flèche : profil en aile, pied boulonné, embout ; attaches des haubans ----------
    for y, xb, ce in BF:
        kb = ce / .124; AILES += [round(xb, 4), y, ZM + .1] if im == 0 else []
        for s in (-1, 1):
            a, c = Vector((B * .8, y - .012 * kb, ZM + .012)), Vector((xb - .004, y, ZM + .1)); R = []
            for u in (0, .03, .5, .97, 1): q = a.lerp(c, u); g = lerp(ce, ce * .66, u) / 2; e = lerp(.0135, .0095, u) * max(.6, kb) * (1.5 if bois else 1); R.append([P(s * q.x, q.y + e * puis(math.sin(t_), 1.15), q.z + g * math.cos(t_)) for t_ in [2 * math.pi * i / 14 for i in range(14)]])
            o = anneaux('barre', R, MC, 50); espar.append(o)
            if bois:
                lu = o.data.uv_layers[0] if o.data.uv_layers else o.data.uv_layers.new(name='UVMap')
                for p_ in o.data.polygons:
                    for li, vi in zip(p_.loop_indices, p_.vertices): v = o.data.vertices[vi].co; lu.data[li].uv = ((3.16 + .68 * min(1, max(0, (-v.y - ZM + ce / 2) / (ce + .1)))) / 8, v.x / TV)
            espar.append(anneaux('pied', [[P(s * q.x, q.y + e * kb * puis(math.sin(t_), .7), q.z + g * puis(math.cos(t_), .7)) for t_ in [2 * math.pi * i / 14 for i in range(14)]] for q, e, g in ((a.lerp(c, -.004), .034, ce * .60), (a.lerp(c, .012), .034, ce * .60), (a.lerp(c, .05), .021, ce * .56), (a.lerp(c, .13), .0185, ce * .53))], INOX if bois else ALU, 40))
            espar.append(anneaux('embout', [[P(s * q.x, q.y + e * (1.5 if bois else 1) * math.sin(t_), q.z + g * math.cos(t_)) for t_ in [2 * math.pi * i / 14 for i in range(14)]] for q, e, g in ((a.lerp(c, .945), .012, ce * .355), (a.lerp(c, .99), .0135, ce * .36), (a.lerp(c, 1.018), .010, ce * .30))], INOX if bois else NOIR, 50))
    if bois: espar += [tournee('frette', [(A * q - .004, y - .035), (A * q + .006, y - .032), (A * q + .006, y + .032), (A * q - .004, y + .035)], INOX, (0, 0, ZM), 'y', 24) for y in (BF[0][0] - .12, BF[1][0] - .12, HM * .93) for q in (co(y),)]
    elif not aile:
        for s in (-1, 1):
            for y, z in ((BF[0][0] - .10, .035) if BF else (YB + 3, .035), (HM - .60, .02)): espar.append(boite('attache', *sorted((s * (B * .76), s * (B + .010))), y - .050 * k, y + .050 * k, ZM + z - .016 * k, ZM + z + .016 * k, INOX, .003, 1))
    if len(BF) > 1 and not bois and im == 0:                                      # feu de hune et projecteur de pont, sur l'avant
        yf = 9.03 if ID == 'croiseur' else BF[0][0] + 1.7; espar += [boite('platine', -.022, .022, yf - .11, yf + .07, zf - .012, zf + .004, NOIR, .003, 1), tournee('feu', [(0, -.045), (.030, -.045), (.034, -.040), (.034, .030), (.026, .040), (0, .042)], GEL, (0, yf, zf - .042), 'y', 14)]
    if bois: r_ = A * co(HM); espar.append(tournee('pomme', [(r_ * .98, HM + .08), (r_ * 1.25, HM + .10), (r_ * 1.35, HM + .13), (r_ * 1.2, HM + .16), (r_ * .5, HM + .185), (0, HM + .19)], MC, (0, 0, ZM), 'y', 20))
    else: espar.append(boite('tete', -B * .45, B * .45, HM + (.06 if not aile else .0), HM + .15, ZM - A * 1.8, ZM + A * 2.0, MC, .006, 1))                             # caisse à réas, potence de l'étai et du pataras

# ---------- bômes : origine au vit-de-mulet, vers l'arrière ----------
def bome(nom, E, ze, kv):
    petit = C_['L'] < 8; q = (E / 4.1) ** .6 * (.72 if petit else 1); BH, BL, L0, L1 = .0775 * q, .0505 * q, .085, E + .10; b_ = []; ex = 1 if bois else .80
    if bois: BL = BH = .0665 * q
    pb = rond_(BH, 32) if bois else [(x, h) for x, h in profil(BH, BL, 32, .80)]; BAS = BH + .0505
    o = anneaux('bome', [[P(x, h, z) for x, h in pb] for z in pas(L0, L1, .22)], MC, 32); b_.append(uvbois(o, (0, 0), 2) if bois else o)
    em = lambda k: [(BL * k * puis(math.cos(t_), ex), BH * k * puis(math.sin(t_), ex)) for t_ in [2 * math.pi * i / 28 for i in range(28)]]; EM = INOX if bois else NOIR
    b_ += [anneaux('embout', [[P(x, h, z) for x, h in em(k)] for z, k in ((L0 - .034, .86), (L0 - .030, .93), (L0 - .006, 1.0), (L0 + .012, 1.035), (L0 + .040, 1.035), (L0 + .044, 1.01))], EM, 40), boite('tenon', -.0125, .0125, -min(.040, BH * .6), min(.040, BH * .6), -.014, L0 - .02, INOX if bois else ALU, .006, 2)]
    b_ += [anneaux('embout', [[P(x, h, z) for x, h in em(k)] for z, k in ((L1 - .046, 1.01), (L1 - .042, 1.035), (L1 - .012, 1.035), (L1 + .006, 1.0), (L1 + .044, .84), (L1 + .048, .78))], EM, 40)]
    w = min(1, BL / .0505); R_ = [0] if petit else [-.026, 0, .026]
    for x in R_: b_ += [tournee('rea', [(.032 * w, -.0088), (.032 * w, -.0068), (.025 * w, -.002), (.025 * w, .002), (.032 * w, .0068), (.032 * w, .0088)], ALU, (x, .014 * w, L1 + .036), 'x', 20)]
    J = [-.013, .013] if petit else [-.040, -.013, .013, .040]; b_ += [boite('joue', x - .0022, x + .0022, -.044 * w, .052 * w, L1 + .010, L1 + .066, EM, .002, 1) for x in J] + [tournee('axe', [(.0055, J[0] - .007), (.0055, J[-1] + .007)], INOX, (0, .014 * w, L1 + .036), 'x', 8)]
    if not petit:
        for x in (-.020 * kv, .020 * kv): b_ += [tournee('rea', [(.021, -.0075), (.021, -.006), (.016, -.002), (.016, .002), (.021, .006), (.021, .0075)], NOIR, (x, -BH - .010, .150), 'x', 16)]            # sortie des bosses de ris, sous l'avant
        b_ += [boite('joue', x - .0014, x + .0014, -BH - .030, -BH + .014, .124, .176, INOX, .001, 1) for x in (-.020 * kv - .012, -.020 * kv + .012, .020 * kv - .012, .020 * kv + .012)]
    def estrope(z, l, mt, k=1.045): return anneaux('estrope', [[P(x, h, z + d) for x, h in em(e)] for d, e in ((-l / 2, 1.004), (-l / 2, k), (l / 2, k), (l / 2, 1.004))], mt, 40, (False, False))
    def suspendu(z, q_):                                                         # estrope cousue autour de la bôme, manille, poulie : axe du réa à BAS sous le pivot
        b_.append(estrope(z, .036, NOIR)); b_.append(tige('manille', [(-.011, -BH - .001, z), (-.011, -BH - .019, z), (.011, -BH - .019, z), (.011, -BH - .001, z)], .0032, INOX, 6, .006, 3)); poulie((0, -BAS, z), q_, 'x', 1.15, NOIR, b_.append); b_.append(boite('chape', -.0085, .0085, -BAS + q_ * .7, -BH - .012, z - .008, z + .008, INOX, .002, 1))
    for z in ((ze,) if petit else (ze, ze - .09)): suspendu(z, .024 if petit else .029)
    zh = E * .33; b_ += [boite('platine', -min(.024, BL * .6), min(.024, BL * .6), -BH - .004, -BH + .010, zh - .075, zh + .075, INOX, .002, 1)]; poulie((0, -BAS, zh), .022 if petit else .027, 'x', 1.1, NOIR, b_.append); b_.append(boite('chape', -.0085, .0085, -BAS + .018, -BH, zh - .009, zh + .009, INOX, .002, 1))
    for z in (zh - .055, zh + .055): b_ += [tournee('tete', [(.0062, 0), (.0062, -.0016), (.003, -.003), (0, -.0032)][::-1], INOX, (x, -BH - .004, z), 'y', 8) for x in (-.014 * w, .014 * w)]
    ar, av = (3.62, 3.30) if ID == 'croiseur' else (round(E * .883, 3), round(E * .805, 3)); b_.append(estrope(E - .02, .042, GEL, 1.05))                     # point d'écoute, et amarrage des bosses de ris
    if not petit: b_ += [estrope(ar, .022, GEL, 1.035), estrope(av, .022, GEL, 1.035)]
    for o in b_:
        if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
    o = assembler(b_, nom); o['bas'] = BAS; o['ris'] = [round(L1 + .036, 4), .040 * w]; o['arriere'] = ar; o['avant'] = av; o['demi'] = [BL, BH]; o['bout'] = L1 + .048; o['vang'] = zh; return o

bomes = [bome('bome_' + n, E, ze, (C_['mats'][im][3] / .095) ** .7 if not aile else 1.25) for n, im, E, yb, ze in C_['bomes']]
for o in espar + fer:
    if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
esp, fr_ = assembler(espar, 'espar', 0), assembler(fer, 'ferrures')
ombrer(esp, .10, mini=.5, autres=[fr_]); ombrer(fr_, .06, mini=.32, autres=[esp])
for o in bomes: ombrer(o, .06, mini=.38)
plat = lambda L: [round(float(q), 4) for p in L for q in p]
esp['sorties'] = plat(SORT) or [0]; esp['pivot'] = [m[5] for m in C_['mats']]; esp['long'] = [m[3] for m in C_['mats']]; esp['aile'] = AILES or [0]; esp['halebas'] = plat(HALE); esp['taquet'] = TAQ or [0]; esp['jupe'] = round(hs, 4)
exporter([esp, fr_, *bomes], os.path.join(SORTIES, 'mat_' + ID + '.glb'))
for o in (esp, fr_, *bomes): print(ID, o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), 'triangles')
if len(sys.argv) > 2:
    for o, c in zip(bomes, C_['bomes']): o.data.transform(Matrix.Translation(P(0, c[3], C_['mats'][c[1]][0] + C_['mats'][c[1]][5])) @ Matrix.Rotation(-.35, 4, 'Z'))
    bpy.ops.import_scene.gltf(filepath=os.path.join(SORTIES, C_.get('pont', ID) + '.glb'))
    for o in bpy.context.selected_objects:
        if o.type == 'MESH' and C_.get('pont') and not o.name.startswith(C_['pont']): o.hide_render = True
    zm, hm, y0, a_, b_, vm, bf = C_['mats'][C_['bomes'][0][1]]; yb = C_['bomes'][0][3]; d = 1 if C_['L'] > 8 else .62; hs = esp['jupe']
    V = [((-.95 * d, yb + .1, zm + .9 * d), (0, yb - .1 * d, zm + .25 * d)), ((-.75 * d, hs + .5 * d, zm + .9 * d), (0, hs + .12, zm + .05)), ((-.3, yb - .75 * d, zm + 1.9 * d), (-.35 * d, yb - .05, zm + 1.7 * d)), ((1.9 * d, yb + 1.9 * d, zm - 1.7 * d), (0, yb + .2, zm)), ((-1.9 * d, yb + .3, zm + C_['bomes'][0][2] + 1.), (-C_['bomes'][0][2] * .34, yb, zm + C_['bomes'][0][2] * .95)), ((.9, (bf[0][0] if bf else hm) - .6, zm + 1.4), (.1, bf[0][0] if bf else hm, zm))]; rendre(sys.argv[2], V[int(sys.argv[3]):int(sys.argv[4])] if len(sys.argv) > 4 else V, (760, 560), 24, 26)
