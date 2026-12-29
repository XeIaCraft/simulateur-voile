// Fait ce que fait le téléphone à l'ouverture : télécharge la version publiée, sans aucun droit d'accès, et vérifie chaque fichier.
import { createHash } from 'node:crypto';
const canal = process.argv[2] || 'essai', attendue = +process.argv[3] || 0, url = `https://github.com/${process.env.GITHUB_REPOSITORY || 'XeIaCraft/simulateur-voile'}/releases/download/${canal}/maj.json`;
const pause = s => new Promise(r => setTimeout(r, s * 1000)); let v = null;
for (let i = 0; i < 5 && !(v && (!attendue || v.version === attendue)); i++) { if (i) await pause(5); const r = await fetch(url); v = r.ok ? await r.json() : null; }
if (!v) { console.log('::warning::Version publiée inaccessible sans connexion : le dépôt est encore privé, les téléphones ne peuvent pas se mettre à jour.'); process.exit(0); }
if (attendue && v.version !== attendue) { console.log(`::error::version ${v.version} en ligne, ${attendue} attendue`); process.exit(1); }
let rates = 0, t = 0; for (const f of [...v.fichiers.map(f => ({ ...f, url: v.base + f.h })), { c: 'simulateur-voile.apk', ...v.apk }]) { let ok = false; for (let i = 0; i < 6 && !ok; i++) { if (i) await pause(5); const r = await fetch(f.url), d = Buffer.from(await r.arrayBuffer()); ok = r.ok && d.length === f.t && createHash('sha256').update(d).digest('hex') === f.h; } t += f.t; if (!ok) { rates++; console.log(`::error::${f.c} illisible`); } }
console.log(`${v.nom} (${canal}) : ${v.fichiers.length} fichiers et l'APK, ${(t / 1048576).toFixed(1)} Mo, ${rates ? rates + ' en erreur' : 'tous vérifiés'}`); process.exit(rates ? 1 : 0);
