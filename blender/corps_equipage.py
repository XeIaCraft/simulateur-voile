"""Les deux corps de l'équipage, mains fermées : barreur (A) et équipière (B)."""
from outils import *; from humain import *
J = lambda q: np.stack([-q[..., 0], q[..., 1], -q[..., 2]], -1) * .1                                       # repère MakeHuman (dm, z vers l'avant) -> jeu (m, -z vers l'avant)
def rot(axe, a): return np.array(Matrix.Rotation(a, 3, Vector(axe)))
def serrer_mains(V):
    W = V.copy(); V0 = V.copy()
    for s in 'LR':
        h = lambda n: joint(V0, n)
        for f in range(1, 6):
            b = [f'finger{f}-{k}.{s}' for k in (1, 2, 3)]; p = [h(q + '____head') for q in b] + [h(b[2] + '____tail')]; d = (p[1] - p[0]) / np.linalg.norm(p[1] - p[0])
            i0, i3 = h(f'finger3-1.{s}____head'), h(f'finger3-3.{s}____tail'); di = h(f'finger3-2.{s}____head') - i0; di /= np.linalg.norm(di); pa = (i3 - i0) - di * np.dot(i3 - i0, di); pa /= np.linalg.norm(pa)   # côté paume
            if f == 1: vers = h(f'finger3-1.{s}____head') - p[0]; pa = pa * .8 + vers / np.linalg.norm(vers) * .7
            ax = np.cross(d, pa); ax /= np.linalg.norm(ax); R = np.eye(3); o = p[0]; orig = p[0]
            for k, a in enumerate((18, 28, 32) if f == 1 else (52, 62, 38)):
                if k: o = o + R @ (p[k] - p[k - 1])
                R = R @ rot(ax, math.radians(a)); w = POIDS[:, OS.index(b[k])][:, None]; W += w * ((V0 - p[k]) @ R.T + o - V0)
    return W
def personne(k, **a): V = serrer_mains(corps(**a)); return (V - [0, V[:13380, 1].min(), 0]) * k
def corps_de(q):
    if q == 'A': return personne(1.075, genre='male', age={'young': .45, 'old': .55}, muscle=.3, poids=.12, taille=.15, plus=[('head/head-square', .3)] if 'head/head-square' in TM['targets'] else [])
    return personne(1.02, genre='female', age='young', muscle=.15, poids=-.15, taille=.1)
