"""Outils communs aux modèles du jeu : formes, matières, dépliage, cuisson des textures, export glTF.

Repère Blender : x tribord, y avant, z haut, en mètres. L'export glTF donne le repère du jeu : x tribord, y haut, avant vers -z.
Chaque pièce existe en deux versions : fine (tous les détails) et légère (celle du jeu). Les détails de la fine sont
cuits dans les textures de la légère. Le soleil n'est jamais cuit : seulement couleur, relief, rugosité, métal, occlusion.
"""
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector, Matrix

def vide():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene

# ---------- formes ----------
def objet(nom, me, mat=None, lisse=True, angle=None):
    o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o)
    if mat: me.materials.append(mat)
    if lisse:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        if angle: me.set_sharp_from_angle(angle=math.radians(angle))
    return o
def maille(nom, v, f): me = bpy.data.meshes.new(nom); me.from_pydata(v, [], f); me.update(); return me
def tour(nom, prof, n, mod=None):
    """Pièce tournée : profil [(rayon, hauteur)] autour de z. mod(angle, r, z) ajoute du relief."""
    v, f, uv, m = [], [], [], len(prof); lo = [0]
    for (a, b), (c, d) in zip(prof, prof[1:]): lo.append(lo[-1] + math.hypot(c - a, d - b))
    for i in range(n + 1):
        a = 2 * math.pi * i / n
        for r, z in prof: rr = r + (mod(a % (2 * math.pi), r, z) if mod else 0); v.append((rr * math.cos(a), rr * math.sin(a), z))
    for i in range(n):
        for j in range(m - 1): a, b = i * m + j, (i + 1) * m + j; f.append((a, b, b + 1, a + 1))
    me = maille(nom, v, f); c = me.uv_layers.new(name='UVMap')                 # u : tour complet, v : le long du profil, en mètres
    rm = max(r for r, z in prof)
    for p in me.polygons:
        for li, vi in zip(p.loop_indices, p.vertices): c.data[li].uv = (vi // m / n * 2 * math.pi * rm, lo[vi % m])
    b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-6); b.to_mesh(me); b.free(); return me   # recoud le raccord, le dépliage reste
def serrer(prof, pas):
    """Ajoute des points au profil pour la version fine."""
    out = [prof[0]]
    for (a, b), (c, d) in zip(prof, prof[1:]):
        k = max(1, math.ceil(math.hypot(c - a, d - b) / pas)); out += [(a + (c - a) * i / k, b + (d - b) * i / k) for i in range(1, k + 1)]
    return out
def arrondir(prof, r=.0008, n=2, vif=25):
    """Casse les angles vifs d'un profil : c'est l'arête brillante qui fait vrai."""
    out = [prof[0]]
    for p, q, s in zip(prof, prof[1:], prof[2:]):
        a, b, c = Vector(p), Vector(q), Vector(s); u, w = (a - b), (c - b); d = min(r, u.length * .45, w.length * .45)
        if u.length < 1e-7 or w.length < 1e-7 or math.degrees(math.pi - u.angle(w)) < vif: out.append(q); continue
        A, C = b + u.normalized() * d, b + w.normalized() * d
        for i in range(n + 1): t = i / n; out.append(tuple(A.lerp(b, t).lerp(b.lerp(C, t), t)))
    return out + [prof[-1]]
def section(pts, K, e=.45):
    """Barre à section rectangulaire arrondie, le long de x : [(x, z, largeur, hauteur)]."""
    v, f = [], []
    for x, z, w, h in pts:
        for k in range(K): a = 2 * math.pi * k / K; c, s = math.cos(a), math.sin(a); v.append((x, w / 2 * math.copysign(abs(c) ** e, c), z + h / 2 * math.copysign(abs(s) ** e, s)))
    for i in range(len(pts) - 1):
        for k in range(K): a, b = i * K + k, i * K + (k + 1) % K; f.append((a, b, b + K, a + K))
    return v, f + [tuple(range(K))[::-1], tuple(range((len(pts) - 1) * K, len(pts) * K))]
def lissage(pts, n):
    """Courbe de Catmull-Rom échantillonnée régulièrement : n points."""
    P = [Vector(p) for p in pts]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; C = []
    for i in range(1, len(P) - 2):
        for k in range(24):
            t = k / 24; a, b, c, d = P[i - 1:i + 3]; C.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    C.append(P[-2]); L = [0]
    for a, b in zip(C, C[1:]): L.append(L[-1] + (b - a).length)
    out, j = [], 0
    for i in range(n):
        s = L[-1] * i / (n - 1)
        while j < len(L) - 2 and L[j + 1] < s: j += 1
        out.append(C[j].lerp(C[j + 1], (s - L[j]) / max(1e-9, L[j + 1] - L[j])))
    return out
def tube(nom, C, r, K, tuile, aplati=None):
    """Cordage : tube le long des points C. u : longueur / tuile, v : tour. aplati(i) : écrasement contre le support."""
    v, f, uvs, s = [], [], [], 0; up = Vector((0, 0, 1)); n = None
    for i, p in enumerate(C):
        t = (C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]).normalized()
        n = (up - t * up.dot(t)).normalized() if n is None else (n - t * n.dot(t)).normalized(); b = t.cross(n)
        if i: s += (p - C[i - 1]).length
        for k in range(K + 1): a = 2 * math.pi * k / K; v.append(p + (n * math.cos(a) + b * math.sin(a)) * r); uvs.append((s / tuile, k / K))
    for i in range(len(C) - 1):
        for k in range(K): a = i * (K + 1) + k; f.append((a, a + K + 1, a + K + 2, a + 1))
    me = maille(nom, v, f); c = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        for li, vi in zip(p.loop_indices, p.vertices): c.data[li].uv = uvs[vi]
    return me

# ---------- matières ----------
class Matiere:
    """Petit atelier de nœuds. Coordonnées : position de l'objet, en mètres."""
    def __init__(s, nom, couleur=(.8, .8, .8), rug=.5, metal=0.):
        s.m = bpy.data.materials.new(nom); s.m.use_nodes = True; s.nt = s.m.node_tree; s.b = next(n for n in s.nt.nodes if n.type == 'BSDF_PRINCIPLED')
        s.mettre('Base Color', (*couleur, 1)); s.mettre('Roughness', rug); s.mettre('Metallic', metal); s.tc = s.nt.nodes.new('ShaderNodeTexCoord'); s.rel = None
    def mettre(s, e, v):
        if hasattr(v, 'links'): s.nt.links.new(v, s.b.inputs[e])
        else: s.b.inputs[e].default_value = v
    def n(s, t, entrees=None, **k):
        x = s.nt.nodes.new('ShaderNode' + t)
        for a, v in k.items(): setattr(x, a, v)
        for a, v in (entrees or {}).items():
            if hasattr(v, 'links'): s.nt.links.new(v, x.inputs[a])
            else: x.inputs[a].default_value = v
        return x
    def pos(s, ech=(1, 1, 1), rot=(0, 0, 0), source='Object'): return s.n('Mapping', {'Vector': s.tc.outputs[source], 'Scale': ech, 'Rotation': rot}).outputs[0]
    def bruit(s, ech, detail=5., rug=.55, vec=None, dist=0.): return s.n('TexNoise', {'Vector': vec or s.pos(), 'Scale': ech, 'Detail': detail, 'Roughness': rug, 'Distortion': dist}).outputs[0]
    def plage(s, x, a, b, c, d, doux=False): return s.n('MapRange', {'Value': x, 'From Min': a, 'From Max': b, 'To Min': c, 'To Max': d}, interpolation_type='SMOOTHSTEP' if doux else 'LINEAR').outputs[0]
    def calc(s, op, a, b=0.): return s.n('Math', {0: a, 1: b}, operation=op).outputs[0]
    def melange(s, t, a, b, mode='MIX'):
        x = s.nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = mode
        for i, v in ((0, t), (6, a), (7, b)):
            if hasattr(v, 'links'): s.nt.links.new(v, x.inputs[i])
            else: x.inputs[i].default_value = v if i == 0 else (*v[:3], 1)
        return x.outputs[2]
    def rampe(s, x, stops):
        r = s.n('ValToRGB', {0: x}); e = r.color_ramp.elements
        while len(e) < len(stops): e.new(.5)
        for q, (p, c) in zip(e, stops): q.position = p; q.color = (*c, 1)
        return r.outputs[0]
    def relief(s, h, prof, force=1.):
        """h de 0 à 1, prof en mètres."""
        k = {'Height': h, 'Strength': force, 'Distance': prof}
        if s.rel: k['Normal'] = s.rel
        s.rel = s.n('Bump', k).outputs[0]; s.nt.links.new(s.rel, s.b.inputs['Normal'])
    def creux(s, dist=.006): return s.n('AmbientOcclusion', {'Distance': dist}, samples=8).outputs['AO']   # 0 au fond des angles

# ---------- dépliage et cuisson ----------
def choisir(objs, actif=None):
    for o in bpy.context.view_layer.objects: o.select_set(False)
    for o in objs: o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = actif or objs[0]
def projeter(o, angle=50):
    """Dépliage automatique d'une pièce qui n'est pas tournée."""
    choisir([o]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(angle), island_margin=.01, correct_aspect=False); bpy.ops.object.mode_set(mode='OBJECT'); return o
def deplier(objs, marge=.004):
    """Range les dépliages de tous les objets dans une seule image, à la même échelle."""
    choisir(objs); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=marge, rotate=True, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
def cycles(ech=16):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = ech; c.use_adaptive_sampling = False; c.use_denoising = False; sc.render.bake.use_selected_to_active = True; return sc
def _canal(mats, canal):
    """Branche une entrée du matériau sur une émission, pour la cuire telle quelle. Rend de quoi remettre en place."""
    retour = []
    for m in mats:
        nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); e = nt.nodes.new('ShaderNodeEmission'); i = b.inputs[canal]
        if i.links: nt.links.new(i.links[0].from_socket, e.inputs[0])
        else: v = i.default_value; e.inputs[0].default_value = tuple(v) if hasattr(v, '__len__') else (v, v, v, 1)
        nt.links.new(e.outputs[0], out.inputs[0]); retour.append((nt, e, b, out))
    return retour
def cuire(paires, taille, dossier, nom, ech_ao=48, gonfle=.0025, sol=()):
    """paires : [(légère, [fines])]. sol : objets qui assombrissent les creux sans être cuits.
    Écrit nom_couleur.png, nom_orm.png (occlusion, rugosité, métal) et nom_relief.png, et rend le matériau du jeu."""
    sc = cycles(1); img = {}; legeres = [a for a, _ in paires]; fines = [x for _, l in paires for x in l]; mats = {s.material for o in fines for s in o.material_slots}
    jeu = bpy.data.materials.new(nom); jeu.use_nodes = True; nt = jeu.node_tree; noeud = nt.nodes.new('ShaderNodeTexImage'); nt.nodes.active = noeud
    for o in legeres: o.data.materials.clear(); o.data.materials.append(jeu)
    def passe(cle, sorte, ech, couleur=False, fond=(0, 0, 0, 1)):
        im = bpy.data.images.new(f'{nom}_{cle}', taille, taille, float_buffer=True, is_data=not couleur); im.generated_color = fond; noeud.image = im; sc.cycles.samples = ech
        for a, l in paires:
            caches = [o for o in fines if o not in l and sorte != 'AO'] + [o for o in legeres if o is not a] + ([] if sorte == 'AO' else list(sol))
            for o in bpy.context.view_layer.objects: o.hide_render = o in caches
            choisir([*l, a], a); bpy.ops.object.bake(type=sorte, use_selected_to_active=True, cage_extrusion=gonfle, max_ray_distance=gonfle * 2.5, margin=max(4, taille // 128), use_clear=False)
        p = np.empty(taille * taille * 4, np.float32); im.pixels.foreach_get(p); return p.reshape(taille, taille, 4)
    for cle, canal, ech in (('couleur', 'Base Color', 4), ('rug', 'Roughness', 4), ('metal', 'Metallic', 1)):
        r = _canal(mats, canal); img[cle] = passe(cle, 'EMIT', ech, cle == 'couleur')
        for t, e, b, out in r: t.links.new(b.outputs[0], out.inputs[0]); t.nodes.remove(e)
    img['relief'] = passe('relief', 'NORMAL', 4, fond=(.5, .5, 1, 1)); img['ao'] = passe('ao', 'AO', ech_ao, fond=(1, 1, 1, 1))
    for o in bpy.context.view_layer.objects: o.hide_render = False
    os.makedirs(dossier, exist_ok=True); lin = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055); un = np.ones((taille, taille), np.float32)
    sortie = {'couleur': np.dstack([*(lin(np.clip(img['couleur'][..., i], 0, 1)) for i in range(3)), un]), 'orm': np.dstack([img['ao'][..., 0], img['rug'][..., 0], img['metal'][..., 0], un]), 'relief': np.dstack([img['relief'][..., :3], un])}
    fichiers = {}
    for k, p in sortie.items():
        im = bpy.data.images.new(f'{nom}_{k}_png', taille, taille, is_data=True); im.pixels.foreach_set(np.clip(p, 0, 1).astype(np.float32).ravel()); fichiers[k] = os.path.join(dossier, f'{nom}_{k}.png'); im.filepath_raw = fichiers[k]; im.file_format = 'PNG'; im.save()
    nt.nodes.remove(noeud); matiere_jeu(jeu, fichiers); return jeu
def reprendre(legeres, dossier, nom):
    """Remet les textures déjà cuites, quand seule la forme des pièces non cuites change."""
    jeu = bpy.data.materials.new(nom)
    for o in legeres: o.data.materials.clear(); o.data.materials.append(jeu)
    matiere_jeu(jeu, {k: os.path.join(dossier, f'{nom}_{k}.png') for k in ('couleur', 'orm', 'relief')}); return jeu
def alleger(objs, nom, part):
    """Copie soudée et simplifiée, pour la vue de loin et l'ombre du soleil."""
    c = []
    for o in objs: q = o.copy(); q.data = o.data.copy(); q.parent = None; bpy.context.scene.collection.objects.link(q); c.append(q)
    choisir(c); bpy.ops.object.join(); o = c[0]; o.name = o.data.name = nom; m = o.modifiers.new('d', 'DECIMATE'); m.ratio = part; choisir([o]); bpy.ops.object.modifier_apply(modifier='d'); return o
def matiere_jeu(m, fichiers):
    """Matériau que l'export glTF sait lire : couleur, ORM, relief."""
    m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    def im(k, data): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(fichiers[k], check_existing=True); t.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return t.outputs[0]
    if 'couleur' in fichiers: nt.links.new(im('couleur', False), b.inputs['Base Color'])
    if 'orm' in fichiers:
        s = nt.nodes.new('ShaderNodeSeparateColor'); o = im('orm', True); nt.links.new(o, s.inputs[0]); nt.links.new(s.outputs[1], b.inputs['Roughness']); nt.links.new(s.outputs[2], b.inputs['Metallic'])
        g = bpy.data.node_groups.get('glTF Material Output')
        if not g: g = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree'); g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat')
        x = nt.nodes.new('ShaderNodeGroup'); x.node_tree = g; nt.links.new(s.outputs[0], x.inputs[0])
    if 'relief' in fichiers: q = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(im('relief', True), q.inputs['Color']); nt.links.new(q.outputs[0], b.inputs['Normal'])
    return m
def exporter(objs, chemin):
    os.makedirs(os.path.dirname(chemin), exist_ok=True); choisir(objs)
    bpy.ops.export_scene.gltf(filepath=chemin, export_format='GLB', use_selection=True, export_yup=True, export_apply=True, export_tangents=False, export_animations=False, export_image_format='AUTO', export_extras=True, export_vertex_color='ACTIVE')
    print('export', chemin, os.path.getsize(chemin) // 1024, 'Ko', sum(len(p.vertices) - 2 for o in objs if o.type == 'MESH' for p in o.data.polygons), 'triangles')
