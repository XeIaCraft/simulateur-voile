"""Peinture de l'équipage, point par point : python3 blender/tenue.py. Chaque pixel de la texture sait où il se trouve sur la personne debout (equipage_cuit.npz, écrit par equipage.py).
Bandes réfléchissantes, renforts, rabat de fermeture, gants, semelles, barbe de trois jours. Alpha : 1 = le jeu teinte la couleur, 0 = couleur gardée telle quelle."""
import os, numpy as np
from PIL import Image, ImageFilter
SOR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sorties')
lis = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def flou(a, r): return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)), np.float32) / 255
def peindre():
    d = np.load(SOR + '/equipage_cuit.npz', allow_pickle=True); C, R, Pp, Z, G = d['couleur'].astype(np.float32), d['relief'].astype(np.float32), d['position'].astype(np.float32), np.round(d['zone']).astype(int), d['gant'].astype(np.float32); o = d['os'].item(); n = C.shape[0]; rnd = np.random.default_rng(3)
    x, y, z = Pp[..., 0], Pp[..., 1], Pp[..., 2]; T = np.ones((n, n), np.float32); H = np.zeros((n, n), np.float32); px = o['cou'][2] - .035; br = lambda e: np.asarray(Image.fromarray((rnd.random((n // e, n // e)) * 255).astype(np.uint8)).resize((n, n), Image.BICUBIC), np.float32) / 255
    def poser(m, c, teinte, k=1.):                                                    # m : masque doux ; c : couleur ; garde les plis de la couleur d'origine
        nonlocal C, T; l = (C.mean(-1, keepdims=True) / .62) ** k; C = C * (1 - m[..., None]) + np.array(c, np.float32) * l * m[..., None]; T = T * (1 - m) + teinte * m
    def zone(*zs): return np.isin(Z, zs)
    def bande(s, a, b, f=.0012): return lis(a - f, a + f, s) * (1 - lis(b - f, b + f, s))
    def couture(s, a, larg=.0011): return np.exp(-((s - a) / larg) ** 2)
    V, S = zone(1), zone(2); noir, gris, refl = (.060, .064, .070), (.115, .125, .14), (.70, .72, .72); epaule = o['bras1G'][1]
    for s in 'GD':
        a, b, c = (np.array(o[k + s]) for k in ('bras1', 'avant1', 'main')); d1, d2 = b - a, c - b; L1, L2 = np.linalg.norm(d1), np.linalg.norm(d2); cote = (x * a[0] > 0)
        t1 = ((x - a[0]) * d1[0] + (y - a[1]) * d1[1] + (z - a[2]) * d1[2]) / L1; t2 = ((x - b[0]) * d2[0] + (y - b[1]) * d2[1] + (z - b[2]) * d2[2]) / L2; bras = V & cote & (t1 > .055) & (abs(x) > .19)
        av = bras & (t2 > .0); hb = av & (t2 > L2 - .072); m = np.where(hb, lis(L2 - .072, L2 - .069, t2), 0); poser(m, noir, 0); H += m * .9 - av * couture(t2, L2 - .066) * .5     # manchette
        pat = np.where(hb & (z < b[2] - .0), bande(t2, L2 - .048, L2 - .022), 0); poser(pat * .9, gris, 0); H += pat * .8                                                              # patte de serrage
        for q0, w in ((L1 * .50, .034),): m = np.where(bras & (t2 < .02), bande(t1, q0 - w / 2, q0 + w / 2), 0); poser(m, refl, 0, .6); H += m * .5                                                                     # bande réfléchissante
    corps_ = V & ~((abs(x) > .19) & (y < epaule - .02)); yk = epaule - .035 - .10 * np.maximum(0, abs(x) - .06) * (z > px); m = np.where(V & (abs(x) < .245), lis(yk - .002, yk + .002, y) * (1 - lis(.232, .235, abs(x))), 0); poser(m, gris, 0, 1.1); H += m * .5; H -= np.where(V & (abs(x) < .24), couture(y, yk - .006) * .5, 0)   # empiècement d'épaules
    dos = corps_ & (z > px + .02) & (abs(x) < .15); m = np.where(dos, bande(y, yk - .062, yk - .034) * bande(abs(x), -1, .115), 0); poser(m, refl, 0, .6); H += m * .5                    # bande du dos
    an = np.arctan2(x, -(z - px)); bo = V & (y > .80) & (y < 1.02) & (np.hypot(x, z - px) < .30); ce = np.linspace(-np.pi, np.pi, 49); yo = np.array([np.percentile(y[bo & (abs(an - a) < .10)], .6) if (bo & (abs(an - a) < .10)).sum() > 30 else np.nan for a in ce]); yo = np.interp(ce, ce[~np.isnan(yo)], yo[~np.isnan(yo)]); print('ourlet', yo.min().round(3), yo.max().round(3)); ourlet = float(yo.min()); yo = np.interp(an, ce, yo)
    m = np.where(corps_, 1 - lis(yo + .034, yo + .036, y), 0); poser(m, noir, 0); H += m * .4
    av = corps_ & (z < px); H += np.where(av, bande(abs(x), -1, .036) * .9 - couture(abs(x), .029, .0009) * .5 - couture(abs(x), .012, .0012) * .3, 0); C *= (1 - .35 * np.where(av, couture(abs(x), .0368, .0010), 0))[..., None]                    # rabat devant la fermeture
    for yy in np.arange(ourlet + .10, epaule, .115): m = np.where(av & (x > 0), bande(y, yy - .009, yy + .009, .0008) * bande(x, .010, .034, .0008), 0); H += m * .5; C *= (1 - .12 * m)[..., None]
    col = V & (y > o['cou'][1] + .0) & (abs(x) < .12) & (np.hypot(x, z - o['cou'][2]) < .115); H += col * br(36) * .8                                   # un peu froissé
    # salopette : renforts des genoux et du fond, bas de jambe
    for s in 'GD':
        g, p = np.array(o['jambe' + s]), np.array(o['pied' + s]); cote = S & (x * g[0] > 0); zg = np.interp(y, [p[1], g[1], o['cuisse1' + s][1]], [p[2], g[2], o['cuisse1' + s][2]]); m = np.where(cote, bande(y, g[1] - .155, g[1] + .115) * lis(0, .004, zg + .012 - z), 0); poser(m, noir, 0, 1.2); H += m * .6
        H -= np.where(cote & (z < zg), (couture(y, g[1] - .02, .0014) + couture(y, g[1] + .035, .0014)) * .4, 0); m = np.where(cote, 1 - lis(p[1] + .050, p[1] + .053, y), 0); poser(m, noir, 0, 1.1); H += m * .4
        m = np.where(cote, bande(y, p[1] + .075, p[1] + .098) * lis(0, .004, abs(x) - abs(np.interp(y, [p[1], g[1]], [p[0], g[0]]))), 0); poser(m, refl, 0, .6); H += m * .4
    cu = o['cuisse1G']; m = np.where(S, lis(0, .004, z - cu[2] - .012) * bande(y, cu[1] - .17, cu[1] + .10), 0); poser(m, noir, 0, 1.2); H += m * .6
    # tissu : légère trame, usure, sel séché en bas
    tis = zone(1, 2); C *= np.where(tis, .90 + .20 * br(180) - .06 * br(12), 1)[..., None]; H += tis * (rnd.random((n, n)).astype(np.float32) * .05 + br(8) * .10 + br(28) * .35)
    # bottes : tige sombre, semelle claire
    B = zone(7); poser(B * 1., (.075, .080, .088), 0, .7); m = np.where(B, 1 - lis(.021, .0225, y), 0); poser(m, (.62, .62, .60), 0, .2); H += m * .6
    # gants : le bout des doigts reste nu
    peau = zone(0); g = peau * lis(.45, .55, G); lum = C.mean(-1, keepdims=True); C = C * (1 - g[..., None]) + g[..., None] * np.float32([.075, .078, .085]) * (.6 + .9 * lum); T = T * (1 - g); H += g * (.8 + .3 * br(10)); bor = peau * np.exp(-((G - .5) / .06) ** 2); C *= (1 - .3 * bor)[..., None]
    # barbe de trois jours du barreur : la mâchoire, sous le nez, en évitant les lèvres
    if 'levre' in d:
        by, bz = d['levre']; tete = peau & (y > o['cou'][1]) & (z < o['tete'][2] + .02) & d['teteA']; lev = np.exp(-(((y - by) / .0095) ** 2 + (x / .029) ** 2) ** 2); f = (1 - lis(by + .004, by + .024, y - .22 * np.maximum(0, abs(x) - .03) - .006 * (abs(x) < .02))) * lis(by - .085, by - .050, y) * (1 - lev); poil = rnd.random((n, n)).astype(np.float32); poil = flou(poil, .7); poil = np.clip((poil - .42) * 5, 0, 1); f = tete * f * (.35 + .75 * poil); C = C * (1 - .40 * f[..., None]) + np.float32([.30, .27, .245]) * .40 * f[..., None]
    H = np.asarray(Image.fromarray(H).filter(ImageFilter.GaussianBlur(1.1)) if False else H, np.float32); k = (np.pad(H, 1, 'edge')); k = (k[:-2, 1:-1] + k[2:, 1:-1] + k[1:-1, :-2] + k[1:-1, 2:] + 4 * k[1:-1, 1:-1]) / 8
    e = np.pad(Z, 1, 'edge'); uni = (e[:-2, 1:-1] == Z) & (e[2:, 1:-1] == Z) & (e[1:-1, :-2] == Z) & (e[1:-1, 2:] == Z); gx, gy = np.gradient(k, axis=1) * 1.1 * uni, np.gradient(k, axis=0) * 1.1 * uni
    N = R * 2 - 1; N[..., 0] -= gx; N[..., 1] += gy; N /= np.linalg.norm(N, axis=-1, keepdims=True); q = N.reshape(n // 2, 2, n // 2, 2, 3).mean((1, 3)); q /= np.maximum(np.linalg.norm(q, axis=-1, keepdims=True), .1)
    Image.fromarray((np.dstack([np.clip(C, 0, 1), np.clip(T, 0, 1)]) * 255 + .5).astype(np.uint8), 'RGBA').save(SOR + '/equipage_couleur.png'); Image.fromarray(((q * .5 + .5) * 255 + .5).astype(np.uint8)).convert('RGBA').save(SOR + '/equipage_relief.png')
if __name__ == '__main__': peindre()
