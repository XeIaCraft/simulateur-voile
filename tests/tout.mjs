// Tous les essais, en parallèle : physique, écran de mise à jour, 24 leçons sur les 5 bateaux.
import { spawn } from 'node:child_process'; import { fileURLToPath } from 'node:url';
const L = [['physique.mjs'], ['maj.mjs'], ['lecons.mjs', 'deriveur,quillard'], ['lecons.mjs', 'croiseur,ketch'], ['lecons.mjs', 'goelette']];
const r = await Promise.all(L.map(([f, ...a]) => new Promise(ok => { let s = ''; const p = spawn('node', [fileURLToPath(new URL(f, import.meta.url)), ...a]); for (const o of [p.stdout, p.stderr]) o.on('data', d => s += d); p.on('close', c => { console.log(`\n===== ${f} ${a}\n${s.trim()}`); ok([c, `${f} ${a}`]); }); })));
const rates = r.filter(([c]) => c); console.log(rates.length ? `\nÉCHEC : ${rates.map(q => q[1]).join(', ')}` : '\nTout est vert'); process.exit(rates.length ? 1 : 0);
