"""Textures qui se répètent, calculées. python3 blender/textures.py -> blender/sorties/{teck,antiderapant,cuir}_*.png
teck : 8 lattes de 48 mm sur 1,536 m de long (u en travers, v le long). antiderapant : 8 x 8 pointes de diamant sur 48 mm."""
import numpy as np, os
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sorties'); os.makedirs(D, exist_ok=True); rng = np.random.default_rng(11)
u8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8); srgb = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
def bruit(h, w, fy, fx, p=1.6):
    """Bruit périodique : fx, fy = nombre de détails par tuile dans chaque sens."""
    ky, kx = np.fft.fftfreq(h) * h, np.fft.fftfreq(w) * w; r = np.hypot(ky[:, None] / fy, kx[None, :] / fx); f = np.fft.ifft2(np.fft.fft2(rng.standard_normal((h, w))) / (1 + r ** 2) ** p).real; return f / f.std()
def relief(h, mx, my):
    """Hauteur en mètres et taille du pixel -> relief OpenGL (y vers le haut de l'image)."""
    gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * mx), -(np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * my); n = np.dstack([-gx, -gy, np.ones_like(h)]); return n / np.linalg.norm(n, axis=2, keepdims=True) * .5 + .5

# ---------- teck ----------
W, H, N = 1024, 2048, 8; L = W // N; mx, my = .048 / L, 1.536 / H; x = (np.arange(W) % L + .5) / L; k = np.arange(W) // L
lent, fin, pores = bruit(H, W, 3, 22), bruit(H, W, 14, 330, 1.3), bruit(H, W, 40, 420, 1.1); cernes = np.zeros((H, W)); teinte = np.zeros((H, W)); g1 = np.zeros((H, W)); g2 = np.zeros((H, W))
for i in range(N):                                                             # chaque latte vient d'une autre planche
    s = slice(i * L, i * L + L); d = int(rng.integers(H)); e = int(rng.integers(W)); q = np.roll(np.roll(lent, d, 0), e, 1)[:, s]; a, b = rng.uniform(5, 13), rng.uniform(-.5, 1.5)
    p = np.arange(L)[None, :] / L; v = np.arange(H)[:, None] / H; ph = (p - b) ** 2 * a * rng.uniform(.5, 1.) + q * .32 + .5 * np.sin(2 * np.pi * (v + rng.random()))
    cernes[:, s] = (ph % 1) ** 3; teinte[:, s] = rng.normal(0, .075) + q * .025; g1[:, s] = np.roll(fin, d // 2, 0)[:, s]; g2[:, s] = np.roll(pores, d // 3, 0)[:, s]
pore = np.clip((g2 - 1.15) / .9, 0, 1); usure = bruit(H, W, 5, 7)              # teck argenté par le soleil et le sel, par plaques
clair, sombre, gris = np.array([.505, .315, .165]), np.array([.255, .140, .066]), np.array([.40, .335, .26])
m = np.clip(.26 + .30 * cernes + .095 * g1 - teinte * 1.6 + .45 * pore, 0, 1)[..., None]; c = clair * (1 - m) + sombre * m; g = np.clip(.30 + .16 * usure - .2 * cernes, 0, .65)[..., None]; c = c * (1 - g) + gris * (1 + .09 * g1[..., None]) * g * (1 - .4 * pore[..., None])
J = .0052 / .048 / 2; bord = np.minimum(x, 1 - x); joint = np.clip((J - bord) / (.7 / L) + .5, 0, 1)[None, :]; gomme = np.array([.017, .017, .018]) * (1 + .25 * bruit(H, W, 60, 200)[..., None] * .4)
salir = 1 - .22 * np.exp(-np.maximum(0, bord - J) / .018)[None, :]; c = c * salir[..., None] * (1 - joint[..., None]) + gomme * joint[..., None]
arete = np.clip((bord - J) / .035, 0, 1); h = (-.00022 * cernes + .00005 * g1 - .00022 * pore) * (1 - joint) + (-.0007 * (1 - np.sqrt(1 - (1 - arete) ** 2)))[None, :] * (1 - joint) - .0011 * joint
Image.fromarray(u8(srgb(c))).save(D + '/teck_couleur.png'); r = relief(h, mx, my); Image.fromarray(u8(r)).resize((W // 2, H // 2), Image.LANCZOS).save(D + '/teck_relief.png')

# ---------- antidérapant : pointes de diamant ----------
n = 256; y, x = np.mgrid[0:n, 0:n] / n * 8; a, b = (x + y) % 1, (x - y) % 1; pt = 2 * np.minimum(np.minimum(a, 1 - a), np.minimum(b, 1 - b)); h = .0011 * np.clip(pt * 1.25 - .12, 0, .8); from_ = np.fft.fft2(h); f = np.exp(-(np.hypot(np.fft.fftfreq(n)[:, None], np.fft.fftfreq(n)[None, :]) * 9) ** 2); h = np.fft.ifft2(from_ * f).real
Image.fromarray(u8(relief(h, .048 / n, .048 / n))).save(D + '/antiderapant_relief.png')

# ---------- cuir de la roue : u le long de la jante (96 mm), v autour ; couture croisée à v = .5 ----------
n = 512; m_ = .1 / n; g = bruit(n, n, 70, 70, 1.6); g2 = bruit(n, n, 26, 26, 2); h = .00009 * np.clip(g, -1.6, 1.1) + .00008 * g2; yy, xx = np.mgrid[0:n, 0:n] / n; d = np.abs(yy - .5) * .1; h -= .0011 * np.exp(-(d / .0011) ** 2); fil = np.zeros((n, n))
for s in (1, -1):
    ph = (xx * 14 + s * (yy - .5) * .1 / .0048 * .5 + (.0 if s > 0 else .5)) % 1; e = np.abs(ph - .5) * .096 / 14; r_ = .00062; tronc = np.clip((.0043 - d) / .0004, 0, 1); f_ = np.sqrt(np.maximum(0, 1 - (e / r_) ** 2)) * tronc; h = np.maximum(h, f_ * .00075 + h * .2); fil = np.maximum(fil, np.clip(f_ * 2, 0, 1))
trou = np.exp(-((d - .0046) / .0007) ** 2) * (np.abs((xx * 14) % 1 - .5) < .2); us = np.clip(.5 + .22 * bruit(n, n, 4, 3), 0, 1)[..., None]; c = np.array([.020, .017, .015]) * (1 - us) + np.array([.052, .043, .036]) * us; c = c * (1 + .10 * np.clip(g, -2, 1.5)[..., None]) * (1 - .6 * trou[..., None]) * (1 - .5 * np.exp(-(d / .0014) ** 2)[..., None]); c = c * (1 - fil[..., None]) + np.array([.42, .38, .30]) * fil[..., None]
Image.fromarray(u8(srgb(c))).save(D + '/cuir_couleur.png'); Image.fromarray(u8(relief(h, .096 / n, m_))).save(D + '/cuir_relief.png')

# ---------- toile de bateau : armure simple, 32 x 32 fils sur 32 mm ----------
n = 256; y, x = np.mgrid[0:n, 0:n] / n * 32; ix, iy = np.floor(x), np.floor(y); a, b_ = x - ix - .5, y - iy - .5; dessus = (ix + iy) % 2 == 0; h = np.where(dessus, np.cos(np.pi * a) ** .7 * (.55 + .45 * np.cos(np.pi * b_)), np.cos(np.pi * b_) ** .7 * (.55 + .45 * np.cos(np.pi * a))) * .00022
Image.fromarray(u8(relief(h, .032 / n, .032 / n))).save(D + '/toile_relief.png')

# ---------- intérieur : placage de teck verni (1,2 m de large, 2,4 m de haut) et plancher à filets clairs (8 lattes de 60 mm, 1,92 m de long) ----------
W, H = 1024, 1024; X, Y = np.meshgrid(np.arange(W) / W, np.arange(H) / H); PL = 4; lp = W // PL; onde, fin, pores = bruit(H, W, 2, 5, 2.), bruit(H, W, 9, 300, 1.2), bruit(H, W, 26, 420, 1.1)
ph = np.zeros((H, W)); ton = np.zeros((H, W))
for i in range(PL):                                                            # quatre feuilles de placage posées en livre : le dessin se répond de l'une à l'autre
    s = slice(i * lp, i * lp + lp); p = (np.arange(lp) + .5) / lp; p = p if i % 2 else 1 - p; w = onde[:, :lp] if i % 2 else onde[:, :lp][:, ::-1]; bosse = np.exp(-((Y[:, :lp] - .5) / .33) ** 2)
    ph[:, s] = 7.5 * p[None, :] + 1.9 * bosse * (1 - p[None, :]) ** 2 + .16 * w; ton[:, s] = .012 * i * (i % 2 * 2 - 1)
ph += .10 * np.sin(2 * np.pi * (Y * 2 + X)); cernes = (ph % 1) ** 2.4; pore = np.clip((pores - 1.25) / .9, 0, 1); large = bruit(H, W, 2, 3, 2.)
m = np.clip(.24 + .40 * cernes + .060 * fin + .030 * large + ton + .30 * pore, 0, 1)[..., None]; c = np.array([.43, .215, .085]) * (1 - m) + np.array([.150, .062, .022]) * m
Image.fromarray(u8(srgb(c))).save(D + '/bois_couleur.png')
N = 8; L = W // N; x = (np.arange(W) % L + .5) / L; fin, lent, pores = bruit(H, W, 12, 330, 1.3), bruit(H, W, 3, 20), bruit(H, W, 36, 420, 1.1); c = np.zeros((H, W, 3))
for i in range(N):
    s = slice(i * L, i * L + L); p = np.arange(L)[None, :] / L; a, b = rng.uniform(3, 8), rng.uniform(-.6, 1.6); q = (((p - b) ** 2 * a + lent[:, s] * .3 + .3 * np.sin(2 * np.pi * (Y[:, s] + rng.random()))) % 1) ** 2.6
    m = np.clip(.30 + .30 * q + .075 * fin[:, s] + .35 * np.clip((pores[:, s] - 1.2) / .9, 0, 1) + rng.normal(0, .06), 0, 1)[..., None]; c[:, s] = np.array([.37, .19, .080]) * (1 - m) + np.array([.150, .068, .027]) * m
bord = np.minimum(x, 1 - x) * .06; filet = np.clip((.0032 - bord) / .0004 + .5, 0, 1)[None, :, None]; c = c * (1 - filet) + np.array([.56, .43, .27]) * (1 + .05 * fin[..., None]) * filet; c *= 1 - .35 * np.exp(-((bord - .0034) / .0005) ** 2)[None, :, None]
Image.fromarray(u8(srgb(c))).save(D + '/plancher_couleur.png')
