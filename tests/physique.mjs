// Vérifie les vitesses de chaque bateau (12 nœuds de vent) et affiche les polaires.
import { readFileSync } from 'node:fs';
const src = readFileSync(new URL('../src/phys.js', import.meta.url), 'utf8');
const M = new Function(src + '\nreturn { BOATS, S, E, KN, RAD, setBoat, trims, pilotTwa, crewTrim, step, get B() { return B; } };')(), { BOATS, S, E, KN, RAD } = M; E.gust = 0;
// [allure, minimum, maximum] en nœuds : garde-fous, pas des mesures d'un vrai bateau
const BORNES = { deriveur: [[42, 3.6, 5.2], [90, 4.6, 6.6]], quillard: [[42, 3.8, 5.4], [90, 5, 7]], croiseur: [[42, 4.4, 6.2], [90, 6, 7.8]], ketch: [[42, 4, 6], [90, 6, 8.2]], goelette: [[42, 4, 6.2], [90, 6, 8.6]], catamaran: [[50, 5.2, 7], [90, 7.4, 9.6]] };
const B0 = id => id === 'catamaran' ? [50, 60, 90, 130, 170] : [42, 60, 90, 130, 170];   // un catamaran de croisière ne serre pas le vent
let rates = 0; for (const id in BOATS) { let l = id.padEnd(10); for (const a of B0(id)) { M.setBoat(id); E.ws = S.tws = 12 / KN; E.t = 0; Object.assign(S, { x: 0, z: 0, psi: -a * RAD, u: 1, v: 0, r: 0, phi: 0, p: 0, side: 1, crew: 0, helm: 0, cmd: 0 }); for (let i = 0; i < 120 * 90; i++) { if (i % 12 === 0) M.trims(); M.pilotTwa(a * RAD); M.crewTrim(1 / 120, 1); M.step(1 / 120); S.x = S.z = 0; } const v = S.u * KN, q = BORNES[id].find(b => b[0] === a), ok = !q || (v >= q[1] && v <= q[2]); if (!ok) rates++; l += `  ${a}° ${v.toFixed(1)} nds gîte ${Math.abs(S.phi / RAD).toFixed(0)}°${ok ? '' : ' HORS BORNES'}`; } console.log(l); }
process.exit(rates ? 1 : 0);
