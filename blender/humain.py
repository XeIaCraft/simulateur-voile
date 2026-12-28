"""Corps humains MakeHuman (domaine public, CC0), lus dans le paquet npm ara3d-data : maillage, morphologies, squelette, peaux, cheveux, tenues.
Le paquet (100 Mo) est téléchargé une fois dans blender/sorties/humain ; rien n'en est exécuté."""
import os, gzip, struct, json, subprocess, tarfile, numpy as np
ICI = os.path.dirname(os.path.abspath(__file__)); REP = os.path.join(ICI, 'sorties', 'humain'); A = os.path.join(REP, 'package', 'assets')
if not os.path.exists(A):
    os.makedirs(REP, exist_ok=True); f = subprocess.run(['npm', 'pack', 'ara3d-data@1.4.0', '--silent'], cwd=REP, capture_output=True, text=True, check=True).stdout.split()[-1]
    with tarfile.open(os.path.join(REP, f)) as t: t.extractall(REP, filter='data')
    os.remove(os.path.join(REP, f))
TY = {'Uint32Array': '<u4', 'Uint16Array': '<u2', 'Uint8Array': 'u1', 'Float32Array': '<f4', 'Int32Array': '<i4', 'Int16Array': '<i2', 'Int8Array': 'i1'}
def paquet(f):
    d = gzip.decompress(open(os.path.join(A, f), 'rb').read()); assert d[:4] == b'MHP1'; n = struct.unpack('<I', d[4:8])[0]; h = json.loads(d[8:8 + n])
    return h['meta'], {a['name']: np.frombuffer(d, TY[a['type']], a['length'], 8 + n + a['offset']) for a in h['arrays']}
BM, BA = paquet('base.pack'); TM, TA = paquet('targets.pack'); BASE = BA['positions'].reshape(-1, 3).astype(float)
def morphe(V, nom, k):
    o, n, e = TM['targets'][nom]; s = slice(o, o + n); i = TA['idx'][s]
    V[i] += k * e * np.stack([(TA[c + 'lo'][s].astype(np.uint16) | TA[c + 'hi'][s].astype(np.uint16) << 8).astype(np.int16) for c in 'xyz'], 1)
def corps(genre='male', age='young', origine='caucasian', muscle=0., poids=0., taille=0., plus=()):
    """muscle, poids, taille : de -1 à 1 autour de la moyenne. Repère MakeHuman : décimètres, y vers le haut, z vers l'avant."""
    V = BASE.copy(); mu = {'averagemuscle': 1 - abs(muscle), 'maxmuscle' if muscle > 0 else 'minmuscle': abs(muscle)}; po = {'averageweight': 1 - abs(poids), 'maxweight' if poids > 0 else 'minweight': abs(poids)}
    ages = age if isinstance(age, dict) else {age: 1}
    for a, ka in ages.items():
        morphe(V, f'macrodetails/{origine}-{genre}-{a}', ka)
        for m, km in mu.items():
            for p, kp in po.items():
                k = ka * km * kp
                if not k: continue
                morphe(V, f'macrodetails/universal-{genre}-{a}-{m}-{p}', k); morphe(V, f'macrodetails/proportions/{genre}-{a}-{m}-{p}-idealproportions', k * .6)
                if taille: morphe(V, f'macrodetails/height/{genre}-{a}-{m}-{p}-' + ('maxheight' if taille > 0 else 'minheight'), k * abs(taille))
    for n, k in plus: morphe(V, n, k)
    return V
def joint(V, nom): return V[BM['joints'][nom]].mean(0)
def piece(V, f):
    """Vêtement, cheveux, yeux… posés sur le corps V : sommets, faces, uv, matière, et de quoi en déduire les poids d'articulation."""
    m, a = paquet(f'proxies/{f}.pack'); r = a['refs'].reshape(-1, 3); w = a['weights'].reshape(-1, 3); e = np.array([abs(V[i][k] - V[j][k]) / d for k, (i, j, d) in enumerate(m['scale'])])
    return dict(m=m, v=(V[r] * w[..., None]).sum(1) + a['offsets'].reshape(-1, 3) * e, r=r, w=w, cache=a.get('deleteVerts'), **faces(a))
def faces(a): return dict(n=a['faceSizes'] if 'faceSizes' in a else np.full(len(a['faceVerts']) // 4, 4), f=a['faceVerts'], fu=a['faceUVs'], uv=a['uvs'].reshape(-1, 2))
OS = [o['name'] for o in BM['bones']]; POIDS = np.zeros((len(BASE), len(OS)), np.float32)
_i = np.repeat(np.arange(len(BASE)), np.diff(BA['wOff'])); np.add.at(POIDS, (_i, BA['wBone']), BA['wVal']); POIDS /= np.maximum(POIDS.sum(1, keepdims=True), 1e-6)
def poids(p): return POIDS if p is None else (POIDS[p['r']] * np.abs(p['w'])[..., None]).sum(1)
