"""IMOCA de 18,28 m : coque large et plate, toit bas sur le cockpit, deux barres, foils, quille pivotante. python3 blender/imoca.py [rendu.jpg [vite [vue]]] -> blender/sorties/imoca.glb
imoca : ce qui ne bouge pas ; coque : peinte par le jeu ; detail : petites pièces, cachées de loin ; safran (barre comprise), foil, quille : à tribord ou dans l'axe, le jeu les place, les tourne et les recopie.
Mêmes formules que src/phys.js (halfB, sheerB, keelB, fo) et solImoca dans src/scene.js. Tout est à tribord (x > 0), finir() recopie à bâbord."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from accastillage import *
ARG = sys.argv[1:]; CARB = simple('carbone', (.020, .021, .023), .34, .5); SAC = simple('sac', (.60, .61, .60), .85); CORDE = simple('corde', (.55, .50, .40), .85)
L, B_, TC, FB0, FB1, FO = 18.28, 2.9, .504, 1.25, 1.75, (.42, 2.4, .62); zs, zb = L * .484, L * .484 - L; T = lambda z: (zs - z) / L
def H(z):                                                                         # demi-largeur au livet : large jusqu'au tiers avant, étrave ronde
    t = min(1, max(0, T(z))); return B_ * (max(0, 1 - ((t - FO[0]) / (1 - FO[0])) ** FO[1]) ** FO[2] if t > FO[0] else 1 - .05 * ((FO[0] - t) / FO[0]) ** 2) + .06 * math.sqrt(min(1, max(0, (z - zb) / .06)))
SH = lambda z: FB0 + (FB1 - FB0) * T(z) ** 2
def fond(z): t = T(z); return -TC * max(0, 1 - (abs(t - .5) / .5) ** 2.4) ** .8 + .12 * min(1, max(0, (.16 - t) / .16)) ** 2 + .10 * min(1, max(0, (t - .82) / .18)) ** 2
RZ = lambda y, z: z + .34 * (1 - lis(zb, zb + 1.9, z)) * min(1, max(0, (y + .1) / 1.8))                       # étrave inversée : le haut est en retrait
Q0 = math.radians(68)
def sect(z, n=11):
    """Demi-section, de la quille au livet : fond plat, bouchain vif, muraille presque droite."""
    h, k = H(z), fond(z); yc = lerp(.60, .98, T(z) ** 1.5); xc = h * lerp(.93, .80, lis(.6, 1, T(z))); a = [Q0 * i / n for i in range(n + 1)]
    return [(xc * math.sin(q) / math.sin(Q0), k + (yc - k) * (1 - math.cos(q)) / (1 - math.cos(Q0))) for q in a] + [(lerp(xc, h, e), lerp(yc, SH(z), y)) for y, e in ((.03, .10), (.10, .30), (.35, .70), (.70, .94), (1, 1))]
def xh(y, z):
    S = sect(z)
    for (x0, y0), (x1, y1) in zip(S, S[1:]):
        if y0 <= y <= y1 and y1 > y0: return lerp(x0, x1, (y - y0) / (y1 - y0))
    return S[-1][0]
def dk(x, z): return SH(z) + (.10 + .10 * lis(-1.5, -6, z)) * (1 - min(1, abs(x) / max(.05, H(z))) ** 2)
# toit : une bulle basse, du pied de mât au cockpit
ZR0, ZR1 = -1.0, 4.45; wr = lambda z: lerp(.46, 1.50, lis(-1.1, 1.7, z)); hr = lambda z: .02 + .70 * lis(-1.0, 1.8, z)
def toit(x, z): s = min(1, abs(x) / wr(z)); return dk(x, z) + (dk(0, z) - dk(x, z) + hr(z)) * math.sqrt(max(0, 1 - s ** 6))
XI, YH, FL, ZF, ZP0, ZP1 = 1.12, 1.55, .92, 2.55, 6.62, 6.88                       # largeur intérieure, dessus des hiloires, plancher, cloison, poutre d'écoute
# ---------- coque ----------
zz = [zs] + vers(8.5, -7.2, .32) + [-7.5, -7.8, -8.1, -8.4, -8.65, -8.87, -9.05, -9.18, -9.28, -9.35, -9.395, -9.42, zb]; Y0, YH_ = -TC - .1, FB1 + TC + .2; uvc = lambda z, y: (T(z), 1 - (y - Y0) / YH_)
NF = 12                                                                          # le fond et la muraille ne partagent pas leurs sommets : le bouchain reste vif
for a, c in ((0, NF), (NF - 1, None)): add_(nappe_uv('coque', [[P(x, y, RZ(y, z)) for x, y in sect(z)[a:c]] for z in zz], GEL, [[uvc(z, y) for x, y in sect(z)[a:c]] for z in zz]), lambda f: f.normal.x if abs(f.normal.x) > .05 else -f.normal.z)
S0 = sect(zs); SB = S0[:NF] + S0[NF:]
def bas_t(x):
    for (x0, y0), (x1, y1) in zip(SB, SB[1:]):
        if x0 <= x <= x1: return lerp(y0, y1, (x - x0) / max(1e-6, x1 - x0))
    return SB[-1][1]
for X in ([x for x, y in SB if x < 1.08] + [1.10], [1.10] + [x for x, y in SB if x > 1.12]):
    ht = lambda x: FL if X[0] < 1 else max(dk(x, zs), bas_t(x)); add_(nappe_uv('tableau', [[P(x, lerp(bas_t(x), ht(x), e), zs + .001) for e in (0, .5, 1)] for x in X], GEL, [[uvc(zs, lerp(bas_t(x), ht(x), e)) for e in (0, .5, 1)] for x in X]), lambda f: -f.normal.y)
coque = assembler(finir(), 'coque', 0); pieces.clear(); demi.clear()
# ---------- pont ----------
def nappe_pont(z0, z1, xi, n=6): R = [[(lerp(H(z), xi(z), e), z) for e in [0, .012, .05, .11] + [.11 + .89 * i / n for i in range(1, n + 1)]] for z in vers(z0, z1, .30)]; o = nappe('pont', [[P(x, dk(x, z), RZ(dk(x, z), z)) for x, z in r] for r in R], GEL); add_(o, lambda f: f.normal.z); return o
ponts = [nappe_pont(ZR0, zb + .004, lambda z: 0, 10), nappe_pont(ZR1, ZR0, lambda z: wr(z) - .015), nappe_pont(ZP0 + .1, ZR1, lambda z: 1.60, 5), nappe_pont(zs, ZP0 + .1, lambda z: 1.10, 6)]
ad(anneaux('lisse', [[P(H(z) - .014 + .026 * math.cos(a), SH(z) + .004 + .026 * math.sin(a), RZ(SH(z), z)) for a in [2 * math.pi * k / 8 for k in range(8)]] for z in vers(zs - .01, zb + .03, .3)], GEL, 60))
# ---------- toit, ouverture arrière, intérieur ----------
PH = [0, 3, 8, 14, 21, 29, 38, 48, 60, 74, 90]; prof = lambda z, d=0: [(s := math.sin(math.radians(p)) ** (1 / 3) if p else 0, (wr(z) - d) * s) for p in PH]
def sec_t(z): return [P(wr(z) * s, dk(wr(z) * s, z) + (dk(0, z) - dk(wr(z) * s, z) + hr(z)) * math.cos(math.radians(p)), z) for p, (s, _) in zip(PH, prof(z))]
rt = nappe('toit', [sec_t(z) for z in vers(ZR1, ZR0, .22)], GEL); add_(rt, lambda f: f.normal.z)
YT = 2.045; inn = lambda z: [P(XI * s, YH - .02 + (YT - YH) * math.cos(math.radians(p)), z) for p, (s, _) in zip(PH, prof(z))]; ext = sec_t(ZR1)
bd = lambda z, k: [a.lerp(b, k) for a, b in zip(ext, inn(ZR1))]
add_(nappe('jambage', [ext, [Vector((p.x, p.y - .018, p.z)) for p in bd(0, .08)], [Vector((p.x, p.y - .022, p.z)) for p in bd(0, .5)], [Vector((p.x, p.y - .018, p.z)) for p in bd(0, .92)], inn(ZR1)], GEL), lambda f: -f.normal.y)
add_(nappe('plafond', [inn(z) for z in (ZR1, 3.8, 3.1, ZF)], CARB), lambda f: -f.normal.z - f.normal.x)
mur = lambda z: [(XI, YH - .02), (XI - .01, 1.40), (XI - .06, 1.02), (XI - .10, FL + .02), (XI - .13, FL)]
add_(nappe('flanc', [[P(x, y, z) for x, y in mur(z)] for z in vers(ZP0 + .05, ZF, .4)], GEL), lambda f: -f.normal.x + f.normal.z * .1)
add_(nappe('flanc', [[P(x, y, z) for x, y in [(1.10, dk(1.10, z)), (1.09, 1.22), (1.06, 1.02), (1.02, FL + .02), (.99, FL)]] for z in vers(zs, ZP0 + .05, .4)], GEL), lambda f: -f.normal.x + f.normal.z * .1)
sol_ = nappe('sol', [[P(x, FL, z) for x in (0, .5, .99)] for z in vers(zs, ZF, .4)], GEL); add_(sol_, lambda f: f.normal.z); ms = Moule(fondre([sol_]), SKID); bpy.data.objects.remove(bpy.data.objects['tout']); ad(ms.grille('sk', lambda z: .06, lambda z: .90, 2.95, 6.55, .05)); ad(ms.grille('sk', lambda z: .06, lambda z: .90, 6.95, 8.75, .05))
add_(nappe('cloison', [[P(x, min(y, toit(x, ZF) - .07), ZF) for y in (FL, 1.4, 1.75, 2.10)] for x in (0, .6, .9, 1.05, 1.15)], CARB), lambda f: -f.normal.y); add(tournee('porte', [(.36, 0), (.36, .03), (.32, .045), (.30, .045), (.29, .02), (0, .02)], ALU, (0, 1.42, ZF), 'z', 28)); add(tournee('volant', [(.13, .05), (.14, .06), (.13, .07), (.12, .06), (.13, .05)], ROUGE, (0, 1.42, ZF), 'z', 20))
for s in (-1, 1): add(boite('ecran', s * .74 - .22, s * .74 + .22, 1.50, 1.78, ZF + .02, ZF + .05, PLEXI, .008, 2))
add(boite('siege', -.27, .27, 1.26, 1.36, 3.05, 3.55, CARB, .04, 3)); add(boite('dossier', -.26, .26, 1.36, 1.88, 3.50, 3.60, CARB, .04, 3)); add(boite('coussin', -.23, .23, 1.35, 1.40, 3.07, 3.48, TOILE, .02, 3)); add(boite('pied', -.12, .12, FL, 1.28, 3.18, 3.42, CARB, .03, 2))
# ---------- hiloires, poutre d'écoute ----------
hil = nappe('hiloire', [[P(x, y if y else dk(x, z) - .004, z) for x, y in [(XI, YH - .02), (XI + .008, YH - .005), (XI + .03, YH), (1.40, YH), (1.45, YH - .012), (1.50, YH - .05), (1.56, 0), (1.62, 0)]] for z in vers(ZP0 + .05, ZR1 - .12, .3)], GEL); add_(hil, lambda f: f.normal.z + f.normal.x * .1); mh_ = Moule(fondre([hil]), SKID); bpy.data.objects.remove(bpy.data.objects['tout']); ad(mh_.grille('sk', lambda z: XI + .05, lambda z: 1.38, 5.25, 6.5, .04))
add(anneaux('poutre', [[P(x, y, z) for y, z in ((1.44, ZP0 + .03), (1.50, ZP0), (1.60, ZP0), (1.625, ZP0 + .03), (1.625, ZP1 - .03), (1.60, ZP1), (1.50, ZP1), (1.44, ZP1 - .03))] for x in (-2.16, -2.0, 0, 2.0, 2.16)], GEL, 40)); ad(boite('pied', 1.10, 2.14, dk(2.1, 6.7) - .06, 1.52, ZP0 + .02, ZP1 - .02, GEL, .03, 3))
ke = 1.5; w, z, y = 1.95, 6.74, 1.627; add(anneaux('rail', [[P(x, y + dy * ke, z + dx * ke) for dx, dy in RAIL] for x in (-w - .10, w + .10)], NOIR, 40)); RL = [round(y + .078 * ke, 4), z]
for s in (-1, 1): add(boite('butee', *sorted((s * (w + .06), s * (w + .10))), y, y + .045, z - .026, z + .026, NOIR, .005, 1)); poulie((s * (w + .13), y + .02, z), .024, 'y', 1., NOIR, add)
# ---------- colonne de moulin, console des winchs ----------
ZG = 5.42; add(tournee('colonne', [(.17, 0), (.17, .012), (.11, .04), (.085, .12), (.075, .60), (.085, .78), (.095, .80), (.095, .90), (.06, .93), (0, .93)], CARB, (0, FL, ZG), 'y', 24)); add(tournee('axe', [(.028, -.24), (.028, .24)], INOX, (0, FL + .85, ZG), 'x', 12))
for s in (-1, 1): add(tige('bras', [(s * .24, FL + .85, ZG), (s * .24, FL + .85 + s * .13, ZG + s * .20)], .017, CARB, 8)); add(tournee('poing', [(.020, 0), (.026, .02), (.026, .12), (.018, .14), (0, .14)] if s > 0 else [(0, -.14), (.018, -.14), (.026, -.12), (.026, -.02), (.020, 0)], NOIR, (s * .25, FL + .85 + s * .13, ZG + s * .20), 'x', 12))
# ---------- vitres du toit, panneaux solaires, antidérapant ----------
def sur_toit(p, z, d=.006): s = math.sin(math.radians(p)) ** (1 / 3) if p else 0; x = wr(z) * s; q = P(x, dk(x, z) + (dk(0, z) - dk(x, z) + hr(z)) * math.cos(math.radians(p)), z); n = Vector((math.sin(math.radians(p)) ** .8, 0, math.cos(math.radians(p)) ** .8)).normalized(); return q + n * d
def lunette(z0, z1, p0, p1, mat=PLEXI, n=8):                                       # vitre collée, bouts arrondis
    zz = vers(z0, z1, .16); e = lambda z: min(1, max(0, min(z0 - z, z - z1) / .22)) ** .5; pm = (p0 + p1) / 2; add_(nappe('lunette', [[sur_toit(lerp(pm, lerp(p0, p1, i / n), max(.02, e(z))), z) for i in range(n + 1)] for z in [z0, z0 - .03, z0 - .08] + zz[1:-1] + [z1 + .08, z1 + .03, z1]], mat), lambda f: f.normal.x + f.normal.z)
lunette(3.95, 1.35, 46, 80)
def solaire(z0, z1, x0, x1, y_):
    n = 4; X = lambda i: lerp(x0, x1, i / n); add_(nappe('solaire', [[P(X(i), y_(X(i), z) + .007, z) for i in range(n + 1)] for z in vers(z0, z1, .3)], PLEXI), lambda f: f.normal.z)
    for i in range(1, 4): x = lerp(x0, x1, i / 4); ad(filet([(x, y_(x, z) + .0075, z) for z in vers(z0 - .02, z1 + .02, .4)], .0012, ALU, 4))
    for z in vers(z0, z1, .165)[1:-1]: ad(filet([(X(i), y_(X(i), z) + .0075, z) for i in range(n + 1)], .0010, ALU, 4))
solaire(4.25, 2.75, 1.78, 2.44, dk); solaire(2.60, 1.10, 1.78, 2.44, dk); solaire(2.55, 1.25, .10, .72, toit)
mp = Moule(fondre(ponts), SKID); bpy.data.objects.remove(bpy.data.objects['tout']); e_ = lambda z: H(z) - .16
for a, c in ((-1.25, -2.9), (-3.0, -4.25), (-5.15, -6.7), (-7.75, -8.45)): ad(mp.grille('sk', lambda z: .05, lambda z: H(max(zb, z - .28 * lis(-7.2, -8, z))) - .16, c, a, .06, .0045, None, 14))
[ad(mp.grille('sk', a, e, z0, z1, .06, .0040, None, n)) for a, e, z0, z1, n in ((lambda z: 2.50, e_, 1.10, 4.25, 4), (lambda z: wr(z) + .12, lambda z: 1.60, -.9, .9, 6), (lambda z: 1.90, e_, -.9, .9, 6), (lambda z: 1.88, e_, 4.5, 6.45, 6), (lambda z: 1.20, e_, 7.75, 8.6, 9))]
mt = Moule(fondre([rt]), SKID); bpy.data.objects.remove(bpy.data.objects['tout']); ad(mt.grille('sk', lambda z: .04, lambda z: .38, 2.75, 3.9, .05))
for x0, x1, z0, z1 in ((.30, .88, -4.98, -4.40),): capot(x0, x1, z0, z1, dk, ad)
capot(1.62, 2.12, 7.12, 7.62, dk, ad)
# ---------- écrans, au bord du toit ----------
XP, le, he, pas_ = 0., .165, .135, .18; ZE = 4.34; YP = toit(0, 4.3) + .115; add(boite('boitier', XP - pas_ * 1.5 - .016, XP + pas_ * 1.5 + .016, YP - he / 2 - .040, YP + he / 2 + .020, ZE - .10, ZE - .004, CARB, .014, 2)); [add(boite('ecran', XP + (i - 1) * pas_ - le / 2 - .006, XP + (i - 1) * pas_ + le / 2 + .006, YP - he / 2 - .006, YP + he / 2 + .006, ZE - .02, ZE - .001, NOIR, .004, 1)) for i in range(3)]
ad(tige('main', [(1.0, toit(1.0, 4.2) - .01, 4.22), (1.0, toit(1.0, 4.2) + .09, 4.22), (1.0, toit(1.0, 3.2) + .09, 3.25), (1.0, toit(1.0, 3.2) - .01, 3.25)], .013, CARB, 8, .06, 5))
# ---------- bout-dehors, étrave ----------
yb = dk(0, -8.6); add(tige('bout-dehors', [(0, yb - .02, -7.6), (0, yb + .10, -8.9), (0, yb + .20, -11.05)], .078, CARB, 14, .5, 5)); add(tournee('embout', [(.080, 0), (.086, .02), (.086, .12), (.06, .15), (0, .15)][::-1], ALU, (0, yb + .205, -11.16), 'z', 16)); add(boite('selle', -.16, .16, yb - .10, yb + .06, -9.05, -8.75, CARB, .04, 3)); add(tige('sous-barbe', [(0, yb + .13, -11.0), (0, .42, zb - .03)], .008, NOIR, 6)); [ad(tige('sous-barbe', [(0, yb + .19, -11.0), (H(-7.9) - .02, SH(-7.9) - .05, -7.9)], .006, NOIR, 6))]
add(boite('ferrure', -.012, .012, .34, .50, zb - .05, zb + .06, INOX, .003, 1))
# ---------- chandeliers, filières, balcons ----------
HF = .64; xe = lambda z: H(z) - .080; zc = vers(8.62, -7.5, 1.95); by = lambda z: dk(xe(z), z)
for z in zc: ad(tige('chandelier', [(xe(z), by(z) - .01, z), (xe(z) + .02, by(z) + HF, z)], .0135, CARB, 8)); ad(tournee('embase', [(.036, 0), (.036, .006), (.019, .012), (.017, .060), (.013, .064)], NOIR, (xe(z), by(z), z), 'y', 10))
for h in (HF, HF * .53): [ad(tige('filiere', [(xe(p) + .02 * h / HF, by(p) + h, p), (xe(q) + .02 * h / HF, by(q) + h, q)], .0045, NOIR, 5)) for p, q in zip(zc, zc[1:])]
a = zc[-1]; ad(tige('balcon', [(xe(a), by(a) - .01, a), (xe(a) + .02, by(a) + HF, a), (xe(-8.5), by(-8.5) + HF + .03, -8.45), (.30, by(-8.9) + HF + .04, -8.98)], .0165, CARB, 9, .10, 6)); ad(tige('balcon', [(.30, by(-8.9) + HF + .04, -8.98), (.24, by(-8.7) - .01, -8.72)], .0150, CARB, 8)); ad(tige('balcon', [(xe(a), by(a) + HF * .53, a), (xe(-8.45) - .02, by(-8.5) + HF * .53, -8.42), (.27, by(-8.9) + HF * .53, -8.85)], .0120, CARB, 8, .10, 5))
FEU = [.30, by(-8.9) + HF + .075, -8.97]; ad(boite('feu', FEU[0] - .030, FEU[0] + .030, FEU[1] - .035, FEU[1] + .035, FEU[2] - .012 + .008, FEU[2] + .05, NOIR, .010, 2))
ad(tige('balcon', [(xe(8.62), by(8.62) + HF, 8.62), (1.62, by(8.62) + HF, 8.70), (1.62, by(8.62) - .01, 8.70)], .0165, CARB, 9, .10, 6)); ad(tige('balcon', [(xe(8.62), by(8.62) + HF * .53, 8.62), (1.62, by(8.62) + HF * .53, 8.70)], .0120, CARB, 8))
# ---------- portique d'antennes ----------
ya = 2.95; ad(tige('mat', [(1.22, dk(1.22, 8.55) - .02, 8.55), (1.10, ya, 8.62)], .028, CARB, 10)); add(tige('traverse', [(-1.14, ya, 8.62), (1.14, ya, 8.62)], .026, CARB, 10)); ad(tournee('dome', [(.17, 0), (.185, .03), (.185, .14), (.16, .24), (.10, .30), (0, .32)], GEL, (.82, ya + .03, 8.62), 'y', 20)); ad(tournee('gps', [(.045, 0), (.050, .02), (.040, .05), (0, .06)], GEL, (.38, ya + .03, 8.62), 'y', 14)); add(tournee('antenne', [(.008, 0), (.005, 1.1), (0, 1.11)], NOIR, (.10, ya, 8.62), 'y', 6))
POUPE = [0, ya - .045, 8.66]; add(tournee('feu', [(.016, -.02), (.024, -.015), (.024, .035), (.016, .04)], NOIR, (0, ya - .055, 8.635), 'y', 12))
# ---------- voiles en sac, sanglées dans le puits arrière ----------
def sac(x, z0, z1, r, g):
    al = random.Random(g); zz = vers(z0, z1, .12); n = 12; R = []
    for i, z in enumerate(zz): u = i / (len(zz) - 1); k = max(.12, min(1, min(u, 1 - u) / .10)) ** .5; R.append([P(x + r * k * (1 + .05 * al.uniform(-1, 1)) * math.cos(a) * 1.08, FL + r * .92 + r * k * .92 * (1 + .05 * al.uniform(-1, 1)) * math.sin(a), z) for a in [2 * math.pi * j / n for j in range(n)]])
    add(anneaux('sac', R, SAC, 60)); [add(tige('sangle', [(x + (r * 1.11) * math.cos(a), FL + r * .92 + r * 1.0 * math.sin(a), z) for a in [2 * math.pi * j / 14 for j in range(15)]], .010, TOILE, 5, .02, 2)) for z in (lerp(z0, z1, .28), lerp(z0, z1, .72))]
sac(-.55, 8.60, 7.05, .30, 1); sac(.12, 8.66, 7.0, .33, 2); sac(.72, 8.55, 7.1, .22, 3)
# ---------- mât : pied, arcs de pont, haubans ----------
mz, mh, ty = -.8, 28.2, 22.6; r = .17; y = toit(0, mz); add(boite('emplanture', -.26, .26, y - .05, y + .05, mz - .30, mz + .34, CARB, .04, 3)); YM = y + .05
ZA, XA, YA = -.35, 4.05, 1.98; ad(tige('arc', [(.10, YM + .30, mz + .02), (XA, YA + .02, ZA)], .050, CARB, 12)); ad(tige('jambe', [(XA - .10, YA, ZA), (H(ZA) - .10, SH(ZA) + .02, ZA)], .020, CARB, 8)); ad(tige('tirant', [(XA, YA, ZA), (xh(.50, ZA) + .01, .50, ZA)], .009, NOIR, 6)); ad(tige('tirant', [(XA, YA + .01, ZA), (H(-3.6) - .06, SH(-3.6) + .03, -3.6)], .007, NOIR, 6)); ad(tige('tirant', [(XA, YA + .01, ZA), (H(3.0) - .06, SH(3.0) + .03, 3.0)], .007, NOIR, 6)); ad(boite('cadene', XA - .035, XA + .035, YA - .05, YA + .09, ZA - .05, ZA + .05, INOX, .010, 2))
for z, x in ((-7.2, H(-7.2) - .17), (-1.9, H(-1.9) - .17), (8.1, H(8.1) - .30)): taquet((x, dk(x, z) + .001, z), .26, 1.8, ad, INOX)
XR = 1.76; rail_long(lambda z: XR, lambda z: dk(XR, z) + .001, -.55, 1.0, 8); avale(XR, dk(XR, .35), .35, ad, 1.7); CAR = [XR, round(dk(XR, .35) + .115, 3)]; poulie((1.72, dk(1.72, 4.72) + .042, 4.72), .036, 'y', 1.4, NOIR, ad); ad(tournee('embase', [(.052, 0), (.052, .008), (.030, .014), (.012, .020), (0, .020)], INOX, (1.72, dk(1.72, 4.72), 4.72), 'y', 16))
# winchs de bastaque
for x, z in ((2.06, 7.95),): ad(tournee('bastaque', [(.115, 0), (.115, .02), (.085, .04), (.078, .10), (.095, .135), (.110, .150), (.110, .165), (.05, .18), (0, .18)], CARB, (x, dk(x, z) - .002, z), 'y', 22)); poulie((x + .28, dk(x + .28, z) + .05, z + .10), .032, 'x', 1.3, NOIR, ad)
# ---------- piano, sur l'arrière du toit ----------
px, pz, pk = .62, 4.02, 1.2; ad(tournee('semelle', [(.125, -.03), (.125, .002), (.118, .0045), (0, .0045)], GEL, (px, toit(px, pz), pz), 'y', 26)); zq = pz - .42 * pk; XM, ZM, PM, XV, ZV, PV = .30, -.48, .044, .56, .35, .038; corps_piano = [XM, ZM, PM, XV, ZV, PV, round(zq, 4)]; Yr = toit
for i in range(4): x = XM + (i - 1.5) * PM; y = Yr(x, ZM); poulie((x, y + .044, ZM), .026, 'x', 1.1, NOIR, ad); ad(boite('patte', x - .003, x + .003, y - .004, y + .034, ZM - .012, ZM + .012, INOX, .001, 1))
ad(boite('organiseur', XV - .088, XV + .088, Yr(XV + .08, ZV) - .010, Yr(XV + .08, ZV) + .006, ZV - .038, ZV + .038, NOIR, .003, 1)); [ad(tournee('rea', [(.022, .004), (.022, .009), (.017, .013), (.017, .019), (.022, .023), (.022, .027), (0, .027)], NOIR, (XV + (i - 1.5) * PV, Yr(XV, ZV) - .002, ZV), 'y', 12)) for i in range(4)]; ad(boite('couvercle', XV - .088, XV + .088, Yr(XV, ZV) + .026, Yr(XV, ZV) + .031, ZV - .036, ZV + .036, NOIR, .002, 1))
ad(boite('platine', px - .115, px + .110, Yr(px, zq) - .02, Yr(px - .1, zq) + .006, zq - .10, zq + .10, INOX, .004, 1))
for i in range(4): x = px - .085 + i * .055; y = Yr(x, zq); ad(boite('bloqueur', x - .021, x + .021, y, y + .052, zq - .088, zq + .088, NOIR, .010, 2)); ad(tournee('axe', [(.006, -.024), (.006, .024)], INOX, (x, y + .034, zq - .02), 'x', 8))
# ---------- puits des foils ----------
ZFO, YFO = -1.75, .70; DF = Vector((math.cos(math.radians(14)), -math.sin(math.radians(14)), 0)); xf = xh(YFO, ZFO)
ad(anneaux('puits', [[P(xf + d, YFO - (d + .1) * .25 + .10 * k * math.sin(a), ZFO + .47 * k * math.cos(a)) for a in [2 * math.pi * j / 20 for j in range(20)]] for d, k in ((-.10, 1.12), (.012, 1.12), (.022, 1.0), (-.03, .92))], CARB, 40, (False, False)))
FIN = {'maillon', 'rea', 'joue', 'embase', 'tete', 'poignee', 'bloqueur', 'charniere', 'axe', 'patte', 'organiseur', 'couvercle', 'ressort', 'butee', 'chape', 'goupille', 'vis', 'filet', 'gps'}
tout_ = finir(); f_ = [o for o in tout_ if o.name.split('.')[0] in FIN]; detail = assembler(f_, 'detail', 0); corps = assembler([o for o in tout_ if o not in f_], 'imoca', 0)
for k, v in dict(feu=FEU, poupe=POUPE, piano=corps_piano, ecrans=[round(q, 4) for q in (XP, YP, ZE, pas_, le, he)], rail_gv=RL, car=CAR, arc=[XA, YA, ZA], mat=round(YM, 3), pivot=[1.55, 1.56, zs + .10], axe_quille=[0, -.42, -.35], foil_dir=[round(DF.x, 4), round(DF.y, 4)]).items(): corps[k] = v
tri = lambda o: sum(len(p.vertices) - 2 for p in o.data.polygons); print('triangles du corps', tri(corps), 'coque', tri(coque), 'détail', tri(detail))
# ---------- pièces mobiles ----------
def aile(nom, S, mat, n=16, dernier=True):
    """Aile : sections (centre, corde, épaisseur, axe de l'épaisseur). La corde suit l'axe du bateau, bord d'attaque vers l'avant."""
    R = []
    for c, co, ep, nn in S:
        r_ = []
        for j in range(n): a = 2 * math.pi * j / n; u = (1 - math.cos(a)) / 2; e = ep * co * 2.6 * (.2969 * math.sqrt(u) - .126 * u - .3516 * u * u + .2843 * u ** 3 - .1036 * u ** 4) * (1 if a <= math.pi else -1); r_.append(P(*(Vector(c) + Vector((0, 0, (u - .4) * co)) + Vector(nn) * e)))
        R.append(r_)
    return anneaux(nom, R, mat, 50)
pieces.clear(); demi.clear(); O = Vector((xf, YFO, ZFO)); D_ = Vector((DF.x, DF.y, 0)); N_ = Vector((-DF.y, DF.x, 0)); bas_ = O + D_ * 1.95; S_ = [(O - D_ * 2.35, .78, .115, N_), (O - D_ * 1.2, .80, .115, N_), (O, .80, .115, N_), (O + D_ * 1.0, .80, .115, N_), (bas_, .78, .115, N_)]
for k in range(1, 6): a = math.radians(-14 + 76 * k / 5); q = bas_ + Vector((.55 * (math.sin(a) + math.sin(math.radians(14))), .55 * (math.cos(math.radians(14)) - math.cos(a)), 0)); S_.append((q, lerp(.78, .62, k / 5), .12, (-math.sin(a), math.cos(a), 0)))
a = math.radians(62); d_ = Vector((math.cos(a), math.sin(a), 0)); n_ = (-math.sin(a), math.cos(a), 0); c0 = S_[-1][0]; coude_ = aile('foil', S_, CARB); add(coude_); add(aile('bout', [(c0, .62, .12, n_), (c0 + d_ * .5, .55, .12, n_), (c0 + d_ * 1.0, .44, .12, n_), (c0 + d_ * 1.35, .32, .11, n_), (c0 + d_ * 1.50, .16, .10, n_)], ROUGE)); foil = assembler(finir(), 'foil')
pieces.clear(); demi.clear(); X_ = (1, 0, 0); add(aile('voile', [((0, .10, 0), .72, .13, X_), ((0, -1.2, .02), .70, .13, X_), ((0, -2.6, .05), .62, .13, X_), ((0, -3.72, .08), .56, .14, X_)], CARB)); add(anneaux('bulbe', [[P(rr * math.cos(q) * 1.12, -3.86 + rr * .86 * math.sin(q), zz_) for q in [2 * math.pi * j / 16 for j in range(16)]] for zz_, rr in ((-1.55, .02), (-1.45, .12), (-1.15, .22), (-.7, .285), (-.1, .30), (.6, .25), (1.2, .15), (1.7, .05), (1.85, .01))], ROUGE, 60)); quille_ = assembler(finir(), 'quille')
pieces.clear(); demi.clear(); add(aile('pelle', [((0, .02, .02), .42, .13, X_), ((0, -.7, .02), .42, .13, X_), ((0, -1.5, .05), .36, .12, X_), ((0, -2.10, .10), .22, .11, X_), ((0, -2.18, .12), .10, .10, X_)], CARB)); add(tige('meche', [(0, .06, -.02), (0, -.55, -.02)], .045, ALU, 10)); add(boite('chape', -.055, .055, -.50, -.36, -.12, .10, CARB, .015, 2)); add(boite('tete', -.05, .05, .0, .09, -.16, .10, CARB, .02, 2)); add(tige('barre', [(0, .055, -.06), (0, .085, -1.0), (0, .06, -1.85)], .024, CARB, 10, .3, 4)); add(tournee('rotule', [(.018, 0), (.026, .01), (.026, .04), (.012, .055), (0, .055)], NOIR, (0, .075, -1.82), 'y', 10)); safran = assembler(finir(), 'safran')
pieces.clear(); demi.clear(); ph = .078; add(boite('chariot', -.070, .070, -ph + .010, -ph + .036, -.026, .026, ALU, .006, 2)); add(tournee('ressort', [(.012, 0), (.014, .005), (.012, .010), (.014, .015), (.012, .020)], INOX, (0, -ph + .036, 0), 'y', 12)); poulie((0, -.006, 0), .032, 'x', 1.5, NOIR, add); [poulie((s * .076, -ph + .030, 0), .014, 'x', .8, NOIR, add) for s in (-1, 1)]; chariot = assembler(finir(), 'chariot'); chariot.data.transform(Matrix.Scale(ke, 4))
mob = [foil, quille_, safran, chariot]; objs = [corps, coque, detail, *mob]; print('mobiles', {o.name: tri(o) for o in mob})
if len(ARG) < 2: ombrer(corps, .8, 48, .13, [coque], .02); ombrer(coque, .8, 16, .4, [corps]); [ombrer(o, .3, 16, .4) for o in mob]; ombrer(detail, .25, 24, .25, [corps, coque])
if ARG:
    from mathutils import Matrix as M_; coque.data.materials[0] = simple('blanc', (.80, .81, .80), .22, .6); m_ = tournee('mat', [(r, 0), (r, 9)], CARB, (0, YM, mz), 'y', 16); add(boite('mer', -60, 60, -.02, 0, -60, 60, simple('mer', (.02, .07, .10), .12), 0)); cop = []
    for s in (1, -1): q = safran.copy(); q.location = P(s * 1.55, 1.56, zs + .10); bpy.context.scene.collection.objects.link(q); cop.append(q)
    q = foil.copy(); q.data = foil.data.copy(); q.data.transform(M_.Scale(-1, 4, (1, 0, 0))); q.data.flip_normals(); bpy.context.scene.collection.objects.link(q); cop.append(q); safran.hide_render = quille_.hide_render = chariot.hide_render = True
    v_ = [((8.5, 5.2, 15), (0, 1.4, 2.5)), ((-9.5, 4.2, -14), (0, 1.2, -3)), ((17, 2.6, -1), (0, 1.3, -.3)), ((-1.34, 2.42, 5.8), (.4, 1.9, -2)), ((3.2, 5.6, 9.2), (-.2, 1.4, 4.6)), ((0, 2.7, 7.4), (0, 1.6, 3)), ((-3.6, 1.5, -13), (0, .8, -8.6)), ((-3, 2.6, 13), (0, 1.0, 8.6))]; rendre(ARG[0], v_ if len(ARG) < 3 else [v_[int(ARG[2])]], (900, 560), 10 if len(ARG) > 1 else 24, 28)
exporter(objs, os.path.join(SORTIES, 'imoca.glb'))
