"""Ce qui est sous la flottaison : quilles, safrans, embases, arbres et hélices. python3 blender/dessous.py [rendu.jpg [bateau]] -> blender/sorties/dessous.glb
Pour chaque bateau : <id> (quille, embase ou arbre : ce qui ne bouge pas), <id>_saf (safran, tourne autour de sa mèche), <id>_hel (hélice, tourne autour de son arbre), dans le repère du jeu ;
un pivot par pièce mobile. noeud : le bout pris dans l'hélice. Tirants d'eau et ligne de carène : les mêmes que src/phys.js (draft, keelB)."""
import sys, os, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils import *
vide(); ARG = sys.argv[1:]
def lis(a, c, x): t = min(1, max(0, (x - a) / (c - a))); return t * t * (3 - 2 * t)
NOIR_, ANTI, BRONZE, INOX, FONTE, ZINC, BOUT = simple('noir', (.014, .014, .015), .5), simple('antif', (.20, .05, .04), .62), Matiere('bronze', (.55, .36, .16), .32, 1.).m, Matiere('inox', (.76, .765, .77), .16, 1.).m, simple('embase', (.30, .31, .32), .45), simple('zinc', (.52, .53, .54), .7), simple('bout_pris', (.03, .20, .42), .8)
X_ = (1, 0, 0); pieces = []
def add(*o): pieces.extend(o); return o[0]
def finir(nom, piv=(0, 0, 0)):
    o = assembler(list(pieces), nom); pieces.clear(); o.data.transform(Matrix.Translation(-P(*piv))); o['pivot'] = [float(v) for v in piv]; return o
def naca(co, ep, n):
    """Contour fermé : (position sur la corde, demi-épaisseur signée). Bord d'attaque à 0."""
    r = []
    for j in range(n): a = 2 * math.pi * j / n; u = (1 - math.cos(a)) / 2; r.append((u, ep * co * 5 * (.2969 * math.sqrt(u) - .126 * u - .3516 * u * u + .2843 * u ** 3 - .1036 * u ** 4) * (1 if a <= math.pi else -1)))
    return r
def aile(nom, S, mat, n=20, bout=True):
    """Aile verticale. S : (y, z du bord d'attaque, corde, épaisseur relative), de haut en bas ; le bout est arrondi."""
    if bout: y, z, co, ep = S[-1]; S = [*S[:-1], (y + .035, z, co, ep), (y + .012, z + .012 * co, co * .985, ep * .82), (y, z + .03 * co, co * .95, ep * .42)]
    return anneaux(nom, [[P(e, y, z + u * co) for u, e in naca(co, ep, n)] for y, z, co, ep in S], mat, 45)
def bulbe(z0, long, y, lx, ly, mat, n=20):
    """Lest : torpille aplatie, nez rond, arrière effilé."""
    R = []
    for u in (.004, .02, .06, .13, .22, .34, .48, .62, .75, .86, .94, .985, 1): r = (math.sin(math.pi * min(1, u / .7) / 2) ** .62) if u < .35 else math.cos(math.pi / 2 * ((u - .35) / .65)) ** .8 if u < 1 else .02; k = max(.03, r / (math.sin(math.pi * .25) ** .62) if u < .35 else r); R.append([P(lx / 2 * k * math.cos(q), y + ly / 2 * k * math.sin(q) * (.82 if math.sin(q) > 0 else 1), z0 + u * long) for q in [2 * math.pi * j / n for j in range(n)]])
    return anneaux('bulbe', R, mat, 50)
def helice(D, n, pas_, mat, moy):
    """n pales vrillées au pas pas_ (en diamètres), autour de l'axe z ; l'eau part vers l'arrière."""
    R = D / 2; o = []
    for k in range(n):
        t0 = 2 * math.pi * k / n + math.pi / 2; S = []
        for u, co, ep in ((.16, .20, .24), (.26, .25, .17), (.40, .33, .11), (.56, .38, .08), (.72, .37, .06), (.86, .29, .055), (.95, .17, .06), (1, .05, .08)):
            r = R * u; phi = math.atan(pas_ * D / (2 * math.pi * r)); c = co * D; t = t0 - .16 * u * u; ra, ta = Vector((math.cos(t), math.sin(t), 0)), Vector((-math.sin(t), math.cos(t), 0)); co_ = ta * math.cos(phi) + Vector((0, 0, 1)) * math.sin(phi); no = ra.cross(co_)
            S.append([P(*(ra * r + co_ * ((q - .5) * c) + no * e)) for q, e in naca(c, ep, 12)])
        o.append(anneaux('pale', S, mat, 60))
    o.append(tournee('moyeu', [(.001, -.075 * moy), (.048 * moy, -.072 * moy), (.056 * moy, -.05 * moy), (.056 * moy, .05 * moy), (.050 * moy, .066 * moy), (.034 * moy, .072 * moy)], mat, (0, 0, 0), 'z', 20)); o.append(tournee('cone', [(.036 * moy, .070 * moy), (.038 * moy, .085 * moy), (.030 * moy, .125 * moy), (.012 * moy, .150 * moy), (.001, .153 * moy)], ZINC, (0, 0, 0), 'z', 16)); return o
def embase(z, yc, yh, D):
    """Embase de sail-drive : une jambe profilée, une torpille, l'anode, la grille d'eau de mer."""
    add(aile('jambe', [(yc + .12, z - .13, .30, .30), (yc - .02, z - .12, .29, .30), ((yc + yh) / 2, z - .11, .27, .29), (yh + .05, z - .13, .30, .26), (yh - .04, z - .13, .28, .22)], FONTE, 18, False)); add(tournee('torpille', [(.002, -.26), (.026, -.245), (.046, -.20), (.056, -.12), (.058, .06), (.054, .125), (.050, .13)], FONTE, (0, yh, z), 'z', 20)); add(tournee('anode', [(.052, .13), (.056, .135), (.056, .158), (.050, .162)], ZINC, (0, yh, z), 'z', 20))
    add(aile('derive', [(yh - .04, z - .05, .17, .10), (yh - .16, z + .01, .10, .10)], FONTE, 12)); add(tournee('joint', [(.17, 0), (.175, -.012), (.14, -.020)], NOIR_, (0, yc + .015, z + .02), 'y', 24)); return (0, yh, z + .162 + .075 * D / .42)
def safran(nom, zm, S, yh, mat=None):
    add(aile('pelle', S, mat or ANTI)); add(tige('meche', [(0, yh + .20, zm), (0, S[0][0] - .10, zm)], .028, INOX, 12)); return finir(nom, (0, yh, zm))
objs = []
# ---------- quillard : voile fine et bulbe, le safran est au tableau ----------
add(aile('voile', [(-.27, -.52, .80, .11), (-.38, -.50, .72, .11), (-.70, -.42, .58, .115), (-1.08, -.34, .50, .12)], ANTI, 20, False)); add(bulbe(-.82, 1.42, -1.085, .25, .23, ANTI)); objs.append(finir('quillard'))
# ---------- croiseur : quille en fonte à bulbe, safran suspendu, sail-drive ----------
add(aile('voile', [(-.76, -.86, 1.92, .125), (-.90, -.82, 1.80, .125), (-1.25, -.70, 1.52, .13), (-1.72, -.52, 1.28, .14)], ANTI, 24, False)); add(bulbe(-.86, 2.15, -1.715, .46, .37, ANTI, 24)); c = embase(2.25, -.79, -1.13, .42); objs.append(finir('croiseur')); add(*helice(.42, 3, .72, BRONZE, .9)); objs.append(finir('croiseur_hel')); objs[-1]['pivot'] = list(map(float, c))
objs.append(safran('croiseur_saf', 4.44, [(-.30, 4.27, .60, .15), (-.55, 4.28, .58, .15), (-1.10, 4.31, .49, .145), (-1.66, 4.35, .38, .14)], -.24))
# ---------- ketch : quille longue, aileron et safran derrière, ligne d'arbre et chaise ----------
add(aile('voile', [(-1.18, -1.95, 4.75, .085), (-1.40, -1.72, 4.35, .09), (-1.75, -1.35, 3.80, .095), (-2.05, -1.10, 3.40, .10)], ANTI, 24)); add(aile('aileron', [(-.30, 5.02, .98, .13), (-.80, 5.16, .72, .13), (-1.40, 5.36, .40, .15)], ANTI, 18)); a, c = Vector((0, -.94, 3.36)), Vector((0, -1.20, 4.52)); d = (c - a).normalized()
add(tige('arbre', [tuple(a - d * .5), tuple(c)], .0175, INOX, 14)); add(tournee('bague', [(.030, -.09), (.034, -.08), (.034, .08), (.030, .09)], BRONZE, tuple(c - d * .16), 'z', 16)); q = c - d * .16
for s in (-1, 1): add(aile('bras', [(-.80, q.z - .06, .13, .16), (q.y + .02, q.z - .05, .10, .16)], BRONZE, 10, False)); o = pieces[-1]; o.data.transform(Matrix.Translation(-P(0, q.y, 0))); o.data.transform(Matrix.Rotation(s * .42, 4, 'Y')); o.data.transform(Matrix.Translation(P(0, q.y, 0)))
objs.append(finir('ketch')); add(*helice(.54, 3, .68, BRONZE, 1.1)); objs.append(finir('ketch_hel')); objs[-1]['pivot'] = list(map(float, c + d * .09)); objs.append(safran('ketch_saf', 5.86, [(-.42, 5.80, .62, .10), (-.90, 5.80, .70, .10), (-1.50, 5.79, .66, .10), (-1.80, 5.80, .52, .10)], -.36))
# ---------- goélette : quille longue d'autrefois, étambot, cage d'hélice, safran accroché derrière ----------
Zg = lambda t: 8.906 - 18.4 * t; kb = lambda t: -1.8 * max(0, 1 - (abs(t - .5) / .5) ** 2.4) ** .8 + .95 * min(1, max(0, (.16 - t) / .16)) ** 2 + .95 * min(1, max(0, (t - .82) / .18)) ** 2; R = []
bas = lambda t: lerp(-2.42, -2.50, lis(.10, .30, t)) if t < .34 else lerp(-2.50, kb(t) - .02, lis(.30, .86, t) ** .85)
for t in (.108, .112, .12, .14, .17, .21, .26, .32, .39, .46, .53, .60, .67, .73, .78, .82, .85):
    h, b_ = kb(t) + .22, bas(t); w0, w1 = .04 + .30 * lis(.10, .34, t) * (1 - .8 * lis(.60, .85, t)), .035 + .15 * lis(.10, .22, t) * (1 - .75 * lis(.60, .85, t)); r = []
    for k in range(7): u = k / 6; r.append((lerp(w0, w1, u ** .6), lerp(h, b_ + .05, u)))
    r += [(w1 * .8, b_ + .012), (w1 * .4, b_)]; R.append([P(x, y, Zg(t)) for x, y in r] + [P(-x, y, Zg(t)) for x, y in r[::-1]])
corps = add(anneaux('longue', R, ANTI, 40)); c = (0, -1.62, Zg(.108) + .16); add(tige('tube', [(0, -1.62, Zg(.14)), (0, -1.62, Zg(.108) + .06)], .045, BRONZE, 14)); add(boite('crapaudine', -.05, .05, -2.47, -2.38, Zg(.12), Zg(.108) + .52, BRONZE, .015, 2)); objs.append(finir('goelette')); add(*helice(.62, 3, .70, BRONZE, 1.3)); objs.append(finir('goelette_hel')); objs[-1]['pivot'] = list(map(float, c))
objs.append(safran('goelette_saf', Zg(.108) + .46, [(-.48, Zg(.108) + .42, .74, .08), (-1.0, Zg(.108) + .42, .92, .075), (-1.8, Zg(.108) + .42, 1.02, .07), (-2.36, Zg(.108) + .42, .90, .07)], -.40))
# ---------- catamaran : une coque ; le jeu la pose deux fois ----------
add(aile('aileron', [(-.62, -.95, 2.95, .12), (-.76, -.88, 2.72, .125), (-1.05, -.66, 2.32, .125), (-1.30, -.46, 2.0, .12)], ANTI, 24)); c = embase(3.95, -.58, -.90, .44); objs.append(finir('catamaran')); add(*helice(.44, 3, .70, BRONZE, .9)); objs.append(finir('catamaran_hel')); objs[-1]['pivot'] = list(map(float, c))
objs.append(safran('catamaran_saf', 5.60, [(-.36, 5.46, .52, .14), (-.60, 5.46, .50, .14), (-1.18, 5.52, .36, .14)], -.29))
# ---------- le bout pris : des tours serrés sur le moyeu, une boucle folle, un brin qui remonte ----------
random.seed(4); C = []
for i in range(150): a = i / 150 * 2 * math.pi * 8.5; u = i / 149; r = .066 + .030 * abs(math.sin(u * 9.2)) + .012 * random.random(); C.append(Vector(P(r * math.cos(a), r * math.sin(a), .10 * math.sin(u * 14) * (1 - .3 * u) - .02)))
add(objet('tours', tube('tours', C, .0075, 6, .1), BOUT)); objs.append(finir('noeud')); C = []
for i in range(44): u = i / 43; a = u * 2 * math.pi * 1.35 + .5; r = .072 + .125 * math.sin(math.pi * u) ** 1.3 * (1 + .35 * math.sin(5 * u + 1)); C.append(Vector(P(r * math.cos(a), r * math.sin(a) - .10 * math.sin(math.pi * u), -.03 + .16 * u + .05 * math.sin(7 * u))))
add(objet('boucle', tube('boucle', C, .0075, 6, .1), BOUT)); C = []                  # une boucle lâche autour des pales, et un bout coupé, effiloché
for i in range(26): u = i / 25; C.append(Vector(P(-.06 - .17 * u ** 1.4 + .02 * math.sin(6 * u), -.05 - .27 * u + .04 * math.sin(4.4 * u), .06 + .10 * math.sin(2.6 * u))))
add(objet('brin', tube('brin', C, .0075, 6, .1), BOUT)); fin, d_ = C[-1], (C[-1] - C[-2]).normalized()
for k in range(9): q = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))) * .45; add(objet('fil', tube('fil', [fin - d_ * .005, fin + (d_ + q) * .02, fin + (d_ + q * 1.7) * .045 + Vector((0, 0, -.008))], .0016, 4, .1), BOUT))
objs.append(finir('boucle'))
for o in objs:
    o.data.materials.update() if hasattr(o.data.materials, 'update') else None
if len(ARG) == 0: [ombrer(o, .3, 24, .35) for o in objs]
print({o.name: sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs})
if ARG:
    ids = [ARG[1]] if len(ARG) > 1 else ['croiseur']
    for o in objs: o.hide_render = not any(o.name.startswith(i) for i in ids); o.location = P(*o['pivot'])
    n = next(o for o in objs if o.name == 'noeud'); n.hide_render = False; h = next(o for o in objs if o.name == ids[0] + '_hel'); n.location = h.location; pz = h['pivot']
    rendre(ARG[0], [((3.4, -.7, 5.8), (0, -1.0, 1.2)), ((.75, pz[1] + .25, pz[2] + .95), (0, pz[1], pz[2] - .05))], (900, 600), 32, 30)
    for o in objs: o.location = (0, 0, 0)
else: exporter(objs, os.path.join(SORTIES, 'dessous.glb'))
