"""Équipage : barreur et équipière, en tenue de mer. python3 blender/equipage.py [rendu.jpg] -> blender/sorties/equipage.glb, equipage_couleur.png, equipage_relief.png
Corps, peaux, veste, pantalon et chaussures : MakeHuman (CC0, voir humain.py). Casquette, lunettes, gilet gonflable et queue de cheval : faits ici.
Les deux personnes ont les mêmes vêtements, taillés à leur corps, et partagent la même texture. Le jeu les teinte par zone et pose le squelette lui-même."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outils import *; from humain import *; from corps_equipage import corps_de, J
from PIL import Image, ImageDraw, ImageFilter
vide(); RND = np.random.default_rng(7); TA_ = 2048
# ---------- squelette du jeu : 5 os au centre, 10 par côté ----------
COTE = [('epaule', ['clavicle', 'shoulder01']), ('bras1', ['upperarm01']), ('bras2', ['upperarm02']), ('avant1', ['lowerarm01']), ('avant2', ['lowerarm02']), ('main', ['wrist', 'metacarpal', 'finger']), ('cuisse1', ['upperleg01']), ('cuisse2', ['upperleg02']), ('jambe', ['lowerleg']), ('pied', ['foot', 'toe'])]
NOMS = ['bassin', 'rein', 'torse', 'cou', 'tete'] + [n + s for s in 'GD' for n, _ in COTE]; TETE_OS = ['root', 'spine05', 'spine03', 'neck01', 'head'] + [p[0] + s for s in ('.L', '.R') for _, p in COTE]; TETE_OS = [t if t in OS else {'lowerleg.L': 'lowerleg01.L', 'lowerleg.R': 'lowerleg01.R'}[t] for t in TETE_OS]
def groupe(o):
    b, s = (o[:-2], o[-1]) if o[-2:] in ('.L', '.R') else (o, '')
    for i, p in enumerate(p for _, p in COTE):
        if any(b.startswith(q) for q in p): return 5 + i + (10 if s == 'R' else 0)
    return 0 if b in ('root', 'pelvis') else 1 if b in ('spine05', 'spine04') else 2 if b.startswith(('spine', 'breast')) else 3 if b.startswith('neck') else 4
REG = np.zeros((len(OS), 25), np.float32); REG[np.arange(len(OS)), [groupe(o) for o in OS]] = 1; GP = lambda p=None: poids(p) @ REG
A_, B_ = corps_de('A'), corps_de('B')
# ---------- maillages : positions, uv d'origine, zone, matière ----------
IMG = {}
def matiere(nom, coul, rel=None):
    m = bpy.data.materials.new(nom); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); s = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission'); u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'src'; b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    t = nt.nodes.new('ShaderNodeTexImage'); t.image = coul if not isinstance(coul, str) else bpy.data.images.load(coul); nt.links.new(u.outputs[0], t.inputs[0]); nt.links.new(t.outputs[0], e.inputs[0]); nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .7
    if rel is not None: r = nt.nodes.new('ShaderNodeTexImage'); r.image = rel if not isinstance(rel, str) else bpy.data.images.load(rel); r.image.colorspace_settings.name = 'Non-Color'; nt.links.new(u.outputs[0], r.inputs[0]); n = nt.nodes.new('ShaderNodeNormalMap'); n.uv_map = 'src'; nt.links.new(r.outputs[0], n.inputs['Color']); nt.links.new(n.outputs[0], b.inputs['Normal'])
    nt.links.new(b.outputs[0], s.inputs[0]); IMG[nom] = (nt, e, b, s); return m
def image(nom, a, brut=False):
    h, w = a.shape[:2]; im = bpy.data.images.new(nom, w, h, is_data=brut); q = np.ones((h, w, 4), np.float32); q[..., :3] = a[::-1] if a.ndim == 3 else a[::-1, :, None]; im.pixels.foreach_set(q.ravel()); im.pack(); return im
def relief(h, k):                                                                 # carte de hauteur (pixels) -> relief
    gx, gy = np.roll(h, -1, 1) - np.roll(h, 1, 1), np.roll(h, -1, 0) - np.roll(h, 1, 0); n = np.stack([-gx * k, gy * k, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5
T_ = A + '/textures/'; peau = lambda n: Image.open(T_ + f'skin_{n}.jpg').convert('RGB')
def chevelure(n, teinte, force):                                                  # les cheveux peints, plus denses et teintés
    c, nu = [np.asarray(peau(q).filter(ImageFilter.GaussianBlur(0)).resize((2048, 2048)), np.float32) / 255 for q in (n, n + '_bare')]; d = np.abs(c - nu).mean(-1); d = np.asarray(Image.fromarray((np.clip(d * 6, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(9)), np.float32) / 255; d[:, :int(.62 * 2048)] = 0
    lum = c.mean(-1, keepdims=True); fil = np.asarray(Image.fromarray((RND.random((2048, 300)) * 255).astype(np.uint8)).resize((2048, 2048), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1)), np.float32)[..., None] / 255
    k = np.clip(d * 1.5, 0, 1)[..., None] * force; return c * (1 - k) + np.array(teinte) * (.35 + lum * .7 + (fil - .5) * .5) * k
def srgb(a): return np.clip(a, 0, 1)
def bruit(w, h, e): return np.asarray(Image.fromarray((RND.random((max(2, h // e), max(2, w // e))) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
# casquette : u autour de la tête, v du bord au bouton ; la visière occupe la bande du bas
W_, H_ = 1024, 512; tr = (np.indices((H_, W_)).sum(0) % 4 < 2) * .5 + (np.indices((H_, W_))[0] % 3 == 0) * .3; cq, hq = Image.new('L', (W_, H_), 226), Image.new('L', (W_, H_), 128); dc, dh = ImageDraw.Draw(cq), ImageDraw.Draw(hq)
for i in range(6):
    x = (i + .5) * W_ / 6; dc.line([(x, 0), (x, 330)], 176, 3); dh.line([(x, 0), (x, 330)], 60, 4)
    for s in (-7, 7): dc.line([(x + s, 0), (x + s, 330)], 200, 1); dh.line([(x + s, 0), (x + s, 330)], 96, 2)
    xo = (i + 0) * W_ / 6 % W_; dc.ellipse([xo - 7, 70, xo + 7, 98], 150); dc.ellipse([xo - 4, 77, xo + 4, 91], 40); dh.ellipse([xo - 7, 70, xo + 7, 98], 190)
for k in range(6): y = 372 + k * 22; dc.line([(0, y), (W_, y)], 196, 1); dh.line([(0, y), (W_, y)], 90, 2)
dc.rectangle([0, 318, W_, 326], 205); dh.line([(0, 316), (W_, 316)], 80, 3); xc = W_ / 2                      # écusson : une ancre brodée
for d_, v in ((dc, 60), (dh, 230)): d_.ellipse([xc - 9, 176, xc + 9, 194], outline=v, width=5); d_.line([(xc, 194), (xc, 262)], v, 7); d_.line([(xc - 20, 208), (xc + 20, 208)], v, 6); d_.arc([xc - 34, 206, xc + 34, 264], 20, 160, v, 7)
hc = np.asarray(hq.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255 + tr * .06; CASQ = (srgb(np.asarray(cq.filter(ImageFilter.GaussianBlur(.6)), np.float32) / 255 * (.93 + .10 * tr) * (.92 + .14 * bruit(W_, H_, 40)))[..., None] * np.ones(3), relief(hc, 3.2))
# gilet : u en travers, v le long
W2, H2 = 256, 1024; cg, hg = Image.new('L', (W2, H2), 205), Image.new('L', (W2, H2), 128); dc, dh = ImageDraw.Draw(cg), ImageDraw.Draw(hg)
for x in (22, W2 - 22): dc.line([(x, 0), (x, H2)], 120, 5); dh.line([(x, 0), (x, H2)], 40, 7); dc.line([(x + (8 if x < 99 else -8), 0), (x + (8 if x < 99 else -8), H2)], 235, 1)
for y in (150, 380, H2 - 380, H2 - 150): dc.rectangle([0, y - 5, W2, y + 5], 150); dh.rectangle([0, y - 5, W2, y + 5], 170)
for y in (270, H2 - 270): dc.rectangle([70, y - 34, W2 - 70, y + 34], 250); dh.rectangle([70, y - 34, W2 - 70, y + 34], 160)
hc = np.asarray(hg.filter(ImageFilter.GaussianBlur(2)), np.float32) / 255 + bruit(W2, H2, 26) * .5 + bruit(W2, H2, 5) * .08; GIL = (srgb(np.asarray(cg.filter(ImageFilter.GaussianBlur(.7)), np.float32) / 255 * (.85 + .25 * bruit(W2, H2, 30)))[..., None] * np.ones(3), relief(hc, 3.))
fil = np.repeat(bruit(256, 8, 2)[:1], 512, 0) * .6 + bruit(256, 512, 6) * .4; fil = np.asarray(Image.fromarray((np.repeat(RND.random((1, 128)), 512, 0) * 255).astype(np.uint8)).resize((256, 512), Image.BICUBIC), np.float32) / 255 * .75 + bruit(256, 512, 24) * .25
QUE = (np.array([.42, .27, .15]) * (.35 + 1.1 * fil[..., None]), relief(fil, 2.2)); UNI = np.full((8, 8, 3), .8)
PLIS = np.asarray(Image.open(T_ + 'outfit_male_casualsuit05_normal.jpg').convert('RGB'), np.float32) / 255; PLIS = np.where((PLIS.min(-1, keepdims=True) > .8) | (PLIS[..., 2:] < .55), np.float32([.5, .5, 1]), PLIS)
def grain(c, k): l = c.mean(-1); f = lambda r: np.asarray(Image.fromarray((np.clip(l, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255; return relief(f(1) - f(9), k)   # pores, rides et cheveux : le détail de la couleur devient du relief
PA_, PB_ = srgb(chevelure('old_caucasian_male', (.46, .44, .42), .55)), srgb(chevelure('young_caucasian_female2', (.42, .27, .15), .9))
MAT = {'tenue': matiere('tenue', T_ + 'outfit_male_casualsuit05_dye.jpg', image('plis', PLIS, True)), 'soulier': matiere('soulier', T_ + 'outfit_shoes01.jpg'), 'peauA': matiere('peauA', image('pA', PA_), image('pAn', grain(PA_, 3), True)), 'peauB': matiere('peauB', image('pB', PB_), image('pBn', grain(PB_, 2), True)),
       'casquette': matiere('casquette', image('cq', CASQ[0]), image('cqn', CASQ[1], True)), 'gilet': matiere('gilet', image('gi', GIL[0]), image('gin', GIL[1], True)), 'lunettes': matiere('lunettes', image('un', UNI)), 'uni': matiere('uni', image('un2', UNI)), 'queue': matiere('queue', image('qu', srgb(QUE[0])), image('qun', QUE[1], True))}
# zone : ce que le jeu teinte ; rug : rugosité
# 10 : doublure fluo du col
ZONE = dict(peau=(0, .52), veste=(1, .62), pantalon=(2, .82), chemise=(3, .85), casquette=(4, .85), gilet=(5, .58), lunettes=(6, .06), soulier=(7, .45), sangle=(8, .7), queue=(0, .5), boucle=(9, .3))
GANT = 1 - np.clip(poids(None)[:, [i for i, n in enumerate(OS) if n.startswith('finger') and (n[-3] == '3' or n[-3] == '2' and not n.startswith('finger1'))]].sum(1), 0, 1)
def piece_(nom, v, F, UV, mat, zones, W, autre=None, gant=None):
    """v : sommets (jeu) ; F : faces ; UV : par coin ; zones : par face ; W : poids des 25 os ; autre : les mêmes sommets sur l'autre personne."""
    me = maille(nom, [P(*q) for q in v], F); lu = me.uv_layers.new(name='src'); lu.data.foreach_set('uv', np.asarray(UV, np.float32).ravel()); o = objet(nom, me, MAT[mat]); at = me.attributes.new('zone', 'INT', 'FACE'); at.data.foreach_set('value', [int(z) for z in zones])
    ag = me.attributes.new('gant', 'FLOAT', 'POINT'); ag.data.foreach_set('value', np.float32(gant) if gant is not None else np.zeros(len(v), np.float32))
    for n in ('mou', 'tissu'): me.attributes.new(n, 'FLOAT', 'POINT')                              # souplesse au vent : cheveux, puis vêtements
    for i, n in enumerate(NOMS):
        g = o.vertex_groups.new(name=n)
        for j in np.nonzero(W[:, i] > .004)[0]: g.add([int(j)], float(W[j, i]), 'REPLACE')
    if autre is not None:
        for k in range(3):
            g = o.vertex_groups.new(name=f'd{k}'); e = np.clip((autre[:, k] - v[:, k]) / .8 + .5, 0, 1)
            for j, q in enumerate(e): g.add([j], float(q), 'REPLACE')
    return o
BOUCHE = lambda u: any(a / 644 < u[:, 0].mean() < c / 644 and 1 - d / 644 < u[:, 1].mean() < 1 - b / 644 for a, b, c, d in [(3, 232, 100, 296), (485, 550, 600, 642), (186, 408, 282, 540)])
def coins(d, garde=None):
    n = d['n'].astype(int); o = np.concatenate([[0], np.cumsum(n)]).astype(int); F, U = [], []
    for i in range(len(n)):
        q = d['f'][o[i]:o[i + 1]]
        if garde is not None and not garde[q].all(): continue
        u = d['uv'][d['fu'][o[i]:o[i + 1]]]
        if garde is not None and BOUCHE(u): continue
        F.append([int(x) for x in q]); U.append(u)
    us = sorted({x for q in F for x in q}); re = {x: i for i, x in enumerate(us)}; return us, [[re[x] for x in q] for q in F], U
def alleger_(o, n):
    d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, n / sum(len(p.vertices) - 2 for p in o.data.polygons)); d.use_collapse_triangulate = True; choisir([o]); bpy.ops.object.modifier_apply(modifier='d'); return o
TEN, SOU = [(piece(A_, f), piece(B_, f)) for f in ('outfit_male_casualsuit05', 'shoes_shoes01')]
dans = lambda u, L: any(a / 644 < u[0] < c / 644 and 1 - d / 644 < u[1] < 1 - b / 644 for a, b, c, d in L); CHEM = [(5, 78, 101, 106), (5, 116, 132, 141), (374, 6, 445, 196), (538, 163, 619, 357), (393, 358, 516, 406)]
def zone_tenue(u): m = u.mean(0); return 3 if dans(m, CHEM) else 2 if m[0] < .6 and m[1] < .45 else 1
BVH = {}
def commun(nom, d, mat, zf, n):
    us, F, U = coins(d[0]); a, b = J(d[0]['v'][us]), J(d[1]['v'][us]); o = piece_(nom, a, F, np.concatenate(U), mat, [zf(u) for u in U], GP(d[0])[us], b)
    if nom == 'tenue':
        BVH['vA'], BVH['vB'] = [(BVHTree.FromPolygons([tuple(q) for q in v], F), v, F, GP(d[0])[us]) for v in (a, b)]
        b = bmesh.new(); b.from_mesh(o.data); zc = b.faces.layers.int['zone']; bmesh.ops.delete(b, geom=[f for f in b.faces if f[zc] == 3], context='FACES'); b.to_mesh(o.data); b.free()      # la chemise est cachée par le plastron
    return alleger_(o, n)
L_ = [commun('tenue', TEN, 'tenue', zone_tenue, 2700), commun('soulier', SOU, 'soulier', lambda u: 7, 460)]
vis = np.zeros(len(A_), bool); vis[:13380] = BA['regions'][:13380] != 255; vis[TEN[0]['cache']] = False; vis[SOU[0]['cache']] = False; G0 = GP(); fa = faces(BA); EXT = vis & (BA['regions'] != 9)
mains = EXT & (G0[:, [10, 20]].sum(1) + G0[:, [8, 9, 18, 19]].sum(1) > .5); tete = EXT & (G0[:, 4] + G0[:, 3] + G0[:, 2] > .5) & ~mains
us, F, U = coins(fa, mains); L_.append(alleger_(piece_('mains', J(A_[us]), F, np.concatenate(U), 'peauA', [0] * len(F), G0[us], J(B_[us]), GANT[us]), 1000))
DEC = 3.; seuls = {}                                                              # la tête de l'équipière est à part, à 3 m, avec sa propre texture
def tete_(nom, V, mat):
    us, F, U = coins(fa, tete); v = J(V[us]); BVH[nom] = (BVHTree.FromPolygons([tuple(q) for q in v], F), v, F, None); return piece_('tete' + nom, v, F, np.concatenate(U), mat, [0] * len(F), G0[us])
rayon = lambda t, o, d: (lambda h: None if h[0] is None else (np.array(h[0]), np.array(h[1])))(t[0].ray_cast(Vector(o), Vector(d).normalized()))
UN = lambda n: np.eye(25, dtype=np.float32)[[4] * n]
def grille(R, UVg, ferme=False):                                                   # rangées de points -> faces et coins
    n, m = len(R), len(R[0]); F, U = [], []
    for i in range(n - 1):
        for k in range(m if ferme else m - 1): q = [(i, k), (i, (k + 1) % m), (i + 1, (k + 1) % m), (i + 1, k)]; F.append([a * m + c for a, c in q]); U.append([UVg(a, c + (1 if ferme and c == 0 and k == m - 1 else 0) * m) for a, c in q])
    return [p for r in R for p in r], F, U
def coiffe(q, V):
    t = BVH[q]; oe = J(joint(V, 'eye.L____head')); h0 = J(joint(V, 'head____head')); c = np.array([0, oe[1] + .036, h0[2] - .008]); N, M = 36, 9; RR = np.zeros((M, N))
    for i in range(M):
        for k in range(N): a, e = 2 * math.pi * k / N, math.radians(-2 + 90 * i / (M - 1)); d = (math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)); h = t[0].ray_cast(Vector(c) + Vector(d) * .3, -Vector(d)); RR[i, k] = np.linalg.norm(np.array(h[0]) - c) if h[0] else .1
    for _ in range(3): B0 = RR; RR = (RR + np.roll(RR, 1, 1) + np.roll(RR, -1, 1) + np.roll(RR, 2, 1) + np.roll(RR, -2, 1)) / 5; RR[1:-1] = (RR[1:-1] * 2 + RR[:-2] + RR[2:]) / 4; RR = np.maximum(RR, B0)
    RR[-1] = RR[-1].mean(); R = []
    for i in range(M):
        e = math.radians(-2 + 90 * i / (M - 1)); L = []
        for k in range(N): a = 2 * math.pi * k / N; f = math.cos(a - math.pi); inc = -.006 * f * math.cos(e); r = RR[i, k] + .005 + .005 * math.sin(math.pi * min(1, i / (M - 1) * 1.15)) + .007 * max(0, f) ** 2 * math.sin(2 * e if e > 0 else 0); L.append(c + np.array([r * math.sin(a) * math.cos(e), r * math.sin(e) + inc, r * math.cos(a) * math.cos(e)]))
        R.append(L)
    v, F, U = grille(R, lambda a, k: (k / N, .37 + .63 * a / (M - 1)), True); o1 = piece_('coiffe', np.array(v), [f[::-1] for f in F], np.concatenate([u[::-1] for u in U]), 'casquette', [4] * len(F), UN(len(v)))
    # visière : deux peaux, bombée
    K, D = 14, 5; R = []
    for dessus in (1, 0):
        for i in (range(D) if dessus else range(D)[::-1]):
            w = i / (D - 1); L = []
            for k in range(K + 1): u = k / K * 2 - 1; a = math.pi + u * math.radians(61); kk = (a / (2 * math.pi) * N) % N; k0 = int(kk); b0 = np.array(R0 := o1.data.vertices[k0].co).tolist(); b1 = o1.data.vertices[(k0 + 1) % N].co; b_ = Vector(b0).lerp(b1, kk - k0); g = np.array([b_.x, b_.z, -b_.y]); av = .074 * w * (1.0001 - abs(u) ** 2.6) ** .75; L.append(g + np.array([g[0] * .05 * w * (1 - u ** 4), -.014 * w - .020 * u * u * w * (1.0001 - u ** 6) + (.0012 if dessus else -.0014) - .002, -av - .001]))
            R.append(L)
    v, F, U = grille(R, lambda a, k: (k / K, .33 * (1 - (a if a < D else 2 * D - 1 - a) / (D - 1)) + .005)); o2 = piece_('visiere', np.array(v), F, np.concatenate(U), 'casquette', [4] * len(F), UN(len(v)))
    return [tourner(o1, lambda f: f.normal.dot(f.calc_center_median() - P(*c))), o2]
def lunettes(q, V):
    t = BVH[q]; oe = J(joint(V, 'eye.L____head')); c = np.array([0, oe[1] - .002, J(joint(V, 'head____head'))[2] - .01]); N = 30; A1 = math.radians(104); r = []
    for k in range(N + 1):
        a = math.pi + (k / N * 2 - 1) * A1; m = 0
        for dy in (-.012, 0, .012): d = Vector((math.sin(a), 0, math.cos(a))); h = t[0].ray_cast(Vector(c) + Vector((0, dy, 0)) + d * .3, -d); m = max(m, np.linalg.norm((np.array(h[0]) - c)[[0, 2]]) if h[0] else 0)
        r.append(m)
    r = np.array(r); y = np.abs(np.linspace(-1, 1, N + 1)) * math.degrees(A1); r = np.where(y < 16, np.interp(16, y[N // 2:], r[N // 2:]) * .985, r)
    for _ in range(4): r = np.convolve(np.pad(r, 1, 'edge'), [.25, .5, .25], 'valid')
    R = []
    for j, (hy, dr) in enumerate(((1, .0015), (.75, .0045), (0, .0062), (-.75, .0045), (-1, .0015))):
        L = []
        for k in range(N + 1):
            a_ = y[k]; a = math.pi + (k / N * 2 - 1) * A1; ht = .0168 * (1 - .30 * (a_ / 42) ** 2) if a_ < 42 else lerp(.0118, .0028, min(1, (a_ - 42) / 16)); bas = ht * (1 - .62 * math.exp(-(a_ / 9) ** 2)); rr = r[k] + .006 + dr * (1 if a_ < 60 else .5); yy = hy * (ht if hy > 0 else bas) + (.004 if a_ > 60 else 0) * min(1, (a_ - 60) / 20); L.append(c + np.array([rr * math.sin(a), yy, rr * math.cos(a)]))
        R.append(L)
    v, F, U = grille(R, lambda a, k: (k / N, a / 4)); return [tourner(piece_('lunettes', np.array(v), F, np.concatenate(U), 'lunettes', [6] * len(F), UN(len(v))), lambda f: f.normal.dot(f.calc_center_median() - P(*c)))]
def balayer(nom, C, Nn, larg, ep, mat, zones, W, uv, K=10):
    """Bande bombée le long de C : Nn normales sortantes ; section en super-ellipse."""
    C, Nn = np.array(C), np.array(Nn); R = []
    for i in range(len(C)):
        t = C[min(i + 1, len(C) - 1)] - C[max(i - 1, 0)]; t /= np.linalg.norm(t); n = Nn[i] - t * np.dot(Nn[i], t); n /= np.linalg.norm(n); s = np.cross(n, t); g = lambda x: math.copysign(abs(x) ** .62, x)
        R.append([C[i] + s * larg(i) / 2 * g(math.cos(2 * math.pi * k / K)) + n * ep(i) / 2 * (g(math.sin(2 * math.pi * k / K)) + .8) for k in range(K)])
    v, F, U = grille(R, uv, True); F += [list(range(K))[::-1], [(len(C) - 1) * K + k for k in range(K)]]; U += [[(.5, .01)] * K, [(.5, .99)] * K]; o = piece_(nom, np.array(v), F, np.concatenate(U), mat, zones(len(F)), W(np.array(v))); ce = [Vector(P(*(c + n * .01))) for c, n in zip(C, Nn)]
    return tourner(o, lambda f: f.normal.dot(f.calc_center_median() - min(ce, key=lambda p: (p - f.calc_center_median()).length)))
TRACE = {}
def plaquer(o, q, haut=9):                                                                # la veste et son col passent sous le gilet
    pt, no, la = TRACE[q]; N0 = np.array([(v.co.x, v.co.z, -v.co.y) for v in o.data.vertices]); M = N0.copy(); C = np.concatenate([lerp(pt[:-1], pt[1:], t) for t in (0, .25, .5, .75)]); Nn = np.concatenate([lerp(no[:-1], no[1:], t) for t in (0, .25, .5, .75)]); L = np.concatenate([lerp(np.array(la[:-1]), np.array(la[1:]), t) for t in (0, .25, .5, .75)])
    fond = np.full(len(N0), .010)
    for f, z in zip(o.data.polygons, o.data.attributes['zone'].data):
        if z.value == 3: fond[list(f.vertices)] = .024                          # la chemise reste sous la veste
    for i, v in enumerate(N0):
        if v[1] > haut: continue
        d = v - C; h = (d * Nn).sum(1); lat = np.linalg.norm(d - h[:, None] * Nn, axis=1); j = np.argmin(lat + abs(h) * .5)
        if lat[j] < L[j] + (.034 if fond[i] > .02 else .016) and -fond[i] < h[j] < .07: M[i] = v - Nn[j] * (h[j] + fond[i]) * min(1, (L[j] + (.034 if fond[i] > .02 else .016) - lat[j]) / .012)
    o.data.vertices.foreach_set('co', np.array([P(*x) for x in M], np.float32).ravel()); o.data.update()
def buste(q):
    t = BVH['v' + q]; hi, W = t[1], t[3]
    def pds(v):                                                                   # suit le buste, jamais les bras
        d = np.linalg.norm(hi[None] - v[:, None], axis=-1).argsort(1)[:, :6]; w = W[d].mean(1); w[:, 5:] *= 0; w[:, 3:5] = 0; w[:, 1] += 1e-4; return w / w.sum(1, keepdims=True)
    return t, pds
def fermer(q, V):                                                                 # devant de la veste, d'un pan à l'autre, puis col montant
    t, pds = buste(q); yc = J(joint(V, 'neck01____head')); ax = J(joint(V, 'spine03____head'))[2]; hem = t[1][(t[3][:, 6:15].sum(1) + t[3][:, 16:25].sum(1) < .3) & (abs(t[1][:, 0]) < .1), 1]; y0, y1 = J(joint(V, 'upperleg01.L____head'))[1] - .045, yc[1] - .012; K, M = 12, 15; Z = np.zeros((M, K + 1)); xs = np.linspace(-.098, .098, K + 1); ys = np.linspace(y0, y1, M)
    for i, y in enumerate(ys):
        for k, x in enumerate(xs): h = rayon(t, (x, y, ax - .6), (0, 0, 1)); Z[i, k] = h[0][2] if h and h[0][2] < ax else np.nan
        g = Z[i]; ok = ~np.isnan(g); Z[i] = np.interp(xs, xs[ok], g[ok]) if ok.sum() > 2 else np.nan
    for i in range(M):
        if np.isnan(Z[i]).any(): Z[i] = Z[min(range(M), key=lambda j: abs(i - j) + 99 * np.isnan(Z[j]).any())]
    Z[-1] = np.maximum(Z[-1], yc[2] - .085); plat = Z.copy()
    for _ in range(5): P_ = np.pad(plat, 1, 'edge'); plat = np.minimum((P_[:-2, 1:-1] + P_[2:, 1:-1] + P_[1:-1, :-2] + P_[1:-1, 2:]) / 4, plat + .001)
    bordure = np.minimum(1, (1 - abs(np.linspace(-1, 1, K + 1))) * 5)                    # rejoint la veste sur les côtés
    R = [[np.array([xs[k], ys[i], plat[i, k] - .004 - .003 * bordure[k] + .012 * (1 - bordure[k])]) for k in range(K + 1)] for i in range(M)]; v, F, U = grille(R, lambda a, k: (k / K, a / (M - 1))); v = np.array(v)
    o = [tourner(piece_('plastron', v, F, np.concatenate(U), 'uni', [1] * len(F), pds(v)), lambda f: -f.normal.dot(P(0, 0, 1)))]
    N = 22; tc = BVH[q]; R = []; c = yc + np.array([0, 0, .006]); rn = []
    for k in range(N): a = 2 * math.pi * k / N; d = np.array([math.sin(a), 0, math.cos(a)]); hs = [rayon(tc, c + np.array([0, dy, 0]) + d * .3, -d) for dy in (.012, .035)]; rn.append(max([np.linalg.norm((h[0] - c)[[0, 2]]) for h in hs if h] or [.065]))
    for _ in range(3): rn = [(rn[k - 1] + rn[k] * 2 + rn[(k + 1) % N]) / 4 for k in range(N)]
    for dy, e in ((-.050, .060), (-.022, .034), (.012, .024), (.044, .021), (.068, .024), (.074, .020), (.070, .015), (.044, .011), (.005, .010)):
        L = []
        for k in range(N): a = 2 * math.pi * k / N; f = max(0, -math.cos(a)); av = f ** 3; h = dy * (1 - .30 * av) - .010 * av; r = rn[k] + e + .012 * av * (dy > .03) + .0015 * math.sin(5 * a + dy * 60); g = rayon(t, c + np.array([0, h - .012 * f, 0]) + np.array([math.sin(a), 0, math.cos(a)]) * .5, (-math.sin(a), 0, -math.cos(a))) if dy < 0 else None; r = min(r, np.linalg.norm((g[0] - c)[[0, 2]]) + .003) if g else r; L.append(c + np.array([r * math.sin(a), h - .012 * f, r * math.cos(a)]))
        R.append(L)
    v, F, U = grille(R, lambda a, k: (k / N, a / 8), True); v = np.array(v); hau = np.repeat([.0, .1, .35, .55, .7, .7, .7, .6, .4], N); w = pds(v) * (1 - hau[:, None]); w[:, 3] += hau; cz = c[2]
    zo = [1] * (5 * N) + [10] * (3 * N); col = piece_('col', v, F, np.concatenate(U), 'uni', zo, w); choisir([col]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
    f0 = max(col.data.polygons, key=lambda f: f.center.y); 
    if f0.normal.y < 0: col.data.flip_normals()
    return o + [col]
def gilet(q, V):
    t, pds = buste(q); ye, yc = J(joint(V, 'upperarm01.L____head'))[1], J(joint(V, 'neck01____head')); tail = J(joint(V, 'spine04____head'))[1] + .045; ax = J(joint(V, 'spine03____head'))[2]
    front = lambda x, y: rayon(t, (x, y, ax - .6), (0, 0, 1)); des = lambda x, z: rayon(t, (x, ye + .4, z), (0, -1, 0)); dos = lambda x, y: rayon(t, (x, y, ax + .6), (0, 0, -1)); C = []
    for k in range(9): s = k / 8; C.append(front(lerp(.074, .088, s), lerp(tail - .010, ye - .035, s)))
    for z in (-.052, -.022, .010, .040): C.append(des((.092, .104, .108, .100)[(-.052, -.022, .010, .040).index(z)], yc[2] + z))
    for x in (.068, .036, 0): C.append(dos(x, yc[1] - .050 - .012 * (1 - x / .068)))
    C = [c for c in C if c]; pt = np.array([c[0] for c in C]); no = np.array([c[1] for c in C]); mi = np.array([-1, 1, 1]); pt = np.concatenate([pt, (pt[:-1] * mi)[::-1]]); no = np.concatenate([no, (no[:-1] * mi)[::-1]])
    for _ in range(3): no[1:-1] = no[1:-1] * .4 + (no[:-2] + no[2:]) * .3
    for _ in range(2): pt[1:-1] = pt[1:-1] * .5 + (pt[:-2] + pt[2:]) * .25
    no /= np.linalg.norm(no, axis=1, keepdims=True); n = len(pt); m = (n - 1) / 2; s = [abs(i - m) / m for i in range(n)]
    o = [balayer('boudin', pt, no, lambda i: lerp(.066, .098, lis(.12, .55, s[i])), lambda i: lerp(.026, .040, lis(.1, .5, s[i])) * (1 - .45 * lis(.9, 1, s[i])), 'gilet', lambda k: [5] * k, pds, lambda a, k: (.5 + .5 * math.cos(2 * math.pi * k / 10), a / (n - 1)))]
    TRACE[q] = (pt, no, [lerp(.066, .098, lis(.12, .55, x)) / 2 for x in s])
    # ceinture et boucle
    Cb, Nb = [], []; N = 34
    for k in range(N + 1):
        a = 2 * math.pi * k / N; d = np.array([math.sin(a), 0, math.cos(a)]); h = rayon(t, np.array([0, tail, ax]) + d * .6, -d); Cb.append(np.linalg.norm(h[0] - [0, tail, ax]) if h else .16)
    r = np.array(Cb[:-1]); r = np.maximum(r, (np.roll(r, 1) + np.roll(r, -1)) / 2); R = []
    for y, e in ((.021, .002), (.019, .0085), (-.019, .0085), (-.021, .002)): R.append([np.array([0, tail + y, ax]) + np.array([math.sin(2 * math.pi * k / N), 0, math.cos(2 * math.pi * k / N)]) * (r[k] + e) for k in range(N)])
    v, F, U = grille(R, lambda a, k: (.45 + .02 * a, k / N), True); o.append(tourner(piece_('ceinture', np.array(v), F, np.concatenate(U), 'gilet', [8] * len(F), pds(np.array(v))), lambda f: f.normal.dot(f.calc_center_median() - P(0, tail, ax))))
    zb = ax - r[N // 2]; b = boite('b', -.030, .030, tail - .024, tail + .024, zb - .018, zb - .002, None, .006, 2); v = np.array([(q.co.x, q.co.z, -q.co.y) for q in b.data.vertices]); F = [list(p.vertices) for p in b.data.polygons]; bpy.data.objects.remove(b); o.append(piece_('boucle', v, F, [(.5, .5)] * sum(map(len, F)), 'lunettes', [9] * len(F), pds(v)))
    return o
def lis(a, c, x): t = min(1, max(0, (x - a) / (c - a))); return t * t * (3 - 2 * t)
def queue(q, V):
    oe = J(joint(V, 'eye.L____head')); t = BVH[q]; h = rayon(t, (0, oe[1] + .035, .6), (0, 0, -1))[0]; C = [h + np.array(p) for p in ((0, -.002, -.012), (0, .006, .018), (.002, -.004, .042), (.004, -.040, .056), (.005, -.090, .054), (.004, -.140, .044), (.002, -.182, .036), (0, -.212, .034))]; w = [.020, .030, .040, .046, .044, .036, .024, .006]
    o = balayer('queue', C, [np.array([0, 1., .2])] * 3 + [np.array([0, .3, 1.])] * 5, lambda i: w[i], lambda i: w[i] * .8, 'queue', lambda k: [0] * k, lambda v: UN(len(v)), lambda a, k: (k / 8, a / 7), 8); o.data.attributes['mou'].data.foreach_set('value', np.float32([min(1, max(0, (C[1][1] - v.co.z) / .20)) for v in o.data.vertices])); return [o]
def bouche(V):                                                                    # un fond sombre derrière les lèvres
    a, b = J(joint(V, 'oris04.L____head')), J(joint(V, 'oris01____tail')); y, z = (a[1] + b[1]) / 2, max(a[2], b[2]) + .012; v = np.array([(x, y + e, z + d) for e in (-.010, .010) for x, d in ((-.037, .020), (-.018, 0), (.018, 0), (.037, .020))]); return [tourner(piece_('bouche', v, [(k, k + 1, k + 5, k + 4) for k in range(3)], [(.5, .5)] * 12, 'lunettes', [8] * 3, UN(8)), lambda f: -f.normal.dot(P(0, 0, 1)))]
tA, tB = tete_('A', A_, 'peauA'), tete_('B', B_, 'peauB'); acc = {q: coiffe(q, V) + lunettes(q, V) + bouche(V) + gilet(q, V) + fermer(q, V) for q, V in (('A', A_), ('B', B_))}; qB = queue('B', B_); alleger_(tA, 1150); alleger_(tB, 1150)
L_ += [tA, tB]; COM = L_[:3]                                                      # vêtements, souliers et mains sont communs aux deux
def rendre2(ch):
    for o in B_objs: o.location.x += 1.2
    rendre(ch, [((-.8, 1.5, -2.2), (.6, 1.05, 0)), ((1.6, 1.75, -1.0), (1.2, 1.5, 0)), ((.45, 1.75, -.75), (0, 1.62, 0)), ((2.2, 1.5, 2.0), (.6, 1.1, 0))], (1000, 760), 16, 38)
    for o in B_objs: o.location.x -= 1.2
def poids_o(o): g = {v.index: v.name for v in o.vertex_groups}; W = np.zeros((len(o.data.vertices), 28), np.float32); ix = {n: i for i, n in enumerate(NOMS + ['d0', 'd1', 'd2'])}; [W.__setitem__((v.index, ix[g[e.group]]), e.weight) for v in o.data.vertices for e in v.groups]; return W
def vers_B(o):
    q = o.copy(); q.data = o.data.copy(); bpy.context.scene.collection.objects.link(q); d = (poids_o(o)[:, 25:] - .5) * .8; v = np.empty(len(q.data.vertices) * 3, np.float32); q.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3) + np.stack([d[:, 0], -d[:, 2], d[:, 1]], 1); q.data.vertices.foreach_set('co', v.ravel()); q.data.update(); return q
def sous_gilet(L, q): [plaquer(o, q, J(joint({'A': A_, 'B': B_}[q], 'neck01____head'))[1] - .015 if o.name.startswith('col') else 9) for o in L if o.name.split('.')[0] in ('tenue', 'plastron', 'col')]
if '--forme' in sys.argv:
    TEINT = ['#f6dfcd', '#b3231a', '#1c2836', '#dfe6ec', '#c2ad86', '#20262b', '#08090b', '#2a2d30', '#16191c', '#8f959a', '#d8f000']
    for nt, e, b, s_ in IMG.values():
        l = b.inputs['Base Color'].links[0].from_socket; at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'teinte'; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1; nt.links.new(l, mx.inputs[6]); nt.links.new(at.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])
    B_objs = [vers_B(o) for o in COM] + [tB] + acc['B'] + qB; sous_gilet(COM + acc['A'], 'A'); sous_gilet(B_objs, 'B')
    for o in COM + [tA] + acc['A'] + B_objs: z = [q.value for q in o.data.attributes['zone'].data]; c = o.data.color_attributes.new('teinte', 'BYTE_COLOR', 'CORNER'); c.data.foreach_set('color_srgb', np.float32([[int(TEINT[z[p.index]][i:i + 2], 16) / 255 for i in (1, 3, 5)] + [1] for p in o.data.polygons for _ in p.loop_indices]).ravel())
    rendre2(sys.argv[1]); sys.exit()
# ---------- une seule image pour tout : couleur et relief ----------
SOR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sorties'); TOUT = L_ + acc['A'] + qB; dedans = {o.name: 1. for o in TOUT}   # les accessoires de l'équipière reprennent la place de ceux du barreur
for o in TOUT + acc['B']: me = o.data; at = me.uv_layers.new(name='atlas'); b_ = np.empty(len(me.loops) * 2, np.float32); me.uv_layers['src'].data.foreach_get('uv', b_); at.data.foreach_set('uv', b_); me.uv_layers.active = at; at.active_render = True
choisir(TOUT); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
FIN = {'teteA': 2.1, 'teteB': 2.1, 'mains': 1.5, 'coiffe': 1.25, 'visiere': 1.1, 'boudin': 1.15, 'lunettes': .5, 'boucle': .5, 'bouche': .3, 'plastron': 1.3, 'col': 1., 'ceinture': .7, 'queue': 1., 'soulier': .95}
def uvs(o, n='atlas'): b_ = np.empty(len(o.data.loops) * 2, np.float32); o.data.uv_layers[n].data.foreach_get('uv', b_); return b_.reshape(-1, 2)
for o in TOUT: o.data.uv_layers['atlas'].data.foreach_set('uv', (uvs(o) * FIN.get(o.name.split('.')[0], 1)).ravel())
choisir(TOUT); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(margin=.004, rotate=True, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT')
for a, b in zip(acc['A'], acc['B']): assert len(a.data.loops) == len(b.data.loops), a.name; b.data.uv_layers['atlas'].data.foreach_set('uv', uvs(a).ravel())
if '--cuit' not in sys.argv:
    sc = cycles(4); sc.render.bake.use_selected_to_active = False; un = np.ones((TA_, TA_, 1), np.float32); lin = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)
    CU = {}
    for cle, sorte, fond in (('relief', 'NORMAL', (.5, .5, 1, 1)), ('couleur', 'EMIT', (.5, .5, .5, 1)), ('position', 'EMIT', (0, 0, 0, 1)), ('divers', 'EMIT', (.94, 0, 0, 1))):
        im = bpy.data.images.new('b_' + cle, TA_, TA_, float_buffer=True, is_data=cle != 'couleur'); im.generated_color = fond
        for nt, e, b, s in IMG.values():
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.nodes.active = t; nt.links.new((e if sorte == 'EMIT' else b).outputs[0], s.inputs[0])
            if cle == 'position': g = nt.nodes.new('ShaderNodeNewGeometry'); m = nt.nodes.new('ShaderNodeVectorMath'); m.operation = 'MULTIPLY_ADD'; m.inputs[1].default_value = (.25,) * 3; m.inputs[2].default_value = (.5,) * 3; nt.links.new(g.outputs['Position'], m.inputs[0]); nt.links.new(m.outputs[0], e.inputs[0])
            if cle == 'divers': c = nt.nodes.new('ShaderNodeCombineColor'); [nt.links.new((lambda a: (setattr(a, 'attribute_name', n), a)[1])(nt.nodes.new('ShaderNodeAttribute')).outputs['Fac'], c.inputs[k]) for k, n in enumerate(('zone', 'gant'))]; nt.links.new(c.outputs[0], e.inputs[0])
        choisir(TOUT); bpy.ops.object.bake(type=sorte, margin=10, use_clear=False); p = np.empty(TA_ * TA_ * 4, np.float32); im.pixels.foreach_get(p); CU[cle] = p.reshape(TA_, TA_, 4)[::-1, :, :3]
    q = CU['position'] * 4 - 2; pos = np.stack([q[..., 0], q[..., 2], -q[..., 1]], -1).astype(np.float32); jt = lambda n: [float(x) for x in J(joint(A_, n))]; la = np.mean([jt('oris04.L____head'), jt('oris01____tail')], 0); mb = np.zeros((TA_, TA_), bool); bb = np.full((TA_, TA_), False)
    # la tête du barreur : ses pixels sont ceux de ses faces dans l'atlas
    ma = Image.new('L', (TA_, TA_), 0); dm = ImageDraw.Draw(ma); uu = uvs(tA)
    for f in tA.data.polygons: dm.polygon([(uu[k][0] * TA_, (1 - uu[k][1]) * TA_) for k in f.loop_indices], 255)
    np.savez(SOR + '/equipage_cuit.npz', couleur=lin(np.clip(CU['couleur'], 0, 1)).astype(np.float16), relief=CU['relief'].astype(np.float16), position=pos, zone=CU['divers'][..., 0].astype(np.float16), gant=CU['divers'][..., 1].astype(np.float16), teteA=np.asarray(ma) > 0, levre=np.float32([la[1], la[2]]), ourlet=np.float32(min(COM[0].data.vertices[i].co.z for f in COM[0].data.polygons if COM[0].data.attributes['zone'].data[f.index].value == 1 for i in f.vertices)), os=np.array({n: jt(t + '____head') for n, t in zip(NOMS, TETE_OS)}, dtype=object))
from tenue import peindre; peindre()
# ---------- les deux personnes, puis leur version légère pour l'ombre et le reflet ----------
B_objs = [vers_B(o) for o in COM] + [tB] + acc['B'] + qB; A_objs = COM + [tA] + acc['A']; sous_gilet(A_objs, 'A'); sous_gilet(B_objs, 'B')
def souple(o):                                                                    # la veste flotte en bas et aux manches, le pantalon un peu partout, rien sous le gilet ni aux mains
    me = o.data; z = np.zeros(len(me.vertices), int); [z.__setitem__(list(f.vertices), me.attributes['zone'].data[f.index].value) for f in me.polygons]; W = poids_o(o); p = np.array([v.co for v in me.vertices]); hj = J(joint(A_, 'upperleg01.L____head'))[1]
    me.attributes['tissu'].data.foreach_set('value', np.float32(np.where(z == 1, np.clip((hj + .16 - p[:, 2]) / .16, 0, 1) * (W[:, 6:10].sum(1) + W[:, 16:20].sum(1) < .3) + .55 * (W[:, [6, 7, 16, 17]].sum(1)), np.where(z == 2, .40 * np.clip((hj - .08 - p[:, 2]) / .2, 0, 1), 0)).clip(0, 1)))
def joindre(L, nom): c = []; [c.append(o.copy()) or setattr(c[-1], 'data', o.data.copy()) or bpy.context.scene.collection.objects.link(c[-1]) for o in L]; choisir(c); bpy.ops.object.join(); c[0].name = nom; return c[0]
def tables(o, ombre=None):
    me = o.data; me.calc_loop_triangles(); n = len(me.loop_triangles); li = np.empty(n * 3, int); me.loop_triangles.foreach_get('loops', li); vi = np.empty(n * 3, int); me.loop_triangles.foreach_get('vertices', vi); pf = np.empty(n, int); me.loop_triangles.foreach_get('polygon_index', pf)
    co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3); no = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', no); no = no.reshape(-1, 3); z = np.empty(len(me.polygons), int); me.attributes['zone'].data.foreach_get('value', z)
    W = poids_o(o)[:, :25]; ix = np.argsort(-W, 1)[:, :4]; w = np.take_along_axis(W, ix, 1); w /= np.maximum(w.sum(1, keepdims=True), 1e-6); g = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1); u = uvs(o)[li]; return dict(p=g(co)[vi], n=g(no)[li], u=np.stack([u[:, 0], 1 - u[:, 1]], 1), j=ix[vi], w=w[vi], z=np.repeat(z[pf], 3), dom=W.argmax(1)[vi], mou=np.array([a.value for a in me.attributes['mou'].data], np.float32)[vi], tis=np.array([a.value for a in me.attributes['tissu'].data], np.float32)[vi], ao=np.ones(n * 3) if ombre is None else ombre[vi])
def ao_(o, bvh, ech=40, dist=.35):                                                # ombre des creux, dans la pose de repos : bras un peu écartés
    me = o.data; D_ = RND.normal(size=(ech, 3)); D_ /= np.linalg.norm(D_, axis=1, keepdims=True); r = np.ones(len(me.vertices))
    for v in me.vertices:
        n = v.normal; s = t = 0
        for d in D_:
            d = Vector(d) + n * 1.02
            if d.length < .05: continue
            h = bvh.ray_cast(v.co + n * .003, d.normalized(), dist); s += 1; t += 1 if h[0] is None else min(1, (h[3] / dist)) ** .6
        r[v.index] = t / max(1, s)
    return r
bruts, extras = [], {}
for q, L, V in (('A', A_objs, A_), ('B', B_objs, B_)):
    souple(L[0]); tout = joindre(L, 'tout' + q); bvh = BVHTree.FromObject(tout, bpy.context.evaluated_depsgraph_get()); T = tables(tout, ao_(tout, bvh)); tri = len(T['z']) // 3; dom, z = T['dom'].reshape(-1, 3)[:, 0], T['z'].reshape(-1, 3)[:, 0]
    part = np.where((dom == 4) | ((dom == 3) & (z == 0)), 0, np.where(((dom < 4) | (dom == 5) | (dom == 15)) & (z != 2), 1, 2)); noms = ['tete', 'tronc', 'membres']
    for i, n in enumerate(noms): m = np.repeat(part == i, 3); bruts.append((q + '_' + n, {k: v[m] for k, v in T.items()}))
    choisir([tout]); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.0005); bpy.ops.object.mode_set(mode='OBJECT'); alleger_(tout, 1300); bruts.append((q + '_ombre', tables(tout))); tout.hide_render = True
    jt = lambda n: [round(float(x), 4) for x in J(joint(V, n))]; os_ = {n: jt(t + '____head') for n, t in zip(NOMS, TETE_OS)}
    for s, c in (('G', 'L'), ('D', 'R')):
        k = np.mean([jt(f'finger{f}-1.{c}____head') for f in (2, 3, 4, 5)], 0); w_ = np.array(os_['main' + s]); a = np.array(jt(f'finger2-1.{c}____head')) - jt(f'finger5-1.{c}____head'); a /= np.linalg.norm(a); d = k - w_; d /= np.linalg.norm(d); os_['prise' + s] = [round(float(x), 4) for x in np.mean([jt(f'finger{f}-{g}.{c}____{h}') for f in (2, 3, 4) for g, h in ((1, 'head'), (2, 'head'), (3, 'head'), (3, 'tail'))], 0)]; os_['axe' + s] = [round(float(x), 4) for x in a]; os_['doigts' + s] = [round(float(x), 4) for x in d]
    os_['oeil'] = [0, *jt('eye.L____head')[1:]]; os_['sommet'] = jt('head____tail'); extras[q] = os_; print(q, tri, 'triangles', {n: int((part == i).sum()) for i, n in enumerate(noms)}, 'taille', round(float(T['p'][:, 1].max()), 3), 'semelle', round(float(T['p'][:, 1].min()), 3))
# ---------- fichier glTF écrit à la main : le squelette est dans les notes, le jeu le pose ----------
import json, struct
bin_, vues, acces, meshes, noeuds = b'', [], [], [], []
def acc_(a, ty, ct, norm=False, idx=False):
    global bin_
    a = np.ascontiguousarray(a); d = a.tobytes(); vues.append(dict(buffer=0, byteOffset=len(bin_), byteLength=len(d), target=34963 if idx else 34962)); bin_ += d + b'\0' * (-len(d) % 4); e = dict(bufferView=len(vues) - 1, componentType=ct, count=len(a), type=ty)
    if norm: e['normalized'] = True
    if ty == 'VEC3' and ct == 5126: e.update(min=a.min(0).tolist(), max=a.max(0).tolist())
    acces.append(e); return len(acces) - 1
for nom, t in bruts:
    wq = np.round(t['w'] * 255).astype(int); wq[:, 0] += 255 - wq.sum(1); cl = np.concatenate([np.round(t['p'], 5), np.round(t['n'], 3), np.round(t['u'], 5), t['j'], wq, t['z'][:, None], np.round(t['ao'], 2)[:, None], np.round(t['mou'], 2)[:, None], np.round(t['tis'], 2)[:, None]], 1); _, un_, inv = np.unique(cl, axis=0, return_index=True, return_inverse=True); f = lambda k: t[k][un_]
    col = np.stack([f('ao') * 255, f('z') * 16, f('mou') * 255, f('tis') * 255], 1).round().astype(np.uint8)
    at = dict(POSITION=acc_(f('p').astype(np.float32), 'VEC3', 5126), NORMAL=acc_(f('n').astype(np.float32), 'VEC3', 5126), TEXCOORD_0=acc_(f('u').astype(np.float32), 'VEC2', 5126), JOINTS_0=acc_(f('j').astype(np.uint8), 'VEC4', 5121), WEIGHTS_0=acc_(wq[un_].astype(np.uint8), 'VEC4', 5121, True), COLOR_0=acc_(col, 'VEC4', 5121, True)); meshes.append(dict(name=nom, primitives=[dict(attributes=at, indices=acc_(inv.ravel().astype(np.uint32), 'SCALAR', 5125, idx=True), material=0)])); noeuds.append(dict(mesh=len(meshes) - 1, name=nom))
noeuds.append(dict(name='equipage', children=list(range(len(noeuds))), extras=dict(noms=NOMS, os=extras))); js = json.dumps(dict(asset=dict(version='2.0', generator='equipage.py'), scene=0, scenes=[dict(nodes=[len(noeuds) - 1])], nodes=noeuds, meshes=meshes, materials=[dict(name='equipage')], accessors=acces, bufferViews=vues, buffers=[dict(byteLength=len(bin_))])).encode(); js += b' ' * (-len(js) % 4)
open(SOR + '/equipage.glb', 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(bin_)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(bin_), 0x004E4942) + bin_)
if len(sys.argv) > 1 and sys.argv[1].endswith('.jpg'): rendre2(sys.argv[1])
