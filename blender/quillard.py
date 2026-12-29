"""Quillard de 6,20 m : cockpit ouvert à bancs de teck, pontage et capot, descente, rail d'écoute, safran suspendu, hors-bord. python3 blender/quillard.py [rendu.jpg] -> blender/sorties/quillard.glb
quillard : ce qui ne bouge pas. chariot (écoute de grand-voile), safran, moteur : à part, le jeu les déplace. Mêmes formules que src/phys.js (halfB, sheerB) et deckProf dans src/scene.js."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from accastillage import *
b, trr, L, zs, FL, SE = 1.1, .24, 6.2, 6.2 * .484, .13, .39
T = lambda z: (zs - z) / L; Z = lambda t: zs - L * t; ZF, ZA = Z(.5), Z(.035)       # bord arrière du pontage, bord avant de la plage arrière
def B_(z): t = T(z); return b * (max(0, 1 - ((t - .38) / .62) ** 2.2) ** .8 if t > .38 else 1 - trr * ((.38 - t) / .38) ** 2)
H = lambda z: .985 * B_(z); SH = lambda z: .56 + .26 * T(z) ** 2
def pont_y(x, z): u = min(1, abs(x) / max(.02, H(z))); return SH(z) + .0473 * (1 - u * u)
# ---------- passavants, hiloires, bancs et plancher : un seul moule, qui tourne autour des angles ----------
CO = [(0, -.004), (.018, .004), (.12, .013), (.205, .018), (.226, .022), (.238, .034), (.246, .048), (.258, .057), (.282, .059), (.302, .055), (.312, .045), (.318, .020)]   # du livet à l'hiloire : (distance, hauteur au-dessus du livet)
BA = [(.330, .47), (.337, .425), (.347, .402), (.366, .3915), (.40, .389), (.53, .386), (.655, .382), (.684, .377), (.698, .364), (.703, .340), (.709, .26), (.714, .180), (.722, .152), (.742, .134), (.775, FL), (.80, FL)]   # banc et marche : hauteurs fixes
ZB, ZV, ZR = ZF + .050, ZF + .30, ZA - .34; NC, NA = 10, 5                       # cloison, fin des parties droites à l'avant et à l'arrière
def haut_(j, z): return SH(z) + CO[j][1] if j < len(CO) else BA[j - len(CO)][1]
D = [d for d, _ in CO + BA]
def interp(K, d):
    for (a, p), (c, q) in zip(K, K[1:]):
        if d <= c: return lerp(p, q, max(0, d - a) / (c - a))
    return K[-1][1]
AR = [(.205, ZA + .062), (.318, ZA - .014), (.366, ZA - .032), (.655, ZA - .30), (.80, ZA - .42)]; AV = [(.205, ZF - .055), (.226, ZF - .044), (.246, ZF - .028), (.282, ZF + .004), (.302, ZF + .026), (.318, ZF + .042)]
def tourne(d, sens):
    """Trajet d'une ligne du moule autour de l'angle, puis en travers jusqu'à l'axe : [(x, z)]."""
    za = interp(AR if sens > 0 else AV, d); r = (lerp(.31, .20, min(1, (d - .205) / .113)) if d < .318 else lerp(.20, .10, min(1, (d - .318) / .4))) if sens > 0 else .05 + .318 - min(d, .318); z0 = ZR if sens > 0 else ZV; zf = za - sens * r; xf = H(zf) - d - r
    out = [(H(lerp(z0, zf, i / 2)) - d, lerp(z0, zf, i / 2)) for i in (1, 2)] + [(xf + r * math.cos(i / NC * math.pi / 2), zf + sens * r * math.sin(i / NC * math.pi / 2)) for i in range(1, NC + 1)]
    return out + [(max(0, xf) * (1 - i / NA), za) for i in range(1, NA + 1)]
def bord_(i, sens, p):
    """Le même rang, au bord du pont : le livet, puis le tableau arrière ou la ligne où commence le pontage."""
    ze = zs if sens > 0 else ZF - .12; z0 = ZR if sens > 0 else ZV; n = 2 + NC // 2
    if i < n: z = lerp(z0, ze, (i + 1) / n); return H(z), z
    return (lerp(H(ze), tourne(.205, sens)[1 + NC][0], (i + 1 - n) / (NC // 2)) if i < 2 + NC else p[0]), ze
def rangees(sens, js):
    ch = [tourne(D[j], sens) for j in range(3, len(D))]; R = []
    for i in range(2 + NC + NA):
        p = ch[0][i]; q = bord_(i, sens, p); r = []
        for j in js:
            if j < 3: t = D[j] / .205; x, z = lerp(q[0], p[0], t), lerp(q[1], p[1], t); r.append(P(x, SH(z) + (CO[j][1] if sens > 0 or i < 7 else lerp(CO[j][1], pont_y(x, z) - SH(z), min(1, (i - 6) / 4))) + (.010 * (1 - (x / H(z)) ** 2) if j and i > 6 and sens > 0 else 0), z))
            else: x, z = ch[j - 3][i]; r.append(P(x, haut_(j, z) + (.014 * (1 - (x / H(z)) ** 2) * min(1, max(0, i - 6) / 4) if j < 12 else 0), z))
        R.append(r)
    return R
droit = [[P(H(z) - d, haut_(j, z), z) for j, d in enumerate(D)] for z in vers(ZR, ZV, .22)]; n_ = len(D); JC = len(CO)
moule = nappe('moule', rangees(1, range(n_))[::-1] + droit, GEL); tourner(moule, lambda f: f.normal.z); ad(moule)
devant = nappe('devant', [droit[-1][:JC]] + rangees(-1, range(JC)), GEL); tourner(devant, lambda f: f.normal.z); ad(devant)
bas = nappe('bas', [droit[-1][JC - 1:]] + [[P(H(z) - d, haut_(j, z) if j != JC - 1 else SH(z) + .02, z) for j, d in list(enumerate(D))[JC - 1:]] for z in (ZF + .17, ZB - .004)], GEL); tourner(bas, lambda f: f.normal.z - .1 * f.normal.x); ad(bas)
sol_ = nappe('sol', [[P(x, FL, z) for x in (0, .1, .2, H(z) - .80)] for z in vers(ZA - .46, ZB - .004, .4)], GEL); tourner(sol_, lambda f: f.normal.z); ad(sol_)
# ---------- pontage avant et capot ----------
za = vers(ZF - .12, Z(.985), .17) + [Z(.994), Z(.999)]; cols = [0, .15, .3, .45, .6, .74, .85, .93, 1]
av = nappe('pontage', [[P(H(z) * q, pont_y(H(z) * q, z), z) for q in cols] for z in za], GEL); tourner(av, lambda f: f.normal.z); ad(av)
capot(-.24, .24, -1.98, -1.52, pont_y)
# ---------- cloison et descente ouverte sur la cale ----------
ho = SH(ZF) + .036; WO, Y0_, Y1_ = .29, .27, .585; xs = [-(H(ZB) - .300), -.55, -WO, 0, WO, .55, H(ZB) - .300]; ys = [FL - .01, .20, Y0_, Y1_, ho]
add(tourner(nappe('cloison', [[P(x, y, ZB) for x in xs] for y in ys], GEL, lambda i, j: i == 2 and j in (2, 3)), lambda f: -f.normal.y))
co = [P(-WO, Y0_, ZB), P(WO, Y0_, ZB), P(WO, Y1_, ZB), P(-WO, Y1_, ZB)]; add(cadre('cadre', co, .020, .008, .07, GEL, normale=Vector((0, -1, 0)))); zp = ZB - 1.0
v = [P(x, y, z) for z in (ZB - .002, zp) for x, y in ((-WO, Y0_), (WO, Y0_), (WO, Y1_), (-WO, Y1_))]; cale = objet('cale', maille('cale', v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]), GEL, False); m = bmesh.new(); m.from_mesh(cale.data); bmesh.ops.subdivide_edges(m, edges=m.edges, cuts=5, use_grid_fill=True); m.to_mesh(cale.data); m.free(); c_ = sum(v, Vector()) / 8; add(tourner(cale, lambda f: (c_ - f.calc_center_median()).dot(f.normal)))
for i, (dz, h) in enumerate(((.30, .16), (.42, .20))): add(boite('sac', -.24 + .20 * i, .02 + .20 * i, Y0_ + .002, Y0_ + h, ZB - dz - .16, ZB - dz, TOILE, .05, 3))                 # sacs à voiles dans la cale
for x in (-.48, .48): add(tournee('compas', [(.066, 0), (.066, .010), (.058, .020), (.050, .022)], NOIR, (x, .485, ZB), 'z', 24)); add(tournee('globe', [(.050, .020), (.044, .034), (.030, .046), (.014, .052), (0, .053)], PLEXI, (x, .485, ZB), 'z', 20))
# ---------- teck : bancs, plancher, plat-bord ; antidérapant ----------
def fondre(objs):
    """Un seul moule, pour poser le teck dessus."""
    v, f = [], []
    for o in objs: k = len(v); v += [q.co.copy() for q in o.data.vertices]; f += [tuple(k + a for a in p.vertices) for p in o.data.polygons]
    return objet('tout', maille('tout', v, f), GEL)
tout = fondre([moule, devant, bas, sol_]); mo = Moule(tout, SKID); bi, be = lambda z: H(z) - .682, lambda z: H(z) - .372
for k, (a, c) in enumerate([(ZB + .012, .80), (.808, 1.60), (1.608, ZR + .02)]): [ad(o) for o in lattes(mo.plaque, f'banc{k}', bi, be, a, c, 1)]
[ad(o) for o in lattes(mo.plaque, 'fond', lambda z: 0, lambda z: H(z) - .790, ZB + .015, ZA - .50)]
ex, in_ = lambda z: H(z) - .040, lambda z: H(z) - .195
for a, c in ((.10, .62), (1.44, 2.06), (2.12, 2.52)): ad(mo.grille('pa', in_, ex, a, c, .025))
bpy.data.objects.remove(tout); mp = Moule(av, SKID); ad(mp.grille('av0', lambda z: .15, lambda z: H(z) - .10, -.62, -.26)); ad(mp.grille('av1', lambda z: .15, lambda z: H(z) - .09, -1.42, -.80)); ad(mp.grille('av2', lambda z: .33, lambda z: H(z) - .08, -2.0, -1.48)); ad(mp.grille('av3', lambda z: .05, lambda z: H(z) - .08, -2.62, -2.08))
zl = [zs - .002] + vers(zs - .02, Z(.90), .20) + [Z(t) for t in (.93, .955, .975, .988, .998)]; se = [(-.020, -.003), (.004, -.003), (.007, .004), (.0065, .022), (.003, .030), (-.004, .033), (-.013, .032), (-.018, .026)]
ad(bois('fargue', [[P(max(.001, B_(z) + dx), SH(z) + dy, z) for dx, dy in se] for z in zl], TECK)); ad(boite('couronnement', 0, H(zs) - .004, SH(zs) - .003, SH(zs) + .024, zs - .026, zs + .002, TECK, .006, 2))
# ---------- barre d'écoute sur sa poutre ----------
ZT, YT, XT = 1.90, .405, .47; hx = H(ZT) - .70
R = [[P(x, y, ZT + dz) for dz, y in ((-.085, .315), (-.085, .385), (-.078, .398), (-.062, YT), (.062, YT), (.078, .398), (.085, .385), (.085, .315), (.070, .305), (-.070, .305))] for x in (-hx - .02, -.15, 0, .15, hx + .02)]; add(anneaux('poutre', R, GEL, 40, (False, False)))
add(anneaux('rail', [[P(x, YT + dy, ZT + dx) for dx, dy in RAIL] for x in (-XT, -.2, 0, .2, XT)], NOIR, 40))
for s in (-1, 1): add(boite('butee', *sorted((s * XT, s * (XT + .03))), YT, YT + .034, ZT - .02, ZT + .02, NOIR, .004, 1)); coinceur(s * (XT + .10), YT, ZT, False, add, .8)
# ---------- écoutes de foc, taquets, cadènes, sangles ----------
xr = lambda z: B_(z) - .18; yr = lambda z: max(mo.sol(xr(z), z), pont_y(xr(z), z) - .004); rail_long(xr, yr, -.80, .02, 6); avale(xr(-.35), yr(-.35), -.35)
coinceur(H(1.24) - .13, mo.sol(H(1.24) - .13, 1.24), 1.24, False)
taquet((H(2.70) - .12, mo.sol(H(2.70) - .12, 2.70) + .002, 2.70), .17, 1., ad, ALU); taquet((0, pont_y(0, -2.52) + .002, -2.52), .19, 1.1, add, ALU)
ZM = -.72; xh, zh = B_(ZM + .1) * .93, ZM + .25; yh = SH(zh); hb = Vector((xh * .5, lerp(.75, 7.5, .52), ZM + .1)); cadene(xh, yh + .004, zh, 1.1); ridoir((xh, yh + .03, zh), hb, .26, .0085)
sangle([(.225, FL + .012, .16), (.235, FL + .085, .30), (.245, FL + .100, .80), (.245, FL + .100, 1.30), (.235, FL + .085, 1.66), (.225, FL + .012, 1.79)], .050)
for z in (.16, 1.79): ad(boite('attache', .195, .255, FL + .007, FL + .017, z - .012, z + .012, INOX, .002, 1))
# ---------- pied de mât et étrave ----------
ym = pont_y(0, ZM); add(tournee('collier', [(.105, -.004), (.105, .008), (.095, .014), (.080, .016), (.074, .040), (.066, .042)], ALU, (0, ym, ZM), 'y', 26))
for x, z in ((.115, ZM + .05), (.115, ZM - .06)): ad(poser(boite('patte', -.012, .012, 0, .02, -.02, .02, INOX, .003, 1), (x, pont_y(x, z), z), (0, 1, 0))); poulie((x, pont_y(x, z) + .036, z), .021, 'x', 1.1, NOIR, ad)
for x in (.20, .27): coinceur(x, pont_y(x, -.25) + .002, -.25, True, ad, .75)
ze = -3.06; ye = pont_y(0, ze); add(boite('ferrure', -.018, .018, ye - .01, ye + .012, ze - .09, ze + .13, INOX, .004, 1)); add(boite('oreille', -.003, .003, ye, ye + .080, ze - .016, ze + .022, INOX, .002, 1)); ridoir((0, ye + .05, ze), (0, 7.5, -.78), .22, .008, add)
zf = -2.80; yf = pont_y(0, zf); add(boite('feu', -.040, .040, yf - .004, yf + .058, zf - .036, zf + .030, NOIR, .012, 2)); FEU = [.036, yf + .030, zf - .020]
pontet((H(ZF + .5) - .13, mo.sol(H(ZF + .5) - .13, ZF + .5), ZF + .5), .055, .018)
# ---------- ferrures sur le tableau ----------
for y in (.20, .46): add(boite('aiguillot', -.016, .016, y - .011, y + .011, zs, zs + .062, INOX, .004, 1)); add(boite('platine', -.055, .055, y - .024, y + .024, zs - .0005, zs + .005, INOX, .003, 1))
XQ = -.46; add(boite('etrier', XQ - .060, XQ + .060, SH(zs) - .20, SH(zs) + .012, zs + .020, zs + .092, ALU, .008, 1)); add(boite('chaise', XQ - .11, XQ + .11, SH(zs) - .24, SH(zs) - .01, zs - .0005, zs + .022, NOIR, .010, 2))                               # platine du moteur
corps = assembler(finir(), 'quillard')

# ---------- chariot de grand-voile : son origine est la prise de l'écoute ----------
pieces.clear(); demi.clear(); ph = .078; C = (0, -ph, 0)
add(boite('chariot', -.060, .060, -ph + .010, -ph + .036, -.026, .026, ALU, .006, 2)); add(tournee('ressort', [(.012, 0), (.014, .005), (.012, .010), (.014, .015), (.012, .020)], INOX, (0, -ph + .036, 0), 'y', 12)); poulie((0, -.006, 0), .030, 'x', 1.4, NOIR, add)
for s in (-1, 1): poulie((s * .068, -ph + .030, 0), .014, 'x', .8, NOIR, add)
chariot = assembler(finir(), 'chariot')
# ---------- safran : tête, pelle profilée, barre de bois verni ----------
pieces.clear(); demi.clear(); PV = (0, SH(zs) + .06, zs + .05)
for s in (-1, 1): add(boite('joue', *sorted((s * .016, s * .021)), .16, .70, zs + .028, zs + .190, ALU, .008, 1))
add(boite('tete', -.016, .016, .60, .695, zs + .034, zs + .184, NOIR, .004, 1)); add(tournee('meche', [(.0065, .15), (.0065, .58)], INOX, (0, 0, zs + .05), 'y', 8)); add(tournee('axe', [(.014, -.026), (.014, .026)], INOX, (0, .24, zs + .11), 'x', 12))
def profil(y):
    t = (.42 - y) / 1.42; c = lerp(.255, .175, t) * math.sqrt(max(.02, 1 - (max(0, t - .88) / .12) ** 2)); z0 = zs + .040 + .06 * t; e = .0155 * (1 - .4 * t); xs = (0, .03, .10, .28, .55, .80, 1); th = (0, .52, .86, 1, .78, .40, .06)
    return [P(e * q, y, z0 + c * u) for u, q in zip(xs, th)] + [P(-e * q, y, z0 + c * u) for u, q in list(zip(xs, th))[::-1][:-1]]
add(anneaux('pelle', [profil(y) for y in (.42, .15, -.20, -.55, -.80, -.88, -.94, -.975, -.995, -1.0)], GEL, 45)); yb = PV[1] + .10; zb_ = PV[2] - 1.15; q_ = [(zs + .185, yb - .010, .017, .021), (zs + .02, yb, .019, .024), (lerp(zs, zb_, .3), yb + .035, .018, .022), (lerp(zs, zb_, .65), yb + .080, .0155, .0175), (zb_ + .05, yb + .098, .0145, .0155), (zb_, yb + .100, .0165, .0175), (zb_ - .02, yb + .100, .010, .011)]
add(bois('barre', [[P(w * math.cos(2 * math.pi * k / 10), y + h * math.sin(2 * math.pi * k / 10), z) for k in range(10)] for z, y, w, h in q_], TECK)); add(tournee('articulation', [(.010, 0), (.013, .006), (.010, .014), (.013, .022), (.008, .030)], NOIR, (0, yb + .115, zb_ + .02), 'y', 8))
barre = assembler(finir(), 'safran')
# ---------- hors-bord : il bascule autour de sa chaise ----------
pieces.clear(); demi.clear(); PM = (XQ, SH(zs) - .015, zs + .125); mx, my, mz = PM
def bloc(nom, S, mat, n=20, e=.62): return anneaux(nom, [[P(mx + w * math.copysign(abs(math.cos(a)) ** e, math.cos(a)), y, mz + z + l * math.copysign(abs(math.sin(a)) ** e, math.sin(a))) for a in [2 * math.pi * k / n for k in range(n)]] for y, z, w, l in S], mat, 45)
add(bloc('capot', [(my + .165, .055, .085, .125), (my + .175, .055, .105, .150), (my + .20, .055, .112, .160), (my + .30, .055, .114, .165), (my + .37, .050, .110, .158), (my + .415, .042, .096, .138), (my + .438, .036, .070, .105), (my + .445, .032, .030, .050)], NOIR)); add(bloc('bande', [(my + .205, .055, .1135, .1615), (my + .228, .055, .1140, .1630)], GEL)); add(bloc('carter', [(my + .172, .055, .092, .135), (my + .12, .055, .070, .105), (my + .05, .06, .046, .070)], GEL))
jb = [(my + .06, .060, .040, .062), (my - .10, .062, .032, .060), (my - .45, .068, .026, .058), (my - .60, .070, .024, .060), (my - .70, .070, .020, .058), (my - .84, .060, .010, .050), (my - .87, .055, .004, .036)]; add(bloc('jambe', jb, NOIR, 14, .9)); add(boite('plaque', mx - .080, mx + .080, my - .545, my - .537, mz - .01, mz + .20, NOIR, .003, 1)); add(tournee('torpille', [(0, -.085), (.018, -.070), (.030, -.030), (.033, .03), (.030, .085), (.024, .110)], NOIR, (mx, my - .69, mz + .07), 'z', 14)); add(tournee('moyeu', [(.022, .112), (.024, .13), (.022, .165), (0, .185)], NOIR, (mx, my - .69, mz + .07), 'z', 12))
for k in range(3):                                                                # hélice : trois pales vrillées
    a = 2 * math.pi * k / 3; R = []
    for r, c, t in ((.018, .020, .95), (.045, .032, .80), (.075, .034, .60), (.093, .022, .50), (.100, .006, .45)): R.append([P(mx + r * math.cos(a) - u * c * math.cos(t) * math.sin(a), my - .69 + r * math.sin(a) + u * c * math.cos(t) * math.cos(a), mz + .07 + .140 + u * c * math.sin(t) + v * .0022) for u, v in ((-1, 0), (0, 1), (1, 0), (0, -1))])
    add(anneaux('pale', R, NOIR, 50))
add(tournee('pivot', [(.016, -.070), (.016, .070)], INOX, (mx, my, mz - .02), 'x', 12))
add(tige('poignee', [(mx, my + .19, mz - .06), (mx, my + .20, mz - .30)], .013, NOIR, 10)); add(tournee('caoutchouc', [(.017, -.12), (.019, -.115), (.019, 0), (.017, .005)], NOIR, (mx, my + .2, mz - .27), 'z', 12)); moteur = assembler(finir(), 'moteur')
if len(sys.argv) < 3: ombrer(corps, .7, 64, .13, degager=.02); ombrer(barre, .25, 24, .25); ombrer(chariot, .1, 24, .3); ombrer(moteur, .3, 24, .25)
if len(sys.argv) > 1:
    n = 40; chariot.data.transform(Matrix.Translation(P(0, YT + ph, ZT)))
    for s in (-1, 1): nappe('coque', [[P(s * B_(Z(i / n)) * math.sin(q / 14 * math.pi / 2) ** .62, lerp(-.10 + .6 * max(0, i / n - .55) ** 2, SH(Z(i / n)), (1 - math.cos(q / 14 * math.pi / 2)) ** 1.05), Z(i / n)) for q in range(15)] for i in range(n + 1)], simple('blanc', (.8, .78, .74), .25))
    rendre(sys.argv[1], [((2.0, 2.3, 4.7), (0, .3, .9)), ((-.9, 1.7, .1), (.2, .3, 1.5)), ((.3, 1.7, 2.7), (0, .4, -.6)), ((1.0, 1.35, 3.5), (.3, .45, 2.5))], (900, 600), 16, 24)
    chariot.data.transform(Matrix.Translation(-P(0, YT + ph, ZT)))
corps['feu'] = FEU; corps['chaise'] = list(PM); barre.data.transform(Matrix.Translation(-P(*PV))); moteur.data.transform(Matrix.Translation(-P(*PM))); exporter([corps, chariot, barre, moteur], os.path.join(SORTIES, 'quillard.glb'))
