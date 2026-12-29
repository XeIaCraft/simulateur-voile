"""Texture de cordage tressé, qui se répète. python3 blender/cordage.py -> blender/sorties/cordage_{couleur,relief}.png
u : le long du bout, v : le tour. Une tuile vaut une circonférence. L'alpha de la couleur est le fil traceur (blanc)."""
import numpy as np, os
from PIL import Image
T, S = 512, 2; n = T * S; rng = np.random.default_rng(3); y, x = np.mgrid[0:n, 0:n] / n; BR = 8                   # huit torons dans chaque sens
def bruit(ax, ay, g):                                                          # bruit périodique étiré
    h = np.zeros((n, n))
    for _ in range(46): a, b = int(rng.integers(-ax, ax + 1)), int(rng.integers(-ay, ay + 1)); h += np.sin(2 * np.pi * (a * x + b * y) + rng.random() * 6.28) / 46 ** .5
    return h * g
h = np.full((n, n), -1.); teinte = np.zeros((n, n)); trace = np.zeros((n, n)); fibres = bruit(5, 5, .05)
for sens in (1, -1):
    p = (x + sens * y + bruit(3, 3, .0018)) * BR; k = np.floor(p).astype(int); f = p - k                          # toron et place en travers
    q = (x - sens * y) * BR; brin = np.minimum(np.abs(f * 2 % 1 - .5) * 2, 1)                                     # deux brins par toron
    m = (q + (k * 1 if sens > 0 else k * 1 + 2)) / 4 * 2 * np.pi; dessus = np.cos(m + (0 if sens > 0 else 0))      # passe deux dessus, deux dessous
    prof = np.sqrt(np.clip(1 - (2 * f - 1) ** 2, 0, 1)); z = .62 * prof + .42 * dessus * (prof > .05) - .10 * brin ** 4
    fil = .035 * np.sin((q * 3.2 + p * 7.) * 2 * np.pi)                                                            # fibres du toron
    z = z + fil * prof; g = z > h; h = np.where(g, z, h); teinte = np.where(g, .92 + .10 * np.sin(k * 2.4 + sens) * .5 + fil, teinte); trace = np.where(g, (k % BR == 0) & (sens > 0), trace)
h = (h - h.min()) / (h.max() - h.min()); creux = np.clip((h - .18) / .5, 0, 1) ** .7
gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 * n, (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2 * n; f = .055     # creux : 5 % de la circonférence
N = np.dstack([-gx * f, -gy * f, np.ones_like(h)]); N /= np.linalg.norm(N, axis=2, keepdims=True)
c = np.clip(teinte * (.30 + .70 * creux) + fibres, 0, 1); red = lambda a: a.reshape(T, S, T, S, -1).mean((1, 3))
d = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sorties'); os.makedirs(d, exist_ok=True); u8 = lambda a: (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
C = red(np.dstack([c, c, c, trace.astype(float)])); R = red(N * .5 + .5); R[..., 1] = R[..., 1]                      # y vers le bas de l'image : v inversé à l'export
Image.fromarray(u8(C), 'RGBA').save(d + '/cordage_couleur.png'); Image.fromarray(u8(R)).save(d + '/cordage_relief.png')
