"""Textures de la mer, répétables, sans Blender : python3 blender/mer.py -> blender/sorties/mer_vagues.png et mer_ecume.png
mer_vagues : pentes des petites vagues (R, G : 0,1 à 6 m ; B, A : rides de 2 cm à 1 m), tirées d'un spectre de vent. mer_ecume : R, écume qui se troue ; G, bulles ; B, traînées ; A, taches."""
import os, numpy as np
from PIL import Image
N = 512; R = np.random.default_rng(11); SOR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sorties'); os.makedirs(SOR, exist_ok=True)
fx = np.fft.fftfreq(N, 1 / N); KX, KY = np.meshgrid(fx, fx); K = np.hypot(KX, KY); K[0, 0] = 1; TH = np.arctan2(KX, KY)      # le vent souffle vers +y
def champ(bas, haut, pente, etal, cambre):
    """Vagues entre bas et haut périodes par tuile, étalées autour du vent. Rend les pentes, d'écart type 1."""
    a = K ** -pente * np.exp(-(bas / K) ** 2) * np.exp(-(K / haut) ** 2) * (np.abs(np.cos(TH / 2)) ** etal + .06); a[0, 0] = 0
    h = np.fft.ifft2(a * np.exp(2j * np.pi * R.random((N, N)))).real; h /= h.std(); h = h + cambre * (h * h - 1); F = np.fft.fft2(h)                # crêtes plus pointues que les creux
    g = [np.fft.ifft2(2j * np.pi * k * F).real for k in (KX, KY)]; s = np.sqrt((g[0] ** 2 + g[1] ** 2).mean() / 2); return [x / s for x in g]
def bruit(p, oct=5, H=.55):
    s = 0
    for i in range(oct): a = np.exp(-((K - p * 2 ** i) / (p * 2 ** i * .5)) ** 2); a[0, 0] = 0; h = np.fft.ifft2(a * np.exp(2j * np.pi * R.random((N, N)))).real; s = s + h / h.std() * H ** i
    return s / s.std()
def egal(a): r = np.empty(a.size); r[np.argsort(a, axis=None)] = np.linspace(0, 1, a.size); return r.reshape(a.shape)              # chaque seuil donne exactement sa part de surface
def lire(a, x, y): x, y = x % N, y % N; i, j = x.astype(int), y.astype(int); u, v = x - i, y - j; i1, j1 = (i + 1) % N, (j + 1) % N; return (a[j, i] * (1 - u) + a[j, i1] * u) * (1 - v) + (a[j1, i] * (1 - u) + a[j1, i1] * u) * v
Y, X = np.mgrid[0:N, 0:N].astype(float)
def trous(n, r0, r1):
    """Des bulles rondes de toutes les tailles : la distance au trou le plus proche, en rayons. L'écume est ce qui reste entre elles."""
    f = np.full((N, N), 3.); u = R.random(n); r = (r0 ** -1.4 + u * (r1 ** -1.4 - r0 ** -1.4)) ** (-1 / 1.4)
    for x, y, q in zip(R.random(n) * N, R.random(n) * N, r): m = int(q * 3) + 2; i, j = np.arange(int(x) - m, int(x) + m + 1), np.arange(int(y) - m, int(y) + m + 1); d = np.hypot(i[None] - x, (j[:, None] - y)) / q; s = np.ix_(j % N, i % N); f[s] = np.minimum(f[s], d)
    return f
ax, ay = champ(3, 60, 2.6, 5, .16); bx, by = champ(4, 90, 2.4, 2.2, .10); q = lambda a: np.clip(a / 7 + .5, 0, 1)
Image.fromarray((np.dstack([q(ax), q(ay), q(bx), q(by)]) * 255 + .5).astype(np.uint8), 'RGBA').save(SOR + '/mer_vagues.png')
g, m, p = trous(420, 13, 62), trous(2600, 4, 17), trous(14000, 1.6, 5); wx, wy = bruit(5) * 9, bruit(5) * 9; px, py = bruit(22) * 2.2, bruit(22) * 2.2
G = lire(np.minimum(g, 2.2), X + wx + px, Y + wy + py); M = lire(np.minimum(m, 2.2), X + wx + px, Y + wy + py); e = egal(egal(G) * .62 + egal(M) * .30 + egal(p) * .10 + egal(bruit(3, 4)) * .34)
st = egal(lire(e, X, Y)); tr = np.fft.ifft2(np.fft.fft2(bruit(40, 3, .8)) * np.exp(-(KY / 7) ** 2)).real; tr = egal(tr + .0)                       # traînées couchées dans le vent
Image.fromarray((np.dstack([st, egal(np.minimum(p, 1.6) + .25 * bruit(60, 2)), tr, egal(bruit(3, 5))]) * 255 + .5).astype(np.uint8), 'RGBA').save(SOR + '/mer_ecume.png')
