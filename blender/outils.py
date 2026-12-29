"""Outils communs aux modèles du jeu : formes, matières, dépliage, cuisson des textures, export glTF.

Repère Blender : x tribord, y avant, z haut, en mètres. L'export glTF donne le repère du jeu : x tribord, y haut, avant vers -z.
Chaque pièce existe en deux versions : fine (tous les détails) et légère (celle du jeu). Les détails de la fine sont
cuits dans les textures de la légère. Le soleil n'est jamais cuit : seulement couleur, relief, rugosité, métal, occlusion.
"""
import bpy, bmesh, math, os
import numpy as np
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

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

# ---------- pièces du pont : matières que le jeu reconnaît par leur nom, ombre des creux dans les sommets ----------
SORTIES = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sorties'); LAT, TV = .048, 1.536   # largeur d'une latte de teck, longueur d'une tuile
P = lambda x, y, z: Vector((x, -z, y))                                          # repère du jeu -> Blender
def simple(nom, c, r, coat=0): m = Matiere(nom, c, r); m.mettre('Coat Weight', coat); return m.m
def texture(nom, coul, rel, rug, c=(.8, .8, .8), force=1.):
    m = Matiere(nom, c, rug); nt = m.nt; uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'UVMap'
    def im(f, data): t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(SORTIES, f)); t.image.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; nt.links.new(uv.outputs[0], t.inputs[0]); return t.outputs[0]
    if coul: m.mettre('Base Color', im(coul, False))
    n = nt.nodes.new('ShaderNodeNormalMap'); n.inputs['Strength'].default_value = force; nt.links.new(im(rel, True), n.inputs['Color']); m.mettre('Normal', n.outputs[0]); return m.m
def tourner(o, juste):
    """Met toutes les faces du même côté, puis les retourne si la face témoin n'est pas du bon. juste(face) -> positif quand elle l'est."""
    m = bmesh.new(); m.from_mesh(o.data); bmesh.ops.recalc_face_normals(m, faces=m.faces)
    if sum(juste(f) * f.calc_area() for f in m.faces) < 0: bmesh.ops.reverse_faces(m, faces=m.faces)
    m.to_mesh(o.data); m.free(); return o
def boite(nom, x0, x1, y0, y1, z0, z1, mat, r=.006, seg=2, u=2):
    v = [P(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; me = maille(nom, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); o = objet(nom, me, mat, True, 40)
    tourner(o, lambda f: f.normal.dot(f.calc_center_median() - P((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)))
    if r: bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.bevel(bm, geom=[e for e in bm.edges], offset=r, segments=seg, profile=.5, affect='EDGES'); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(40))
    lu = me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        for li, vi in zip(p.loop_indices, p.vertices): q = me.vertices[vi].co; e = (-q.y - z0) / (z1 - z0) if x1 - x0 > .1 else (q.z - y0) / (y1 - y0) * .5 + (q.x - x0) / (x1 - x0) * .5; lu.data[li].uv = ((u + .16 + .68 * min(1, max(0, e))) / 8, (q.x if x1 - x0 > .1 else q.y) / TV)
    return o
def ombrer(o, dist=.7, ech=48, mini=.16, autres=(), degager=0):
    """Occlusion cuite dans la couleur des sommets. autres : objets qui font de l'ombre aussi."""
    sc = cycles(ech); mo = sc.world or bpy.data.worlds.new('m'); sc.world = mo; mo.light_settings.distance = dist; at = o.data.color_attributes.new('Col', 'BYTE_COLOR', 'POINT'); o.data.color_attributes.active_color = at; o.data.attributes.active_color_name = 'Col'
    sc.render.bake.target = 'VERTEX_COLORS'; sc.render.bake.use_selected_to_active = False
    for x in bpy.context.scene.objects: x.hide_render = x is not o and x not in autres
    choisir([o]); bpy.ops.object.bake(type='AO')
    for x in bpy.context.scene.objects: x.hide_render = False
    if degager: degage(o, at, degager)
    for q in at.data: a = max(mini, q.color[0]); q.color = (a, a, a, 1)
def degage(o, at, d):
    """Un sommet caché sous une pièce posée dessus (tapis, taquet) est tout noir : son ombre déborderait autour. Il prend la teinte de ses voisins découverts."""
    from mathutils.bvhtree import BVHTree
    m = o.data; bvh = BVHTree.FromPolygons([v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons]); n = len(m.vertices); vo = [[] for _ in range(n)]
    for e in m.edges: a, b = e.vertices; vo[a].append(b); vo[b].append(a)
    cache = {i for i, v in enumerate(m.vertices) if bvh.ray_cast(v.co + v.normal * 4e-4, v.normal, d)[0] is not None}; val = [q.color[0] for q in at.data]
    while cache:
        su = {i: [val[j] for j in vo[i] if j not in cache] for i in cache}; su = {i: sum(L) / len(L) for i, L in su.items() if L}
        if not su: break
        for i, a in su.items(): val[i] = a
        cache -= set(su)
    for q, a in zip(at.data, val): q.color = (a, a, a, 1)
def assembler(pieces, nom, poids=60):
    for o in pieces:
        if not o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
    choisir(pieces); bpy.ops.object.join(); o = pieces[0]; o.name = o.data.name = nom; b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.triangulate(b, faces=[p for p in b.faces if len(p.verts) > 4]); b.to_mesh(o.data); b.free()
    if poids: w = o.modifiers.new('n', 'WEIGHTED_NORMAL'); w.keep_sharp = True; w.weight = poids; bpy.ops.object.modifier_apply(modifier='n')
    return o
def rendre(chemin, vues, taille=(900, 560), ech=24, focale=20):
    """Rendus de contrôle au soleil. vues : [(œil, cible)] dans le repère du jeu."""
    sc = bpy.context.scene; mo = sc.world or bpy.data.worlds.new('m'); sc.world = mo; mo.use_nodes = True; nt = mo.node_tree; ciel = nt.nodes.new('ShaderNodeTexSky'); ciel.sun_elevation = math.radians(42); ciel.sun_rotation = math.radians(230); ciel.sun_intensity = .5; nt.links.new(ciel.outputs[0], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = .12
    co = bpy.data.cameras.new('c'); co.lens = focale; ca = bpy.data.objects.new('c', co); sc.collection.objects.link(ca); sc.camera = ca; cycles(ech); sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = taille; sc.view_settings.view_transform = 'AgX'; sc.render.image_settings.file_format = 'JPEG'
    for i, (o, c) in enumerate(vues): ca.location = P(*o); ca.rotation_euler = (P(*c) - P(*o)).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = chemin.replace('.jpg', f'{i}.jpg'); bpy.ops.render.render(write_still=True)
lerp = lambda p, q, t: p + (q - p) * t
pas = lambda a, c, p=.09: [lerp(a, c, i / max(1, round((c - a) / p))) for i in range(max(1, round((c - a) / p)) + 1)]
def nappe(nom, R, mat, trou=None):
    f = []; n = len(R[0])
    for i in range(len(R) - 1):
        for j in range(n - 1):
            if trou and trou(i, j): continue
            f.append((i * n + j, i * n + j + 1, i * n + n + j + 1, i * n + n + j))
    return objet(nom, maille(nom, [p for r in R for p in r], f), mat)
def souder(o, d=1e-5): m = bmesh.new(); m.from_mesh(o.data); bmesh.ops.remove_doubles(m, verts=m.verts, dist=d); bmesh.ops.dissolve_degenerate(m, dist=1e-6, edges=m.edges); m.to_mesh(o.data); m.free()
class Moule:
    """Une surface sur laquelle on pose le teck et l'antidérapant."""
    def __init__(s, o, skid): souder(o); s.skid = skid; s.a = BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons])
    def sol(s, x, z):
        for e in (0, .003, -.003):                                              # juste sur le bord, le rayon peut passer à côté
            h = s.a.ray_cast(P(x + e, 5, z), Vector((0, 0, -1)))[0]
            if h: return h.z
        return 0
    def plaque(s, nom, rangees, uvs, ep, mat, jupe=True):
        """Grille de points (x, z) posée sur le moule, épaisse de ep, bords rabattus."""
        n, m = len(rangees), len(rangees[0]); v = [P(x, s.sol(x, z) + ep, z) for r in rangees for x, z in r]; f = []; u = [q for r in uvs for q in r]
        for i in range(n - 1):
            for j in range(m - 1): f.append((i * m + j, i * m + j + 1, i * m + m + j + 1, i * m + m + j))
        if jupe:
            tour_ = [j for j in range(m)] + [i * m + m - 1 for i in range(1, n)] + [(n - 1) * m + j for j in range(m - 2, -1, -1)] + [i * m for i in range(n - 2, 0, -1)]; k = len(v)
            for q in tour_: v.append(v[q] - Vector((0, 0, ep + .001))); u.append(u[q])
            for a in range(len(tour_)): c = (a + 1) % len(tour_); f.append((tour_[a], k + a, k + c, tour_[c]))
        me = maille(nom, v, f); l = me.uv_layers.new(name='UVMap')
        for p in me.polygons:
            for li, vi in zip(p.loop_indices, p.vertices): l.data[li].uv = u[vi]
        return tourner(objet(nom, me, mat, True, 35), lambda f: f.normal.z)
    def grille(s, nom, x0, x1, z0, z1, rr=.03, ep=.0016, mat=None, cols=5):
        """Plaque d'antidérapant à coins arrondis. x0, x1 : bords selon z."""
        zz = [z0, z0 + rr * .08, z0 + rr * .3, z0 + rr * .6, z0 + rr, *pas(z0 + rr, z1 - rr)[1:-1], z1 - rr, z1 - rr * .6, z1 - rr * .3, z1 - rr * .08, z1]; R = []
        for z in zz: q = min(z - z0, z1 - z); e = rr - math.sqrt(max(0, rr * rr - (rr - min(q, rr)) ** 2)); a, c = x0(z) + e, x1(z) - e; R.append([(lerp(a, c, i / cols), z) for i in range(cols + 1)])
        return s.plaque(nom, R, [[(x / LAT, -z / LAT) for x, z in r] for r in R], ep, mat or s.skid, False)
def anneaux(nom, R, mat, angle=40, fermer=(True, True)):
    n = len(R[0]); v = [p for r in R for p in r]; f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(R) - 1) for k in range(n)]
    if fermer[0]: f.append(tuple(range(n))[::-1])
    if fermer[1]: f.append(tuple((len(R) - 1) * n + k for k in range(n)))
    o = objet(nom, maille(nom, v, f), mat, True, angle); c = sum(v, Vector()) / len(v); return tourner(o, lambda q: q.normal.dot(q.calc_center_median() - c))
def tournee(nom, prof, mat, o, axe='y', n=24, angle=35):
    """Pièce tournée autour de l'axe y (vertical) ou z (longitudinal) ou x du jeu, centrée en o. prof : (rayon, position sur l'axe)."""
    def pt(r, h, a): c, s = r * math.cos(a), r * math.sin(a); return P(*(Vector(o) + Vector({'y': (c, h, s), 'z': (c, s, h), 'x': (h, c, s)}[axe])))
    return anneaux(nom, [[pt(max(r, 1e-4), h, 2 * math.pi * k / n) for k in range(n)] for r, h in prof], mat, angle)
def coude(pts, r, n=6):
    pts = [Vector(p) for p in pts]; out = [pts[0]]
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        u, w = (a - b).normalized(), (c - b).normalized(); t = math.tan((math.pi - u.angle(w)) / 2) * r; p, q = b + u * t, b + w * t; m = b + (u + w).normalized() * (r / math.sin(u.angle(w) / 2)); e0, e1 = p - m, q - m; an = e0.angle(e1)
        out += [m + (e0 * math.sin((1 - i / n) * an) + e1 * math.sin(i / n * an)) / math.sin(an) for i in range(n + 1)]
    return out + [pts[-1]]
def bouts(C, d=.035):                                                             # une section près de chaque bout : l'ombre du raccord ne s'étale pas sur tout le tube
    if (C[1] - C[0]).length > 3 * d: C = [C[0], C[0] + (C[1] - C[0]).normalized() * d] + C[1:]
    if (C[-1] - C[-2]).length > 3 * d: C = C[:-1] + [C[-1] + (C[-2] - C[-1]).normalized() * d, C[-1]]
    return C
def tige(nom, pts, r, mat, K=12, coins=.06, n=6): C = bouts([Vector(P(*p)) for p in (coude(pts, coins, n) if len(pts) > 2 else pts)]); o = objet(nom, tube(nom, C, r, K, .1), mat, True, 50); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); b.to_mesh(o.data); b.free(); return tourner(o, lambda q: q.normal.dot(q.calc_center_median() - min(C, key=lambda p: (p - q.calc_center_median()).length)))
