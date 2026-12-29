"""Bibliothèque d'humains Microsoft Rocketbox (licence MIT, https://github.com/microsoft/Microsoft-Rocketbox) : faits par des artistes d'après photos.
avatar(nom, matières) -> points, triangles, normales, uv, poids et squelette dans le repère du jeu. Les fichiers se téléchargent une fois dans blender/sorties/rocketbox/."""
import os, urllib.request, numpy as np, bpy
ICI = os.path.dirname(os.path.abspath(__file__)); DOS = os.path.join(ICI, 'sorties', 'rocketbox'); URL = 'https://raw.githubusercontent.com/microsoft/Microsoft-Rocketbox/master/'
def prendre(chemin):
    f = os.path.join(DOS, chemin)
    if not os.path.exists(f): os.makedirs(os.path.dirname(f), exist_ok=True); urllib.request.urlretrieve(URL + chemin, f + '.part'); os.rename(f + '.part', f)
    return f
JX = lambda a: np.stack([-a[..., 0], a[..., 2], a[..., 1]], -1)                                                       # Blender (regarde vers -y) -> jeu (regarde vers -z)
def avatar(dossier, mats):
    nom = dossier.split('/')[-1]; avant = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=prendre(f'Assets/Avatars/{dossier}/Export/{nom}.fbx')); neufs = [o for o in bpy.data.objects if o not in avant]
    arm = next(o for o in neufs if o.type == 'ARMATURE'); o = next(o for o in neufs if o.type == 'MESH' and 'hipoly' in o.name); me = o.data; M = np.array(o.matrix_world); n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get('co', co); V = JX(co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3])
    me.calc_loop_triangles(); m = len(me.loop_triangles); li = np.empty(m * 3, int); vi = np.empty(m * 3, int); ma = np.empty(m, int); me.loop_triangles.foreach_get('loops', li); me.loop_triangles.foreach_get('vertices', vi); me.loop_triangles.foreach_get('material_index', ma)
    no = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3) @ np.linalg.inv(M[:3, :3]); no = np.nan_to_num(JX(no / np.maximum(np.linalg.norm(no, axis=1, keepdims=True), 1e-9))); uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
    os_ = {b.name.replace('Bip01 ', ''): JX(np.array(arm.matrix_world @ b.head_local)) for b in arm.data.bones}; gr = [g.name.replace('Bip01 ', '') for g in o.vertex_groups]; W = np.zeros((n, len(gr)), np.float32)
    for v in me.vertices:
        for g in v.groups: W[v.index, g.group] = g.weight
    W /= np.maximum(W.sum(1, keepdims=True), 1e-6); suf = [x.name.split('_')[-1].split('.')[0] for x in me.materials]; R = {}
    n3 = no[li].reshape(-1, 3, 3); q3 = V[vi.reshape(-1, 3)]; fn = np.cross(q3[:, 1] - q3[:, 0], q3[:, 2] - q3[:, 0]); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-12); vide_ = np.linalg.norm(n3, axis=2) < .5; n3[vide_] = np.repeat(fn[:, None], 3, 1)[vide_]; print(nom, 'normales refaites', int(vide_.sum()))
    for k in mats: s = ma == suf.index(k); R[k] = dict(vi=vi.reshape(-1, 3)[s], no=n3[s], uv=uv[li].reshape(-1, 3, 2)[s])
    pre = me.materials[0].name.split('_')[0]
    for x in neufs: bpy.data.objects.remove(x)
    return dict(V=V, W=W, gr=gr, os=os_, m=R, tex=lambda k, s: prendre(f'Assets/Avatars/{dossier}/Textures/{pre}_{k}_{s}.tga'))
def morceaux(V, T):
    """Numéro du morceau de chaque triangle : les points confondus sont reliés."""
    _, w = np.unique(np.round(V, 4), axis=0, return_inverse=True); w = w.ravel(); par = np.arange(w.max() + 1)
    def rac(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for a, b, c in w[T]: par[rac(b)] = rac(a); par[rac(c)] = rac(a)
    r = np.array([rac(i) for i in w[T[:, 0]]]); _, k = np.unique(r, return_inverse=True); return k
