"""Postes de barre, d'après des photos de vrais bateaux : colonne et roue inox (croiseur), colonne à pupitre et roue de bois (ketch), pupitre moulé, roue gainée et deux manettes (catamaran).
python3 blender/barre.py [rendu.jpg [croiseur|ketch|catamaran]] -> blender/sorties/barre.glb
Origine de chaque poste : plancher du cockpit, au droit de l'axe de barre (b.wz). Les roues et les manettes ont leur origine sur leur axe.
Chaque poste porte son plan (propriété « plan », en JSON) : hauteur du moyeu, rayon, compas, tableau et cadrans. Le jeu y pose le compas, les aiguilles et les gestes."""
import sys, os, math, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils import *
vide(); GEL, NOIR, TECK = simple('gelcoat', (.76, .745, .70), .24, .3), simple('noir', (.014, .014, .015), .5), texture('teck', 'teck_couleur.png', 'teck_relief.png', .72)
CUIR, CORDE = texture('cuir', 'cuir_couleur.png', 'cuir_relief.png', .5), simple('corde', (.62, .58, .48), .85); i_ = Matiere('inox', (.76, .765, .77), .16, 1.); INOX = i_.m; ROUGE = simple('rouge', (.45, .025, .015), .35, .4); VERNIS, PLEXI = simple('vernis', (.20, .062, .020), .14, 1), simple('plexi', (.006, .008, .01), .06)
def sec(y, a, b, zc, e=.62, K=40): return [P(math.copysign(abs(math.cos(t)) ** e, math.cos(t)) * a, y, zc + math.copysign(abs(math.sin(t)) ** e, math.sin(t)) * b) for t in (2 * math.pi * k / K for k in range(K))]
def couronne(nom, prof, mat, o, axe='z', n=48):                                 # pièce tournée percée : le profil se referme sur lui-même
    def pt(r, h, a): c, s = r * math.cos(a), r * math.sin(a); return P(*(Vector(o) + Vector({'y': (c, h, s), 'z': (c, s, h), 'x': (h, c, s)}[axe])))
    m = [sum(q[i] for q in prof) / len(prof) for i in (0, 1)]; c = Vector(o); ax = Vector({'y': (0, 1, 0), 'z': (0, 0, 1), 'x': (1, 0, 0)}[axe]); jeu = lambda p: Vector((p.x, p.z, -p.y))
    def dehors(f): q, nn = jeu(f.calc_center_median()) - c, jeu(f.normal); h = q.dot(ax); d = q - ax * h; return nn.dot(d.normalized()) * (d.length - m[0]) + nn.dot(ax) * (h - m[1])
    return tourner(anneaux(nom, [[pt(r, h, 2 * math.pi * k / n) for k in range(n)] for r, h in prof + prof[:1]], mat, 35, (False, False)), dehors)
def pencher(objs, M):
    for o in objs: o.data.transform(M)
    return objs
def plan_incline(x, y, z, t): return Matrix.Translation(P(x, y, z)) @ Matrix.Rotation(-t, 4, 'X')   # repère d'un tableau : x à droite, y vers le haut de la pente, z vers le barreur
def arrondi(w, h, r, z, n=5): return [P(sx * (w - r) + r * math.cos(math.radians(a0 + 90 * i / n)), sy * (h - r) + r * math.sin(math.radians(a0 + 90 * i / n)), z) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for i in range(n + 1)]
def plaque(nom, w, h, r, z0, z1, mat, b=.003): return anneaux(nom, [arrondi(w, h, r, z0), arrondi(w, h, r, z1 - b), arrondi(w - b * .35, h - b * .35, r - b * .35, z1 - b * .3), arrondi(w - b, h - b, max(.001, r - b), z1)], mat, 40)
# un cadran : cuvette noire, lunette polie qui dépasse ; le jeu y met la face et l'aiguille
def lunette(x, y, r, mat=INOX, e=.0): return couronne('lunette', [(r * .955, e + .002), (r * .985, e + .0085), (r * 1.03, e + .0115), (r * 1.10, e + .0100), (r * 1.15, e + .0045), (r * 1.155, e - .001)], mat, (x, y, 0), 'z', 40)
def cle(x, y): return [tournee('barillet', [(.0125, -.002), (.0125, .004), (.0105, .006), (.0095, .006), (.0095, .009), (0, .009)], INOX, (x, y, 0), 'z', 20), boite('panneton', x - .0012, x + .0012, y - .013, y + .013, .008, .034, INOX, .0008, 1), couronne('anneau', [(.0135, -.0011), (.0165, -.0011), (.0165, .0011), (.0135, .0011)], INOX, (x, y - .022, .030), 'x', 18)]
def bouton(x, y, mat=NOIR, r=.0085): return [couronne('collerette', [(r * 1.05, 0), (r * 1.45, 0), (r * 1.45, .003), (r * 1.2, .0045), (r * 1.05, .0045)], INOX, (x, y, 0), 'z', 20), tournee('bouton', [(r, 0), (r, .0075), (r * .85, .0095), (0, .0098)], mat, (x, y, 0), 'z', 18)]
def habitacle(x, y, z): return [tournee('habitacle', [(.108, -.062), (.114, -.050), (.117, -.030), (.117, .028), (.113, .044), (.106, .051), (.098, .052), (.0945, .048), (.093, .035), (0, .030)], NOIR, (x, y, z), 'y', 40), couronne('jonc', [(.1168, .018), (.1198, .021), (.1198, .029), (.1168, .032)], INOX, (x, y, z), 'y', 40)]
def pied(x, z, y=0, k=1.): return tournee('pied', [(.034 * k, 0), (.034 * k, .005), (.031 * k, .008), (.019 * k, .010), (.018 * k, .024), (.0145 * k, .026)], INOX, (x, y, z), n=20)
def moyeu_fixe(y, z0, z1): return [tournee('palier', [(.055, z0), (.055, z1 - .035), (.049, z1 - .010), (.036, z1 - .004), (.031, z1), (.031, z1 + .022), (0, z1 + .022)], GEL, (0, y, 0), 'z', 30), tournee('frein', [(.013, 0), (.013, .022), (.024, .024), (.026, .030), (.026, .044), (.022, .050), (0, .050)], NOIR, (.0, 0, 0), 'x', 16)]
plans = {}

# ========== croiseur : colonne ronde, compas sous son dôme, arceau, tablette et tableau du moteur ==========
Z, HY, HR = -.10, .88, .46
S = [(0, .165), (.012, .165), (.018, .158), (.021, .134), (.032, .124), (.06, .117), (.22, .104), (.50, .092), (.70, .092), (.78, .098), (.845, .118), (.885, .134), (.925, .140), (.945, .139), (.955, .132), (.958, .115)]
poste = [anneaux('colonne', [sec(y, a, a * 1.02, Z + .035, .92, 48) for y, a in S], GEL, 60)] + habitacle(0, 1.012, Z + .035)
for k in range(6): a = math.pi * (k + .5) / 3; poste.append(tournee('vis', [(.011, .011), (.011, .0175), (.0085, .020), (0, .020)], INOX, (.146 * math.cos(a), 0, Z + .035 + .149 * math.sin(a)), n=10))
pa, fr = moyeu_fixe(HY, .02, .085); fr.data.transform(Matrix.Translation(P(.090, .80, Z + .06))); poste += [pa, fr]
A = -.375; H0, RA = 1.150, .218; arc = [(-RA, .004, A), (-RA, H0, A + .012)] + [(-RA * math.cos(t), H0 + RA * math.sin(t), A + .012 + .02 * math.sin(t)) for t in (math.pi * k / 14 for k in range(1, 14))] + [(RA, H0, A + .012), (RA, .004, A)]
ar = objet('arceau', tube('arceau', [P(*p) for p in arc], .0145, 12, .1), INOX, True, 50); poste.append(tourner(ar, lambda q: q.normal.dot(q.calc_center_median() - min([P(*p).lerp(P(*c), t) for p, c in zip(arc, arc[1:]) for t in (0, .5)], key=lambda p: (p - q.calc_center_median()).length))))
for s in (-1, 1): poste += [pied(s * RA, A), tige('bride', [(s * .085, .72, Z), (s * RA, .72, A + .008)], .008, INOX, K=8), tournee('collier', [(.0148, -.016), (.022, -.014), (.022, .014), (.0148, .016)], GEL, (s * RA, 1.063, A + .011), 'y', 18)]
def tablette(y0, y1, w, z0, z1, r):                                             # planche moulée à coins ronds
    c, d = (z0 + z1) / 2, (z1 - z0) / 2; f = lambda q, y: [P(p.x, y, c + p.z) for p in arrondi(w - q, d - q, r - q * .5, 0)]; return anneaux('tablette', [f(.004, y0), f(0, y0 + .004), f(0, y1 - .005), f(.0025, y1 - .0015), f(.006, y1)], GEL, 45)
TY = 1.072; poste.append(tablette(TY - .020, TY, .275, -.425, -.195, .040)); poste.append(couronne('gobelet', [(.040, TY - .018), (.052, TY - .018), (.052, TY - .003), (.049, TY), (.042, TY), (.040, TY - .003)], GEL, (.318, 0, -.315), 'y', 30)); poste.append(tige('fond', [(.318, TY - .016, -.365), (.318, TY - .085, -.362), (.318, TY - .085, -.268), (.318, TY - .016, -.265)], .0035, INOX, 6, .02, 3))
t = .44; DY, DZ = 1.186, -.262; M = plan_incline(0, DY, DZ, t); bl = [plaque('coque', .196, .101, .022, -.075, -.004, GEL, .010), plaque('face', .183, .088, .013, -.006, .0012, NOIR, .002)]
cad = [['tours0', -.092, .004, .064], ['temp0', .030, .034, .0385], ['gazole', .124, .034, .0385]]
for _, x, y, r in cad: bl.append(lunette(x, y, r))
bl += cle(.012, -.048) + bouton(.062, -.048) + bouton(.098, -.048, NOIR) + bouton(.134, -.048, ROUGE); poste += pencher(bl, M)
poste.append(boite('support', -.10, .10, TY - .004, TY + .045, -.355, -.285, GEL, .008, 2))
plans['poste'] = dict(hy=HY, hz=.16, r=HR, comp=[0, 1.012, Z + .035], tab=[0, DY, DZ, t], cad=cad, thr=[[.128, .80, Z - .02]], pil=[-.15, .90, .12], frein=[.14, .80, Z + .06], ecran=[-.405, 1.175, -.285, .42, .28])
# traceur sur un bras articulé, à bâbord du poste : hors simulation seulement. Origine : centre de l'écran.
traceur = [anneaux('boitier', [arrondi(.1335, .099, .003, -.004), arrondi(.1355, .101, .004, .0065), arrondi(.139, .1045, .007, .010), arrondi(.156, .121, .018, .010), arrondi(.160, .125, .021, .006), arrondi(.162, .127, .023, -.004), arrondi(.160, .125, .022, -.024), arrondi(.142, .108, .02, -.050), arrondi(.10, .07, .015, -.058)], NOIR, 40), tige('bras', [(0, -.02, -.050), (0, -.02, -.095), (.20, -.02, -.095)], .011, NOIR, 10, .02, 4), tournee('rotule', [(.024, -.064), (.026, -.058), (.026, -.052), (.0, -.050)], NOIR, (0, -.02, 0), 'z', 18)]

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
table += [ame, tige('jambe', [(0, .004, T1 + .09), (.0015, .70, T1 + .09)], .019, INOX, K=14), tournee('semelle', [(.048, 0), (.048, .005), (.044, .009), (.024, .011), (.022, .022), (.019, .024)], INOX, (0, 0, T1 + .09), n=20)]
for z in (T1 + .12, T0 - .10): table += [tige('charniere', [(-.0945, .7015, z - .03), (-.0945 + .189, .7015, z - .03)], .004, INOX, K=6)]

# ========== ketch : colonne carrée, pupitre large, main courante, cadrans clairs dans le bois verni ==========
KY = .865; zc = -.13; pk = [anneaux('colonne', [sec(y, a, b, zc, .30, 40) for y, a, b in ((0, .165, .150), (.012, .165, .150), (.018, .158, .143), (.022, .138, .122), (.034, .128, .112), (.08, .122, .106), (.50, .114, .100), (.80, .114, .100), (.93, .118, .104))], GEL, 50)]
for s in (-1, 1): pk.append(boite('joue', *sorted((s * .113, s * .131)), .075, .885, zc - .082, zc + .082, VERNIS, .006, 2, 0))
def loft(nom, prof, xs, mat, angle=42, centre=None):                            # un profil (z, y) répété le long de x, resserré vers son centre aux deux bouts
    c = centre or [sum(q[i] for q in prof) / len(prof) for i in (0, 1)]; return anneaux(nom, [[P(x, y + (c[1] - y) * k, z + (c[0] - z) * k) for z, y in prof] for x, k in xs], mat, angle)
def adoucir(pts, r=.018, n=4):                                                  # coins d'un profil fermé arrondis
    out = []; m = len(pts)
    for i in range(m):
        a, b, c = (Vector((*pts[j % m], 0)) for j in (i - 1, i, i + 1)); u, w = (a - b), (c - b); q = min(r, u.length * .45, w.length * .45); p0, p1 = b + u.normalized() * q, b + w.normalized() * q
        out += [tuple(p0.lerp(b, s).lerp(b.lerp(p1, s), s))[:2] for s in (k / n for k in range(n + 1))]
    return out
bouts_x = lambda w: [(-w, .16), (-w + .004, .085), (-w + .012, .030), (-w + .026, 0), (w - .026, 0), (w - .012, .030), (w - .004, .085), (w, .16)]
pk.append(loft('pupitre', adoucir([(-.02, .925), (.030, .945), (.034, 1.005), (.012, 1.022), (-.150, 1.026), (-.375, 1.215), (-.418, 1.205), (-.430, .955), (-.37, .925)], .02), bouts_x(.285), GEL)); pk += habitacle(0, 1.062, -.062)
pa, fr = moyeu_fixe(KY, -.03, .085); fr.data.transform(Matrix.Translation(P(.128, .80, Z + .04))); pk += [pa, fr]; kt = math.atan2(.225, .189); KM = plan_incline(0, 1.122, -.2635, kt)
kc = [['tours0', 0, .008, .062], ['temp0', -.138, .008, .045], ['gazole', .138, .008, .045]]; bl = [plaque('planche', .222, .092, .014, -.004, .006, VERNIS, .003)] + [lunette(x, y, r, INOX, .006) for _, x, y, r in kc]; pk += pencher(bl, KM)
aft = plan_incline(0, .975, .033, .03); pk += pencher(cle(.150, .0) + bouton(.196, .0) + bouton(.234, .0, ROUGE) + [plaque('pilote', .045, .024, .006, -.002, .010, NOIR, .002)], aft); pk[-1].data.transform(Matrix.Translation(P(-.19, 0, 0)))
pk += [tige('main', [(-.245, 1.10, -.395), (-.245, 1.275, -.418), (.245, 1.275, -.418), (.245, 1.10, -.395)], .0125, INOX, coins=.055, n=6)]
plans['poste_ketch'] = dict(hy=KY, hz=.16, r=HR, comp=[0, 1.062, -.062], tab=[0, 1.122, -.2635, kt, .006], cad=kc, thr=[[.150, .82, Z - .06]], pil=[-.19, .975, .05], frein=[.18, .80, Z + .04], ecran=[-.43, 1.215, -.325, .42, .28])
for k in range(4): pk.append(tournee('vis', [(.011, .011), (.011, .0175), (.0085, .020), (0, .020)], INOX, ((-1) ** k * .140, 0, zc + (1 if k < 2 else -1) * .126), n=10))

# ========== catamaran : pupitre moulé contre la cloison, casquette noire, deux manettes, poche à manivelle, repose-pied ==========
CY, CR = .84, .43; pu = [boite('meuble', -.560, .600, .0, .985, -.66, -.045, GEL, .035, 4)]
pu.append(loft('casquette', adoucir([(-.185, .955), (-.200, 1.004), (-.425, 1.262), (-.462, 1.285), (-.525, 1.268), (-.720, .900), (-.740, .800), (-.60, .78)], .022), bouts_x(.425), GEL))
ct = math.atan2(.225, .258); CM = plan_incline(0, 1.131, -.3105, ct); cc = [['tours0', -.292, .040, .050], ['tours1', .292, .040, .050], ['temp0', -.292, -.056, .027], ['temp1', .292, -.056, .027], ['gazole', 0, -.084, .029]]
nav = [.150, .031, .0605]; bl = [plaque('dalle', .372, .138, .022, -.004, .007, PLEXI, .003)] + [lunette(x, y, r, INOX, .007) for _, x, y, r in cc] + [lunette(k * nav[0], nav[1], nav[2], INOX, .007) for k in (-1, 0, 1)]
for s in (-1, 1): bl += cle(s * .222, -.078) + bouton(s * .182, -.078) + bouton(s * .145, -.078, ROUGE)
pu += pencher(bl[:1], CM); pu += pencher(bl[1:], CM @ Matrix.Translation(P(0, 0, 0)))
for s in (-1, 1): pu.append(tige('poignee', [(s * .428, 1.02, -.30), (s * .470, 1.05, -.30), (s * .470, 1.20, -.44), (s * .428, 1.19, -.46)], .011, INOX, coins=.03, n=5))
pu += habitacle(-.440, 1.040, -.165); pa, _ = moyeu_fixe(CY, -.10, .085); pu.append(pa); bpy.data.objects.remove(_)
# bloc des manettes : socle, tambour strié en travers, deux passages de levier
GX, GY, GZ = .492, 1.020, -.150; pu += [boite('socle', GX - .078, GX + .078, .982, .996, GZ - .062, GZ + .062, INOX, .004, 2)]
r = .046; pu.append(tournee('tambour', [(.0, -.066), (r * .86, -.066), (r, -.060)] + [q for k in range(9) for q in ((r, -.052 + k * .013 - .0042), (r * .955, -.052 + k * .013 - .0030), (r * .955, -.052 + k * .013 + .0030), (r, -.052 + k * .013 + .0042))] + [(r, .060), (r * .86, .066), (0, .066)], INOX, (GX, GY, GZ), 'x', 30, 30))
# rail à gobelets sur le plat, devant les cadrans
ra = 1.028; pu.append(tige('rail', [(-.300, ra, -.075), (.300, ra, -.075), (.300, ra, -.168), (-.300, ra, -.168), (-.300, ra, -.076)], .0048, INOX, 8, .018, 4)); pu += [tige('travers', [(x, ra, -.075), (x, ra, -.168)], .004, INOX, 8) for x in (-.17, .17)] + [tige('montant', [(x, .984, z), (x, ra, z)], .004, INOX, 8) for x in (-.300 + .05, 0, .25) for z in (-.075, -.168)]
# poche à manivelle, manivelle rangée dedans
pu += [boite('poche', .425, .535, .545, .800, -.047, .028, GEL, .012, 3), boite('creux', .436, .524, .790, .8015, -.036, .018, NOIR, .002, 1), tige('manivelle', [(.462, .70, -.010), (.462, .862, -.010), (.462, .868, .075)], .0095, INOX, 10, .02, 4), tournee('poignee', [(.012, .0), (.0165, .006), (.0175, .05), (.0165, .098), (.012, .104), (0, .104)], NOIR, (.462, .868, .070), 'z', 18)]
# repose-pied en lattes noires, sur deux équerres
fp = plan_incline(0, .115, .050, .95); pu += pencher([boite('latte', -.40, .40, -.075 + k * .038, -.075 + k * .038 + .031, -.008, .008, NOIR, .004, 2) for k in range(4)], fp) + [boite('equerre', x - .008, x + .008, .0, .115, -.05, .055, GEL, .003, 1) for x in (-.30, .30)]
pu.append(plaque('pilote', .062, .040, .008, -.002, .012, NOIR, .003)); pu[-1].data.transform(Matrix.Translation(P(-.455, .80, -.043)))
plans['pupitre'] = dict(hy=CY, hz=.16, r=CR, comp=[-.440, 1.040, -.165], tab=[0, 1.131, -.3105, ct, .007], cad=cc, nav=nav, thr=[[GX + .024, GY, GZ], [GX - .024, GY, GZ]], pil=[-.455, .80, -.02], frein=[0, CY, .10], ecran=[-.665, 1.20, -.27, .42, .35])

# ========== goélette : coffret d'acajou sur l'avant de l'habitacle ==========
gc = [['tours0', 0, .012, .056], ['temp0', -.122, .012, .040], ['gazole', .122, .012, .040]]; gt = .42; GM = plan_incline(0, 0, 0, gt)
go = [plaque('coffret', .205, .100, .010, -.060, -.002, VERNIS, .008), plaque('planche', .186, .082, .006, -.006, .004, VERNIS, .002)] + [lunette(x, y, r, INOX, .004) for _, x, y, r in gc] + cle(.075, -.056) + bouton(.110, -.056) + bouton(.142, -.056, ROUGE)
for o in go[-7:]: o.data.transform(Matrix.Translation(P(0, 0, .004)))
go = pencher(go, GM) + [tige('pied', [(s * .11, -.02, -.045), (s * .11, -.27, -.045)], .011, INOX, 10) for s in (-1, 1)]; plans['coffret'] = dict(tab=[0, 0, 0, gt, .004], cad=gc)

# ---------- roues ----------
def jante(R, r0, mat, N=96, K=12, tuile=.0982):
    v, u = [], []
    for i in range(N + 1):
        a = 2 * math.pi * i / N
        for k in range(K + 1): t_ = 2 * math.pi * k / K; q = R - r0 * math.cos(t_); v.append(P(q * math.sin(a), q * math.cos(a), r0 * math.sin(t_))); u.append((R * a / tuile, k / K + .5) if mat is CUIR else (.06 + k / K * .10, R * a / TV))
    f = [(i * (K + 1) + k, i * (K + 1) + k + 1, (i + 1) * (K + 1) + k + 1, (i + 1) * (K + 1) + k) for i in range(N) for k in range(K)]; me = maille('jante', v, f); l = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        for li, vi in zip(p.loop_indices, p.vertices): l.data[li].uv = u[vi]
    o = tourner(objet('jante', me, mat), lambda q: q.normal.dot(q.calc_center_median() - q.calc_center_median().normalized() * R)); b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6); b.to_mesh(me); b.free(); return o
def roue_(R, r0, mat, n, rr, creux, manchon=None):
    L = [jante(R, r0, mat)]
    for i in range(n):
        a = 2 * math.pi * i / n; d = lambda r, z: P(r * math.sin(a), r * math.cos(a), z); C = lissage([d(r, z) for r, z in ((.036, -.030), (.10, -.030 - creux * .25), (R * .45, -.030 - creux * .15), (R * .78, -.014), (R - r0 * .7, 0))], 10); L.append(tourner(objet('rayon', tube('rayon', C, rr, 10, .1), INOX, True, 50), lambda q, C=C: q.normal.dot(q.calc_center_median() - min(C, key=lambda p: (p - q.calc_center_median()).length))))
        if manchon: e = lissage([d(R - r0 - .048, -.0065), d(R - r0 - .02, -.003), d(R - r0 * .6, 0)], 4); m = objet('manchon', tube('manchon', e, rr * 1.75, 12, .1), manchon, True, 50); L.append(tourner(m, lambda q, e=e: q.normal.dot(q.calc_center_median() - min(e, key=lambda p: (p - q.calc_center_median()).length))))
    L.append(tournee('moyeu', [(0, .030), (.010, .030), (.017, .026), (.020, .018), (.020, .006), (.026, .004), (.034, .001), (.046, -.010), (.052, -.020), (.052, -.040), (.046, -.047), (.026, -.050), (.023, -.055), (.023, -.080)], INOX, (0, 0, 0), 'z', 32)); L.append(tournee('ecrou', [(.0165, .024), (.0165, .036), (.0145, .038), (0, .038)], INOX, (0, 0, 0), 'z', 6, 20))
    for j in range(5):                                                          # repère de barre à zéro : une surliure en haut de la jante
        a = (j - 2) * .0074 / R; c = Vector((R * math.sin(a), R * math.cos(a), 0)); e = Vector((c.x, c.y, 0)).normalized(); q = r0 + .0018; C = [P(*(c + e * (q * math.cos(s)) + Vector((0, 0, q * math.sin(s))))) for s in (2 * math.pi * k / 11 for k in range(12))]; o = objet('surliure', tube('surliure', C, .0037, 6, .1), CORDE, True, 60); L.append(tourner(o, lambda q, c=c: q.normal.dot(q.calc_center_median() - P(*(c + (Vector((q.calc_center_median().x, q.calc_center_median().z, -q.calc_center_median().y)) - c).normalized() * r0)))))
    return L
roue = roue_(HR, .0128, INOX, 6, .0062, .02)
# pilote de roue : l'anneau du moteur, trois brides sur les rayons, son levier d'embrayage
roue += [couronne('anneau', [(.138, -.060), (.212, -.060), (.218, -.056), (.218, -.030), (.211, -.024), (.141, -.024), (.133, -.029), (.133, -.056)], NOIR, (0, 0, 0), 'z', 64)]
for k in range(3): a = 2 * math.pi * 2 * k / 6; c, s = math.cos(a), math.sin(a); o = boite('bride', -.021, .021, .185, .232, -.052, .000, NOIR, .007, 3); o.data.transform(Matrix.Rotation(a, 4, 'Y')); roue.append(o)
o = boite('embrayage', .150, .176, -.150, -.085, -.026, -.008, NOIR, .005, 2); roue.append(o)
roue_bois = roue_(HR, .0170, VERNIS, 5, .0068, .03); roue_cuir = roue_(CR, .0165, CUIR, 6, .0066, .025, NOIR)
# ---------- manettes : axe en x ----------
manette = [tournee('embase', [(.052, -.030), (.052, .004), (.047, .012), (.030, .016), (.027, .030), (.022, .035), (0, .035)], INOX, (0, 0, 0), 'x', 28), tige('levier', [(.026, 0, 0), (.036, .055, 0), (.050, .150, 0)], .0066, INOX, K=10, coins=.05), tournee('pommeau', [(.008, .138), (.0135, .146), (.0165, .160), (.0165, .186), (.013, .197), (0, .200)], NOIR, (.052, 0, 0), 'y', 18)]
levier = [tige('levier', [(0, .040, 0), (0, .085, .004), (.0, .135, -.006), (0, .172, -.004)], .0062, INOX, K=10, coins=.05), tournee('boule', [(.0185 * math.sin(math.pi * k / 12), .186 - .0185 * math.cos(math.pi * k / 12)) for k in range(13)], INOX, (0, 0, -.004), 'y', 20), boite('fente', -.0075, .0075, .036, .052, -.013, .013, INOX, .002, 1)]

def veiner(o):                                                                   # bois verni : une seule planche, le fil dans la longueur
    q = [jeu_(v.co) for v in o.data.vertices]; y0, y1 = min(p[1] for p in q), max(p[1] for p in q); l = o.data.uv_layers.new(name='UVMap')
    for p in o.data.polygons:
        for li, vi in zip(p.loop_indices, p.vertices): l.data[li].uv = ((.16 + .68 * (q[vi][1] - y0) / max(1e-6, y1 - y0)) / 8, q[vi][0] / TV + .3)
jeu_ = lambda p: (p.x, p.z, -p.y)
for L in (pk, go):
    for o in L:
        if o.data.materials[0] is VERNIS and not o.data.uv_layers: veiner(o)
T = dict(poste=poste, table=table, roue=roue, manette=manette, traceur=traceur, poste_ketch=pk, roue_bois=roue_bois, pupitre=pu, roue_cuir=roue_cuir, levier=levier, coffret=go); T = {n: assembler(p, n) for n, p in T.items()}
bas = objet('sol', maille('sol', [P(-.60, 0, -1.6), P(.60, 0, -1.6), P(.60, 0, .7), P(-.60, 0, .7)], [(0, 1, 2, 3)]), GEL, False)
for n, o in T.items(): ombrer(o, .5 if n in ('poste', 'table', 'poste_ketch', 'pupitre') else .12, 32, .16 if n in ('poste', 'table', 'poste_ketch', 'pupitre') else .3, autres={'poste': [bas, T['table']], 'table': [bas, T['poste']], 'poste_ketch': [bas], 'pupitre': [bas]}.get(n, []))
for n, q in plans.items(): T[n]['plan'] = json.dumps({k: ([round(x, 5) if isinstance(x, float) else x for x in v] if isinstance(v, list) and not isinstance(v[0], list) else v) for k, v in q.items()})
exporter(list(T.values()), os.path.join(SORTIES, 'barre.glb'))
for o in T.values(): print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), 'triangles', [m.name for m in o.data.materials])
if len(sys.argv) > 1:
    qui = sys.argv[2] if len(sys.argv) > 2 else 'croiseur'; p_, r_ = {'croiseur': ('poste', 'roue'), 'ketch': ('poste_ketch', 'roue_bois'), 'catamaran': ('pupitre', 'roue_cuir')}[qui]; pl = plans[p_]
    for n, o in T.items(): o.hide_render = n not in (p_, r_, 'levier' if qui == 'catamaran' else 'manette')
    T[r_].location = P(0, pl['hy'], pl['hz']); T['manette'].location = P(*pl['thr'][0]); T['levier'].location = P(*pl['thr'][0]); rendre(sys.argv[1], [((.10, 1.70, .72), (0, 1.0, -.15)), ((.95, 1.55, .85), (0, .80, -.18))], (900, 620), 24, 24)
