"""Moteur du croiseur, derrière l'échelle. python3 blender/moteur.py [rendu.jpg] -> blender/sorties/moteur.glb

Un trois-cylindres marin de 30 chevaux, vu par l'avant : courroie, alternateur, pompe à eau de mer, échangeur, injection, jauge, filtres, vannes.
Tout ce qui se touche ou bouge est une pièce à part, modelée autour de son axe ; le jeu la pose d'après `plan`.
"""
import sys; _a = sys.argv; sys.argv = _a[:1]
from cabine import *; sys.argv = _a; import cabine
IMG = next((a for a in sys.argv[1:] if a.endswith('.jpg')), None)
for o in [*cabine.fixes, *cabine.surfs, *[q for L in cabine.mobiles.values() for q in L]]: bpy.data.objects.remove(o)
fixes = cabine.fixes; fixes.clear(); cabine.fixes = fixes; mob = {}; plan = {}
PEINT, FONTE, ALU, BRONZE, CUIVRE = Matiere('peinture', (.40, .43, .45), .36, .15).m, Matiere('fonte', (.24, .25, .26), .55, .5).m, Matiere('alu', (.62, .63, .64), .42, .9).m, Matiere('bronze', (.62, .42, .20), .34, 1.).m, Matiere('cuivre', (.72, .38, .22), .35, 1.).m
GOMME, MOUSSE, BLANC, JAUNE, BLEU, ROUGE_ = simple('gomme', (.022, .022, .024), .62), simple('mousse', (.060, .062, .066), .95), simple('gel', (.66, .655, .62), .45), simple('jaune', (.86, .58, .03), .42), simple('bleu', (.03, .16, .42), .4), simple('rouge_', (.50, .025, .02), .45)
def cy(nom, x, y, z0, z1, r, mat, c=.003, n=28, axe='z'):
    """Cylindre chanfreiné le long de z (ou de x, y : x, y sont alors les deux autres coordonnées, dans l'ordre du jeu)."""
    o = {'z': (x, y, 0), 'x': (0, x, y), 'y': (x, 0, y)}[axe]; return tournee(nom, [(.001, z0), (r - c, z0), (r, z0 + c), (r, z1 - c), (r - c, z1), (.001, z1)], mat, o, axe, n)
def vis(x, y, z, r=.0065, mat=INOX): return [tournee('rondelle', [(r * 1.55, 0), (r * 1.55, -.0015), (r, -.0016)], mat, (x, y, z), 'z', 14), tournee('vis', [(r, -.0015), (r, -.0065), (r * .8, -.0078), (.001, -.0078)], mat, (x, y, z), 'z', 6, 20)]
def collier(p, r, axe='y'):
    x, y, z = p; e = {'y': (r, 0, 0), 'x': (0, 0, -r), 'z': (0, r, 0)}[axe]; b = (x + e[0], y + e[1], z + e[2]); d = {'y': (.004, .006, .009), 'x': (.006, .009, .004), 'z': (.009, .004, .006)}[axe]
    return [tournee('collier', [(r - .001, -.0055), (r + .0012, -.0055), (r + .0012, .0055), (r - .001, .0055)], INOX, p, axe, 22), bloc('tete_c', b[0] - d[0], b[0] + d[0], b[1] - d[1], b[1] + d[1], b[2] - d[2], b[2] + d[2], INOX, .0015, 1)]
def tuyau(pts, r, mat=GOMME, colliers=(), coin=.05, K=14): return [tige('tuyau', pts, r, mat, K, coin, 6), *[c for p, a in colliers for c in collier(p, r + .0012, a)]]
# ---------- compartiment : mousse contre le bruit, fond en stratifié blanc, longerons ----------
Z0, ZV, ZR = 1.602, ZA + .012, 2.78; XA, XB = .290, .415; Y0, YP_ = -.43, .508                      # le cockpit passe juste au-dessus
def feuille(nom, coins, mat, nu=1, nv=1): a, b, c, d = [Vector(q) for q in coins]; return nappe(nom, [[P(*(a.lerp(b, i / nu).lerp(d.lerp(c, i / nu), j / nv))) for j in range(nv + 1)] for i in range(nu + 1)], mat)
def vers_ici(o, z=2.0): return tourner(o, lambda f: (P(0, .1, z) - f.calc_center_median()).dot(f.normal))
for s in (-1, 1):
    ajoute(vers_ici(feuille('mur', [(s * XA, Y0 - .03, Z0), (s * XA, Y0 - .03, ZV), (s * XA, .84, ZV), (s * XA, .84, Z0)], MOUSSE, 3, 6)), vers_ici(feuille('retour', [(s * XA, Y0 - .03, ZV), (s * XB, Y0 - .03, ZV), (s * XB, .84, ZV), (s * XA, .84, ZV)], MOUSSE, 1, 6), 1.), vers_ici(feuille('mur_r', [(s * XB, Y0 - .06, ZV), (s * XB, Y0 - .06, ZR), (s * XB, YP_ + .02, ZR), (s * XB, YP_ + .02, ZV)], MOUSSE, 6, 6)))
    for i in range(5):                                                          # joints des plaques de mousse, tenues par des rondelles
        for y in (-.05, .33): ajoute(tournee('plot', [(.013, 0), (.012, -.004), (.001, -.005)], INOX, (s * (XB - .001), y, ZV + .1 + .16 * i), 'x', 12) if s > 0 else tournee('plot', [(.013, 0), (.012, .004), (.001, .005)], INOX, (s * (XB - .001), y, ZV + .1 + .16 * i), 'x', 12))
    ajoute(bloc('longeron', s * .20 - .035, s * .20 + .035, Y0, -.235, Z0 + .10, ZR, BLANC, .012, 3))
ajoute(vers_ici(feuille('fond', [(-XB, Y0, ZV), (-XB, Y0 - .05, ZR), (XB, Y0 - .05, ZR), (XB, Y0, ZV)], BLANC, 4, 4)), vers_ici(feuille('fond_av', [(-XA, Y0, Z0), (-XA, Y0, ZV), (XA, Y0, ZV), (XA, Y0, Z0)], BLANC, 3, 2)), vers_ici(feuille('arriere', [(-XB, Y0 - .05, ZR), (XB, Y0 - .05, ZR), (XB, YP_ + .02, ZR), (-XB, YP_ + .02, ZR)], MOUSSE, 4, 4)), vers_ici(feuille('plafond', [(-XB, YP_, ZV), (XB, YP_, ZV), (XB, YP_, ZR), (-XB, YP_, ZR)], MOUSSE, 4, 4)), vers_ici(feuille('plaf_av', [(-XA, .838, Z0), (XA, .838, Z0), (XA, .838, ZV), (-XA, .838, ZV)], MOUSSE, 2, 2)), vers_ici(feuille('front_c', [(-XA, YP_ - .012, ZV), (XA, YP_ - .012, ZV), (XA, .84, ZV), (-XA, .84, ZV)], MOUSSE, 2, 2), 1.), bloc('seuil_m', -XA, XA, Y0, cabine.S0 + .018, Z0 - .012, Z0 + .012, BLANC, .004, 2))
# ---------- le bloc ----------
ZB = 1.800
ajoute(bloc('bloc', -.150, .150, -.175, .160, ZB, 2.36, PEINT, .016, 3), bloc('culasse', -.128, .128, .163, .232, ZB + .015, 2.34, PEINT, .010, 3), bloc('joint', -.131, .131, .158, .165, ZB + .012, 2.345, FONTE, .001, 1), bloc('cache', -.092, .070, .232, .292, ZB + .035, 2.31, PEINT, .020, 4), bloc('carter_h', -.128, .128, -.300, -.172, ZB + .03, 2.32, PEINT, .024, 3), bloc('volant', -.165, .165, -.235, .150, 2.36, 2.46, PEINT, .05, 4), bloc('inverseur', -.095, .095, -.25, .06, 2.46, 2.70, PEINT, .03, 3))
for x in (-.118, .118):
    for z in (1.86, 2.02, 2.18, 2.30): ajoute(tournee('goujon', [(.0085, 0), (.0085, .010), (.0065, .012), (.001, .012)], INOX, (x, .232, z), 'y', 6, 20))
for i in range(3): ajoute(*[bloc('nervure', -.152, .152, -.115 + .085 * i, -.103 + .085 * i, ZB + .06, 2.33, PEINT, .004, 2)])
# carter de distribution : contour fondu, vis tout autour
CD = [(-.140, -.150), (-.158, -.085), (-.150, -.020), (-.085, .020), (-.070, .110), (-.062, .205), (-.030, .226), (.030, .226), (.066, .200), (.090, .080), (.135, .030), (.138, -.120), (.085, -.176), (-.070, -.178)]
ajoute(lame('distribution', CD, ZB - .034, ZB + .004, PEINT, .006)); [ajoute(*vis(x * .91, y * .93 + .001, ZB - .034, .0055)) for x, y in CD if abs(x) > .02 or y < 0]
# bouchon d'huile jaune, reniflard, plaque
ajoute(tournee('bouchon', [(.030, .290), (.030, .306), (.026, .312), (.012, .313), (.012, .322), (.001, .323)], JAUNE, (-.012, 0, 1.915), 'y', 22), bloc('plaque', -.060, .020, .2915, .2935, 2.06, 2.16, simple('plaque', (.75, .75, .72), .3), .0008, 1), *tuyau([(.035, .285, 2.0), (.035, .345, 2.0), (.13, .345, 2.03), (.150, .300, 2.05)], .010, colliers=(((.035, .305, 2.0), 'y'),)))
# ---------- poulies et courroie ----------
PO = {'poulie_v': (0, -.050, .066), 'poulie_e': (-.004, .158, .050), 'poulie_a': (.172, .092, .035)}; ZP = 1.728
def poulie(r, trous, mat):
    L = [tournee('p', [(.012, -.014), (r * .34, -.014), (r * .36, -.006), (r * .86, -.004), (r - .002, -.011), (r, -.010), (r - .009, -.0015), (r - .009, .0015), (r, .010), (r - .002, .011), (.012, .011)], mat, (0, 0, 0), 'z', 40), tournee('ecrou', [(r * .26, -.014), (r * .26, -.022), (r * .2, -.024), (.001, -.024)], INOX, (0, 0, 0), 'z', 6, 20)]
    return L + [tournee('trou', [(r * .13, -.0052), (r * .11, -.0066), (.001, -.0066)], NOIR, (r * .6 * math.cos(a), r * .6 * math.sin(a), 0), 'z', 12) for a in [2 * math.pi * k / trous for k in range(trous)]]
for k, (x, y, r) in PO.items(): mob[k] = poulie(r, 4 if k != 'poulie_a' else 3, FONTE if k != 'poulie_a' else ALU); plan[k] = [x, y, ZP]
pts = [(x + (r - .002) * math.cos(a), y + (r - .002) * math.sin(a)) for x, y, r in PO.values() for a in [2 * math.pi * i / 40 for i in range(40)]]
def enveloppe(Q):
    Q = sorted(Q); c = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); H_ = []
    for S_ in (Q, Q[::-1]):
        h = []
        for p in S_:
            while len(h) > 1 and c(h[-2], h[-1], p) <= 0: h.pop()
            h.append(p)
        H_ += h[:-1]
    return H_
E = enveloppe(pts); E = [tuple(a[j] + (b[j] - a[j]) * i / n_ for j in (0, 1)) for a, b in zip(E, E[1:] + E[:1]) for n_ in [max(1, int(math.dist(a, b) / .03))] for i in range(n_)]; R = []
for i, (x, y) in enumerate(E): a, b = E[i - 1], E[(i + 1) % len(E)]; tx, ty = b[0] - a[0], b[1] - a[1]; l = math.hypot(tx, ty); nx, ny = ty / l, -tx / l; R.append([P(x + nx * d, y + ny * d, ZP + z) for d, z in ((-.006, -.0035), (.003, -.0062), (.003, .0062), (-.006, .0035))])
mob['courroie'] = [tourner(anneaux('courroie', R + R[:1], GOMME, 30, (False, False)), lambda f: f.normal.length)]; plan['courroie'] = [0, 0, 0]
cb = Vector(P(.055, .06, ZP)); o = mob['courroie'][0]; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); ext = max(bm.faces, key=lambda f: (f.calc_center_median() - cb).length)
if ext.normal.dot(ext.calc_center_median() - cb) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces)
bm.to_mesh(o.data); bm.free()
# axes derrière les poulies, pompe de circulation, alternateur et son bras
x, y, r = PO['poulie_e']; ajoute(cy('nez_e', x, y, ZP + .010, ZB - .02, .030, PEINT), cy('nez_v', 0, -.05, ZP + .010, ZB - .02, .034, FONTE)); x, y, r = PO['poulie_a']
ajoute(cy('axe_a', x, y, ZP + .009, 1.76, .012, INOX), tournee('alternateur', [(.014, 1.752), (.050, 1.754), (.060, 1.764), (.062, 1.780), (.062, 1.812), (.064, 1.814), (.064, 1.846), (.062, 1.848), (.062, 1.880), (.050, 1.892), (.001, 1.893)], ALU, (x, y, 0), 'z', 34)); [ajoute(bloc('ouie', x + .040 * math.cos(a) - .0045, x + .040 * math.cos(a) + .0045, y + .040 * math.sin(a) - .0045, y + .040 * math.sin(a) + .0045, 1.7525, 1.7545, NOIR, 0)) for a in [2 * math.pi * k / 10 for k in range(10)]]
ajoute(lame('bras_a', [(.050, .196), (.058, .212), (.180, .176), (.196, .160), (.186, .148), (.172, .158)], 1.758, 1.764, FONTE, .001), lame('patte_a', [(.120, .030), (.195, .030), (.200, .046), (.120, .060)], 1.80, 1.83, PEINT, .004), *vis(.060, .200, 1.758, .007), *vis(.186, .160, 1.758, .007))
# ---------- pompe à eau de mer, à gauche : corps en bronze, couvercle à six vis, turbine en caoutchouc ----------
XP, YP, ZC_ = -.112, -.092, 1.722
ajoute(tournee('corps_p', [(.030, ZB - .03), (.030, 1.765), (.040, 1.760), (.041, ZC_ + .004), (.038, ZC_), (.031, ZC_), (.030, ZC_ + .022), (.001, ZC_ + .022)], BRONZE, (XP, YP, 0), 'z', 36), cy('emb_1', YP + .012, 1.746, XP - .062, XP - .030, .0125, BRONZE, axe='x'), cy('emb_2', XP - .010, 1.746, YP + .030, YP + .064, .0125, BRONZE, axe='y'))
mob['couvercle'] = [tournee('couv', [(.001, 0), (.040, 0), (.041, -.001), (.041, -.003), (.040, -.004), (.001, -.004)], BRONZE, (0, 0, 0), 'z', 36), *[v for k in range(6) for v in vis(.034 * math.cos(1.047 * k + .5), .034 * math.sin(1.047 * k + .5), -.004, .0036)]]; plan['couvercle'] = [XP, YP, ZC_ - .0002]
def turbine(ailes):
    L = [tournee('moyeu', [(.001, -.004), (.006, -.004), (.0062, -.002), (.0115, -.002), (.0118, .016), (.001, .016)], GOMME, (0, 0, 0), 'z', 20), tournee('axe_t', [(.0055, -.0045), (.001, -.0048)], INOX, (0, 0, 0), 'z', 14)]
    for k in range(6):
        l = ailes[k % len(ailes)]
        if l <= 0: continue
        a = 1.047 * k; pt = lambda r_, w: (r_ * math.cos(a + .35 * (r_ / .029) ** 2) - w * math.sin(a), r_ * math.sin(a + .35 * (r_ / .029) ** 2) + w * math.cos(a)); c = [pt(.010 + (l - .010) * i / 4, .0016) for i in range(5)] + [pt(l + .001, .0026), pt(l + .001, -.0026)] + [pt(.010 + (l - .010) * i / 4, -.0016) for i in range(4, -1, -1)]; L.append(lame('ailette', c, -.002, .016, GOMME))
    return L
mob['turb_ok'], mob['turb_us'], mob['turb_mo'] = turbine([.0288]), turbine([.0288, .018, .0288, 0, .0215, .0288]), turbine([0]); [plan.__setitem__(k, [XP, YP, ZC_ + .004]) for k in ('turb_ok', 'turb_us', 'turb_mo')]
# ---------- échangeur et collecteur d'échappement, à gauche ; coude d'échappement humide ----------
ajoute(cy('echangeur', -.192, .150, 1.835, 2.330, .056, PEINT, .008, 34), cy('bout_e1', -.192, .150, 1.808, 1.846, .0595, GOMME, .008, 34), cy('bout_e2', -.192, .150, 2.322, 2.360, .0595, GOMME, .008, 34), *collier((-.192, .150, 1.830), .0600, 'z'), *collier((-.192, .150, 2.338), .0600, 'z'), bloc('collecteur', -.175, -.120, .105, .195, 1.86, 2.30, PEINT, .012, 3))
ajoute(tournee('goulot', [(.024, .195), (.024, .222), (.001, .222)], ALU, (-.192, 0, 1.900), 'y', 24), tournee('bouchon_r', [(.031, .220), (.032, .224), (.032, .232), (.024, .238), (.010, .240), (.001, .240)], INOX, (-.192, 0, 1.900), 'y', 26), bloc('oreille', -.232, -.152, .228, .235, 1.892, 1.908, INOX, .002, 2))
ajoute(*tuyau([(-.192, .150, 2.36), (-.192, .150, 2.43), (-.215, .02, 2.47), (-.235, -.18, 2.50), (-.26, -.30, 2.62)], .034, colliers=(((-.192, .150, 2.385), 'z'),), coin=.09))
# ---------- injection à droite : pompe, trois tubes d'acier vers les injecteurs, filtre à gazole du moteur, démarreur ----------
ajoute(bloc('pompe_i', .150, .205, -.045, .040, 1.93, 2.09, ALU, .008, 3), bloc('regul', .150, .200, -.085, -.035, 1.90, 2.12, PEINT, .010, 3))
for i in range(3):
    z = 1.965 + .045 * i; zi_ = 1.90 + .165 * i; ajoute(cy('raccord', .182, z, .040, .058, .0075, INOX, .001, 6, 'y'), cy('injecteur', .098, zi_, .232, .286, .0105, ALU, .002, 16, 'y'), cy('ecrou_i', .098, zi_, .286, .298, .009, INOX, .001, 6, 'y'), tige('tube_i', [(.182, .056, z), (.182, .125 + .018 * i, z), (.172, .240, (z + zi_) / 2), (.150, .318, zi_), (.098, .318, zi_), (.098, .294, zi_)], .0032, INOX, 8, .025, 5))
ajoute(tournee('filtre_m', [(.030, -.012), (.034, -.016), (.034, -.090), (.028, -.100), (.001, -.102)], simple('filtre', (.70, .70, .68), .35), (.196, .035, 1.862), 'y', 28), cy('tete_f', .196, 1.862, .020, .042, .036, ALU, .004, 28, 'y'), cy('purge_m', .196, 1.862, .042, .054, .008, INOX, .001, 6, 'y'))
ajoute(cy('demarreur', .190, -.125, 2.13, 2.34, .043, NOIR, .006, 28), cy('solenoide', .175, -.060, 2.20, 2.32, .024, ALU, .004, 22), *tuyau([(.205, -.09, 2.14), (.235, -.10, 2.05), (.250, -.23, 1.95), (.262, -.36, 1.80), (.262, -.40, 1.66)], .0085, ROUGE_, coin=.05, K=10), *tuyau([(.150, -.12, 2.12), (.225, -.17, 2.05), (.240, -.28, 1.93), (.246, -.385, 1.80), (.246, -.405, 1.66)], .0085, GOMME, coin=.05, K=10))
# jauge à huile : le tube, puis la tige avec son anneau jaune
ajoute(cy('tube_j', .146, 1.832, -.150, .105, .0062, INOX, .001, 12, 'y')); plan['jauge'] = [.146, .106, 1.832]
mob['jauge'] = [tige('tige_j', [(0, .004, 0), (0, -.30, 0)], .0022, INOX, 8), tournee('bouchon_j', [(.0095, .000), (.0095, .012), (.005, .016), (.001, .016)], JAUNE, (0, 0, 0), 'y', 16), tige('anneau_j', [(.019 * math.sin(a), .034 - .019 * math.cos(a), 0) for a in [2 * math.pi * k / 18 for k in range(19)]], .0034, JAUNE, 8), bloc('plat_j', -.0036, .0036, -.300, -.222, -.0009, .0009, INOX, .0005, 1), *[bloc('trait_j', -.0038, .0038, y, y + .0014, -.0011, .0011, NOIR, 0) for y in (-.284, -.244)]]
mob['huile'] = [bloc('huile', -.0038, .0038, 0, 1, -.0011, .0011, simple('huile', (.040, .017, .004), .06), 0)]; plan['huile'] = [0, -.300, 0]
# ---------- à gauche, l'eau de mer : vanne en bronze sur la coque, filtre à couvercle, tuyaux ----------
XV, ZV_ = -.222, 1.668
ajoute(tournee('passe', [(.036, Y0 + .001), (.036, Y0 + .012), (.024, Y0 + .018), (.021, Y0 + .030), (.021, -.345), (.029, -.342), (.029, -.292), (.021, -.289), (.0165, -.262), (.0165, -.238), (.001, -.238)], BRONZE, (XV, 0, ZV_), 'y', 26, 30), cy('tige_v', XV, -.317, ZV_ - .040, ZV_ - .020, .009, BRONZE, .001, 14)); plan['lev_v'] = [XV, -.317, ZV_ - .040]
mob['lev_v'] = [cy('moyeu_v', 0, 0, -.006, .004, .013, INOX, .001, 18), bloc('lame_v', -.0085, .0085, 0, .115, -.0045, -.0015, INOX, .001, 1), bloc('main_v', -.0125, .0125, .040, .128, -.0085, .0015, BLEU, .004, 3), *vis(0, 0, -.006, .006)]
XF, YF, ZF_ = -.222, .235, 1.690; plan['eau'] = [XF, YF + .004, ZF_]
ajoute(tournee('tete_f2', [(.030, .100), (.052, .102), (.054, .108), (.054, .128), (.050, .134), (.020, .136), (.018, .146), (.001, .147)], NOIR, (XF, YF, ZF_), 'y', 32), tournee('socle_f', [(.001, -.012), (.044, -.012), (.048, -.006), (.048, .004), (.001, .004)], NOIR, (XF, YF, ZF_), 'y', 32), bloc('patte_f', -XB + .13, XF - .03, YF + .105, YF + .128, ZF_ - .02, ZF_ + .02, NOIR, .003, 2), *[tige('panier', [(XF + .026 * math.cos(a), YF + .010, ZF_ + .026 * math.sin(a)), (XF + .026 * math.cos(a), YF + .100, ZF_ + .026 * math.sin(a))], .0009, INOX, 4) for a in [2 * math.pi * k / 16 for k in range(16)]], *[tournee('cercle', [(.0255, h), (.027, h), (.027, h + .0015), (.0255, h + .0015)], INOX, (XF, YF, ZF_), 'y', 20) for h in (.012, .038, .064, .090)])
verres = [tournee('bol', [(.0445, .004), (.0455, .010), (.0455, .100), (.0445, .102)], simple('verre', (.8, .9, .9), .05), (XF, YF, ZF_), 'y', 34)]; mob['eau'] = [tournee('eau', [(.001, 0), (.0435, 0), (.0435, 1), (.001, 1)], simple('eau', (.10, .22, .22), .05), (0, 0, 0), 'y', 28)]
ajoute(*tuyau([(XV, -.262, ZV_), (XV - .014, -.02, ZV_ + .016), (XV, .226, ZF_)], .0195, colliers=(((XV, -.250, ZV_), 'y'), ((XV, -.232, ZV_), 'y')), coin=.05), *tuyau([(XF + .050, YF + .116, ZF_), (XF + .100, YF + .116, ZF_), (XF + .108, YF - .06, ZF_ + .02), (XP - .066, YP + .07, 1.72), (XP - .080, YP + .012, 1.746), (XP - .045, YP + .012, 1.746)], .0155, colliers=(((XP - .050, YP + .012, 1.746), 'x'), ((XF + .066, YF + .116, ZF_), 'x')), coin=.035), *tuyau([(XP - .010, YP + .050, 1.746), (XP - .010, YP + .115, 1.746), (XP - .045, .100, 1.775), (-.192, .118, 1.80), (-.192, .140, 1.815)], .0150, colliers=(((XP - .010, YP + .056, 1.746), 'y'),), coin=.04))
# ---------- à droite, le gazole : robinet à levier jaune, filtre décanteur à bol transparent ----------
XG, YG, ZG = .225, .235, 1.690; plan['gaz'] = [XG, YG + .005, ZG]
ajoute(tournee('tete_g', [(.030, .098), (.043, .100), (.045, .106), (.045, .146), (.040, .152), (.012, .154), (.012, .160), (.001, .160)], ALU, (XG, YG, ZG), 'y', 30), tournee('cartouche', [(.026, .030), (.030, .034), (.030, .098), (.026, .099)], simple('cartouche', (.72, .66, .50), .8), (XG, YG, ZG), 'y', 24), tournee('fond_g', [(.004, -.022), (.012, -.020), (.034, -.006), (.036, .000), (.036, .005), (.001, .005)], NOIR, (XG, YG, ZG), 'y', 28), cy('robinet_p', XG, ZG, YG - .040, YG - .020, .006, LAITON, .001, 10, 'y'), bloc('patte_g', XG + .03, XB - .13, YG + .110, YG + .140, ZG - .02, ZG + .02, ALU, .003, 2)); plan['poire'] = [XG, YG + .160, ZG]
mob['poire'] = [tournee('poire', [(.0085, 0), (.0085, .006), (.014, .009), (.0145, .022), (.011, .028), (.001, .029)], NOIR, (0, 0, 0), 'y', 20)]
verres.append(tournee('bol_g', [(.0365, .004), (.0380, .012), (.0380, .092), (.0365, .098)], simple('verre', (.8, .9, .9), .05), (XG, YG, ZG), 'y', 32)); mob['gaz'] = [tournee('gaz', [(.001, 0), (.0355, 0), (.0355, 1), (.001, 1)], simple('gazole', (.62, .30, .05), .05), (0, 0, 0), 'y', 26)]
YR = .515; ajoute(bloc('corps_r', XG - .016, XG + .016, YR - .024, YR + .024, ZG - .014, ZG + .014, LAITON, .003, 2), cy('axe_r', XG, YR, ZG - .024, ZG - .012, .007, LAITON, .001, 12), *tuyau([(XG, .70, ZG), (XG, YR + .026, ZG)], .0065, CUIVRE), *tuyau([(XG, YR - .024, ZG), (XG, YR - .070, ZG), (XG - .030, .400, ZG - .002), (XG - .066, .372, ZG), (XG - .040, YG + .126, ZG)], .0065, GOMME, colliers=(((XG, YR - .036, ZG), 'y'),), coin=.02, K=10), *tuyau([(XG - .044, YG + .118, ZG + .012), (XG - .085, YG + .110, ZG + .03), (XG - .060, .12, 1.80), (.190, .060, 1.845), (.196, .034, 1.86)], .0060, GOMME, coin=.03, K=10)); plan['lev_g'] = [XG, YR, ZG - .024]
mob['lev_g'] = [cy('moyeu_g', 0, 0, -.005, .002, .010, INOX, .001, 16), bloc('main_g', -.0085, .0085, -.006, .072, -.0075, -.0025, JAUNE, .003, 2), *vis(0, 0, -.0075, .004)]
# ---------- vase d'expansion, faisceau électrique, filtre à air, supports ----------
ajoute(bloc('vase', -.275, -.165, .44, .57, 1.70, 1.80, simple('vase', (.72, .74, .72), .4), .014, 3), cy('bouchon_x', -.245, 1.75, .568, .588, .018, BLEU, .003, 18, 'y'), *tuyau([(-.192, .230, 1.93), (-.150, .30, 1.90), (-.150, .40, 1.80), (-.182, .43, 1.76), (-.182, .445, 1.75)], .0045, GOMME, coin=.04, K=8))
ajoute(bloc('filtre_air', .055, .215, .335, .425, 2.06, 2.30, NOIR, .022, 4), *tuyau([(.05, .27, 2.20), (.05, .33, 2.20), (.09, .37, 2.20)], .024, coin=.03), *tuyau([(.246, .60, 1.72), (.250, .30, 1.78), (.140, .262, 1.82), (.128, .255, 2.20), (.205, -.02, 2.25)], .0095, NOIR, coin=.05, K=10), *tuyau([(.205, .10, 1.895), (.215, .22, 1.90), (.150, .262, 1.90)], .006, NOIR, coin=.04, K=8))
for s in (-1, 1):
    for z in (1.90, 2.38): ajoute(bloc('patte_m', min(s * .13, s * .235), max(s * .13, s * .235), -.170, -.158, z - .035, z + .035, PEINT, .003, 2), tournee('silent', [(.030, -.235), (.030, -.212), (.020, -.200), (.020, -.180), (.016, -.172), (.001, -.172)], GOMME, (s * .205, 0, z), 'y', 22), tournee('tige_s', [(.0085, -.172), (.0085, -.128), (.001, -.127)], INOX, (s * .205, 0, z), 'y', 12), tournee('ecrou_s', [(.015, -.158), (.015, -.146), (.001, -.146)], INOX, (s * .205, 0, z), 'y', 6, 20))
for s in (-1, 1):                                                               # coutures des plaques de mousse
    for z in (2.05, 2.30, 2.55): ajoute(bloc('couture', s * XB - .002, s * XB + .002, Y0, YP_, z - .003, z + .003, NOIR, 0))
    ajoute(bloc('couture', s * XB - .002, s * XB + .002, .138, .144, ZV, ZR, NOIR, 0), bloc('couture', s * XA - .002, s * XA + .002, .138, .144, Z0, ZV, NOIR, 0))
# ---------- sortie ----------
def sale(me):
    """Quinze ans de service : un voile gras vers le bas, des taches, un peu de rouille près de l'échappement."""
    from mathutils import noise; k = np.ones((len(me.vertices), 3), np.float32)
    for i, v in enumerate(me.vertices): n = noise.noise(v.co * 14) * .5 + noise.noise(v.co * 43) * .5; bas = min(1, max(0, (.02 - v.co.z) / .30)); d = 1 - .30 * max(0, n + .15) - .22 * bas * (1 + n); k[i] = (d, d * (1 - .03 * bas), d * (1 - .09 * bas - .05 * max(0, n)))
    return k
def poser(k):
    for o in mob[k]: o.location = P(*plan[k])
if __name__ == '__main__':
    print('triangles', sum(len(p.vertices) - 2 for o in [*fixes, *verres, *[q for L in mob.values() for q in L]] for p in o.data.polygons))
    if IMG:
        for k in mob:
            poser(k)
            if k in ('huile', 'turb_us', 'turb_mo', 'eau', 'gaz'): [setattr(o, 'hide_render', True) for o in mob[k]]
        for o in verres: o.hide_render = True
        sc = bpy.context.scene
        for q, e in (((-.25, .75, 1.0), 9), ((.3, .5, .9), 6)): l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = .25; o = bpy.data.objects.new('l', l); o.location = P(*q); o.rotation_euler = (Vector(P(0, .05, 1.8)) - Vector(P(*q))).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(o)
        rendre(IMG, [((0, .62, .72), (0, .12, 1.75)), ((-.12, .30, 1.15), (-.16, .02, 1.75)), ((.14, .45, 1.15), (.19, .22, 1.75)), ((0, .15, 1.2), (.03, .03, 1.75))], (760, 560), 24, 20); sys.exit()
    fx = reunir(fixes, 'moteur'); vr = reunir(verres, 'verres'); ms = [reunir(L, k) for k, L in mob.items()]; tous = [fx, *ms]
    for k, o in zip(mob, ms): o.location = P(*plan[k])
    bpy.context.view_layer.update(); vr.hide_render = True; sc = cycles(48); sc.render.bake.target = 'VERTEX_COLORS'; sc.render.bake.use_selected_to_active = False; mo = sc.world or bpy.data.worlds.new('m'); sc.world = mo; mo.light_settings.distance = .30
    for k, o in zip(['', *mob], tous):                                          # l'ombre des creux, multipliée à la couleur
        if k in ('huile', 'eau', 'gaz', 'turb_us', 'turb_mo'): continue
        for m, q in zip(mob, ms): q.hide_render = m in ('huile', 'eau', 'gaz', 'turb_us', 'turb_mo') or k.startswith('turb') and m == 'couvercle'
        me = o.data; at = me.color_attributes.new('AO', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = at; choisir([o]); bpy.ops.object.bake(type='AO'); n = len(me.vertices); a = np.empty(n * 4, np.float32); c = np.empty(n * 4, np.float32); me.color_attributes['AO'].data.foreach_get('color', a); me.color_attributes['Col'].data.foreach_get('color', c); c = c.reshape(-1, 4); c[:, :3] *= (.10 + .90 * a.reshape(-1, 4)[:, :1]) * sale(me); me.color_attributes['Col'].data.foreach_set('color', c.ravel()); me.color_attributes.remove(me.color_attributes['AO']); me.color_attributes.active_color = me.color_attributes['Col']
    for o in ms: o.location = (0, 0, 0)
    fx['plan'] = json.dumps({k: [round(x, 4) for x in v] for k, v in plan.items()}); exporter([fx, vr, *ms], os.path.join(SORTIES, 'moteur.glb'))
