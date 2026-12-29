"""Cockpit, barre, rouf et pont du croiseur vus de loin : une seule pièce légère, une seule matière, la couleur dans les sommets.
À lancer après cockpit.py, barre.py, rouf.py et pont.py. python3 blender/loin.py -> blender/sorties/loin.glb"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from coque import *
import numpy as np
from PIL import Image
vide(); hexa = lambda h: [((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (1, 3, 5)]
def moyenne(f): a = np.asarray(Image.open(os.path.join(SORTIES, f)).convert('RGB')) / 255; return list((((a + .055) / 1.055) ** 2.4).mean((0, 1)))
# mêmes couleurs que MAT dans src/modeles.js ; le métal, qui reflète le ciel, devient un gris clair
COUL = dict(gelcoat=hexa('#dedbd1'), antiderapant=hexa('#cfccc2'), teck=moyenne('teck_couleur.png'), noir=hexa('#17181a'), plexi=hexa('#0a0f12'), inox=(.42, .45, .48), alu=(.36, .38, .40), cuir=moyenne('cuir_couleur.png'), corde=hexa('#cfc8b4'), rouge=hexa('#b3261c'), toile=hexa('#1b466b'), bosse=hexa('#2c6f9e'), bouee=hexa('#f0bf1c'), bouee_b=hexa('#cfd4d4'), etiquette=(.5, .5, .5))
WZ, garde = 3.5, {'cockpit': 1, 'capot': 1, 'panneaux': 1, 'rouf': 1, 'poste': 1, 'table': 1, 'roue': 1, 'pont': 1, 'tambour': 1}; L = []
for f in ('cockpit', 'barre', 'rouf', 'pont'):
    avant = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(SORTIES, f + '.glb'))
    for o in set(bpy.data.objects) - avant:
        if o.type != 'MESH' or o.name.split('.')[0] not in garde: continue
        o.data.transform(o.matrix_world); o.matrix_world = Matrix(); d = {'poste': (0, FL, WZ), 'table': (0, FL, WZ), 'roue': (0, FL + .88, WZ + .16), 'tambour': (0, 1.47, -5.09)}.get(o.name.split('.')[0]); d and o.data.transform(Matrix.Translation(P(*d)))
        me = o.data; ao = me.color_attributes[0]; val = [c.color[0] for c in ao.data]; coins = ao.domain == 'CORNER'; new = me.color_attributes.new('Loin', 'FLOAT_COLOR', 'CORNER'); noms = [m.name.split('.')[0] for m in me.materials]
        for p in me.polygons:
            c = COUL[noms[p.material_index]]
            for li in p.loop_indices: q = val[li if coins else me.loops[li].vertex_index]; a = (.45 + .55 * q) * min(1, q / .3) ** 2.5; new.data[li].color = (c[0] * a, c[1] * a, c[2] * a, 1)
        # sans les petites pièces ni les disques de moins de 4 cm
        bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); vus = set(); jeter = []
        for v0 in bm.verts:
            if v0 in vus: continue
            pile, ile = [v0], []; vus.add(v0)
            while pile:
                v = pile.pop(); ile.append(v)
                for e in v.link_edges:
                    w = e.other_vert(v)
                    if w not in vus: vus.add(w); pile.append(w)
            q = [[v.co[k] for v in ile] for k in range(3)]
            d = math.dist([min(x) for x in q], [max(x) for x in q])
            if d < .09 or d > 4 and f == 'pont': jeter += ile                     # les câbles, trop fins, sont remplacés par des traits dans le jeu
        bmesh.ops.delete(bm, geom=jeter, context='VERTS'); bm.to_mesh(me); bm.free()
        for a in [a.name for a in me.color_attributes if a.name != 'Loin']: me.color_attributes.remove(me.color_attributes[a])
        me.materials.clear(); L.append(o)
m = bpy.data.materials.new('loin')
for o in L:
    o.data.materials.append(m); n = len(o.data.polygons); cible = {'cockpit': 2600, 'capot': 160, 'panneaux': 80, 'rouf': 3400, 'poste': 700, 'table': 60, 'roue': 420, 'pont': 2000, 'tambour': 120}[o.name.split('.')[0]]
    d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, cible / sum(len(p.vertices) - 2 for p in o.data.polygons)); d.use_collapse_triangulate = True; choisir([o]); bpy.ops.object.modifier_apply(modifier='d'); print(o.name, n, '->', len(o.data.polygons))
o = assembler(L, 'loin', 0); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.set_sharp_from_angle(angle=math.radians(38)); o.data.attributes.active_color_name = o.data.attributes.default_color_name = 'Loin'
exporter([o], os.path.join(SORTIES, 'loin.glb'))
