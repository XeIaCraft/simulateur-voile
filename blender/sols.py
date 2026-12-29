# Fait ressources/sols.webp : cinq sols vus de dessus, 2,56 m de côté chacun, raccordables bord à bord, l'un sous l'autre.
# 0 bitume, 1 dalles de granit, 2 herbe, 3 gravier et sable, 4 béton. Rouge et vert : la pente (vers la droite, vers le bas). Bleu : la teinte et l'ombre des creux.
# Usage : cd blender && python3 sols.py   (environ une minute)
import numpy as np, os
from PIL import Image
N, T = 512, 2.56; px = T / N; u, v = np.meshgrid((np.arange(N) + .5) / N, (np.arange(N) + .5) / N)
def bruit(f, g):
    A = g.random((f, f)); x, y = u * f, v * f; i, j = np.floor(x).astype(int), np.floor(y).astype(int); a, b = x - i, y - j; a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b); q = lambda p, r: A[r % f, p % f]; return (q(i, j) * (1 - a) + q(i + 1, j) * a) * (1 - b) + (q(i, j + 1) * (1 - a) + q(i + 1, j + 1) * a) * b
def fbm(f, n, g, k=.5):
    s = t = 0; a = 1
    for _ in range(n): s = s + a * bruit(f, g); t += a; a *= k; f = min(f * 2, N)
    return s / t
def flou(A, r): f = np.fft.fftfreq(N) * N / T; return np.fft.ifft2(np.fft.fft2(A) * np.exp(-2 * (np.pi * r)**2 * (f[None, :]**2 + f[:, None]**2))).real
def grains(n, g, r0, r1, haut):                                              # des cailloux posés : pour chaque point, le plus haut des dômes. Rend la hauteur et la teinte du caillou
    H = np.zeros((N, N)); C = np.full((N, N), .5); P = g.random((n, 2)) * N; R = (r0 + (r1 - r0) * g.random(n)**2.2) / px; t = g.random(n); e = .62 + .38 * g.random(n); a = g.random(n) * np.pi; z = g.random(n) * haut
    for k in range(n):
        r = R[k]; m = int(r) + 2; x0, y0 = int(P[k, 0]), int(P[k, 1]); I = np.arange(-m, m + 1); X, Y = np.meshgrid(I + x0 + .5 - P[k, 0], I + y0 + .5 - P[k, 1]); c, s = np.cos(a[k]), np.sin(a[k]); d = ((X * c + Y * s) / r)**2 + ((Y * c - X * s) / r / e[k])**2; h = np.where(d < 1, np.sqrt(np.clip(1 - d**1.5, 0, 1)) * r * px * .8 + z[k], -9); jx, jy = np.ix_((I + y0) % N, (I + x0) % N); A = H[jx, jy]; q = h > A; H[jx, jy] = np.where(q, h, A); C[jx, jy] = np.where(q, t[k], C[jx, jy])
    return H, C
def sort(H, coul, force, ao=1.):
    om = np.clip(1 - ao * np.clip(sum(w * (flou(H, r) - H) / r for r, w in ((.012, .7), (.05, .8))), -.25, 1.2), .15, 1.3); gu = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / (2 * px); gv = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / (2 * px); c = lambda q: np.clip(.5 + np.tanh(q * force) * .5, 0, 1); b = om * coul; b = np.clip(b * .5 / b.mean(), 0, 1); print('%.3f %.3f' % (b.mean(), b.std())); return np.stack([c(gu), c(gv), b], -1)
g = np.random.default_rng(4)
def bitume():                                                                # des graviers pris dans le liant, usés par les roues, et deux fissures
    H, C = grains(26000, g, .003, .0085, .001); w = fbm(3, 5, g); H = np.minimum(H, .0062) + (w - .5) * .004; f = abs(fbm(4, 6, g, .55) - .5); f2 = np.clip(1 - f / .004, 0, 1) * (bruit(3, g) > .58); return sort(H - f2 * .006, (.72 + .5 * (C - .5) * (H > .003) + .5 * (w - .5)) * (1 - .55 * f2), .55, .7)
def dalles():                                                                # granit, 64 cm sur 32, posé en décalé, joints au mortier
    nx, ny = 4, 8; y = v * ny; j = np.floor(y).astype(int); x = u * nx + .5 * (j % 2); i = np.floor(x).astype(int); a, b = (x - i) * T / nx, (y - j) * T / ny; K = g.random((ny, nx, 4)); k = K[j % ny, i % nx]; on = (fbm(6, 4, g) - .5) * .006; d = np.minimum(np.minimum(a, T / nx - a), np.minimum(b, T / ny - b)) + on
    H = np.clip((d - .005) / .007, 0, 1); H = H * H * (3 - 2 * H) * .008 + (k[..., 0] - .5) * .003 + (k[..., 1] - .5) * .008 * (a - .32) + (fbm(64, 3, g) - .5) * .003; m, _ = grains(9000, g, .004, .010, 0); joint = d < .007; gr = g.random((N, N)); gr = flou(gr, .0035); gr = (gr - gr.mean()) / gr.std()
    return sort(H, np.where(joint, .42 + .1 * bruit(64, g), .62 + .22 * (k[..., 2] - .5) + .055 * gr + .22 * (fbm(5, 5, g) - .5)), .8, .5)
def herbe():                                                                 # des brins courbes, les plus hauts par-dessus les autres
    H = np.zeros((N, N)); C = np.full((N, N), .22); n = 17000; P = g.random((n, 2)) * N; A = g.random(n) * 2 * np.pi; L = (.025 + .055 * g.random(n)) / px; B = (g.random(n) - .5) * 1.7; h = .012 + .045 * np.sort(g.random(n)); t = g.random(n); mou = fbm(5, 4, g)
    for k in range(n):
        q = np.arange(0, 1, .9 / L[k]); a = A[k] + B[k] * q; x = P[k, 0] + np.cumsum(np.cos(a)) * .9; y = P[k, 1] + np.cumsum(np.sin(a)) * .9; w = 1.15 * (1 - q**2.5); z = h[k] * np.sin(q * 1.9)
        for s in (-1.0, -.5, 0, .5, 1.0):
            X = np.floor(x - np.sin(a) * s * w).astype(int) % N; Y = np.floor(y + np.cos(a) * s * w).astype(int) % N; hz = z - abs(s) * .0016; o = hz > H[Y, X]; H[Y[o], X[o]] = hz[o]; C[Y[o], X[o]] = ((.55 + .5 * t[k]) * (.72 + .38 * q))[o]
    return sort(flou(H, .0028), C * (.75 + .5 * mou), .42, .8)
def gravier():                                                               # stabilisé : sable, petits cailloux, quelques gros
    H, C = grains(5200, g, .004, .017, .002); s = fbm(96, 3, g); w = fbm(3, 5, g); H2 = .0045 + (w - .5) * .008 + (s - .5) * .003; o = H > H2; return sort(np.where(o, H, H2), np.where(o, .55 + .55 * C, .74 + .3 * (s - .5) + .25 * (w - .5)), .6, .8)
def beton():                                                                 # taloché, joint de dilatation au bord, taches et bullage
    w = fbm(3, 6, g, .55); d = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v)) * T; j = np.clip(1 - d / .008, 0, 1); b, _ = grains(700, g, .0015, .004, 0); st = flou(g.random((N, N)), .004); st = (st - st.mean()) / st.std(); return sort((w - .5) * .004 - j * .008 - b * .5 + st * .00012, .72 + .35 * (w - .5) + .03 * st - .3 * j - .25 * (b > .001) + .16 * (fbm(9, 5, g) - .5), .9, .5)
F = [f() for f in (bitume, dalles, herbe, gravier, beton)]; f = '../ressources/sols.webp'; Image.fromarray((np.concatenate(F, 0) * 255 + .5).astype(np.uint8)).save(f, quality=84, method=6); print(os.path.getsize(f) // 1024, 'Ko')
os.makedirs('sorties', exist_ok=True); V = []
for q, c in zip(F, ((88, 88, 87), (172, 164, 150), (96, 118, 52), (178, 162, 132), (168, 165, 157))):
    n = np.stack([-np.arctanh(np.clip(q[..., 0] * 2 - 1, -.98, .98)), -np.arctanh(np.clip(q[..., 1] * 2 - 1, -.98, .98)), np.full((N, N), 1.)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); l = np.array([.5, .5, .75]); l /= np.linalg.norm(l); s = np.clip(n @ l, 0, 1) * .85 + .28; V.append(np.clip(np.array(c) * (q[..., 2] * 2)[..., None] * s[..., None], 0, 255))
Image.fromarray(np.concatenate(V, 1).astype(np.uint8)).save('sorties/sols.jpg')
