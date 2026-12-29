"""Mât, bôme et barres de flèche du croiseur, avec leurs ferrures. python3 blender/mat.py [rendu.jpg] -> blender/sorties/mat.glb
espar : ce qui se voit de partout. ferrures : ce qui ne se voit que de près. bome : origine au vit-de-mulet, vers l'arrière."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from coque import *; from accastillage import *
ZM, Y0, HM, YB, VM, E = -1.25, 1.75, 16.3, 3.15, .145, 4.1                       # comme dans src/phys.js ; VM : du centre du mât à l'axe du vit-de-mulet
A, B = .095, .0575                                                             # demi-longueur et demi-largeur du profil

def puis(v, e): return math.copysign(abs(v) ** e, v)
def profil(a, b, n=36, e=.86, bas=False):
    """Section fermée (travers, long) d'un espar : ovale plein, gorge de ralingue à l'arrière. Du bord de la gorge à l'autre."""
    g, l, c, p = .0048, .0035, .0105, .021; t0 = math.asin((g / b) ** (1 / e)); L = [(b * puis(math.sin(t), e), a * puis(math.cos(t), e)) for t in [t0 + (2 * math.pi - 2 * t0) * i / n for i in range(n + 1)]]
    return L + [(-g, a - l), (-c, a - l - .003), (-c, a - p), (c, a - p), (c, a - l - .003), (g, a - l)]
pf = profil(A, B); ys = pas(1.66, 5.3, .13) + pas(5.3, 7.0, .85)[1:] + [7.2, 7.33, 7.46] + pas(7.46, 11.4, 1.3)[1:] + [11.53, 11.66] + pas(11.66, HM + .1, 1.6)[1:]
espar, fer = [], []; mat = anneaux('mat', [[P(x, y, ZM + z) for x, z in pf] for y in ys], ALU, 32); espar.append(mat)
flanc = lambda z: B * max(0, 1 - (abs(z) / A) ** (2 / .86)) ** (.43)                # demi-largeur du mât à z de son axe
def rivets(L, n, r=.0032):
    for p in L: fer.append(poser(tournee('rivet', [(r, 0), (r * .9, r * .35), (r * .5, r * .6), (0, r * .65)], ALU, (0, 0, 0), 'y', 6), p, n))
def plaque(contour, ep, mat_, vers_, x0=0):
    """Tôle découpée, au contour (z, y), épaisse de ep selon x, du côté vers_."""
    return anneaux('tole', [[P(vers_ * (x0 + e), y, z) for z, y in c] for e, c in ((0, contour), (ep * .7, contour), (ep, [(lerp(sum(q[0] for q in contour) / len(contour), z, .985), lerp(sum(q[1] for q in contour) / len(contour), y, .985)) for z, y in contour]))], mat_, 40)
def gelule(z, y, l, h, n=6): r = l / 2; return [(z + r * math.cos(t), y + (h / 2 - r) * (1 if math.sin(t) >= 0 else -1) + r * math.sin(t)) for t in [2 * math.pi * (i + .5) / (4 * n) for i in range(4 * n)]]

# ---------- sorties de drisse : fente cerclée d'inox, réa au fond ; le bout en sort vers le bas ----------
SORT = []
for s in (-1, 1):
    for i in range(4):
        if s < 0 and i in (1, 2): SORT.append([-.030 + .020 * (i - 1.5) * 2, YB - .098, ZM + VM + .050]); continue      # les bosses de ris sortent de la bôme
        z = (-.045, -.016, .013, .042)[i if s > 0 else 3 - i] ; y = Y0 + 1.42 + (.34, 0, .52, .17)[i]; x = flanc(z)
        fer.append(plaque(gelule(ZM + z, y, .025, .165), .0030, INOX, s, x - .0012)); fer.append(plaque(gelule(ZM + z, y + .004, .0135, .108), .0008, NOIR, s, x + .0019))
        fer.append(tournee('rea', [(.017, -.0052), (.017, -.004), (.0135, 0), (.017, .004), (.017, .0052)], NOIR, (s * (x - .004), y + .030, ZM + z), 'z', 12)); rivets([(s * (x + .0018), y + e, ZM + z) for e in (-.074, .074)], (s, 0, 0), .0036); SORT.append([s * (x + .0080), y + .012, ZM + z])
# ---------- vit-de-mulet : ferrure rivetée, deux oreilles, axe et anneau brisé ----------
za = ZM + A; fer += [boite('ferrure', -.036, .036, YB - .125, YB + .125, za - .012, za + .0045, INOX, .003, 1)] + [boite('oreille', -.021, .021, YB + s * .046 - .004, YB + s * .046 + .004, za, ZM + VM + .019, INOX, .0035, 2) for s in (-1, 1)]
fer += [tournee('axe', [(0, -.070), (.0060, -.069), (.0060, .055), (.0115, .056), (.0115, .061), (0, .063)], INOX, (0, YB, ZM + VM), 'y', 14), tournee('anneau', [(.009, -.0010), (.0105, 0), (.009, .0010), (.0078, 0), (.009, -.0010)], INOX, (0, YB - .063, ZM + VM + .008), 'x', 12)]; rivets([(sx * .028, YB + sy, za + .0045) for sx in (-1, 1) for sy in (-.108, -.075, .075, .108)], (0, 0, 1), .0042)
# ---------- ancrage du hale-bas, au pied ----------
YV = Y0 + .16; fer += [boite('ferrure', -.030, .030, YV - .070, YV + .070, za - .012, za + .0045, INOX, .003, 1), boite('oreille', -.004, .004, YV - .022, YV + .022, za, za + .046, INOX, .0035, 2)]; rivets([(sx * .021, YV + sy, za + .0045) for sx in (-1, 1) for sy in (-.056, .056)], (0, 0, 1), .0042); poulie((0, YV, za + .056), .030, 'x', 1.1, NOIR, fer.append)
# ---------- rail de tangon, son chariot et son anneau ----------
zf = ZM - A; fer += [boite('rail', -.016, .016, 2.55, 5.05, zf - .0135, zf - .0105, ALU, .001, 1), boite('ame', -.007, .007, 2.55, 5.05, zf - .012, zf + .006, ALU, .001, 1)] + [boite('butee', -.019, .019, y - .014, y + .014, zf - .021, zf - .002, NOIR, .004, 1) for y in (2.55, 5.05)]; rivets([(0, y, zf - .0135) for y in pas(2.65, 4.95, .19)], (0, 0, -1), .0034)
YT = 3.72; fer += [boite('chariot', -.027, .027, YT - .060, YT + .060, zf - .030, zf - .005, ALU, .005, 2), tournee('bouton', [(.0085, 0), (.0085, .016), (.0065, .019), (0, .0195)], NOIR, (0, YT + .040, zf - .049), 'z', 12), tige('anneau', [(0, YT - .030, zf - .026), (0, YT - .036, zf - .058), (0, YT + .012, zf - .072), (0, YT + .018, zf - .026)], .0052, INOX, 8, .016, 4)]
# ---------- taquets de drisses de pavillon ----------
for s in (-1, 1):
    x0, z = flanc(.03), ZM + .03; fer.append(anneaux('taquet', [[P(s * (x0 + .021 + r * .9 * math.cos(2 * math.pi * i / 8) + .010 * (h / .056) ** 2), 2.62 + h, z + r * math.sin(2 * math.pi * i / 8)) for i in range(8)] for r, h in ((.0030, -.056), (.0062, -.040), (.0085, -.014), (.0085, .014), (.0062, .040), (.0030, .056))], NOIR, 60))
    fer.append(boite('pied', *sorted((s * (x0 - .003), s * (x0 + .020))), 2.62 - .017, 2.62 + .017, z - .0075, z + .0075, NOIR, .003, 1))
# ---------- jupe : du rond du rouf à l'ovale du mât, serrée par un collier ----------
bpy.ops.import_scene.gltf(filepath=os.path.join(SORTIES, 'rouf.glb')); imp = list(bpy.context.selected_objects); hs = 0
from mathutils.bvhtree import BVHTree
for o in imp:
    if o.type == 'MESH' and o.name.startswith('rouf'): M = o.matrix_world; h = BVHTree.FromPolygons([M @ v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons]).ray_cast(P(.109, 5, ZM), Vector((0, 0, -1)))[0]; hs = max(hs, h.z if h else 0)
for o in imp: bpy.data.objects.remove(o, do_unlink=True)
print('jupe', round(hs, 3)); tor = lambda k, e=0: [(lerp(.112 * math.cos(t), (B + e) * puis(math.cos(t), .86), k), lerp(.112 * math.sin(t), (A + e) * puis(math.sin(t), .86), k)) for t in [2 * math.pi * i / 40 for i in range(40)]]
fer.append(anneaux('jupe', [[P(x, hs + y, ZM + z) for x, z in tor(k, .004)] for y, k in ((-.012, 0), (.002, .04), (.016, .22), (.034, .62), (.052, .93), (.066, 1), (.120, 1), (.124, .985))], NOIR, 50, (False, False))); fer.append(anneaux('collier', [[P(x, hs + y, ZM + z) for x, z in tor(1, e)] for y, e in ((.082, .004), (.082, .0062), (.096, .0062), (.096, .004))], INOX, 30, (False, False))); fer.append(boite('vis', B + .003, B + .017, hs + .080, hs + .098, ZM - .014, ZM + .014, INOX, .002, 1))
# ---------- barres de flèche : profil en aile, pied boulonné, embout ; attaches des bas-haubans ----------
BX = H(ZM + .1) * .93
for y, k, ce in ((7.33, .62, .124), (11.515, .50, .108)):
    for s in (-1, 1):
        a, c = Vector((.046, y - .012, ZM + .012)), Vector((BX * k - .004, y, ZM + .1)); R = []
        for u in (0, .03, .5, .97, 1): m = a.lerp(c, u); g = lerp(ce, ce * .66, u) / 2; e = lerp(.0135, .0095, u); R.append([P(s * m.x, m.y + e * puis(math.sin(t), 1.15), m.z + g * math.cos(t)) for t in [2 * math.pi * i / 14 for i in range(14)]])
        espar.append(anneaux('barre', R, ALU, 50)); m = a.lerp(c, .055)
        espar.append(anneaux('pied', [[P(s * q.x, q.y + e * puis(math.sin(t), .7), q.z + g * puis(math.cos(t), .7)) for t in [2 * math.pi * i / 14 for i in range(14)]] for q, e, g in ((a.lerp(c, -.004), .034, ce * .60), (a.lerp(c, .012), .034, ce * .60), (a.lerp(c, .05), .019, ce * .56), (a.lerp(c, .13), .0165, ce * .53))], ALU, 40))
        espar.append(anneaux('embout', [[P(s * q.x, q.y + e * math.sin(t), q.z + g * math.cos(t)) for t in [2 * math.pi * i / 14 for i in range(14)]] for q, e, g in ((a.lerp(c, .945), .012, ce * .355), (a.lerp(c, .99), .0135, ce * .36), (a.lerp(c, 1.018), .010, ce * .30))], NOIR, 50))
for s in (-1, 1):
    for y, z in ((7.33 - .10, .035), (HM - .60, .02)): espar.append(boite('attache', *sorted((s * (B - .014), s * (B + .010))), y - .050, y + .050, ZM + z - .016, ZM + z + .016, INOX, .003, 1))
# feu de hune et projecteur de pont, sur l'avant
espar += [boite('platine', -.022, .022, 8.92, 9.10, zf - .012, zf + .004, NOIR, .003, 1), tournee('feu', [(0, -.045), (.030, -.045), (.034, -.040), (.034, .030), (.026, .040), (0, .042)], GEL, (0, 9.03, zf - .042), 'y', 14)]
# tête de mât : caisse à réas, potence de l'étai et du pataras
espar += [boite('tete', -.026, .026, HM + .06, HM + .15, ZM - .17, ZM + .19, ALU, .006, 1)]
# ---------- bôme ----------
BH, BL, L0, L1 = .0775, .0505, .085, E + .10; b_ = []; pb = [(x, h) for x, h in profil(BH, BL, 32, .80)]
b_.append(anneaux('bome', [[P(x, h, z) for x, h in pb] for z in pas(L0, L1, .22)], ALU, 32))
em = lambda k: [(BL * k * puis(math.cos(t), .80), BH * k * puis(math.sin(t), .80)) for t in [2 * math.pi * i / 28 for i in range(28)]]
b_ += [anneaux('embout', [[P(x, h, z) for x, h in em(k)] for z, k in ((L0 - .034, .86), (L0 - .030, .93), (L0 - .006, 1.0), (L0 + .012, 1.035), (L0 + .040, 1.035), (L0 + .044, 1.01))], NOIR, 40), boite('tenon', -.0125, .0125, -.040, .040, -.014, L0 - .02, ALU, .006, 2)]
b_ += [anneaux('embout', [[P(x, h, z) for x, h in em(k)] for z, k in ((L1 - .046, 1.01), (L1 - .042, 1.035), (L1 - .012, 1.035), (L1 + .006, 1.0), (L1 + .044, .84), (L1 + .048, .78))], NOIR, 40)]
for x in (-.026, 0, .026): b_ += [tournee('rea', [(.032, -.0088), (.032, -.0068), (.025, -.002), (.025, .002), (.032, .0068), (.032, .0088)], ALU, (x, .014, L1 + .036), 'x', 20)]
b_ += [boite('joue', x - .0022, x + .0022, -.044, .052, L1 + .010, L1 + .066, NOIR, .002, 1) for x in (-.040, -.013, .013, .040)] + [tournee('axe', [(.0055, -.047), (.0055, .047)], INOX, (0, .014, L1 + .036), 'x', 8)]
for x in (-.020, .020): b_ += [tournee('rea', [(.021, -.0075), (.021, -.006), (.016, -.002), (.016, .002), (.021, .006), (.021, .0075)], NOIR, (x, -BH - .010, .150), 'x', 16)]            # sortie des bosses de ris, sous l'avant
b_ += [boite('joue', x - .0014, x + .0014, -BH - .030, -BH + .014, .124, .176, INOX, .001, 1) for x in (-.032, -.008, .008, .032)]
def estrope(z, l, m, k=1.045): return anneaux('estrope', [[P(x, h, z + d) for x, h in em(e)] for d, e in ((-l / 2, 1.004), (-l / 2, k), (l / 2, k), (l / 2, 1.004))], m, 40, (False, False))
def suspendu(z, q):                                                              # estrope cousue autour de la bôme, manille, poulie : axe du réa à BAS sous le pivot
    b_.append(estrope(z, .036, NOIR)); b_.append(tige('manille', [(-.011, -BH - .001, z), (-.011, -BH - .019, z), (.011, -BH - .019, z), (.011, -BH - .001, z)], .0032, INOX, 6, .006, 3)); poulie((0, -BAS, z), q, 'x', 1.15, NOIR, b_.append); b_.append(boite('chape', -.0085, .0085, -BAS + q * .7, -BH - .012, z - .008, z + .008, INOX, .002, 1))
BAS = .128
for z in (2.35, 2.26): suspendu(z, .029)
b_ += [boite('platine', -.024, .024, -BH - .004, -BH + .010, E * .33 - .075, E * .33 + .075, INOX, .002, 1)]; poulie((0, -BAS, E * .33), .027, 'x', 1.1, NOIR, b_.append); b_.append(boite('chape', -.0085, .0085, -BAS + .018, -BH, E * .33 - .009, E * .33 + .009, INOX, .002, 1))
for z in (E * .33 - .055, E * .33 + .055): b_ += [tournee('tete', [(.0062, 0), (.0062, -.0016), (.003, -.003), (0, -.0032)][::-1], INOX, (x, -BH - .004, z), 'y', 8) for x in (-.014, .014)]
b_ += [estrope(E - .02, .042, GEL, 1.05), estrope(3.62, .022, GEL, 1.035), estrope(3.30, .022, GEL, 1.035)]          # point d'écoute, et amarrage des bosses de ris

for o in espar + fer + b_:
    if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
esp, fr_, bo = assembler(espar, 'espar', 0), assembler(fer, 'ferrures'), assembler(b_, 'bome')
ombrer(esp, .10, mini=.5, autres=[fr_]); ombrer(fr_, .06, mini=.32, autres=[esp]); ombrer(bo, .06, mini=.38)
esp['sorties'] = [round(q, 4) for p in SORT for q in p]; esp['pivot'] = VM; esp['aile'] = [round(BX * .62, 4), 7.33, round(BX * .5, 4), 11.515, ZM + .1]; esp['halebas'] = [0, YV, ZM + A + .056]; esp['taquet'] = [round(flanc(.03) + .02, 4), 2.62, ZM + .03]; esp['jupe'] = round(hs, 4)
bo['bas'] = BAS; bo['ris'] = [round(L1 + .036, 4), .040]; bo['arriere'] = 3.62; bo['avant'] = 3.30; bo['demi'] = [BL, BH]; bo['bout'] = L1 + .048
exporter([esp, fr_, bo], os.path.join(SORTIES, 'mat.glb'))
for o in (esp, fr_, bo): print(o.name, sum(len(p.vertices) - 2 for p in o.data.polygons), 'triangles')
if len(sys.argv) > 1:
    bo.data.transform(Matrix.Translation(P(0, YB, ZM + VM)) @ Matrix.Rotation(-.35, 4, 'Z'))
    bpy.ops.import_scene.gltf(filepath=os.path.join(SORTIES, 'rouf.glb'))
    for o in bpy.context.selected_objects:
        if o.type == 'MESH' and not o.name.startswith('rouf'): o.hide_render = True
    V = [((-.95, 3.25, -.35), (0, 3.05, -1.0)), ((.8, 3.3, -2.2), (0, 3.3, -1.2)), ((-.7, 2.2, -.4), (0, 1.95, -1.15)), ((-1.9, 3.2, 3.6), (-1.35, 3.1, 2.6)), ((-.2, 2.5, .6), (-.4, 3.05, .5)), ((.9, 6.7, .2), (.1, 7.33, -1.2))]; rendre(sys.argv[1], V[int(sys.argv[2]):int(sys.argv[3])] if len(sys.argv) > 3 else V, (760, 560), 24, 26)
