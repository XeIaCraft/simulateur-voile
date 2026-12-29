"""Équipage : python3 blender/marins.py [rendu.jpg] -> blender/sorties/equipage.glb, cheveux.glb et les textures skipper_*, equipiere_*, cheveux_couleur.
Humains Microsoft Rocketbox (voir avatars.py), vêtements reteints en tenue de mer, gilet autogonflant fin fait ici. Repère du jeu : y en haut, regard vers -z, droite en +x.
Couleur de sommet : ombre des creux, matière / 16 (0 peau, 1 tissu, 2 œil, 3 gilet, 4 le reste), souplesse de la queue de cheval, tissu qui bat.
Texture : corps, tête puis gilet, de haut en bas. « matiere » : relief dans rouge et vert, rugosité dans bleu."""
import sys, os, math, json, struct; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy; from mathutils import Vector; from mathutils.bvhtree import BVHTree; from PIL import Image, ImageFilter, ImageDraw
from avatars import *
SOR = os.path.join(ICI, 'sorties'); N = 2048; BG = 256; NH = 2 * N + BG; rnd = np.random.default_rng(4); lis = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)); nrm = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9); COT = (('G', 'L'), ('D', 'R'))
NOMS = ['bassin', 'rein', 'torse', 'cou', 'tete'] + [k + s for s in 'GD' for k in ('epaule', 'bras1', 'bras2', 'avant1', 'avant2', 'main', 'cuisse1', 'cuisse2', 'jambe', 'pied')] + ['machoire'] + [k + s for s in 'GD' for k in ('oeil', 'paup', 'bas', 'sourc', 'coin')] + [f'd{f}{k}{s}' for s in 'GD' for f in range(5) for k in range(3)]
def liens(a):
    """Nos os d'après ceux de la bibliothèque ; bras et cuisses en deux moitiés, pour que la peau se torde en douceur."""
    V, W, gr = a['V'], a['W'], a['gr']; X = np.zeros((len(V), len(NOMS)), np.float32); o = a['os']
    def met(g, *c): [X.__setitem__((slice(None), NOMS.index(n)), X[:, NOMS.index(n)] + W[:, gr.index(g)] * f) for n, f in c if g in gr]
    def coupe(g, fin, n1, n2, d=.12, e=.88): p, q = o[g], o[fin]; t = ((V - p) @ (q - p)) / ((q - p) @ (q - p)); s = lis(d, e, t).astype(np.float32); X[:, NOMS.index(n1)] += W[:, gr.index(g)] * (1 - s); X[:, NOMS.index(n2)] += W[:, gr.index(g)] * s
    met('Pelvis', ('bassin', 1)); met('Spine', ('bassin', .25), ('rein', .75)); met('Spine1', ('rein', .4), ('torse', .6)); met('Spine2', ('torse', 1)); met('Neck', ('cou', 1)); [met(g, ('machoire', 1)) for g in ('MJaw', 'MBottomLip', 'MTongue')]
    for s, c in COT:
        met(f'{c} Clavicle', ('epaule' + s, 1)); coupe(f'{c} UpperArm', f'{c} Forearm', 'bras1' + s, 'bras2' + s); coupe(f'{c} Forearm', f'{c} Hand', 'avant1' + s, 'avant2' + s); met(f'{c} Hand', ('main' + s, 1)); coupe(f'{c} Thigh', f'{c} Calf', 'cuisse1' + s, 'cuisse2' + s); met(f'{c} Calf', ('jambe' + s, 1)); met(f'{c} Foot', ('pied' + s, 1)); met(f'{c} Toe0', ('pied' + s, 1))
        [met(f'{c} Finger{f}{k or ""}', (f'd{f}{k}{s}', 1)) for f in range(5) for k in range(3)]; met(c + 'Eye', ('oeil' + s, 1)); met(c + 'EyeBlinkTop', ('paup' + s, 1)); met(c + 'EyeBlinkBottom', ('bas' + s, 1)); met(c + 'InnerEyebrow', ('sourc' + s, 1)); met(c + 'OuterEyebrow', ('sourc' + s, .7)); met(c + 'MouthCorner', ('coin' + s, 1)); met(c + 'Caninus', ('coin' + s, .45)); met(c + 'Cheek', ('coin' + s, .35)); met(c + 'MouthBottom', ('machoire', .75), ('coin' + s, .25)); met(c + 'Upperlip', ('coin' + s, .15))
    X[:, 4] += np.maximum(0, 1 - X.sum(1)); return X / X.sum(1, keepdims=True)
def fig(q, **r): return dict(q=q, **r)
rot = lambda ax, a: (lambda K: np.eye(3) + math.sin(a) * K + (1 - math.cos(a)) * K @ K)(np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]))
SERRE = [(22, 34, 38)] + [(52, 66, 34)] * 4                                              # degrés, main fermée sur un cordage
def squelette(a):
    o = a['os']; f = lambda v: [round(float(x), 4) for x in v]; m = lambda n1, n2, t: o[n1] * (1 - t) + o[n2] * t; R = dict(rein=f(o['Spine']), torse=f(o['Spine1']), cou=f(o['Neck']), tete=f(o['Head']), machoire=f(o['MJaw'])); h = (o['L Thigh'] + o['R Thigh']) / 2; R['bassin'] = f(h + [0, .0083, .095]); AX = {}
    for s, c in COT:
        F = f'{c} Forearm'; R |= {'epaule' + s: f(o[f'{c} Clavicle']), 'bras1' + s: f(o[f'{c} UpperArm']), 'bras2' + s: f(m(f'{c} UpperArm', F, .4)), 'avant1' + s: f(o[F]), 'avant2' + s: f(m(F, f'{c} Hand', .5)), 'main' + s: f(o[f'{c} Hand']), 'cuisse1' + s: f(o[f'{c} Thigh']), 'cuisse2' + s: f(m(f'{c} Thigh', f'{c} Calf', .4)), 'jambe' + s: f(o[f'{c} Calf']), 'pied' + s: f(o[f'{c} Foot'])}; R |= {k + s: f(o[c + 'Eye']) for k in ('oeil', 'paup', 'bas')}; R |= {'sourc' + s: f(o[c + 'InnerEyebrow']), 'coin' + s: f(o[c + 'MouthCorner'])}
        J = [[o[f'{c} Finger{i}{k or ""}'] for k in range(3)] for i in range(5)]; [j.append(j[2] + (j[2] - j[1]) * .85) for j in J]; w = o[f'{c} Hand']; pa = nrm(np.cross(J[1][0] - w, J[4][0] - w)); pa *= np.sign(sum(((j[2] - j[1]) - (j[1] - j[0])) @ pa for j in J[1:])); fin = []
        for i, j in enumerate(J):
            d = nrm(j[1] - j[0]); v = pa if i else nrm(nrm(J[2][0] - j[0]) * .9 + pa * .55); ax = nrm(np.cross(d, v)); Q = np.eye(3); p = j[0].copy(); L = [p]
            for k in range(3): R[f'd{i}{k}{s}'] = f(j[k]); AX[f'd{i}{k}{s}'] = f(ax); Q = Q @ rot(ax, math.radians(SERRE[i][k])); p = p + Q @ (j[k + 1] - j[k]); L.append(p)
            fin.append(L)
        k = np.mean([j[0] for j in J[1:]], 0); R['prise' + s] = f(np.mean([fin[i] for i in (1, 2, 3)], (0, 1))); R['axe' + s] = f(nrm(J[1][0] - J[4][0])); R['doigts' + s] = f(nrm(k - w))
    R['oeil'] = [0, R['oeilG'][1], R['oeilG'][2]]; return R, AX
# ---------- couleurs ----------
def img(f, s=N): return np.asarray(Image.open(f).convert('RGB').resize((s, s), Image.LANCZOS) if Image.open(f).size[0] != s else Image.open(f).convert('RGB'), np.float32) / 255
def flou(a, r): h, w = a.shape; p = Image.fromarray(a.astype(np.float32)).resize((w // 8, h // 8), Image.BILINEAR); return np.asarray(p.filter(ImageFilter.GaussianBlur(r / 8)).resize((w, h), Image.BICUBIC)) if False else _fl(a, r)
def _fl(a, r):                                                                        # flou large, par moyennes glissantes sur une image réduite
    e = 8; h, w = a.shape; b = a.reshape(h // e, e, w // e, e).mean((1, 3)); k = max(1, int(r / e))
    for _ in range(3):
        for ax in (0, 1): c = np.cumsum(np.insert(np.pad(b, [(k, k) if i == ax else (0, 0) for i in (0, 1)], 'edge'), 0, 0, ax), ax); n = b.shape[ax]; b = (np.take(c, np.arange(2 * k + 1, 2 * k + 1 + n), ax) - np.take(c, np.arange(n), ax)) / (2 * k + 1)
    return np.kron(b, np.ones((e, e), np.float32))
def rect(*R):
    y, x = np.mgrid[0:N, 0:N] / N; m = np.zeros((N, N), bool)
    for x0, x1, y0, y1 in R: m |= (x >= x0) & (x < x1) & (y >= y0) & (y < y1)
    return m
def teindre(C, m, coul, g=1., grain=.0):
    """Remplace la couleur en gardant les plis et l'usure de la photo."""
    l = C.mean(-1); mf = m.astype(np.float32); moy = _fl(l * mf, 150) / np.maximum(_fl(mf, 150), 1e-3); r = np.clip(l / np.maximum(moy, .02), .15, 2.6) ** g; r = r * (1 + grain * (rnd.random(l.shape) - .5)); n = np.float32(coul) * r[..., None]; n = n + .10 * np.maximum(0, r - 1.25)[..., None]; C[m] = n[m]
def rapiecer(*A, r, dy):                                                              # efface une inscription avec le tissu voisin
    x0, x1, y0, y1 = (int(v * N) for v in r); d = int(dy * N); y, x = np.mgrid[y0:y1, x0:x1]; b = np.minimum(np.minimum(x - x0, x1 - 1 - x), np.minimum(y - y0, y1 - 1 - y)); k = np.clip(b / 10, 0, 1)[..., None]
    for a in A: a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - k) + a[y0 + d:y1 + d, x0:x1] * k
def equipement(coul, liser):
    """Bande du bas : tissu du gilet (0-1400), sangle (1420-1860), boucle (1880-2048)."""
    C = np.zeros((BG, N, 3), np.float32); H = np.zeros((BG, N), np.float32); R = np.full((BG, N), .72, np.float32); y, x = np.mgrid[0:BG, 0:N].astype(np.float32); br = lambda e: np.asarray(Image.fromarray((rnd.random((BG // e + 1, N // e + 1)) * 255).astype(np.uint8)).resize((N, BG), Image.BICUBIC), np.float32) / 255
    tr = .5 + .25 * np.sin(x * 2.1) * np.sin(y * 2.1); C[:] = np.float32(coul) * (.80 + .22 * br(64) + .16 * br(12) + .10 * tr)[..., None]; H += tr * .10 + br(24) * .5 + .8 * np.sin(x / 11 + 5 * br(48)) * .25 * np.exp(-((y - 128) / 90) ** 2); u = (y - 128) / 128
    for c, w in ((-.80, .030), (.80, .030)): k = np.exp(-((u - c) / w) ** 2); C += (np.float32(liser) - C) * k[..., None] * .9; H += k * 1.2                                           # passepoil
    for c in (-.66, .66): k = np.exp(-((u - c) / .012) ** 2) * (np.sin(x * .9) > -.2); C += k[..., None] * .16; H -= np.exp(-((u - c) / .02) ** 2) * .9
    for x0 in (150, 1250): m = (abs(x - x0) < 60) & (abs(u) < .34); C[m] = np.float32([.70, .72, .73]) * (.9 + .1 * tr[m])[:, None]; R[m] = .38; H += m * .5                      # bandes réfléchissantes
    m = (x > 1420) & (x < 1860); C[m] = (np.float32([.075, .080, .088]) * (.85 + .3 * (np.sin(x * .55 + (np.floor(y / 6) % 2) * 3.1) > 0))[..., None])[m]; H[m] = (.6 * (np.sin(x * .55 + (np.floor(y / 6) % 2) * 3.1) > 0) * 1.)[m]; R[m] = .8; m = x >= 1880; C[m] = (.055, .058, .062); R[m] = .34; H[m] = 0
    gx, gy = np.gradient(H, axis=1) * .55, np.gradient(H, axis=0) * .55; n = nrm(np.dstack([-gx, gy, np.ones_like(H)])); return C, np.dstack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, R])
PERS = dict(A=dict(corps='Professions/Gardener_Male_01', tete='Professions/Gardener_Male_01', nom='skipper'), B=dict(corps='Professions/Security_Female_01', tete='Adults/Female_Adult_01', nom='equipiere'))
def textures(q, a, t):
    C, S, T = img(a['tex']('body', 'color')).copy(), img(a['tex']('body', 'specular')).mean(-1), img(t['tex']('head', 'color')).copy(); Nb, Nt = img(a['tex']('body', 'normal')).copy(), img(t['tex']('head', 'normal')); St = img(t['tex']('head', 'specular')).mean(-1); l = C.mean(-1); sat = C.max(-1) - C.min(-1); R = np.full((N, N), .78, np.float32)
    if q == 'A':
        jambes = rect((0, .29, 0, .335), (.71, 1, 0, .335)); bottes = rect((0, .29, .338, .455), (.71, 1, .338, .455), (.2, .42, .84, 1), (.60, .81, .84, 1)) & (sat > .16); sem = rect((.22, .30, .70, .86), (.70, .78, .70, .86)); gants = rect((0, .235, .79, 1), (.765, 1, .79, 1)) & ~bottes; veste = ~jambes & ~bottes & ~gants & ~sem & (rect((0, .3, .455, .79), (.7, 1, .455, .79)) | (rect((.29, .71, 0, .74)) & (sat > .035) & (l < .42)))
        teindre(C, veste, (.43, .085, .068), 1.05); teindre(C, jambes, (.105, .125, .165), 1.05); teindre(C, bottes, (.060, .085, .130), .9); teindre(C, gants, (.085, .088, .095), 1.2); R[bottes | sem] = .36; R[veste] = .70; R[gants] = .82; nues = np.zeros_like(veste)
    else:
        rapiecer(C, Nb, r=(.415, .585, .222, .282), dy=-.066); rapiecer(C, Nb, r=(.372, .438, .458, .508), dy=.056); l = C.mean(-1); jambes = rect((0, .285, 0, .445), (.715, 1, 0, .445)); nues = rect((0, .235, .815, 1), (.765, 1, .815, 1)); pieds = rect((.2, .39, .66, 1), (.61, .80, .66, 1)); manches = rect((0, .29, .445, .83), (.71, 1, .445, .83)); tronc = rect((.29, .71, 0, .74)); veste = (manches | tronc) & ~nues & ~pieds & (l < .36)
        teindre(C, veste, (.075, .190, .250), .62); teindre(C, jambes, (.120, .125, .140), .75); R[veste] = .80; R[pieds] = .5; R[nues] = .52
    ourlet = rect((.30, .70, .69, .845) if q == 'A' else (.31, .69, .715, .775)) & (C.mean(-1) > .3) & (C.max(-1) - C.min(-1) < .12); teindre(C, ourlet, (.075, .080, .095), .6)                         # bas de chemise, sous la veste
    R -= np.clip(S - _fl(S, 60), -.2, .4) * .5; pe = (T[..., 0] - T[..., 2] > .13) & (T.mean(-1) > .34) if q == 'A' else np.ones((N, N), bool); Rt = np.where(pe, .50, .72) - np.clip(St - _fl(St, 60), -.2, .4) * .7; oeil = rect((.19, .36, .83, 1)); Rt[oeil] = .10; Rt[rect((0, .19, .6, 1))] = .4
    T[oeil] = np.clip(T[oeil] * 1.12, 0, 1); G, Mg = equipement((.115, .125, .145), (.62, .08, .06) if q == 'A' else (.80, .62, .10)); coul = np.concatenate([C, T, G]); mat = np.concatenate([np.dstack([Nb[..., 0], Nb[..., 1], np.clip(R, .06, .95)]), np.dstack([Nt[..., 0], Nt[..., 1], np.clip(Rt, .06, .95)]), Mg])
    Image.fromarray((np.clip(coul, 0, 1) * 255 + .5).astype(np.uint8)).save(f'{SOR}/{PERS[q]["nom"]}_couleur.png', compress_level=1); m = mat.reshape(NH // 2, 2, N // 2, 2, 3).mean((1, 3)); Image.fromarray((np.clip(m, 0, 1) * 255 + .5).astype(np.uint8)).save(f'{SOR}/{PERS[q]["nom"]}_matiere.png', compress_level=1); return coul
# ---------- gilet ----------
def gilet(corps, os_):
    """Deux boudins plats qui épousent la veste, ceinture, boucle, sangle dans le dos."""
    V, T = corps; bvh = BVHTree.FromPolygons([tuple(v) for v in V], [tuple(int(i) for i in t) for t in T]); ye, yc, zc = os_['bras1G'][1], os_['cou'][1], os_['cou'][2]; yt = os_['torse'][1] + .015; zt = os_['torse'][2]; out = []
    def ray(o, d): h = bvh.ray_cast(Vector(o), Vector(d), 1.5); return (np.array(h[0]), np.array(h[1])) if h[0] is not None else None
    C = [((lerp(.088, .098, k / 8), lerp(yt - .012, ye - .045, k / 8), zt - .6), (0, 0, 1)) for k in range(9)] + [((x, ye + .5, zc + z), (0, -1, 0)) for x, z in ((.104, -.060), (.110, -.025), (.110, .012), (.102, .045))] + [((x, yc - .045 - .02 * (1 - x / .07), zt + .6), (0, 0, -1)) for x in (.070, .036, 0)]
    H = [ray(*c) for c in C]; H = [(h[0], -np.array(c[1], float) * .75 + h[1] * np.sign(h[1] @ -np.array(c[1], float)) * .25) for h, c in zip(H, C) if h]; p, n = np.array([h[0] for h in H]), np.array([h[1] for h in H]); mi = np.array([-1, 1, 1]); p = np.concatenate([p, (p[:-1] * mi)[::-1]]); n = np.concatenate([n, (n[:-1] * mi)[::-1]])
    for _ in range(4): p[1:-1] = p[1:-1] * .5 + (p[:-2] + p[2:]) * .25; n[1:-1] = n[1:-1] * .4 + (n[:-2] + n[2:]) * .3
    n = nrm(n); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); K = 44; e = np.linspace(0, s[-1], K); p = np.stack([np.interp(e, s, p[:, i]) for i in range(3)], 1); n = nrm(np.stack([np.interp(e, s, n[:, i]) for i in range(3)], 1)); t = nrm(np.gradient(p, axis=0)); b = nrm(np.cross(t, n)); m = abs(np.linspace(-1, 1, K)); la = .039 + .008 * lis(.45, .8, m) - .010 * lis(.93, 1, m); ep = .017 + .008 * lis(.4, .75, m); ep *= 1 - .55 * lis(.93, 1, m)
    U = np.array([-1.04, -1, -.93, -.72, -.38, 0, .38, .72, .93, 1, 1.04]); B = np.zeros((K, len(U), 3)); h0 = np.zeros((K, len(U)))
    for i in range(K):
        for j, u in enumerate(U): o = p[i] + b[i] * la[i] * u; r = bvh.ray_cast(Vector(o + n[i] * .12), Vector(-n[i]), .20); h0[i, j] = .12 - r[3] if r[0] is not None else -.02
    for _ in range(3): h0[1:-1] = h0[1:-1] * .5 + (h0[:-2] + h0[2:]) * .25; h0[:, 1:-1] = h0[:, 1:-1] * .6 + (h0[:, :-2] + h0[:, 2:]) * .2
    pr = np.array([-.012, .15, .55, .88, 1, 1, 1, .88, .55, .15, -.012]); hh = np.where((abs(U) > 1.01)[None], h0 - .010, np.maximum(h0, h0.mean(1, keepdims=True) - .006) + .002 + ep[:, None] * pr[None]); B = p[:, None] + b[:, None] * la[:, None, None] * U[None, :, None] + n[:, None] * hh[..., None]; k = len(U)
    def grille(B, u, bouts=False):
        a, c = B.shape[:2]; F = [f for i in range(a - 1) for j in range(c - 1) for f in ((i * c + j, i * c + j + 1, (i + 1) * c + j + 1), (i * c + j, (i + 1) * c + j + 1, (i + 1) * c + j))]; v = B.reshape(-1, 3); uv = u.reshape(-1, 2)
        if bouts: ce = [len(v), len(v) + 1]; v = np.concatenate([v, B[:1].mean(1) + 0, B[-1:].mean(1)]); uv = np.concatenate([uv, u[:1, c // 2], u[-1:, c // 2]]); F += [(ce[0], j + 1, j) for j in range(c - 1)] + [(ce[1], (a - 1) * c + j, (a - 1) * c + j + 1) for j in range(c - 1)]
        return v, np.array(F), uv
    px = lambda x, y: np.stack([x / N, y / BG], -1); u = px(np.repeat(np.linspace(8, 1392, K)[:, None], k, 1), np.repeat(((U + 1.04) / 2.08 * 250 + 3)[None], K, 0)); out.append((*grille(B, u, True), 'ext'))
    q = 40; an = np.linspace(0, 2 * math.pi, q + 1); r = []
    for a in an[:-1]: d = np.array([math.sin(a), 0, math.cos(a)]); g = [ray(np.array([0, yt + dy, zt]) + d * .6, -d) for dy in (-.016, 0, .016)]; r.append(max([math.hypot(*(x[0] - [0, yt, zt])[[0, 2]]) for x in g if x] or [.15]))
    r = np.array(r); r = np.array([max(r[(i + k) % q] * math.cos(2 * math.pi * k / q) for k in range(-3, 4)) for i in range(q)]); r = (r + np.roll(r, 1) + np.roll(r, -1)) / 3; r = np.append(r, r[0])
    def tour(y0, h, ep): return np.stack([np.stack([(r + e) * np.sin(an), np.full(q + 1, yt + y0 + y), zt + (r + e) * np.cos(an)], 1) for y, e in ((h, -.004), (h, ep), (-h, ep), (-h, -.004))], 1)
    out.append((*grille(tour(0, .019, .0045), px(np.repeat(np.linspace(1425, 1425 + 430 * 1, q + 1)[:, None], 4, 1), np.repeat(np.array([20, 40, 216, 236.])[None], q + 1, 0))), 'axe'))
    def boite(x0, x1, y0, y1, z0, z1): v = np.array([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]); F = np.array([(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]); return v, F, np.full((8, 2), 0.) + [1960 / N, .5]
    zb = zt - r[q // 2]; out.append((*boite(-.034, .034, yt - .023, yt + .023, zb - .016, zb + .004), 'plat')); out.append((*boite(-.012, .012, yt - .014, yt + .014, zb - .020, zb - .010), 'plat'))
    y1 = yc - .085; Y = np.linspace(yt, y1, 7); D = []
    for y in Y: g = ray((0, y, zt + .6), (0, 0, -1)); D.append(g[0][2] if g else zt + .12)
    D = np.array(D); D = np.maximum(D, np.interp(Y, [Y[0], Y[-1]], [D[0], D[-1]])); out.append((*grille(np.stack([np.stack([np.full(7, x), Y, D + e], 1) for x, e in ((-.019, -.004), (-.019, .005), (.019, .005), (.019, -.004))], 1), px(np.repeat(np.linspace(1430, 1600, 7)[:, None], 4, 1), np.repeat(np.array([20, 40, 216, 236.])[None], 7, 0))), 'dos'))
    return out
lerp = lambda a, b, t: a + (b - a) * t
def normales(V, F, dur=None):
    n = np.zeros_like(V); f = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); fn = nrm(f)
    if dur: return np.repeat(fn[:, None], 3, 1)
    [np.add.at(n, F[:, j], f) for j in range(3)]; _, w = np.unique(np.round(V, 5), axis=0, return_inverse=True); w = w.ravel(); m = np.zeros((w.max() + 1, 3)); np.add.at(m, w, n); return nrm(m[w])[F]
# ---------- assemblage ----------
bpy.ops.wm.read_factory_settings(use_empty=True); bruts, chev, extras, axes, COUL = [], [], {}, {}, {}; meches = Image.new('RGBA', (2 * 1024, 1024)); XC = np.arange(len(NOMS))
for q, d in PERS.items():
    a = avatar(d['corps'], ['body'] + (['head', 'opacity'] if d['tete'] == d['corps'] else [])); t = a if d['tete'] == d['corps'] else avatar(d['tete'], ['head', 'opacity']); os_, ax = squelette(a); extras[q], axes[q] = os_, ax; Xa, Xt = liens(a), liens(t); COUL[q] = textures(q, a, t)
    P_, N_, U_, X_, Z_, M_ = [], [], [], [], [], []                                                                # par coin de triangle
    def ajoute(p, n, u, x, z, mou=None): P_.append(p.reshape(-1, 3)); N_.append(n.reshape(-1, 3)); U_.append(u.reshape(-1, 2)); X_.append(x.reshape(-1, len(NOMS))); Z_.append(np.broadcast_to(z, (len(p.reshape(-1, 3)),)) if np.ndim(z) < 2 else z.reshape(-1)); M_.append(np.zeros(len(P_[-1])) if mou is None else mou.reshape(-1))
    b = a['m']['body']; k = np.ones(len(b['vi']), bool)
    if q == 'B': mo = morceaux(a['V'], b['vi']); k = mo == np.argmax(np.bincount(mo))                               # sans l'étui
    Va = a['V'].copy(); Vc, Tc = Va, b['vi'][k]; yt = os_['torse'][1] + .015; tr = Xa[:, [0, 1, 2]].sum(1); s = np.exp(-((Va[:, 1] - yt) / .032) ** 2) * .010 * lis(.5, .9, tr); r = Va - [0, 0, os_['torse'][2]]; r[:, 1] = 0; Va -= nrm(r) * s[:, None]                                       # la ceinture serre la veste
    u = b['uv'][k]; uu = np.stack([u[..., 0] % 1.00001, (1 - u[..., 1]) * N / NH], -1); cx, cy = u[..., 0], 1 - u[..., 1]; peau = ((cy > .815) & ((cx < .235) | (cx > .765))) if q == 'B' else np.zeros(cx.shape, bool); ajoute(Va[b['vi'][k]], b['no'][k], uu, Xa[b['vi'][k]], np.where(peau, 0, 1).astype(float))
    h = t['m']['head']; u = h['uv']; uu = np.stack([u[..., 0], (1 + (1 - u[..., 1])) * N / NH], -1); cx, cy = u[..., 0], 1 - u[..., 1]; z = np.where((cy > .6) & (cx < .36), np.where((cx > .19) & (cy > .8), 2, 4), 0).astype(float); p = t['V'][h['vi']]; queue = np.clip((p[..., 2] - .145) / .04, 0, 1) * np.clip((1.645 - p[..., 1]) / .26, 0, 1) if q == 'B' else np.zeros(z.shape); ajoute(p, h['no'], uu, Xt[h['vi']], z, queue)
    tro = Xa[:, [NOMS.index(n_) for n_ in ('bassin', 'rein', 'torse', 'cou', 'epauleG', 'epauleD')]].sum(1) > .55; Tt = Tc[tro[Tc].all(1)]; ids = np.unique(Tt); ps = Va[ids]; cv = (Va, Tt); torse = np.array(os_['torse'])   # le gilet ne connaît que le buste, pas les bras
    for v, F, uv, sens in gilet(cv, os_):
        n = normales(v, F, sens == 'plat'); c = v[F].mean(1); fn = np.cross(v[F[:, 1]] - v[F[:, 0]], v[F[:, 2]] - v[F[:, 0]]); ex = c - np.array([0, 0, torse[2]]) - [0, 1, 0] * c if sens == 'axe' else c - v.mean(0) if sens == 'plat' else c - (torse + [0, .2, 0])
        if sens == 'plat': f = (fn * ex).sum(1) < 0; F[f] = F[f][:, ::-1]; n = normales(v, F, True)
        elif (fn * ex).sum() < 0: F = F[:, ::-1]; n = normales(v, F)
        i = np.empty(len(v), int)
        for j, w in enumerate(v): i[j] = ids[np.argmin(((ps - w) ** 2).sum(1))]
        x = Xa[i].copy(); x[:, 5:] *= .0 if sens != 'ext' else .35; x /= np.maximum(x.sum(1, keepdims=True), 1e-6); ajoute(v[F], n, np.stack([uv[F][..., 0], (2 * N + uv[F][..., 1] * BG) / NH], -1), x[F], 3.)
    p, n, u, x, z, mou = (np.concatenate(l) for l in (P_, N_, U_, X_, Z_, M_)); sol = min(0, p[:, 1].min()); F = np.arange(len(p)).reshape(-1, 3)
    # ombre des creux
    pu, iu = np.unique(np.round(p, 4), axis=0, return_inverse=True); iu = iu.ravel(); nu = np.zeros_like(pu); np.add.at(nu, iu, n); nu = nrm(nu); bvh = BVHTree.FromPolygons([tuple(v) for v in pu], [tuple(int(i) for i in f) for f in iu[F]]); D = nrm(rnd.normal(size=(26, 3))); ao = np.empty(len(pu))
    for i in range(len(pu)): w = nu[i]; ao[i] = np.mean([1 if (g := bvh.ray_cast(Vector(pu[i] + w * .003), Vector(nrm(e + w * 1.03)), .30))[0] is None else (g[3] / .30) ** .6 for e in D])
    ao = ao[iu]; tis = np.where(z == 1, .35 * lis(0, .10, abs(p[:, 1] - 1.45)), 0); dom = x.argmax(1).reshape(-1, 3)[:, 0]; te = np.isin(dom, [4] + [NOMS.index(n_) for n_ in NOMS if n_[:4] in ('mach', 'oeil', 'paup', 'bas', 'basG', 'basD', 'sour', 'coin')]) | (dom == 3) & (z.reshape(-1, 3)[:, 0] == 0)
    mem = np.array([NOMS[i][:4] in ('avan', 'main', 'cuis', 'jamb', 'pied') or NOMS[i][0] == 'd' or NOMS[i].startswith('bras2') for i in dom]); part = np.where(te, 0, np.where(mem, 2, 1)); X = dict(p=p, n=n, u=u, x=x, z=z, mou=mou, ao=ao, tis=tis)
    for i, nom in enumerate(('tete', 'tronc', 'membres')): m = np.repeat(part == i, 3); bruts.append((f'{q}_{nom}', {k_: v[m] for k_, v in X.items()}))
    # version légère : ombre, reflet, vue de loin
    me = bpy.data.meshes.new('o' + q); me.from_pydata([tuple(v) for v in pu], [], [tuple(int(i) for i in f) for f in iu[F]]); me.validate(); o = bpy.data.objects.new('o' + q, me); bpy.context.scene.collection.objects.link(o); g = [o.vertex_groups.new(name=n_) for n_ in NOMS]; xu = np.zeros((len(pu), len(NOMS)), np.float32); xu[iu] = x
    for v, w in enumerate(xu): [g[j].add([v], float(w[j]), 'REPLACE') for j in np.nonzero(w > .01)[0]]
    l = me.uv_layers.new(name='u'); cl = {}; [cl.setdefault(tuple(sorted(int(i) for i in iu[f])), f) for f in F]
    for pl in me.polygons:
        f = cl[tuple(sorted(pl.vertices))]; m_ = {int(iu[i]): i for i in f}; [l.data.__getitem__(li).__setattr__('uv', u[m_[vi]]) for li, vi in zip(pl.loop_indices, pl.vertices)]
    bpy.context.view_layer.objects.active = o; mo = o.modifiers.new('d', 'DECIMATE'); mo.ratio = 1900 / len(me.polygons); de = bpy.context.evaluated_depsgraph_get(); oe = o.evaluated_get(de); me2 = bpy.data.meshes.new_from_object(oe, preserve_all_data_layers=True, depsgraph=de); me2.calc_loop_triangles(); li = np.array([i for t_ in me2.loop_triangles for i in t_.loops]); vi = np.array([i for t_ in me2.loop_triangles for i in t_.vertices]); v2 = np.array([v.co for v in me2.vertices]); xx = np.zeros((len(v2), len(NOMS)), np.float32)
    for v in me2.vertices:
        for g_ in v.groups: xx[v.index, g_.group] = g_.weight
    xx /= np.maximum(xx.sum(1, keepdims=True), 1e-6); u2 = np.array([x_.uv for x_ in me2.uv_layers[0].data]); f2 = vi.reshape(-1, 3); m = len(vi); bruts.append((f'{q}_ombre', dict(p=v2[vi], n=normales(v2, f2).reshape(-1, 3), u=u2[li], x=xx[vi], z=np.ones(m), mou=np.zeros(m), ao=np.full(m, .85), tis=np.zeros(m))))
    print(q, len(F), 'triangles', {n_: int((part == i).sum()) for i, n_ in enumerate(('tete', 'tronc', 'membres'))}, 'ombre', m // 3, 'taille', round(float(p[:, 1].max()), 3))
    # ---------- mèches et cils : bords transparents ----------
    h = t['m']['opacity']; im = Image.open(t['tex']('opacity', 'color')).convert('RGBA').resize((1024, 1024), Image.LANCZOS); meches.paste(im, (1024 * (q == 'B'), 0)); p = t['V'][h['vi']].reshape(-1, 3); n = h['no'].reshape(-1, 3); ce = np.array(os_['tete']) + [0, .10, .02]; r = nrm(p - ce); n = nrm(np.where(((n * r).sum(1) < 0)[:, None], -n, n) * .5 + r * .5); u = h['uv'].reshape(-1, 2); mou = np.clip((p[:, 2] - .145) / .04, 0, 1) * np.clip((1.645 - p[:, 1]) / .26, 0, 1) if q == 'B' else np.zeros(len(p)); m = len(p); chev.append((f'{q}_cheveux', dict(p=p, n=n, u=np.stack([(u[:, 0] + (q == 'B')) / 2, 1 - u[:, 1]], 1), x=Xt[h['vi']].reshape(-1, len(NOMS)), z=np.zeros(m), mou=mou, ao=np.ones(m), tis=np.zeros(m))))
meches.save(SOR + '/cheveux_couleur.png')
# ---------- fichiers glTF écrits à la main : le squelette est dans les notes, le jeu le pose ----------
def ecrire(fichier, L, racine, notes):
    bin_, vues, acces, meshes, noeuds = bytearray(), [], [], [], []
    def acc_(a, ty, ct, norm=False, idx=False):
        a = np.ascontiguousarray(a); d = a.tobytes(); vues.append(dict(buffer=0, byteOffset=len(bin_), byteLength=len(d), target=34963 if idx else 34962)); bin_.extend(d + b'\0' * (-len(d) % 4)); e = dict(bufferView=len(vues) - 1, componentType=ct, count=len(a), type=ty)
        if norm: e['normalized'] = True
        if ty == 'VEC3' and ct == 5126: e.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        acces.append(e); return len(acces) - 1
    for nom, t in L:
        ix = np.argsort(-t['x'], 1)[:, :4]; w = np.take_along_axis(t['x'], ix, 1); w /= np.maximum(w.sum(1, keepdims=True), 1e-6); wq = np.round(w * 255).astype(int); wq[:, 0] += 255 - wq.sum(1); cl = np.concatenate([np.round(t['p'], 5), np.round(t['n'], 2), np.round(t['u'], 5), ix, wq, t['z'][:, None]], 1); _, un, inv = np.unique(cl, axis=0, return_index=True, return_inverse=True); f = lambda k: t[k][un]
        col = np.stack([f('ao') * 255, f('z') * 16, f('mou') * 255, f('tis') * 255], 1).round().astype(np.uint8); at = dict(POSITION=acc_(f('p').astype(np.float32), 'VEC3', 5126), NORMAL=acc_(f('n').astype(np.float32), 'VEC3', 5126), TEXCOORD_0=acc_(f('u').astype(np.float32), 'VEC2', 5126), JOINTS_0=acc_(ix[un].astype(np.uint8), 'VEC4', 5121), WEIGHTS_0=acc_(wq[un].astype(np.uint8), 'VEC4', 5121, True), COLOR_0=acc_(col, 'VEC4', 5121, True)); meshes.append(dict(name=nom, primitives=[dict(attributes=at, indices=acc_(inv.ravel().astype(np.uint32), 'SCALAR', 5125, idx=True), material=0)])); noeuds.append(dict(mesh=len(meshes) - 1, name=nom))
    noeuds.append(dict(name=racine, children=list(range(len(noeuds))), extras=notes)); js = json.dumps(dict(asset=dict(version='2.0', generator='marins.py'), scene=0, scenes=[dict(nodes=[len(noeuds) - 1])], nodes=noeuds, meshes=meshes, materials=[dict(name=racine)], accessors=acces, bufferViews=vues, buffers=[dict(byteLength=len(bin_))])).encode(); js += b' ' * (-len(js) % 4)
    open(os.path.join(SOR, fichier), 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(bin_)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(bin_), 0x004E4942) + bytes(bin_))
ecrire('equipage.glb', bruts, 'equipage', dict(noms=NOMS, os=extras, axes=axes, serre=SERRE)); ecrire('cheveux.glb', chev, 'cheveux', {})
