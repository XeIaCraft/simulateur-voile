"""Winch self-tailing du jeu. python3 blender/winch_jeu.py [taille des textures] [garde] -> blender/sorties/winch.glb
garde : reprend les textures déjà cuites (10 s au lieu de 2 min) quand seuls les bouts ou la version légère changent.

Objets exportés : socle (fixe), bras (guide de sortie, à tourner vers le cockpit), tambour (tourne), manivelle et son
enfant poignee (tourne sur elle-même), et l'écoute : charge_B / charge_T (trois tours, dans les mâchoires) et libre_B /
libre_T (deux tours mous), B pour le winch bâbord et T pour tribord. Tout tourne dans le sens horaire vu de dessus, comme
en vrai : l'écoute arrive de l'avant et se pose du côté tribord du tambour.
"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils import *
TAILLE = int(sys.argv[1]) if len(sys.argv) > 1 else 1024; ICI = os.path.dirname(os.path.abspath(__file__)); SORTIE = os.path.join(ICI, 'sorties'); R = .0062; TUILE = 2 * math.pi * R
vide(); N, F = 56, 288                                                         # facettes autour : version légère, version fine

# ---------- matières ----------
def inox(nom, rug, brosse=0., grain=0.):
    m = Matiere(nom, (.76, .765, .77), rug, 1.); taches = m.bruit(24, 8, .6); fines = m.bruit(150, 4, .6, dist=1.)
    # traces : sel séché et doigts (plus mat par plaques), micro-rayures brillantes, crasse au fond des angles
    r = m.calc('ADD', m.plage(taches, .42, .72, rug * .75, rug * 1.7), m.plage(fines, .55, .8, 0., .06)); ray = 0
    for i, a in enumerate((.3, 1.4, 2.5)): ray = m.calc('ADD', m.plage(m.bruit(1, 2, .5, m.pos((40 + 17 * i, 900, 40), (.2 * i, .4, a))), .66, .72, 0, 1), ray)
    m.mettre('Roughness', m.calc('ADD', r, m.calc('MULTIPLY', ray, .05))); cr = m.plage(m.creux(.005), .25, .8, 0, 1, True)
    m.mettre('Base Color', m.melange(cr, (.30, .285, .26), m.melange(m.plage(taches, .5, .75, 0, .35), (.77, .775, .78), (.66, .66, .65))))
    if brosse: m.relief(m.bruit(1, 5, .7, m.pos((9, 2600, 1), source='UV')), .00012, brosse)
    if grain: m.relief(m.bruit(1500, 2), .00012, grain)
    m.relief(ray, -.00004, .5); return m.m
POLI, BROSSE, GRENU = inox('inox poli', .09), inox('inox tourné', .17, .5), inox('inox grenaillé', .34, 0., .9)
def noir(nom, rug, ech, prof):
    m = Matiere(nom, (.014, .0145, .016), rug); u = m.plage(m.bruit(30, 6), .45, .7, 0, 1); m.mettre('Base Color', m.melange(u, (.013, .0135, .015), (.035, .036, .038))); m.mettre('Roughness', m.plage(u, 0, 1, rug - .1, rug + .12)); m.relief(m.n('TexVoronoi', {'Vector': m.pos(), 'Scale': ech}).outputs[0], prof, .8); return m.m
NYLON, GOMME = noir('nylon', .45, 1400, .00008), noir('gomme', .62, 700, .00022)

# ---------- profils ----------
embase = [(0, 0), (.0935, 0), (.0965, .0022), (.0965, .0088), (.093, .0125), (.080, .016), (.0765, .021), (.0745, .028), (.028, .028)]
tambour = [(.03, .029), (.079, .029), (.0815, .0315), (.081, .035), (.074, .0405), (.066, .047), (.0625, .056), (.0615, .070), (.0618, .088), (.064, .100), (.0695, .109), (.0765, .114), (.0785, .117), (.077, .1195), (.05, .120)]
mach = lambda z, s: [(.045, z), (.0835, z), (.0862, z + s * .0022), (.0855, z + s * .0052), (.066, z + s * .0098), (.045, z + s * .0105)][::s]
chapeau = [(.045, .1475), (.0835, .1475), (.0852, .150), (.0846, .1555), (.078, .1615), (.060, .1655), (.036, .1672), (.0325, .1662), (.0318, .1605), (.0155, .1602)]
nervures = lambda a, r, z: .0013 * max(0, math.cos(a * 30)) ** 3 * min(1, max(0, (z - .046) / .006)) * min(1, max(0, (.108 - z) / .006)) if r < .068 else 0
dents = lambda a, r, z: .0012 * max(0, math.cos(a * 36)) ** 2 if .05 < r < .078 else 0
etoile = lambda a, r, z: .0026 * math.cos(a * 8)
moyeu = [(0, -.012), (.0235, -.012), (.0245, -.0105), (.0245, .017), (.022, .020), (.0148, .0205)]; levier = [(.0148, .0203), (.0145, .0225), (.0135, .0268), (.009, .0278), (0, .028)]
poignee = [(0, .021), (.0205, .021), (.0225, .024), (.0215, .030), (.0178, .040), (.0165, .058), (.0172, .078), (.0190, .096), (.0208, .110), (.0205, .120), (.0165, .127), (.008, .1305), (0, .131)]; bague = [(.0, .0125), (.0195, .0125), (.0205, .0145), (.0205, .0195), (.0190, .0215), (.012, .0215)]
doigts = lambda a, r, z: -.0009 * max(0, math.cos((z - .044) / .0175 * 2 * math.pi)) * (.044 < z < .102) + .0004 * math.cos(a * 14) * (.036 < z < .104)
bras_m = [(.012, .004, .034, .023), (.035, .0045, .032, .022), (.08, .008, .026, .018), (.16, .014, .0235, .0155), (.215, .017, .026, .0155), (.238, .0172, .031, .016), (.2575, .0172, .024, .015), (.2615, .0172, .014, .013)]
def ovale(nom, pts, K, mat): return objet(nom, maille(nom, *section(pts, K)), mat, True, 40)
def fin(nom, prof, mat, mod=None, z=0): o = objet(nom + '_f', tour(nom + '_f', serrer(arrondir(prof, .0009, 3), .0012), F, mod), mat); o.location.z = z; return o
def leger(nom, prof, n=N, ar=.0009, mod=None): return objet(nom, tour(nom, arrondir(prof, ar, 1), n, mod), None, True, 48)
def joindre(nom, objs): choisir(objs); bpy.ops.object.join(); objs[0].name = nom; objs[0].data.name = nom; return objs[0]
def vis(k, a, n): o = objet(f'vis{k}', tour('vis', [(.0060, .0110), (.0060, .0158), (.0052, .0173), (.0031, .0177), (.0029, .0150), (0, .0150)], n, None if n < 40 else lambda a, r, z: .0003 * math.cos(a * 6) if r < .003 and z > .0151 else 0), None if n < 40 else POLI, True, 30); o.location = (.0866 * math.cos(a), .0866 * math.sin(a), 0); return o
def appliquer(objs):
    choisir(objs); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
def gravure(txt, r, z, h, a0):
    """Lettres posées en rond sur le chapeau."""
    out = []
    for i, c in enumerate(txt):
        if c == ' ': continue
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = c; cu.size = h; cu.extrude = .00025; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; o = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(o)
        a = a0 - i * h * .78 / r; o.location = (r * math.cos(a), r * math.sin(a), z); o.rotation_euler = (0, 0, a - math.pi / 2); choisir([o]); bpy.ops.object.convert(target='MESH'); o = bpy.context.object; o.data.materials.append(GRENU); out.append(o)
    appliquer(out); return out

# ---------- version fine ----------
AV = [i / 6 * 2 * math.pi + .25 for i in range(6)]
f_socle = [fin('embase', embase, POLI)] + [vis(i, a, 48) for i, a in enumerate(AV)]; appliquer(f_socle)
f_tambour = [fin('tamb', tambour, BROSSE, nervures), fin('mb', mach(.1215, 1), BROSSE, dents), fin('mh', mach(.1475, -1), BROSSE, dents), fin('chap', chapeau, POLI), fin('creux', [(.0155, .1602), (.0146, .159), (.0146, .124), (0, .124)], GRENU, etoile)] + gravure('44 ST', .058, .1660, .0105, math.radians(118)) + gravure('2 VITESSES', .058, .1660, .0072, math.radians(-50))
bras_p = [(.036, .1345, .020, .0062), (.058, .1345, .016, .0062), (.082, .1345, .015, .0066), (.0935, .1345, .017, .0085), (.1005, .1345, .015, .0080)]
f_bras = [ovale('bras_f', bras_p, 48, POLI)]
b = ovale('bm_f', bras_m, 64, BROSSE); f_mani = [b, fin('moyeu', moyeu, POLI), fin('levier', levier, NYLON), fin('bague', bague, POLI)]; f_mani[3].location = (.243, 0, .0045); appliquer(f_mani)
f_poig = [fin('poi', poignee, GOMME, doigts)]; f_poig[0].location = (0, 0, .0045); appliquer(f_poig)

# ---------- version légère ----------
l = [leger('embase', embase[1:-1])] + [vis(i, a, 12) for i, a in enumerate(AV)]; appliquer(l); socle = joindre('socle', l)
tamb = joindre('tambour', [leger('t0', tambour[1:-1]), leger('t1', [(.076, .1215)] + mach(.1215, 1)[1:5] + [(.058, .1315)], N, .0005), leger('t2', [(.058, .1375)] + mach(.1475, -1)[1:5], N, .0005), leger('t3', chapeau[1:]), leger('t4', [(.0155, .1602), (.0146, .150), (0, .150)], 16, .0002)])
bras = projeter(ovale('bras', bras_p, 10, None))
l = [projeter(ovale('m0', bras_m, 14, None)), leger('m1', moyeu, 28), leger('m2', levier, 20), leger('m3', bague, 20)]; l[3].location = (.243, 0, .0045); appliquer(l); mani = joindre('manivelle', l)
poig = leger('poignee', poignee, 22); poig.location = (0, 0, .0045); appliquer([poig])
legeres = [socle, tamb, bras, mani, poig]; deplier(legeres, .005)
# rangés à l'écart les uns des autres pour que la manivelle n'assombrisse pas le tambour
sol = objet('sol', maille('sol', [(-.4, -.4, 0), (.4, -.4, 0), (.4, .4, 0), (-.4, .4, 0)], [(0, 1, 2, 3)]), Matiere('sol', (.7, .7, .7)).m); sol.location.z = -.0005
paires = [(socle, f_socle), (tamb, f_tambour), (bras, f_bras), (mani, f_mani), (poig, f_poig)]
for k, (a, fs) in enumerate(paires[3:]):
    for o in [a, *fs]: o.location.x += 1.5 + k
if 'garde' in sys.argv: reprendre(legeres, SORTIE, 'winch')
else: cuire(paires, TAILLE, SORTIE, 'winch', sol=[sol])
for k, (a, _) in enumerate(paires[3:]): a.location.x -= 1.5 + k
mani.location = (0, 0, .166); poig.parent = mani; poig.location = (.243, 0, 0); bras.rotation_euler = (0, 0, 0)

# ---------- écoute sur le tambour ----------
COR = bpy.data.materials.new('cordage'); objets = [socle, tamb, bras, mani, poig]
def bout(nom, sortie, charge):
    r0 = .0622 + R - .0004; C = []; deg = math.radians
    tours = (3 if charge else 1) * 360 + ((-sortie) % 360); fin_z = .053 + (.0128 if charge else .0135) * (tours / 360 - (.72 if charge else 0)); n = int(tours / 9)
    C.append((r0, .10, .0535)); C.append((r0, .05, .0532))
    for i in range(n + 1):
        t = i / n * tours; a = -deg(t); u = max(0, (t - tours + 285) / 285) if charge else 0; m = min(1, u / .22); m = m * m * (3 - 2 * m)   # u : trajet vers les mâchoires puis dedans
        z = min(.053 + .0128 * t / 360, fin_z); z += (.1345 - z) * m; r = r0 + (.0725 - r0) * m + (.0028 * math.sin(t / 47) ** 2 + .0012 if not charge else 0); C.append((r * math.cos(a), r * math.sin(a), z))
    a = deg(sortie); d = Vector((math.sin(a), -math.cos(a), 0)); p = Vector(C[-1])                      # sortie tangente, sens horaire
    C += [p + d * .03 + Vector((0, 0, -.0008)), p + d * .055 + Vector((0, 0, -.004 if charge else -.006))]
    L = sum((Vector(q) - Vector(p)).length for p, q in zip(C, C[1:])); me = tube(nom, lissage(C, int(L / (.0085 if charge else .0105))), R, 8, TUILE); o = objet(nom, me, COR); o['bout'] = [*C[-1]]; o['sens'] = [*(Vector(C[-1]) - Vector(C[-2])).normalized()]; objets.append(o)
for c, s in (('B', 35), ('T', 290)): bout('charge_' + c, s, True); bout('libre_' + c, s, False)
# ---------- de loin et pour l'ombre ----------
objets.append(alleger([socle, tamb, bras], 'loin', .12)); r0 = .0622 + R
for k in range(3): a = objet(f'l{k}', tube(f'l{k}', [Vector((r0 * math.cos(-i / 20 * 2 * math.pi), r0 * math.sin(-i / 20 * 2 * math.pi), .0535 + .0128 * (k + i / 20))) for i in range(21)], R, 5, TUILE), COR); objets.append(a)
joindre('loin_bout', objets[-3:]); del objets[-2:]
exporter(objets, os.path.join(SORTIE, 'winch.glb'))
