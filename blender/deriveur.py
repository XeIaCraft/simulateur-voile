"""Dériveur en double de 4,20 m : intérieur moulé, pontage, banc, puits, sangles, accastillage, safran. python3 blender/deriveur.py [rendu.jpg] -> blender/sorties/deriveur.glb
deriveur : tout ce qui ne bouge pas, dans le repère du bateau. safran : autour de son axe, le jeu le tourne. Mêmes formules que src/phys.js (halfB, sheerB) et deckProf dans src/scene.js."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils import *
vide(); INOX, ALU, NOIR, GEL, SKID, TOILE, BOSSE, ROUGE = Matiere('inox', (.76, .765, .77), .16, 1.).m, Matiere('alu', (.62, .63, .64), .34, 1.).m, simple('noir', (.014, .014, .015), .5), simple('gelcoat', (.76, .745, .70), .24, .3), texture('antiderapant', None, 'antiderapant_relief.png', .58, (.62, .60, .55), .7), simple('toile', (.02, .07, .17), .9), simple('bosse', (.03, .15, .32), .85), simple('rouge', (.46, .02, .015), .3); TECK = texture('teck', 'teck_couleur.png', 'teck_relief.png', .72)
b, trr, L, zs, FL, ZF, ZC = .78, .22, 4.2, 4.2 * .484, .10, -.487, -.80           # demi-largeur, tableau, plancher, bord arrière du pontage, cloison avant
def lis(a, c, x): t = min(1, max(0, (x - a) / (c - a))); return t * t * (3 - 2 * t)
T = lambda z: (zs - z) / L; Z = lambda t: zs - L * t
def B_(z): t = T(z); return b * (max(0, 1 - ((t - .38) / .62) ** 2.2) ** .8 if t > .38 else 1 - trr * ((.38 - t) / .38) ** 2)
H = lambda z: .985 * B_(z); SH = lambda z: .4 + .1 * T(z) ** 2
def bombe(x, z): u = min(1, abs(x) / max(.02, H(z))); return .034 * (1 - u * u)   # bouge du pontage
pieces, tri = [], []; add = pieces.append; demi = []; ad = demi.append            # demi : pièces à tribord, recopiées à bâbord
def rond(d, r): return r - math.sqrt(max(0, r * r - (r - min(max(d, 0), r)) ** 2))
vers = lambda a, c, p: pas(c, a, p)[::-1]                                      # de l'arrière vers l'avant
def coin(z): return max(rond(z - ZF, .15), rond(zs - .062 - z, .10)) if z > ZF else .15   # coins arrondis du cockpit
# ---------- caissons latéraux et plancher : un seul moule ----------
def coupe(z):
    h, s, e = H(z), SH(z), coin(z); k = lis(-.24, ZF, z); f = math.sqrt(max(0, 1 - (max(0, z - zs + .035) / .035) ** 2)); y = lambda x, o: s + lerp(o * f, bombe(x, z) + .012 * (1 - k), k) if z < 0 else s + o * f
    top = [(h, -.004), (h - .004, .016), (h - .016, .029), (h - .040, .035), (h - .10, .037), (h - .17, .034), (h - .235 - e * .5, .028), (h - .262 - e, .020)]; R = [(x, y(x, o)) for x, o in top]; y0 = R[-1][1]
    R += [(h - .283 - e, y0 - .010), (h - .297 - e, y0 - .026), (h - .304 - e, y0 - .048)]; w = h - .306 - e
    R += [(lerp(w, w - .028, q), lerp(y0 - .06, FL + .075, q)) for q in (.33, .66, 1)] + [(w - .031, FL + .045), (w - .041, FL + .020), (w - .060, FL + .006), (w - .085, FL)] + [(lerp(w - .085, 0, q), FL) for q in (.34, .67, 1)]; return R
zz = [zs, zs - .003, zs - .010, zs - .020, zs - .035, zs - .062, zs - .066, zs - .075, zs - .092, zs - .115, zs - .14, zs - .165] + vers(zs - .165, ZF + .15, .20)[1:-1] + [ZF + d for d in (.15, .115, .08, .05, .026, .010, .002, 0)]
dedans = nappe('moule', [[P(x, y, z) for x, y in coupe(z)] for z in zz], GEL); tourner(dedans, lambda f: f.normal.z + .2 * -f.normal.x); ad(dedans)
sous = nappe('sous', [[P(x, y, z) for x, y in coupe(z)[8:]] for z in (ZF, ZF - .05, ZF - .16, ZC)], GEL); tourner(sous, lambda f: f.normal.z - f.normal.x); ad(sous)      # la même paroi continue sous le pontage
# ---------- pontage avant, ouvert autour du mât ----------
XM, ZM = .062, -.70                                                             # fente du mât
def pont_y(x, z): return SH(z) + bombe(x, z) + .012 * (1 - lis(-.24, ZF, z))
za = [ZF, ZF - .06, ZF - .13, ZM, ZM - .03] + vers(ZM - .03, Z(.985), .15)[1:] + [Z(.994), Z(.999)]; cols = [0, .5, 1, 1.8, 3.2, 5, 6.6, 7.8, 8.6, 9.3, 10]
def rang(z): h = H(z); return [P(min(h, XM * q) if q <= 1 else lerp(min(XM, h * .2), h, (q - 1) / 9), pont_y(min(h, XM * q) if q <= 1 else lerp(min(XM, h * .2), h, (q - 1) / 9), z), z) for q in cols]
av = nappe('pontage', [rang(z) for z in za], GEL, lambda i, j: i < 3 and j < 2); tourner(av, lambda f: f.normal.z); ad(av)
bordure = [(0, 0), (.007, -.002), (.012, -.008), (.013, -.017), (.008, -.028), (-.004, -.034), (-.020, -.036)]
xx = [XM, .10, .16, .24, .32, H(ZF) - .30]; lev = nappe('levre', [[P(x, pont_y(x, ZF) + dy, ZF + dz) for x in xx] for dz, dy in bordure], GEL); tourner(lev, lambda f: -f.normal.y * .3 + (f.calc_center_median().z - pont_y(.2, ZF) + .018) * f.normal.z * 50); ad(lev)
fente = [(XM, ZF + .010), (XM, ZF - .04), (XM, ZM + .045), (XM * .85, ZM + .018), (XM * .5, ZM + .003), (0, ZM)]; fo = nappe('fente', [[P(x + (.004 if dy == 0 and x else 0), pont_y(x, z) + dy + (.0015 if dy == 0 else 0), z) for dy in (0, -.004, -.045)] for x, z in fente], GEL); tourner(fo, lambda f: -f.normal.x * .5 - f.normal.y); ad(fo)
hw = coupe(ZC)[-1]; ad(tourner(nappe('cloison', [[P(x, y, ZC) for x in (0, .14, .30, H(ZC) - .2)] for y in (FL - .01, .2, .33, .46)], GEL), lambda f: -f.normal.y))
# ---------- tableau arrière : poutre arrondie, fond du cockpit remonté ----------
pr = [(0, -.006), (-.002, .012), (-.010, .024), (-.026, .031), (-.042, .029), (-.055, .020), (-.061, .004), (-.064, -.03), (-.068, -.20), (-.074, -.245), (-.088, -.275), (-.112, -.296), (-.135, -.300)]
pt = nappe('poutre', [[P(x, SH(zs) + dy, zs + dz) for x in (0, .15, .30, .42, H(zs) - .12)] for dz, dy in pr], GEL); tourner(pt, lambda f: f.normal.z + f.normal.y); ad(pt)
# ---------- liston de caoutchouc, le long du livet ----------
sec = [(-.004, .012), (.010, .010), (.017, .002), (.018, -.012), (.013, -.024), (-.004, -.028)]; zl = [zs + .004] + vers(zs - .02, Z(.90), .17) + [Z(t) for t in (.93, .955, .975, .99, .999)]
ad(anneaux('liston', [[P(max(0, B_(z)) + dx, SH(z) + dy, z) for dx, dy in sec] for z in zl], NOIR, 45))
# ---------- antidérapant : plancher et dessus des caissons ----------
m = Moule(dedans, SKID); g = lambda n, x0, x1, z0, z1, r=.03: ad(m.grille(n, x0, x1, z0, z1, r))
for z0, z1 in ((-.30, .36), (.74, 1.24), (1.29, 1.80)): g('sol', lambda z: .075, lambda z: H(z) - .306 - coin(z) - .115, z0, z1)
for z0, z1 in ((-.20, .42), (.47, 1.06), (1.11, 1.70)): g('caisson', lambda z: H(z) - .245, lambda z: H(z) - .055, z0, z1)
# ---------- puits de dérive et banc ----------
hp = [(-.40, .20), (-.395, .24), (-.37, .262), (-.30, .275), (.40, .325), (.76, .335), (.785, .325), (.80, .30), (.80, .20)]
R = [[P(s * w, y, z) for s, w, y in ((1, .052, FL - .01), (1, .046, FL + .02), (1, .038, h - .03), (1, .032, h - .008), (1, .020, h), (-1, .020, h), (-1, .032, h - .008), (-1, .038, h - .03), (-1, .046, FL + .02), (-1, .052, FL - .01))] for z, h in hp]; add(anneaux('puits', R, GEL, 40))
add(boite('fente', -.0085, .0085, .20, .3245, -.30, .385, NOIR, 0)); fe = pieces[-1]
for v in fe.data.vertices: v.co.z = .278 + (.30 - v.co.y) * .0714 if v.co.z > .21 else v.co.z
ZB_, LB = .55, .105; ye = SH(ZB_) + .012; xb = H(ZB_) - .296                    # banc
zb_ = [(-LB, -.018), (-LB + .004, -.006), (-LB + .018, .002), (-.05, .006), (0, .007), (.05, .006), (LB - .018, .002), (LB - .004, -.006), (LB, -.018), (LB - .003, -.030), (LB - .018, -.034), (-LB + .018, -.034), (-LB + .003, -.030)]
R = [[P(x, ye + dy, ZB_ + dz * (1 + .35 * (max(0, abs(x) - xb + .09) / .09) ** 2)) for dz, dy in zb_] for x in (-xb - .02, -xb + .02, -xb + .05, -xb + .09, -.2, 0, .2, xb - .09, xb - .05, xb - .02, xb + .02)]; add(anneaux('banc', R, GEL, 40, (False, False)))
ad(boite('patin', .06, xb - .11, ye + .004, ye + .0092, ZB_ - .072, ZB_ + .072, SKID, .002, 1))
# dérive : tête, levier et bout de relevage
add(boite('derive', -.0075, .0075, .24, .372, -.215, -.10, GEL, .004, 2)); add(tournee('axe', [(.012, -.047), (.012, .047)], INOX, (0, .215, -.24), 'x', 10)); add(tige('levier', [(0, .360, -.15), (0, .392, -.06), (0, .392, .12)], .009, ALU, 8, .05, 4))
# ---------- pied d'écoute : tourelle, bras, poulie violon, coinceur ----------
ZE, YE = .70, .335
add(tournee('tourelle', [(.036, 0), (.036, .006), (.030, .010), (.022, .014), (.020, .040), (.026, .043), (.026, .050), (.010, .053), (.010, .066), (0, .067)], ALU, (0, YE, ZE), 'y', 18))
def poulie(c, r=.028, axe='x', k=1., st=NOIR, cible=None):
    """Poulie à billes : réa cannelé, deux joues ajourées, axe inox."""
    cible = add if cible is None else cible; x, y, z = c
    cible(tournee('rea', [(r, -.0085 * k), (r, -.0065 * k), (r * .80, -.003 * k), (r * .80, .003 * k), (r, .0065 * k), (r, .0085 * k)], st, c, axe, 18)); i = 'xyz'.index(axe)
    for s in (-1, 1): q = list(c); q[i] += s * .0115 * k; cible(tournee('joue', [(r * 1.10, -.0014), (r * 1.10, .0014), (r * .5, .0024 * (1 if s > 0 else 1)), (r * .22, .0024)] if s > 0 else [(r * .22, -.0024), (r * .5, -.0024), (r * 1.10, -.0014), (r * 1.10, .0014)], st, tuple(q), axe, 18)); q[i] += s * .0026 * k; cible(tournee('tete', [(.0075, -.001), (.0075, .001), (.004, .0022), (0, .0024)][::1] if s > 0 else [(0, -.0024), (.004, -.0022), (.0075, -.001), (.0075, .001)], INOX, tuple(q), axe, 8))
poulie((0, YE + .092, ZE), .030, 'x', 1.3); poulie((0, YE + .142, ZE), .020, 'x', 1.)
add(boite('bras', -.013, .013, YE + .046, YE + .052, ZE, ZE + .115, INOX, .002, 1))
def coinceur(x, y, z, axe_z=True, cible=ad, k=1.):
    """Coinceur à cames : semelle, deux cames dentées, pontet."""
    d = (lambda a, c: (a, c)) if axe_z else (lambda a, c: (c, a)); f = lambda n, a0, a1, y0, y1, c0, c1, m_, r: cible(boite(n, *((x + a0 * k, x + a1 * k, y + y0 * k, y + y1 * k, z + c0 * k, z + c1 * k) if axe_z else (x + c0 * k, x + c1 * k, y + y0 * k, y + y1 * k, z + a0 * k, z + a1 * k)), m_, r * k, 1))
    f('semelle', -.034, .034, 0, .007, -.014, .014, NOIR, .003)
    for s in (-1, 1): ox, oz = d(s * .017 * k, 0); cible(tournee('came', [(.013 * k, .007 * k), (.0145 * k, .010 * k), (.012 * k, .013 * k), (.0145 * k, .016 * k), (.012 * k, .019 * k), (.0135 * k, .022 * k), (.006 * k, .024 * k), (0, .025 * k)], NOIR, (x + ox, y, z + oz), 'y', 9, 60))
coinceur(0, YE + .052, ZE + .098, True, add, .95)
# ---------- écoutes de foc : filoir à poulie et coinceur sur le caisson ----------
ZJ = -.30; xj = H(ZJ) - .10; yj = m.sol(xj, ZJ); ad(boite('embase', xj - .020, xj + .020, yj - .002, yj + .006, ZJ - .045, ZJ + .045, INOX, .002, 1)); poulie((xj, yj + .044, ZJ), .022, 'x', 1.1, NOIR, ad); ad(tournee('ressort', [(.009, .004), (.011, .008), (.009, .012), (.011, .016), (.009, .020)], INOX, (xj, yj, ZJ), 'y', 10))
zc = .06; xc = H(zc) - .20; coinceur(xc, m.sol(xc, zc) + .001, zc, False)
# ---------- haubans : cadènes et lattes ridoirs, mêmes départs que rigInto ----------
ZH = -.62 + .25; xh = B_(-.62 + .1) * .93; yh = SH(ZH); c = Vector((xh * .5, lerp(.5, 4.75, .52), -.52)); a = Vector((xh, yh, ZH)); d = (c - a).normalized()
ad(boite('cadene', xh - .003, xh + .003, yh - .02, yh + .055, ZH - .011, ZH + .011, INOX, .001, 1)); ad(boite('platine', xh - .016, xh + .016, yh + .012, yh + .019, ZH - .030, ZH + .030, INOX, .002, 1))
for e in (-.0065, .0065): la = boite('latte', -.0012, .0012, .035, .205, -.0095, .0095, INOX, 0); la.data.transform(Matrix.Translation(P(*a)) @ P(*d).to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Translation((e, 0, 0))); ad(la)
for y in (.045, .075, .105, .135, .165, .195): t_ = tournee('goupille', [(0, -.0095), (.0036, -.0095), (.0036, .0095), (0, .0095)], INOX, (0, y, 0), 'x', 6); t_.data.transform(Matrix.Translation(P(*a)) @ P(*d).to_track_quat('Z', 'Y').to_matrix().to_4x4()); ad(t_)
# ---------- sangles de rappel, trappes, vide-vite, pontets ----------
def sangle(P_, l, mat=TOILE, cible=ad, ep=.0035):
    C = [Vector(p) for p in P_]; R = []
    for i, p in enumerate(C): t = (C[min(i + 1, len(C) - 1)] - C[max(0, i - 1)]).normalized(); w = Vector((1, 0, 0)); n = t.cross(w).normalized(); n = n if n.y > 0 else -n; R.append([P(*(p + w * (u * l / 2) + n * v * ep)) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    cible(anneaux('sangle', R, mat, 50))
sangle([(.205, FL + .006, 1.93), (.205, FL + .030, 1.86), (.21, FL + .115, 1.72), (.215, FL + .150, 1.45), (.215, FL + .158, 1.15), (.21, FL + .165, .86), (.20, FL + .205, .68), (.195, SH(.6) - .030, .615)], .050)
sangle([(.16, FL + .235, .485), (.17, FL + .170, .36), (.175, FL + .150, .10), (.175, FL + .150, -.20), (.17, FL + .120, -.44), (.165, FL + .02, -.60)], .048)
ad(boite('attache', .175, .235, FL, FL + .010, 1.905, 1.945, INOX, .002, 1))
def trappe(c, n, r=.072):
    o = [tournee('collet', [(r + .012, 0), (r + .012, .004), (r + .008, .007), (r, .007), (r - .002, .0035)], GEL, (0, 0, 0), 'y', 24), tournee('bouchon', [(r - .002, .003), (r - .004, .006), (r * .62, .006), (r * .58, .0035), (0, .0035)], NOIR, (0, 0, 0), 'y', 24), boite('poignee', -r * .5, r * .5, .003, .008, -.007, .007, NOIR, .002, 1)]
    for q in o: q.data.transform(Matrix.Translation(P(*c)) @ P(*n).to_track_quat('Z', 'Y').to_matrix().to_4x4()); ad(q)
w = coupe(1.42); (x0, y0), (x1, y1) = w[11], w[13]; trappe(((x0 + x1) / 2, (y0 + y1) / 2, 1.42), (-(y0 - y1), (x0 - x1), 0)); trappe((.33, .27, ZC + .001), (0, 0, 1), .06)
def pontet(p, l=.045, h=.016, mat=INOX, cible=ad): x, y, z = p; cible(tige('pontet', [(x, y - .002, z - l / 2), (x, y + h, z - l / 2 + .006), (x, y + h, z + l / 2 - .006), (x, y - .002, z + l / 2)], .003, mat, 6, .007, 3))
for z in (.02, -.10): pontet((H(z) - .20, m.sol(H(z) - .20, z), z))
for x in (.40,):                                                                 # vide-vite : trou ovale et clapet, dehors sur le tableau
    ov = lambda r1, r2, z: [P(x + r1 * math.cos(2 * math.pi * k / 20), FL + .075 + r2 * math.sin(2 * math.pi * k / 20), z) for k in range(20)]; ad(anneaux('clapet', [ov(.070, .042, zs + .002), ov(.070, .042, zs + .007), ov(.066, .038, zs + .009)], NOIR, 40)); ad(boite('charniere', x - .045, x + .045, FL + .114, FL + .124, zs, zs + .012, INOX, .002, 1))
    ad(anneaux('trou', [ov(.060, .034, zs - .0775), ov(.060, .034, zs - .0755)], NOIR, 40))
# ---------- étrave : ferrure d'étai, pontet d'amarre ; pied de mât : poulies, taquets ----------
ze = -2.0; ye_ = pont_y(0, ze); add(boite('ferrure', -.013, .013, ye_ - .004, ye_ + .006, ze - .075, ze + .055, INOX, .003, 1)); add(boite('oreille', -.0025, .0025, ye_, ye_ + .050, ze - .012, ze + .016, INOX, .002, 1)); pontet((0, ye_ + .004, ze + .095), .05, .022, INOX, add)
def taquet(p, l=.10, k=.62, cible=ad):
    x, y, z = p; pf = [(.0035, -l / 2), (.0085, -l * .30), (.0125, 0), (.0085, l * .30), (.0035, l / 2)]
    cible(anneaux('taquet', [[P(x + r * k * 1.15 * math.cos(2 * math.pi * i / 6), y + (.030 + .02 * (h / l * 2) ** 2 + r * math.sin(2 * math.pi * i / 6)) * k, z + h) for i in range(6)] for r, h in pf], NOIR, 60)); cible(boite('pied', x - .008, x + .008, y, y + .024 * k, z - .018, z + .018, NOIR, .003, 1))
taquet((.135, pont_y(.135, -.56), -.56)); poulie((.085, pont_y(.085, -.70) + .026, -.72), .015, 'x', .8, NOIR, ad)
add(tournee('emplanture', [(.075, 0), (.075, .012), (.058, .018), (.052, .018)], ALU, (0, FL, -.62), 'y', 16))
# ---------- ferrures de safran sur le tableau ----------
for y in (.16, .355): add(boite('aiguillot', -.014, .014, y - .009, y + .009, zs, zs + .058, INOX, .004, 1)); add(boite('platine', -.040, .040, y - .020, y + .020, zs - .0005, zs + .004, INOX, .003, 1))

for o in list(demi):
    q = o.copy(); q.data = o.data.copy(); bpy.context.scene.collection.objects.link(q); q.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))); q.data.flip_normals(); demi.append(q)
# ---------- safran : tête, mèche, pelle profilée, barre ----------
PV = (0, SH(zs) + .06, zs + .05); saf = []; sa = saf.append                    # l'axe, comme K.rud dans le jeu
for s in (-1, 1): sa(boite('joue', *sorted((s * .011, s * .015)), .10, .555, zs + .030, zs + .165, ALU, .006, 1))
sa(boite('tete', -.011, .011, .470, .550, zs + .036, zs + .160, NOIR, .003, 1)); sa(tournee('meche', [(.0055, .115), (.0055, .45)], INOX, (0, 0, zs + .05), 'y', 8)); sa(tournee('axe', [(.012, -.020), (.012, .020)], INOX, (0, .165, zs + .10), 'x', 10))
def profil(y):
    """Section symétrique de la pelle : bord d'attaque rond, bord de fuite fin."""
    t = (.30 - y) / 1.02; c = lerp(.205, .150, t) * math.sqrt(max(.02, 1 - (max(0, t - .86) / .14) ** 2)); z0 = zs + .045 + .075 * t; e = .0105 * (1 - .35 * t); xs = (0, .03, .10, .28, .55, .80, 1); th = (0, .52, .86, 1, .78, .40, .06)
    return [P(e * q, y, z0 + c * u) for u, q in zip(xs, th)] + [P(-e * q, y, z0 + c * u) for u, q in list(zip(xs, th))[::-1][:-1]]
sa(anneaux('pelle', [profil(y) for y in (.30, .10, -.15, -.40, -.56, -.62, -.66, -.69, -.71, -.718)], GEL, 45))
yb = PV[1] + .10; sa(tige('barre', [(0, yb - .02, zs + .15), (0, yb, zs + .03), (0, yb + .10, PV[2] - 1.15 * L / 6.2)], .0145, ALU, 10, .05, 3)); sa(tournee('articulation', [(.010, 0), (.013, .006), (.010, .014), (.013, .022), (.008, .030)], NOIR, (0, yb + .11, PV[2] - 1.15 * L / 6.2 + .012), 'y', 8)); sa(tournee('grip', [(.0165, -.02), (.018, -.01), (.018, .20), (.0165, .21)], NOIR, (0, yb + .088, PV[2] - 1.15 * L / 6.2 + .02), 'z', 10)); saf[-1].data.transform(Matrix.Translation(P(0, yb + .088, PV[2] - 1.15 * L / 6.2 + .02)) @ Matrix.Rotation(math.radians(7), 4, 'X') @ Matrix.Translation(-P(0, yb + .088, PV[2] - 1.15 * L / 6.2 + .02)))
corps = assembler(pieces + demi, 'deriveur'); barre = assembler(saf, 'safran')
if len(sys.argv) < 3: ombrer(corps, .5, 48, .14); ombrer(barre, .25, 24, .25)
if len(sys.argv) > 1:
    coq = []; n = 40
    for s in (-1, 1): coq.append(nappe('coque', [[P(s * B_(Z(i / n)) * math.sin(q / 14 * math.pi / 2) ** .62, lerp(-.10 + .50 * max(0, i / n - .55) ** 2, SH(Z(i / n)), (1 - math.cos(q / 14 * math.pi / 2)) ** 1.05), Z(i / n)) for q in range(15)] for i in range(n + 1)], simple('jaune', (.86, .44, .02), .25)))
    add_ = anneaux('tab', [[P(B_(zs) * math.sin(q / 14 * math.pi / 2) ** .62 * s, lerp(-.12, .4, (1 - math.cos(q / 14 * math.pi / 2)) ** 1.05), zs - .0005) for s, q in [(1, q) for q in range(15)] + [(-1, q) for q in range(14, 0, -1)]]] * 2, simple('jaune2', (.86, .44, .02), .25), 40)
    rendre(sys.argv[1], [((1.5, 1.7, 3.2), (0, .2, .5)), ((-.9, 1.5, -.1), (.15, .15, .75)), ((.0, 1.2, 1.7), (0, .25, -.5)), ((1.3, .8, 3.0), (0, .15, 1.95))], (900, 600), 20, 24)
barre.data.transform(Matrix.Translation(-P(*PV))); exporter([corps, barre], os.path.join(SORTIES, 'deriveur.glb'))
