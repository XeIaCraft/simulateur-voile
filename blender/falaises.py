# Fait ressources/falaise_bancs.webp et falaise_blocs.webp : 48 m sur 48 m de paroi, raccordables bord à bord.
# Rouge et vert : la pente du relief (vers la droite, vers le haut). Bleu : l'ombre des creux et la patine.
# Usage : cd blender && python3 falaises.py   (environ une minute)
import numpy as np, os
from PIL import Image
N, T = 1024, 48.0; px = T / N; G = np.random.default_rng(11)
u, v = np.meshgrid((np.arange(N) + .5) / N, (np.arange(N) + .5) / N)       # u vers la droite, v vers le haut
def bruit(fu, fv, g):                                                      # bruit lisse raccordable, fu sur fv mailles
    A = g.random((fv, fu)); x, y = u * fu, v * fv; i, j = np.floor(x).astype(int), np.floor(y).astype(int); a, b = x - i, y - j; a, b = a**3 * (a * (6 * a - 15) + 10), b**3 * (b * (6 * b - 15) + 10)
    q = lambda p, r: A[r % fv, p % fu]; return (q(i, j) * (1 - a) + q(i + 1, j) * a) * (1 - b) + (q(i, j + 1) * (1 - a) + q(i + 1, j + 1) * a) * b
def fbm(fu, fv, n, g, k=.5, crete=False):
    s, t, a = 0, 0, 1
    for _ in range(n):
        b = bruit(fu, fv, g); b = 1 - abs(2 * b - 1) if crete else b; s = s + a * b; t += a; a *= k; fu *= 2; fv *= 2
    return s / t
def flou(A, r):                                                            # flou gaussien raccordable, r en mètres
    f = np.fft.fftfreq(N) * N / T; w = np.exp(-2 * (np.pi * r)**2 * (f[None, :]**2 + f[:, None]**2)); return np.fft.ifft2(np.fft.fft2(A) * w).real
def sort(H, coul, nom, force):
    # l'ombre des creux : ce qui est plus bas que son voisinage, à plusieurs tailles
    ao = sum(w * np.clip((flou(H, r) - H) / r, -1, 1.5) for r, w in ((.25, .5), (.8, .55), (2.6, .5))); om = np.clip(1 - .75 * np.clip(ao, 0, None) + .22 * np.clip(-ao, 0, None), .12, 1.25)
    gu = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / (2 * px); gv = (np.roll(H, -1, 0) - np.roll(H, 1, 0)) / (2 * px); c = lambda g: np.clip(.5 + np.tanh(g * force) * .5, 0, 1)
    b = np.clip(om * coul / 1.25, 0, 1); im = np.stack([c(gu), c(gv), b], -1)[::-1]; f = f'../ressources/{nom}.webp'; Image.fromarray((im * 255 + .5).astype(np.uint8)).save(f, quality=88, method=6); print(nom, os.path.getsize(f) // 1024, 'Ko', 'ombre moyenne %.2f' % b.mean())
    # une vue de contrôle, éclairée de biais
    n = np.stack([-gu, -gv, np.ones_like(gu)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); l = np.array([.5, .62, .6]); l /= np.linalg.norm(l); s = np.clip(n @ l, 0, 1) * .85 + .3; os.makedirs('sorties', exist_ok=True); Image.fromarray((np.clip(s * b * 1.35, 0, 1)[::-1] * 235).astype(np.uint8)).save(f'sorties/{nom}.jpg')

def facettes(nu, nv, g, wu, wv, pente=.9, bris=.8):                         # la roche casse par plans : le plus haut de plusieurs pans inclinés, chacun à son bloc. En mètres.
    P = np.stack([np.arange(nu)[None, :] + g.random((nv, nu)), np.arange(nv)[:, None] + g.random((nv, nu))], -1); su, sv = T / nu, T / nv; h = g.random((nv, nu)) * (su + sv) * .22; a = g.random((nv, nu)) * 1.2 - .6; pu, pv = g.normal(size=(2, nv, nu)) * bris * .45
    x, y = u * nu + wu, v * nv + wv; i, j = np.floor(x).astype(int), np.floor(y).astype(int); H = np.full((N, N), -99.)
    for b in range(-2, 3):
        for c in range(-2, 3):
            I, J = i + c, j + b; m, n = J % nv, I % nu; q = P[m, n]; dx = (x - np.floor(I / nu) * nu - q[..., 0]) * su; dy = (y - np.floor(J / nv) * nv - q[..., 1]) * sv; co, si = np.cos(a[m, n]), np.sin(a[m, n]); X, Y = dx * co + dy * si, dy * co - dx * si
            H = np.maximum(H, h[m, n] + pu[m, n] * X + pv[m, n] * Y - pente * np.maximum(abs(X) * (su + sv) / 2 / su, abs(Y) * (su + sv) / 2 / sv))
    return H - H.mean()
def ondes(g, f, k): return (fbm(f, f, 5, g, .55) - .5) * k, (fbm(f, f, 5, g, .55) - .5) * k
# ----- bancs : craie, calcaire, grès, schiste. Des corniches qui vont et viennent, entre des pans cassés -----
def bancs():
    g = np.random.default_rng(5); w = (v + (fbm(3, 2, 6, g, .55) - .5) * .05) % 1; e = g.gamma(1.6, 1, 17) + .3; b = np.cumsum(e) / e.sum(); k = np.searchsorted(b, w) % 17; h0 = np.concatenate([[0], b[:-1]]); t = (w - h0[k]) / (e / e.sum())[k]
    R = g.random((17, 24)); x = u * 24; i = np.floor(x).astype(int); a = x - i; a = a * a * (3 - 2 * a); r = R[k, i % 24] * (1 - a) + R[k, (i + 1) % 24] * a                   # l'avancée d'un banc change le long de la paroi
    H = (r - .5) * 1.5 + (1 - t) * .5 * r; H = flou(H, .09); wu, wv = ondes(g, 7, .7)
    H += facettes(8, 4, g, wu, wv, .5) * .9 + facettes(19, 12, g, wu * 2, wv * 2, .7) * .8 + facettes(44, 30, g, wu * 4, wv * 4, .8) * .75 + facettes(110, 84, g, wu * 9, wv * 9, .9) * .6
    H += (fbm(5, 1, 4, g, .5, True) - .5) * 3 + (fbm(120, 120, 3, g, .6) - .5) * .12
    st = fbm(30, 2, 5, g, .6); coul = .98 - .26 * np.clip((st - .5) * 4, 0, 1) - .12 * (g.random(17)[k] - .5) + .25 * (fbm(7, 9, 6, g, .6) - .5); return H, coul
# ----- blocs : granit, basalte. De gros pans, des couloirs, des angles arrondis -----
def masse():
    g = np.random.default_rng(23); wu, wv = ondes(g, 6, .8); H = facettes(5, 4, g, wu, wv, .75) * 1. + facettes(12, 9, g, wu * 2, wv * 2, .85) * .9; H = flou(H, .12)
    H += facettes(30, 24, g, wu * 4, wv * 4, .8) * .6 + facettes(80, 70, g, wu * 9, wv * 9, .8) * .4 + (fbm(5, 1, 4, g, .5, True) - .5) * 2.4 + (fbm(100, 100, 4, g, .6) - .5) * .14
    st = fbm(22, 2, 5, g, .6); coul = .97 - .24 * np.clip((st - .5) * 4, 0, 1) + .32 * (fbm(6, 6, 6, g, .6) - .5); return H, coul
sort(*bancs(), 'falaise_bancs', .5); sort(*masse(), 'falaise_blocs', .5)
