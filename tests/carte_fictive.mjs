// Un petit monde inventé, servi à la place des vraies cartes : les essais du monde réel tournent sans réseau et donnent toujours la même chose.
// Une côte droite d'est en ouest, la terre au nord, un port de trois pontons (le dernier en biais) et sa digue au sud, une rue, des maisons, et la mer qui descend à 60 m.
import { PNG } from 'pngjs'; import { gzipSync } from 'node:zlib';
export const LIEU = { la: 47.5885, lo: -3.0245, n: 'Port-Essai' };
const TOUR = 40075016.686, mx = lo => (lo + 180) / 360, my = la => { const s = Math.sin(la * Math.PI / 180); return .5 - Math.log((1 + s) / (1 - s)) / 4 / Math.PI; }, X0 = mx(LIEU.lo), Y0 = my(LIEU.la), K = TOUR * Math.cos(LIEU.la * Math.PI / 180);
// Hauteur en mètres, d mètres au sud du trait de côte (négatif : à terre).
export const fond = d => d < 0 ? Math.min(140, 5.5 + -d * .045) : d < 40 ? 4 - d * .2 : -Math.min(60, 4 + (d - 40) * .012);
export const sud = la => (my(la) - Y0) * K + COTE;                            // mètres au sud du trait de côte
const COTE = 160;                                                             // le trait de côte passe à 160 m au nord du port
// ----- écriture d'une tuile vectorielle -----
const vi = n => { const r = []; do { r.push(n % 128 + (n > 127 ? 128 : 0)); n = Math.floor(n / 128); } while (n); return r; }, ch = (f, b) => [...vi(f * 8 + 2), ...vi(b.length), ...b], ent = (f, n) => [...vi(f * 8), ...vi(n)], zz = n => n < 0 ? -n * 2 - 1 : n * 2, txt = s => [...Buffer.from(s)];
function couche(nom, F, z, x, y) {                                             // F : { t, p, g : suites de points en mètres autour du port }
  const n = 2 ** z, Q = 4096, C = [], V = [], corps = []; for (const o of F) {
    const g = [], tags = []; let a = 0, b = 0; for (const L of o.g) { const P = L.map(([e, s]) => [Math.round(((X0 + e / K) * n - x) * Q), Math.round(((Y0 + s / K) * n - y) * Q)]); if (o.t === 3) P.forEach(p => { p[0] = Math.max(-400, Math.min(4496, p[0])); p[1] = Math.max(-400, Math.min(4496, p[1])); }); P.forEach(([u, v], i) => { if (i < 2) g.push(i ? 2 + 8 * (P.length - 1) : 9); g.push(zz(u - a), zz(v - b)); a = u; b = v; }); if (o.t === 3) g.push(15); }
    for (const [k, v] of Object.entries(o.p)) { let i = C.indexOf(k), j = V.indexOf(v); if (i < 0) i = C.push(k) - 1; if (j < 0) j = V.push(v) - 1; tags.push(i, j); } corps.push(ch(2, [...ch(2, tags.flatMap(vi)), ...ent(3, o.t), ...ch(4, g.flatMap(vi))])); }
  const r = [...ent(15, 2), ...ch(1, txt(nom))]; for (const c of corps) for (const q of c) r.push(q); for (const k of C) r.push(...ch(3, txt(k))); for (const v of V) r.push(...ch(4, typeof v === 'string' ? ch(1, txt(v)) : [...ent(5, v)])); return [...ent(5, Q), ...r];
}
const rect = (a, b, c, d) => [[a, b], [c, b], [c, d], [a, d]], FLOT = '{"floating":"yes"}', MER = { t: 3, p: { subtype: 'ocean', class: 'ocean' }, g: [rect(-1e6, -COTE, 1e6, 1e6)] };
const PORT = [-1, 0, 1].map(i => ({ t: 2, p: { subtype: 'pier', class: 'pier', source_tags: FLOT }, g: [[[i * 60, -COTE + 30], [i * 60 + (i > 0 ? 55 : 0), 40]]] })), DIGUE = { t: 2, p: { subtype: 'water', class: 'breakwater' }, g: [[[-190, -COTE], [-190, 90], [-40, 120]]] };
const MAISONS = Array.from({ length: 60 }, (_, i) => { const a = -500 + (i % 15) * 70, b = -COTE - 60 - Math.floor(i / 15) * 45; return { t: 3, p: { class: 'house' }, g: [rect(a, b, a + 12 + i % 5, b + 10)] }; });
const COUCHES = { base: (z, x, y) => [['water', [MER]], ['land_use', [{ t: 3, p: { subtype: 'recreation', class: 'marina', '@name': 'Port-Essai' }, g: [rect(-190, -COTE, 190, 120)] }]], ['infrastructure', [...PORT, DIGUE]], ['land', [{ t: 1, p: { subtype: 'tree', class: 'tree' }, g: [[[30, -COTE - 30]]] }]]].map(([n, F]) => couche(n, F, z, x, y)), buildings: (z, x, y) => [couche('building', MAISONS, z, x, y)], transportation: (z, x, y) => [couche('segment', [{ t: 2, p: { subtype: 'road', class: 'residential' }, g: [[[-600, -COTE - 30], [600, -COTE - 30]]] }], z, x, y)] };
const hil = (z, x, y) => { let a = 0, d = 0; for (let k = 0; k < z; k++) a += 4 ** k; for (let s = 2 ** z / 2; s >= 1; s /= 2) { const rx = Math.floor(x / s) % 2, ry = Math.floor(y / s) % 2; d += s * s * ((3 * rx) ^ ry); x %= s; y %= s; if (!ry) { if (rx) { x = s - 1 - x; y = s - 1 - y; } [x, y] = [y, x]; } } return a + d; };
function archive(nom) {                                                       // un fichier PMTiles entier : en-tête, un seul dossier, puis les tuiles
  const T = []; for (const [z, r] of [[8, 1], [10, 1], [11, 2], [12, 3], [13, 5], [14, 8]]) { const n = 2 ** z, a = Math.floor(X0 * n), b = Math.floor(Y0 * n); for (let x = a - r; x <= a + r; x++) for (let y = b - r; y <= b + r; y++) { const c = COUCHES[nom](z, x, y).flatMap(l => ch(3, l)); T.push([hil(z, x, y), gzipSync(Buffer.from(c))]); } }
  T.sort((a, b) => a[0] - b[0]); const D = [...vi(T.length)]; let p = 0; for (const [t] of T) { D.push(...vi(t - p)); p = t; } for (const _ of T) D.push(1); for (const [, b] of T) D.push(...vi(b.length)); T.forEach((_, i) => D.push(...vi(i ? 0 : 1))); const d = gzipSync(Buffer.from(D)), h = Buffer.alloc(127), o = 127 + d.length; h.write('PMTiles'); h[7] = 3; const q = [127, d.length, 0, 0, o, 0, o]; q.forEach((v, i) => h.writeBigUInt64LE(BigInt(v), 8 + i * 8)); h[100] = 8; h[101] = 14; return Buffer.concat([h, d, ...T.map(t => t[1])]);
}
const PNGS = new Map(); function relief(z, x, y) { const n = 2 ** z, cle = `${z}/${y}`; let b = PNGS.get(cle); if (b) return b; const p = new PNG({ width: 256, height: 256 }); for (let j = 0; j < 256; j++) { const h = fond(((y + (j + .5) / 256) / n - Y0) * K + COTE) + 32768, a = h >> 8, v = h & 255, f = Math.floor((h % 1) * 256); for (let i = 0; i < 256; i++) { const o = (j * 256 + i) * 4; p.data[o] = a; p.data[o + 1] = v; p.data[o + 2] = f; p.data[o + 3] = 255; } } PNGS.set(cle, b = PNG.sync.write(p, { deflateLevel: 1 })); return b; }
export async function brancher(page) {                                         // R.coupe = true : plus de réseau, comme au large
  const R = { coupe: false, n: 0, autres: [] }, A = {}, cors = { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*' };
  await page.route(u => u.hostname !== '127.0.0.1', async r => {
    const u = new URL(r.request().url()); if (R.coupe) return r.abort(); let m; if (r.request().method() === 'OPTIONS') return r.fulfill({ status: 204, headers: cors });
    if (m = u.pathname.match(/terrarium\/(\d+)\/(\d+)\/(\d+)\.png/)) { R.n++; return r.fulfill({ status: 200, headers: cors, contentType: 'image/png', body: relief(+m[1], +m[2], +m[3]) }); }
    if (u.search.includes('list-type')) return r.fulfill({ status: 200, headers: cors, body: '<R><CommonPrefixes><Prefix>tiles/2026-01-01.0/</Prefix></CommonPrefixes></R>' });
    if (m = u.pathname.match(/tiles\/[^/]+\/(\w+)\.pmtiles/)) { R.n++; const b = A[m[1]] ||= archive(m[1]), g = r.request().headers().range?.match(/(\d+)-(\d+)/); return r.fulfill({ status: 206, headers: cors, body: g ? b.subarray(+g[1], +g[2] + 1) : b }); }
    R.autres.push(u.hostname); return r.abort();
  }); return R;
}
