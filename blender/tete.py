"""Têtes de mât, girouette et chaise de mât : ce qu'on ne voit que de là-haut. python3 blender/tete.py [rendu.jpg [bateau]] -> blender/sorties/tete.glb
tete_<bateau> : caisse à réas, axes, feu, antenne, bras d'anémomètre ; origine à l'axe du mât, au sommet (masts.h de src/phys.js).
tete_<bateau>_gv : le bout de drisse qui passe sur son réa (absent quand elle a cassé). d_gv, d_bal, d_av, d_av2 : là où chaque bout quitte son réa.
fleche : la girouette, tourne autour de y. coupes et volet : l'anémomètre, posés au point « anemo ». chaise : la chaise, origine au milieu du siège ; anneau : là où se noue la drisse.
moignon, pele, glene, souris : la drisse cassée, la drisse usée, la drisse neuve lovée, le lest et son filin."""
import sys, os, math, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils import *
tube0 = tube
def tube(nom, C, r, K, tuile):                                                    # un tracé qui part à la verticale n'a pas de travers : on le penche d'un cheveu
    C = list(C); d = C[1] - C[0]
    if math.hypot(d.x, d.y) < 1e-4: C[0] = C[0] + Vector((2e-4, 0, 0))
    return tube0(nom, C, r, K, tuile)
vide(); ARG = sys.argv[1:]; random.seed(7)
ALU, INOX, NOIR, CARBONE, VERNIS = Matiere('alu', (.62, .635, .645), .36, 1.).m, Matiere('inox', (.76, .765, .77), .16, 1.).m, simple('noir', (.012, .012, .013), .55), simple('carbone', (.012, .013, .015), .3), simple('vernis', (.42, .20, .06), .2)
GEL, ROUGE, CORDE, BOSSE, TOILE, SAC, CUIR = simple('gelcoat', (.76, .745, .70), .24), simple('rouge', (.45, .02, .012), .3), simple('corde', (.62, .58, .46), .85), simple('bosse', (.03, .15, .32), .85), simple('toile', (.012, .055, .14), .9), simple('sac', (.40, .41, .41), .85), simple('cuir', (.07, .035, .018), .75)
objs, pieces = [], []
def add(*o): pieces.extend(o); return o[0]
def finir(nom, **u):
    o = assembler(list(pieces), nom); pieces.clear(); objs.append(o)
    for k, v in u.items(): o[k] = [round(float(q), 4) for q in v]
    while nom != 'chaise' and o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])      # seule la toile de la chaise a un relief : le reste s'en passe, le fichier est deux fois plus léger
    return o
def cercle(z, y, r, n=20): return [(z + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
def enveloppe(pts):
    """Enveloppe convexe, dans le sens direct."""
    pts = sorted(set((round(a, 5), round(b, 5)) for a, b in pts)); cr = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    def moitie(L):
        h = []
        for p in L:
            while len(h) > 1 and cr(h[-2], h[-1], p) <= 1e-9: h.pop()
            h.append(p)
        return h[:-1]
    return moitie(pts) + moitie(pts[::-1])
def tole(contour, x0, x1, mat, b=.0012):
    """Plaque découpée au contour (z, y), de x0 à x1, arêtes cassées."""
    n = len(contour); C = [Vector(c) for c in contour]; N = []
    for i in range(n): d = (C[(i + 1) % n] - C[i - 1]).normalized(); N.append(Vector((d.y, -d.x)))
    r = lambda e: [C[i] - N[i] * e for i in range(n)]; return anneaux('tole', [[P(x, q.y, q.x) for q in r(e)] for x, e in ((x0, b), (x0 + b, 0), (x1 - b, 0), (x1, b))], mat, 40)
def corde(pts, r, mat, K=8, coins=.02, n=5):
    """Tige coudée ; un point aligné avec ses voisins ne fait pas de coude."""
    q = [Vector(p) for p in pts]; L = [q[0]]
    for b, c in zip(q[1:], q[2:]):
        if (b - L[-1]).angle(c - b) > .02: L.append(b)
    L.append(q[-1]); L[0] = L[0] + Vector((2e-4 if (L[1] - L[0]).xz.length < 1e-4 else 0, 0, 0)); return tige('bout', [tuple(p) for p in L], r, mat, K, coins, n)
def boulon(x, y, z, s, r=.007, tete='hex'):
    """Tête de boulon sur une joue, du côté s."""
    n = 6 if tete == 'hex' else 16; h = r * .75; o = tournee('boulon', [(r * 1.55, 0), (r * 1.55, .0012), (r, .0013), (r, h), (r * .82, h * 1.15), (0, h * 1.15)], INOX, (0, 0, 0), 'x', n * 2 if n > 6 else 12, 30); o.data.transform(Matrix.Translation(P(x, y, z)) @ (Matrix.Rotation(math.pi, 4, 'Z') if s < 0 else Matrix.Identity(4))); return o
def rea(x, y, z, r, l, mat=NOIR, n=30):
    """Réa à gorge, centré en x, large de l."""
    g = l * .36; return tournee('rea', [(r * .2, -l / 2), (r * .78, -l / 2), (r * .80, -l / 2 + .001), (r * .97, -l / 2 + .001), (r, -l / 2 + .0022), (r - g * .75, -g * .42), (r - g, 0), (r - g * .75, g * .42), (r, l / 2 - .0022), (r * .97, l / 2 - .001), (r * .80, l / 2 - .001), (r * .78, l / 2), (r * .2, l / 2)], mat, (x, y, z), 'x', n, 45)
def gousset(x, y0, y1, z0, z1, e, mat): return boite('gousset', x - e / 2, x + e / 2, y0, y1, z0, z1, mat, .001, 1)

def feu(y, z, k=1.):
    """Feu tricolore et de mouillage : embase noire, lentille cannelée, chapeau."""
    add(tournee('embase', [(.020 * k, 0), (.031 * k, .001), (.033 * k, .004), (.033 * k, .016), (.030 * k, .020), (0, .020)], NOIR, (0, y, z), 'y', 28))
    L = [(.0255 * k, .020)] + [q for i in range(9) for q in ((.0275 * k, .0225 + i * .0056), (.0262 * k, .0253 + i * .0056))] + [(.0255 * k, .072)]; add(tournee('lentille', L, GEL, (0, y, z), 'y', 28, 20))
    add(tournee('chapeau', [(.0265 * k, .071), (.031 * k, .072), (.032 * k, .075), (.029 * k, .082), (.017 * k, .087), (0, .088)], NOIR, (0, y, z), 'y', 28))
    for a in range(3): t = 2.09 * a + .4; add(tournee('vis', [(.0032, .018), (.0032, .0215), (0, .0215)], INOX, (.0295 * k * math.cos(t), y, z + .0295 * k * math.sin(t)), 'y', 8))
def antenne(x, y, z, h=.95):
    add(boite('patte', min(x, x * .55), max(x, x * .55), y - .004, y, z - .018, z + .018, INOX, .001, 1), boite('patte', x - .002 if x > 0 else x, x if x > 0 else x + .002, y - .05, y, z - .018, z + .018, INOX, .0008, 1))
    add(tournee('ferrule', [(.013, 0), (.0155, .002), (.0155, .012), (.012, .016), (.0115, .030), (.0105, .110), (.0070, .124), (.0036, .150), (.0024, .152)], NOIR, (x, y, z), 'y', 14)); add(objet('fouet', tube('fouet', [Vector(P(x + .012 * (i / 8) ** 2, y + .15 + (h - .15) * i / 8, z + .02 * (i / 8) ** 2)) for i in range(9)], .0012, 6, .1), INOX)); add(tournee('boule', [(0, -.003), (.0026, -.0015), (.0026, .0015), (0, .003)], INOX, (x + .012, y + h, z + .02), 'y', 8))
    add(corde([(x, y - .006, z), (x, y - .035, z + .004), (x * .9, y - .075, z + .010), (x * .7, y - .13, z + .012)], .0032, NOIR, 6))      # le câble coaxial rentre dans le mât
def bras(y0, z0, y1, z1, mat=NOIR):
    """Bras de l'anémomètre : il se détache du mât pour prendre un vent propre."""
    add(corde([(0, y0, z0), (0, lerp(y0, y1, .25), lerp(z0, z1, .35)), (0, y1, lerp(z0, z1, .9)), (0, y1, z1)], .0085, mat, 10, .10, 6)); add(tournee('manchon', [(.0095, -.02), (.0125, -.018), (.0125, .018), (.0095, .02)], INOX, (0, y1, lerp(z0, z1, .80)), 'z', 14))
    add(tournee('corps', [(0, -.046), (.0135, -.046), (.0165, -.040), (.0165, -.010), (.0145, .004), (.0145, .030), (.010, .040), (.0035, .044), (.0035, .060), (0, .060)], NOIR, (0, y1, z1), 'y', 20)); return (0, y1, z1)

def tete(ID, A, B, mat, y0, y1, k, hv, course=False):
    """Caisse à réas par-dessus la poutre pleine déjà modelée dans mat.py (demi-largeur .45 B, de y0 à y1, de -1,8 A à 2 A)."""
    xi = max(B * .45 + .0008, .0265 * k); e = .005 * k; r = .042 * k; yc = (y0 + y1) / 2 + (.012 if not course else .02); zf, za = -1.8 * A - .058 * k, 2 * A + .060 * k; l = xi - .0022
    C = enveloppe(cercle(zf, yc, r * 1.06) + cercle(za, yc, r * 1.06) + cercle(-.13 * k, yc + r * 1.25, .012) + cercle(.13 * k, yc + r * 1.25, .012) + cercle(-A * .7, y0 - .025, .014) + cercle(A * .7, y0 - .025, .014)); haut = yc + r * 1.25 + .012
    for s in (-1, 1):
        x = s * xi; add(tole(C, min(x, x + s * e), max(x, x + s * e), mat))
        for z in (zf, za): add(boulon(s * (xi + e), yc, z, s, .0085 * k))
        for z, y in ((-A * .72, y0 - .012), (A * .72, y0 - .012), (-A * .9, yc + r * .72), (A * .9, yc + r * .72), (0, yc)): add(boulon(s * (xi + e), y, z, s, .0052 * k))
        add(tournee('goupille', [(.0045 * k, -.0008), (.0056 * k, 0), (.0045 * k, .0008), (.0036 * k, 0), (.0045 * k, -.0008)], INOX, (s * (xi + e + .006 * k), yc - .012 * k, za), 'x', 10))
    for z in (zf, za):
        for s in (-1, 1): add(rea(s * (l / 2 + .0008), yc, z, r, l - .001))
        add(boite('cloison', -.0009, .0009, yc - r * .7, yc + r * .8, z - r * .8, z + r * .8, INOX, 0), tournee('axe', [(.0065 * k, -xi - e), (.0065 * k, xi + e)], INOX, (0, yc, z), 'x', 12))
    ec = lambda z, d, s, bas, r_: [(s * (l / 2 + .0008), yc + r + r_ * .55 + .006 * k, z - d * .085 * k), (s * (l / 2 + .0008), yc + r + r_ * .55, z - d * .028 * k)] + [(s * (l / 2 + .0008), yc + (r + r_ * .55) * math.cos(a), z + d * (r + r_ * .55) * math.sin(a)) for a in [math.pi / 2 * i / 7 for i in range(8)]] + [(s * (l / 2 + .0008), yc - bas, z + d * (r + r_ * .55))]
    fin = lambda z, d, s, bas, r_: (s * (l / 2 + .0008), yc - bas, z + d * (r + r_ * .55)); rb = .0055 * min(1.3, k); brin = lambda *a, m: objet('bout', tube('bout', bouts([Vector(P(*p)) for p in ec(*a)]), a[-1], 9, .1), m)
    add(brin(za, 1, 1, .11 * k, rb * .82, m=CORDE), brin(zf, -1, -1, .11 * k, rb, m=BOSSE), brin(zf, -1, 1, .11 * k, rb, m=CORDE))
    add(boite('platine', -xi - e, xi + e, haut - .002, haut + .003, -.20 * k, .17 * k, mat, .0015, 1)); feu(haut + .003, -.125 * k, min(1.25, k)); u = {}
    if hv: add(tournee('pied', [(.018, 0), (.018, .004), (.010, .007), (.0072, .016), (.0072, hv - haut - .014), (.0042, hv - haut - .012), (.0036, hv - haut), (0, hv - haut + .002)], NOIR, (0, haut + .003, 0), 'y', 14)); repere(hv - .045)
    antenne(-(xi + e + .022), haut - .004, .10 * k, .95 if not course else 1.15); an = bras(yc + .035 * k, zf - .02 * k, haut + .13, zf - (.40 if not course else .75), CARBONE if course else NOIR); add(corde([(xi * .4, yc + .030 * k, zf + .01), (.008, yc + .050 * k, zf - .05), (.0095, lerp(yc, haut + .13, .5), zf - .12)], .0028, NOIR, 6))
    finir('tete_' + ID, d_bal=fin(za, 1, 1, .11 * k, rb * .82), d_gv=fin(za, 1, -1, .11 * k, rb), d_av=fin(zf, -1, -1, .11 * k, rb), d_av2=fin(zf, -1, 1, .11 * k, rb), anemo=an, haut=[haut], rea=[-(l / 2), yc, za], feu=[0, haut + .05, -.125 * k])
    add(brin(za, 1, -1, .11 * k, rb, m=CORDE)); finir(f'tete_{ID}_gv')
def repere(y):
    """Deux bras fixes à plaquettes : l'angle du près de chaque bord, à lire sous la flèche."""
    for s in (-1, 1):
        a = s * math.radians(32); d = (math.sin(a), math.cos(a)); add(corde([(0, y, 0), (d[0] * .12, y, d[1] * .12), (d[0] * .235, y, d[1] * .235)], .0024, NOIR, 6)); o = boite('plaquette', -.017, .017, y - .001, y + .001, -.017, .017, ROUGE, .0005, 1); o.data.transform(Matrix.Translation(P(d[0] * .25, 0, d[1] * .25)) @ Matrix.Rotation(a, 4, 'Z')); add(o)
    add(tournee('noix', [(.0072, -.008), (.0105, -.006), (.0105, .006), (.0072, .008)], NOIR, (0, y, 0), 'y', 12))

def poulie(x, y, z, k=1.):
    """Poulie en bois à estrope, pendue à sa manille : joues bombées, réa de bronze."""
    for s in (-1, 1): o = tournee('joue', [(0, .012), (.026, .0115), (.038, .008), (.043, 0), (.040, -.004), (0, -.004)], VERNIS, (0, 0, 0), 'x', 24); o.data.transform(Matrix.Diagonal((1, .82, 1.25, 1)).to_4x4()); o.data.transform(Matrix.Translation(P(s * .015, 0, 0)) @ (Matrix.Rotation(math.pi, 4, 'Z') if s < 0 else Matrix.Identity(4))); o.data.transform(Matrix.Scale(k, 4)); o.data.transform(Matrix.Translation(P(x, y, z))); add(tourner(o, lambda f, c=P(x + s * .018 * k, y, z): f.normal.dot(f.calc_center_median() - c)))
    add(rea(x, y, z, .030 * k, .014 * k, INOX, 24), tournee('axe', [(0, -.030 * k), (.006 * k, -.030 * k), (.006 * k, .030 * k), (0, .030 * k)], INOX, (x, y, z), 'x', 10), corde([(x - .012 * k, y + .050 * k, z), (x - .012 * k, y + .082 * k, z), (x + .012 * k, y + .082 * k, z), (x + .012 * k, y + .050 * k, z)], .0045 * k, INOX, 8, .010 * k))
def tete_bois(ID, r, hv):
    """Goélette : mât plein, pomme dorée. Un capelage de fer cerclé porte trois poulies."""
    yb = -.30; add(tournee('cercle', [(r - .004, yb - .040), (r + .009, yb - .036), (r + .009, yb + .036), (r - .004, yb + .040)], INOX, (0, 0, 0), 'y', 30))
    D = {}; k = 1.25
    for nom, a in (('d_gv', 0), ('d_bal', math.radians(48)), ('d_av', math.pi), ('d_av2', math.radians(220))):
        d = (math.sin(a), math.cos(a)); o = boite('oeil', -.005, .005, yb - .016, yb + .016, r + .004, r + .052, INOX, .003, 1); o.data.transform(Matrix.Rotation(a, 4, 'Z')); add(o); q = r + .042; add(corde([(d[0] * q, yb + .004, d[1] * q), (d[0] * (q + .010), yb - .018, d[1] * (q + .010)), (d[0] * q, yb - .034, d[1] * q)], .0045, INOX, 8, .006))
        x, z, y = d[0] * q, d[1] * q, yb - .034 - .082 * k; poulie(x, y, z, k); m = BOSSE if nom == 'd_av' else CORDE; rb = .0068; R = .030 * k + rb * .5; sz = 1 if abs(a) < 1.6 else -1; f = (x, y - .16, z + sz * R); P_ = [(x, y - .30, z - sz * R), (x, y, z - sz * R)] + [(x, y + R * math.sin(t), z - sz * R * math.cos(t)) for t in [math.pi * i / 9 for i in range(1, 9)]] + [(x, y, z + sz * R), f]; b = objet('bout', tube('bout', [Vector(P(*p)) for p in P_], rb, 9, .1), m); D[nom] = f
        if nom == 'd_gv': gv = b; D['rea'] = (x, y, z)
        else: add(b)
    feu(.19, 0, 1.0); add(tournee('pied', [(.018, 0), (.018, .004), (.0072, .010), (.0072, hv - .30), (.0036, hv - .28), (0, hv - .28)], NOIR, (0, .28, 0), 'y', 14)); repere(hv - .045); antenne(-(r * 1.35 + .034), .02, .02); finir('tete_' + ID, feu=[0, .24, 0], haut=[.19], **D); add(gv); finir(f'tete_{ID}_gv')

tete('croiseur', .095, .0575, ALU, .06, .15, 1., .39)
tete('ketch', .112, .070, ALU, .06, .15, 1.12, .5325)
tete('catamaran', .145, .090, ALU, .06, .15, 1.36, .525)
tete('imoca', .26, .05, CARBONE, 0, .15, 1.25, .6855, True)
tete('trimaran', .2145, .05, CARBONE, 0, .15, 1.25, .795, True)
tete_bois('goelette', .1325 * .80, .69)

# ---------- girouette mécanique : flèche fine, empennage, contrepoids ; elle se lit du cockpit ----------
add(tournee('moyeu', [(.0042, -.012), (.0085, -.011), (.0095, -.004), (.0095, .006), (.0050, .011), (0, .012)], NOIR, (0, 0, 0), 'y', 14), corde([(0, 0, -.235), (0, .0005, -.05), (0, .0005, .05), (0, 0, .150)], .0030, NOIR, 7), tournee('pointe', [(0, -.275), (.0065, -.243), (.0075, -.236), (.0032, -.226)], ROUGE, (0, 0, 0), 'z', 12))
Q = [(.075, .002), (.110, .034), (.180, .038), (.168, 0), (.180, -.038), (.110, -.034), (.075, -.002)]; add(tole(Q, -.0008, .0008, NOIR, .0003), tole([(.128, .0355), (.180, .038), (.176, .025), (.124, .022)][::-1], -.0014, .0014, ROUGE, .0002), tole([(.128, -.0355), (.124, -.022), (.176, -.025), (.180, -.038)][::-1], -.0014, .0014, ROUGE, .0002)); finir('fleche')
# ---------- anémomètre : trois coupelles qui tournent, un volet qui montre le vent ----------
add(tournee('moyeu', [(.004, -.074), (.0105, -.070), (.0115, -.060), (.0115, -.050), (.004, -.047)], NOIR, (0, 0, 0), 'y', 14))
for i in range(3):
    a = 2 * math.pi * i / 3; L = [corde([(.008, -.060, 0), (.03, -.060, 0), (.046, -.060, 0)], .0021, NOIR, 6), tournee('coupelle', [(0, -.0165), (.010, -.0135), (.0165, -.005), (.0180, .004), (.0165, .0040), (.0150, -.0042), (.0090, -.0120), (0, -.0148)], NOIR, (.060, -.060, 0), 'z', 14, 60)]
    for o in L: o.data.transform(Matrix.Rotation(a, 4, 'Z')); add(o)
finir('coupes')
add(tournee('moyeu', [(.0040, .056), (.0095, .058), (.0095, .068), (.0040, .072)], NOIR, (0, 0, 0), 'y', 12), corde([(0, .064, -.085), (0, .064, -.01), (0, .064, .09)], .0026, NOIR, 6), tournee('contre', [(0, -.106), (.007, -.100), (.007, -.082), (.0026, -.078)], NOIR, (0, .064, 0), 'z', 10), tole([(.060, .066), (.075, .098), (.125, .102), (.118, .040), (.080, .044), (.060, .062)][::-1], -.0009, .0009, NOIR, .0003)); finir('volet')

# ---------- la chaise : planche gainée de toile, dossier, quatre sangles qui montent à l'anneau, poches à outils ----------
W2, ZA, ZR = .225, -.135, .125; AN = (0, .56, -.17); SEGM = 14
def nappe_(nom, R, ep, mat):
    """Toile épaisse : la même nappe des deux côtés, bords fermés. R : rangées de points du jeu."""
    n, m = len(R), len(R[0]); V = [Vector(P(*p)) for r in R for p in r]; f = [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)]; o = objet(nom, maille(nom, V, f), mat, True, 50); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = ep; s.offset = 0; choisir([o]); bpy.ops.object.modifier_apply(modifier='s'); u = o.data.uv_layers.new(name='UVMap')
    for p in o.data.polygons:
        for li, vi in zip(p.loop_indices, p.vertices): q = o.data.vertices[vi].co; a = p.normal; u.data[li].uv = (q.x / .11, q.y / .11) if abs(a.z) > .6 else (q.y / .11, q.z / .11) if abs(a.x) > .6 else (q.x / .11, q.z / .11)
    return o
add(boite('planche', -W2 + .012, W2 - .012, -.012, .010, ZA + .012, ZR - .010, TOILE, .010, 4)); siege = [[(lerp(-W2, W2, i / 16), .013 + .010 * math.sin(math.pi * i / 16) * math.sin(math.pi * j / 8) + (.012 * (abs(i / 8 - 1)) ** 6), lerp(ZA, ZR, j / 8)) for i in range(17)] for j in range(9)]; add(nappe_('assise', siege, .006, TOILE))
def bord(t):
    """Le tour du dossier, d'une hanche à l'autre par derrière. t de -1 à 1."""
    a = t * math.pi / 2; return (W2 * 1.02 * math.copysign(abs(math.sin(a)) ** .72, a), lerp(-.02, ZR + .035, abs(math.cos(a)) ** .60))
dos = []
for j in range(8):
    v = j / 7; r = []
    for i in range(33): t = lerp(-1, 1, i / 32); x, z = bord(t); h = lerp(.115, .245, math.cos(t * math.pi / 2) ** .8); r.append((x * (1 - .05 * v), -.006 + (h + .006) * v, z - .012 * v + .0025 * math.sin(i * 1.15) * math.sin(math.pi * v)))
    dos.append(r)
add(nappe_('dossier', dos, .005, TOILE)); add(objet('ourlet', tube('ourlet', [Vector(P(x, y + .001, z)) for x, y, z in dos[-1]], .0062, 7, .1), SAC))
for s in (-1, 1):
    for z0, zc, l in ((ZA + .030, -.150, .024), (ZR - .02, -.140, .024)):                       # une sangle avant et une arrière de chaque côté, cousues sous la planche
        H = coude([Vector(q) for q in [(s * .002, -.0165, z0), (s * (W2 + .008), -.0150, z0), (s * (W2 + .010), .045, z0), (s * .016, AN[1] - .014, AN[2])]], .018, 6); H = H[:-1] + [H[-2].lerp(H[-1], q) for q in (.25, .5, .75, 1)]; R = []
        for i, q in enumerate(H): d = (H[min(i + 1, len(H) - 1)] - H[max(i - 1, 0)]).normalized(); w = Vector((0, 0, 1)); w = (w - d * w.dot(d)).normalized(); g = l * lerp(1, .62, (i / (len(H) - 1)) ** 3); R.append([tuple(q - w * g), tuple(q), tuple(q + w * g)])
        add(nappe_('sangle', R, .0030, SAC))
    q = Vector((s * (W2 + .010), .045, ZA + .030)).lerp(Vector((s * .016, AN[1] - .014, AN[2])), .24); add(boite('boucle', q.x - .004, q.x + .004, q.y - .013, q.y + .013, q.z - .029, q.z + .029, INOX, .002, 1))
# l'anneau en D, la ceinture, l'entrejambe
add(objet('anneau', tube('anneau', [Vector(P(.036 * math.sin(a) * (1 if math.cos(a) > -.3 else 1.0), AN[1] + .034 * max(-.42, math.cos(a)) + .004, AN[2])) for a in [2 * math.pi * i / 40 for i in range(41)]], .0052, 9, .1), INOX))
cein = [[(W2 * .98 * math.sin(t), .165 + .006 * math.cos(3 * t) + h, -.02 - .215 * math.cos(t)) for t in [math.pi / 2 * lerp(-1, 1, i / 24) for i in range(25)]] for h in (-.020, 0, .020)]; add(nappe_('ceinture', cein, .0028, SAC), boite('fermoir', -.030, .030, .140, .196, -.245, -.231, NOIR, .005, 2), boite('fermoir', -.010, .010, .150, .186, -.2495, -.243, NOIR, .003, 1))
# poches : à droite les outils, à gauche le ruban et les manilles
def poche(s):
    zc, L, H_ = .03, .085, .150; x0 = s * (W2 + .012); prof = [[(x0 + s * (.004 + .045 * math.sin(math.pi * i / 12) ** .55 * lerp(.75, 1, v)), .105 - H_ * (1 - v), zc + L * math.cos(math.pi * i / 12) * -1) for i in range(13)] for v in (0, .06, .3, .6, .9, 1)]; add(nappe_('poche', prof, .004, TOILE)); fond = prof[0]; add(nappe_('fond', [[(x0 + s * .002, .105 - H_, p[2]) for p in fond], fond], .004, TOILE)); add(objet('ourlet', tube('ourlet', [Vector(P(*p)) for p in prof[-1]], .0045, 6, .1), SAC))
for s in (-1, 1): poche(s)
def manche(x, y, z, a, b, mat, r=.0075, L=.13): d = Vector((math.sin(a) * math.cos(b), math.cos(a), math.sin(a) * math.sin(b))); p = Vector((x, y, z)); return [corde([tuple(p), tuple(p + d * L * .5 + Vector((0, 0, .004))), tuple(p + d * L)], r, mat, 9), corde([tuple(p - d * .06), tuple(p - d * .03), tuple(p + d * .004)], r * .55, INOX, 7)]
xp = W2 + .030; add(*manche(xp, .10, .055, .10, .4, ROUGE), *manche(xp + .006, .10, .030, .16, 2.4, ROUGE), *manche(xp - .002, .09, -.022, .12, 5.0, NOIR, .010, .11), *manche(xp + .010, .085, .000, .22, 1.2, CUIR, .0085, .10))
add(tournee('ruban', [(.020, -.012), (.044, -.012), (.046, -.010), (.046, .010), (.044, .012), (.020, .012), (.020, -.012)], NOIR, (-xp, .108, .035), 'x', 26), corde([(-xp, .10, -.03), (-xp - .010, .135, -.03), (-xp, .150, -.03), (-xp + .010, .135, -.03), (-xp, .10, -.03)], .0045, INOX, 8, .008))
# le nœud de chaise est tressé dans le jeu (src/mature.js), pour suivre la drisse ; « anneau » en est le haut
y0 = AN[1] + .03; z0 = AN[2]
for o in pieces: o.data.transform(Matrix.Identity(4))
finir('chaise', anneau=(0, y0 + .26, z0))

# ---------- la drisse : cassée, usée, neuve ----------
def toron(p, d, L, r, n, ouv, mat, tombe=.25):
    for i in range(n): a, b = 2 * math.pi * random.random(), random.random(); q = Vector((math.cos(a) * b, 0, math.sin(a) * b)) * ouv; add(objet('fil', tube('fil', [Vector(P(*(p + (d + q * u) * L * u * .9 - Vector((0, 1, 0)) * tombe * L * u * u))) for u in (0, .35, .7, 1)], r, 4, .1), mat))
B0 = [(0, 0, 0), (.004, .05, .008), (.012, .10, .022), (.026, .135, .040), (.046, .150, .060)]; add(objet('brin', tube('brin', lissage([Vector(P(*p)) for p in B0], 14), .0056, 8, .1), CORDE)); toron(Vector(B0[-1]), Vector((.55, .2, .6)).normalized(), .055, .0009, 16, .8, CORDE, .8); toron(Vector(B0[-1]), Vector((.55, .1, .65)).normalized(), .035, .0013, 9, .5, SAC, .3); finir('moignon')
for y0_, y1_ in ((-.002, .045), (.150, .205)): add(tournee('gaine', [(.0040, y0_), (.0056, y0_ + .002), (.0056, y1_ - .003), (.0050, y1_)], CORDE, (0, 0, 0), 'y', 9))
add(objet('ame', tube('ame', [Vector(P(.0008 * math.sin(i * 1.3), .040 + .115 * i / 9, .0008 * math.cos(i))) for i in range(10)], .0041, 8, .1), SAC))
for i in range(150):                                                              # la gaine s'est ouverte : des fils couchés le long de l'âme, d'autres en l'air, plus serrés près des bords
    bas = i % 2; y = (.044 + .055 * random.random() ** 2) if bas else (.151 - .055 * random.random() ** 2); a = random.random() * 6.28; e = random.random() ** 2; L_ = random.uniform(.010, .030); v = Vector((math.cos(a), 0, math.sin(a))); p = v * .0044 + Vector((0, y, 0)); d = (Vector((0, 1 if bas else -1, 0)) + v * (.12 + 1.5 * e) + Vector((random.uniform(-.4, .4), 0, random.uniform(-.4, .4)))).normalized(); c = Vector((random.uniform(-.3, .3), -.35, random.uniform(-.3, .3)))
    add(objet('fil', tube('fil', [Vector(P(*(p + (d + c * t * e) * t * L_))) for t in (0, .5, 1)], .00055, 3, .1), CORDE))
finir('pele')
C = []
for i in range(9 * 34 + 1): a = i / 34 * 2 * math.pi; k = i / 34; e = .002 * math.sin(i * 1.7); C.append(Vector(P((.085 + .006 * math.sin(k * 2.1)) * math.sin(a), -.20 + (.195 + .010 * math.sin(k * 1.7)) * math.cos(a) + e, .006 * (k - 4) + .010 * math.sin(a * 2 + k) + e)))
add(objet('glene', tube('glene', C, .0056, 5, .1), CORDE)); T_ = [Vector(P(.030 * math.cos(t), -.075 + .010 * i / 11, .036 * math.sin(t))) for i in range(45) for t in [2 * math.pi * i / 11]]; add(objet('tours', tube('tours', T_, .0056, 6, .1), CORDE)); finir('glene')
add(tournee('lest', [(0, -.075), (.0045, -.072), (.0065, -.060), (.0065, -.010), (.004, -.002), (0, 0)], INOX, (0, 0, 0), 'y', 10), objet('filin', tube('filin', [Vector(P(.002 * math.sin(i), i * .05, 0)) for i in range(5)], .0011, 5, .1), GEL)); finir('souris')

tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons)
print({o.name: tri(o) for o in objs}, sum(map(tri, objs)))
if ARG:
    id_ = ARG[1] if len(ARG) > 1 else 'croiseur'; V = {'goelette': [((.75, .15, .95), (0, -.25, 0)), ((.35, -.55, .6), (0, -.42, .05))], 'chaise': [((.55, .75, -.95), (0, .22, -.02)), ((.75, .45, .55), (0, .15, 0))], 'bouts': [((.25, .12, -.45), (0, .02, 0)), ((.3, .1, -.3), (.1, .05, 0))]}.get(id_, [((.95, .55, 1.05), (0, .12, -.05)), ((.42, .02, .75), (0, .08, .18))])
    if id_ == 'bouts':
        for i, n in enumerate(('moignon', 'pele', 'glene', 'souris', 'coupes', 'volet', 'fleche')): bpy.data.objects[n].location = P(-.30 + .10 * i, 0, 0)
    for o in objs: o.hide_render = not (o.name.startswith('tete_' + id_) or o.name == id_ or id_ == 'bouts' and not o.name.startswith(('tete', 'chaise')) or id_ in ('croiseur', 'ketch', 'catamaran', 'imoca', 'trimaran', 'goelette') and o.name in ('fleche', 'coupes', 'volet'))
    if id_ in ('croiseur', 'ketch', 'catamaran', 'imoca', 'trimaran', 'goelette'):
        t = bpy.data.objects['tete_' + id_]; bpy.data.objects['fleche'].location = P(0, {'croiseur': .39, 'ketch': .5325, 'catamaran': .525, 'imoca': .6855, 'trimaran': .795, 'goelette': .69}[id_], 0)
        for n in ('coupes', 'volet'):
            if 'anemo' in t: bpy.data.objects[n].location = P(*t['anemo'])
            else: bpy.data.objects[n].hide_render = True
    rendre(ARG[0], V, (1100, 760), 40, 34)
else:
    for o in objs: ombrer(o, .12 if o.name != 'chaise' else .25, 24, .35)
    exporter(objs, os.path.join(SORTIES, 'tete.glb'))
