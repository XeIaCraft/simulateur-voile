// ===== À bord pour de vrai : le bateau est froid, fermé, amarré. Tout se fait à la main, à sa place. =====
// gv : lazy (sac à fermeture), taud (housse et rabans) ou sac (dériveur). av : enr (enrouleur) ou mousq (mousquetons). voiles : [nom, bordure, guindant] en part de la voile d'origine.
// bat : [service, moteur] en ampères-heures. mot : cuve en litres, conso à plein régime en litres par heure, régimes, jerrican du bord. croc : l'œillet de ris se croche au mât.
const GRE = {
  deriveur: { gv: 'sac', av: 'mousq', voiles: [['Foc', 1, 1]] },
  quillard: { gv: 'taud', av: 'mousq', spi: 'main', mot: { t: 'hb', cuve: 12, conso: 2.6, ral: 900, max: 5400, jer: 5 }, voiles: [['Foc', 1, 1], ['Tourmentin', .52, .56]] },
  croiseur: { gv: 'lazy', av: 'enr', spi: 'chaussette', bat: [220, 75], mot: { t: 'diesel', cuve: 150, conso: 6.6, ral: 850, max: 3400, jer: 20 }, voiles: [['Génois', 1, 1], ['Solent', .66, .98], ['Tourmentin', .36, .52]] },
  ketch: { gv: 'taud', av: 'enr', croc: 1, bat: [400, 100], mot: { t: 'diesel', cuve: 400, conso: 15, ral: 750, max: 2900, jer: 20 }, voiles: [['Génois', 1, 1], ['Yankee', .7, .96], ['Tourmentin', .34, .5]] },
  goelette: { gv: 'taud', av: 'enr', croc: 1, bat: [600, 140], mot: { t: 'diesel', cuve: 800, conso: 24, ral: 650, max: 2400, jer: 20 }, voiles: [['Foc', 1, 1], ['Tourmentin', .42, .55]] },
  catamaran: { gv: 'lazy', av: 'enr', croc: 1, bat: [600, 100], mot: { t: 'diesel', n: 2, cuve: 600, conso: 9.5, ral: 850, max: 3300, jer: 20 }, voiles: [['Génois', 1, 1], ['Solent', .68, .97], ['Tourmentin', .3, .45]] },
  imoca: { gv: 'taud', av: 'enr', croc: 1, spi: 'emmagasineur', bat: [400, 80], mot: { t: 'diesel', cuve: 80, conso: 6.6, ral: 850, max: 3400, jer: 20 }, voiles: [['J2', 1, 1], ['J3', .62, .74], ['Tourmentin', .3, .42]] },
  trimaran: { gv: 'taud', av: 'enr', croc: 1, spi: 'emmagasineur', bat: [300, 80], mot: { t: 'diesel', cuve: 80, conso: 7.5, ral: 850, max: 3400, jer: 20 }, voiles: [['J1', 1, 1], ['J2', .7, .9], ['J3', .5, .66]] },
};
const HOUSSE = { lazy: ['Lazy-bag', 'fermé, la voile est dedans', 'ouvert', ['Ouvrir la fermeture éclair', 5], ['Refermer', 6]], taud: ['Taud', 'en place, lacé sous la bôme', 'plié en soute', ['Délacer et ôter le taud', 9], ['Remettre le taud', 10]], sac: ['Grand-voile', 'pliée dans son sac', 'ralingue engagée, lattes en place', ['Sortir la voile, engager la ralingue', 9], ['Dégréer et replier', 10]] };
// État du bord. Rempli par armerBord ; `on` dit si la simulation est en cours.
const BD = { on: false, dj: {}, mot: [], v: {}, av: {}, spi: {}, anc: {}, am: [], eq: null, jrn: [], lieu: '', obj: '', qui: 'moi' };
let GARDE = {}; try { GARDE = JSON.parse(localStorage.getItem('voile-bord') || '{}'); } catch (e) {}
const heureBord = () => { const m = Math.floor(BD.h / 60) % 1440; return `${Math.floor(m / 60)} h ${String(m % 60).padStart(2, '0')}`; };
const journal = t => { BD.jrn.push([heureBord(), t]); if (BD.jrn.length > 60) BD.jrn.shift(); }, vois = (t, c = '', d = 4.5) => { say(t, c, d); };
const nomAv = () => BD.F.voiles[BD.av.voile ?? 0][0], av0 = () => B.sails.find(s => s.k === 'foc');
const deLa = n => /^[AEIOUÉ]/.test(n) ? `d’${n.toLowerCase()}` : /^J\d/.test(n) ? `de ${n}` : /^(Trinquette|Grand-voile|Misaine|Artimon)/.test(n) ? `de ${n.toLowerCase()}` : `de ${n.toLowerCase()}`;

function armerBord(id, o = {}) {
  const F = GRE[id], g = GARDE[id] || {}, M = F.mot, h = Math.random; for (const k in ROPES) if (ROPES[k].bd) delete ROPES[k];
  Object.assign(BD, {
    F, dj: {}, vsel: 0, batS: false, batM: false, coup: false, cS: g.cS ?? .62 + .34 * h(), cM: g.cM ?? .74 + .24 * h(), vS: 12.4, vM: 12.6, aS: 0, cuve: M?.cuve || 0, gaz: g.gaz ?? (M ? M.cuve * (.12 + .7 * h()) : 0), jer: g.jer ?? M?.jer ?? 0, nable: false,
    mot: Array.from({ length: M ? M.n || 1 : 0 }, (_, i) => ({ cle: 0, on: false, tr: 0, T: 18, pre: 0, lance: 0, air: 0, ve: false, vg: true, niv: g.niv?.[i] ?? (h() < .22 ? .08 + .1 * h() : .5 + .4 * h()), turb: g.turb?.[i] ?? 1, hrs: g.hrs?.[i] ?? Math.round(400 + 2200 * h()), al: {}, bas: false, ev: false, poire: 0, st: false, cc: false, noy: 0, ti: 0, ferme: 0 })),
    v: {}, av: { voile: F.av === 'enr' ? 0 : null, amure: F.av === 'enr', gorge: F.av === 'enr', dr: F.av === 'enr', ec: F.av === 'enr', verrou: F.av === 'enr' }, spi: { et: 0, haut: 0 }, bal: 1, anc: { gou: true, L: 0, sens: 0 }, pb: [1, 1], cable: !!F.bat, cc: 0, croc: 0, gou: id !== 'deriveur', der: id !== 'deriveur', nab: id !== 'deriveur', gilet: id === 'deriveur', longe: 0, mer: null, mat: null, hm: null, fer: null, hel: null, perdu: 0, gps: false, capot: false, pann: true, ech: false, lis: false, plaf: true,
    jrn: g.jrn || [], eq: o.solo || id === 'deriveur' ? null : { lieu: 'barre', t: null, tr: 0, bout: null, barre: null }, qui: 'moi', t: null, lieu: 'ponton', obj: '', tr: null, h: { dore: 20.4, clair: 10.4, gros: 14.5, nuit: 23.6, brume: 8.2 }[O.amb] * 3600 || 36000, dist: 0, loupe: null, pan: '', tg: 0, bruits: '', eau0: false, uneFois: {}, cote: 1, larg: false,
  });
  for (const s of B.sails) if (s.t === 'boom') BD.v[s.k] = { taud: true, rab: F.gv === 'taud', dr: false }; armerAvaries(); ropesBord(); BD.L = lieuxBord(B);
}
// ----- cordages propres à la simulation -----
function ropesBord() {
  const f = () => sail('foc');
  ROPES.bal = { bd: 1, n: 'Balancine', tenue: 'bloqueur', pal: 4, lev: 3, w: 'pT', get: () => BD.bal, set(v) { const d = BD.dri; if (d?.bal || d?.bc) return note(d.bc ? 'Elle vient toute seule, sans rien au bout.' : 'Elle tient la têtière, la bôme ne montera pas avec.'); BD.bal = clamp(v, 0, 1); }, load: () => sail('gv').up > .9 ? 40 : 60 + 260 * (B.L / 10) * BD.bal, sp: .45, tr: .08, why: 'Elle porte tout le poids de la bôme.' };
  ROPES.drg = { bd: 1, n: 'Drisse d’avant', tenue: 'bloqueur', pal: 2, lev: 2, w: 'pT', get: () => f().up, set(v) { const s = f(), a = BD.av; if (v > s.up && (a.voile == null || !a.dr)) return note('Rien au bout de la drisse : elle monterait toute seule en tête de mât.'); if (v > s.up && !a.amure) return note('Le point d’amure n’est pas fixé : la voile partirait en drapeau.'); if (v > s.up && !a.gorge) return note(BD.F.av === 'enr' ? 'La ralingue n’est pas dans la gorge de l’étai.' : 'Les mousquetons ne sont pas sur l’étai.'); if (v < s.up && s.furl < .97 && s.up > .5) return note('La voile est roulée sur l’étai : elle ne descendra pas.'); s.up = s.upT = clamp(v, 0, 1); }, libre: () => clamp(1.1 - force(f()) / (B.SA * 14), 0, 1) * .25, load: () => 60 + B.SA * .8 + force(f()) * .3 + 900 * smooth(.95, 1, f().up) * (B.L / 10), sp: .12, tr: .03, why: 'Trop dur : la voile porte. Il faut la vider de son vent.' };
  for (const sd of [-1, 1]) ROPES[sd < 0 ? 'spiB' : 'spiT'] = { bd: 1, n: `Écoute de ${sail('spi')?.d.n.toLowerCase() || 'spi'}`, side: sd, tenue: 'winch', w: sd < 0 ? 'gB' : 'gT', get: () => sail('spi').sheet, set(v) { if (sd !== -S.side) return note('Cette écoute est au vent, elle est molle.'); sail('spi').sheet = clamp(v, 0, 1); }, load: () => force(sail('spi')) * .5 * (.35 + .65 * sail('spi').sheet), sp: .3, tr: .04, why: 'Trop dur à la main.' };
  for (const s of B.sails) if (s.t === 'boom' && s.k !== 'gv') {
    const q = () => sail(s.k); ROPES['dr_' + s.k] = { bd: 1, n: `Drisse ${deLa(s.n)}`, tenue: 'taquet', pal: 5, get: () => q().up, set(v) { const m = v > q().up && bloqueVoile(s.k); if (m) return note(m); q().up = q().upT = clamp(v, 0, 1); }, libre: () => clamp(1.15 - force(q()) / (areaOf(q()) * 65 + 460), 0, 1) * .26, load: () => 70 + s.A * 2 + (q().sheet > .4 ? force(q()) * .3 : force(q()) * .04) + 700 * smooth(.95, 1, q().up), sp: .08, tr: .03, why: 'Trop dur : la voile porte. Choque son écoute.' };
    ROPES['ec_' + s.k] = { bd: 1, n: `Écoute ${deLa(s.n)}`, tenue: 'taquet', pal: 6, get: () => q().sheet, set(v) { q().sheet = clamp(v, 0, 1); }, load: () => force(q()) * .22 * (.4 + .6 * q().sheet), sp: .3, tr: .045, why: 'Trop de charge.' };
  }
  const p = nomAv(); ROPES.focB.nb = `Écoute ${deLa(p)}`; ROPES.focT.nb = ROPES.focB.nb;
}
const enveloppe = (k, m, f) => { const r = ROPES[k], v = r[m]; r[m] = function (...a) { return BD.on ? f.call(this, v.bind(this), ...a) : v.apply(this, a); }; };
// Ce qui empêche une grand-voile (ou une voile à bôme) de monter.
function bloqueVoile(k) {
  const v = BD.v[k], F = BD.F, s = sail(k), h = k === 'gv' ? gvState().h : s.up; if (v.taud) return F.gv === 'sac' ? 'La voile est encore dans son sac.' : F.gv === 'lazy' ? 'Le lazy-bag est fermé : la voile reste coincée dedans.' : 'La voile est sous son taud.';
  if (v.rab) return 'Les rabans tiennent la voile serrée sur la bôme.'; if (!v.dr) return k === 'gv' && BD.dri?.cas ? 'Elle vient toute seule, sans rien au bout : la drisse a cassé là-haut.' : 'La drisse n’est pas sur la têtière : elle monterait toute seule.'; if (F.gv === 'lazy' && h > .12 && h < .8 && Math.abs(S.twa) > 42 * RAD) return 'Une latte se prend dans les lazy-jacks : le bateau n’est pas face au vent.'; return '';
}
enveloppe('dr', 'set', (f, v) => { const m = v > gvState().h + 1e-6 && bloqueVoile('gv'); return m ? note(m) : f(v); });
enveloppe('furl', 'set', (f, v) => { const a = BD.av, s = sail('foc'); if (a.verrou) return note('Le tambour ne bouge pas d’un millimètre.'); if (s.up < .9) return note('L’enrouleur tourne à vide.'); return f(v); });
for (const k of ['focB', 'focT']) enveloppe(k, 'set', function (f, v) { return BD.av.ec && BD.av.voile != null ? f(v) : note('Aucune écoute n’est frappée sur la voile.'); });
for (const k of ['r1', 'r2']) enveloppe(k, 'load', f => sail('gv').up < .02 ? 60 : f());

// ----- électricité -----
const sousV = () => BD.F?.bat ? (BD.batS || BD.coup && BD.batM) && BD.vS > 10.6 : true, sousMot = () => !!BD.F?.bat && (BD.batM || BD.coup && BD.batS) && BD.vM > 8.5, inst0 = () => BD.F.bat ? BD.dj.inst && sousV() : true;
const CONSO = { inst: 1.2, feux: 4.8, hune: 1.6, vhf: .7, pil: 2.4, ecl: 2.2, pompe: 0, gui: 0 }, NDJ = { inst: 'Instruments', feux: 'Feux de route', hune: 'Feu de hune', vhf: 'VHF', pil: 'Pilote', gui: 'Guindeau', pompe: 'Pompe de cale', ecl: 'Éclairage' };
function electricite(dt) {
  const F = BD.F; if (!F.bat) return; let a = 0; if (BD.batS || BD.coup && BD.batM) for (const k in BD.dj) if (BD.dj[k]) a += CONSO[k]; if (BD.pompeT) a += 5.5; if (S.auto != null && BD.barre === 'pil') a += 1.5 + 9 * Math.abs(S.cmd - S.helm); if (BD.anc.sens && !BD.anc.main) a += BD.anc.sens < 0 ? 85 : 30;
  let alt = 0; for (const m of BD.mot) if (m.on && m.cle > 0 && m.cour < 1) alt += 62 * smooth(800, 2100, m.tr); const quai = BD.cable ? 22 : 0, dem = BD.mot.some(m => m.dem) ? 210 : 0, acc = (c, C) => C * clamp((1.02 - c) * .9, .01, .30);
  const eS = Math.min(alt + quai, acc(BD.cS, F.bat[0]) + a), eM = Math.min(Math.max(0, alt + quai - eS), acc(BD.cM, F.bat[1])); BD.cS = clamp(BD.cS + (eS - a - (BD.coup ? dem * .7 : 0)) * dt / 3600 / F.bat[0], 0, 1); BD.cM = clamp(BD.cM + (eM - (BD.coup ? dem * .3 : dem)) * dt / 3600 / F.bat[1], 0, 1); BD.aS = eS - a;
  const u = (c, ch, i, r) => (ch > .5 ? 13.3 + .9 * c : 11.55 + 1.2 * c ** .8) - i * r; BD.vS += (u(BD.cS, eS - a, a + (BD.coup ? dem * .7 : 0), .006) - BD.vS) * Math.min(1, dt * 6); BD.vM += (u(BD.cM, eM, BD.coup ? dem * .3 : dem, .007 + .02 * (1 - BD.cM) ** 1.5) - BD.vM) * Math.min(1, dt * 6);
  if (S.auto != null && BD.barre === 'pil' && !(BD.dj.pil && sousV())) { S.auto = null; BD.barre = null; vois('Le pilote s’est arrêté : plus de courant.', 'bad'); journal('Pilote en panne de courant'); }
}
// ----- moteurs -----
const levier = i => clamp(S.gasT + (i ? -S.gdT : S.gdT), -1, 1), conso = (m, i) => { const M = BD.F.mot, g = Math.abs(levier(i)); return M.conso * (.07 + .93 * g ** 2.5); };
function cale(m, t) { m.on = false; m.tr = Math.min(m.tr, 300); vois(t, 'bad', 5); }
function moteurs(dt) {
  const M = BD.F.mot; if (!M) return; BD.mot.forEach((m, i) => {
    const g = levier(i), pt = Math.abs(g) < .05, ch = Math.abs(g); m.dem = false; m.fum = Math.max(0, (m.fum || 0) - dt);
    if (M.t === 'diesel') {
      const jus = sousMot(); if (m.cle === 2 && jus) m.pre = Math.min(1, m.pre + dt / 7); else m.pre = Math.max(0, m.pre - dt / 28);
      if (m.cle === 3 && jus && !m.on) { if (!pt) { if (!m.dit) { m.dit = 1; vois('La clé ne fait rien : la manette n’est pas au point mort.'); } } else if (m.serre) { if (!m.dit) { m.dit = 1; vois('Le démarreur grogne, le moteur est serré par la chaleur.', 'bad'); } } else { m.dem = true; m.lance += dt; const f = BD.gaz > .05 && m.vg && !m.air, chaud = m.T > 45 || m.pre > .55; m.tr += (Math.max(0, 260 * (BD.vM - 7) / 4) - m.tr) * Math.min(1, dt * 7); if (f && BD.vM > 9.2 && m.lance > (chaud ? .8 : 5.5)) { m.on = true; m.fum = chaud ? 2 : 9; m.dem = false; journal(`Moteur ${BD.mot[1] ? i ? 'tribord ' : 'bâbord ' : ''}en route`); } } } else if (m.cle !== 3) { m.lance = 0; m.dit = 0; }
      m.al = { huile: m.cle > 0 && jus && (!m.on || m.niv < .1), charge: m.cle > 0 && jus && !m.on, eau: m.cle > 0 && m.T > 97, pre: m.cle === 2 && jus };
    }
    if (m.on) {
      if (!m.vg) { if ((m.res = (m.res ?? 14) - dt * (.6 + ch)) < 0) { cale(m, 'Le moteur tousse deux fois et s’arrête.'); } } else m.res = 14;
      BD.gaz = Math.max(0, BD.gaz - conso(m, i) * dt / 3600); if (BD.gaz <= 0 && m.on) { m.air = 1; cale(m, 'Le moteur ratatouille, puis plus rien.'); journal('Panne sèche'); }
      const but = M.ral + ch * (M.max - M.ral) * (.86 + .14 * clamp(S.u / 3, 0, 1)); m.tr += (but - m.tr) * Math.min(1, dt * 2.6); m.hrs += dt / 3600;
      if (M.t === 'diesel') {
        const frais = debitE(m), gene = 24 * smooth(.35, .82, m.bou || 0); if (!m.ve) m.turb = Math.max(0, m.turb - dt / 45); m.T += frais ? (77 + 7 * ch + gene - m.T) * dt / (m.T < 77 ? 62 / (.55 + ch) : 22) : (.30 + .75 * ch) * dt; if (m.T > 118) { m.serre = true; cale(m, 'Le moteur ralentit, force, et se bloque. De la vapeur sort du compartiment.'); journal('Moteur serré : surchauffe'); }
        if (m.niv < .04 && (m.sec = (m.sec || 0) + dt) > 60) { m.serre = true; cale(m, 'Un claquement métallique, et le moteur se bloque.'); }
      } else {
        m.T += (80 - m.T) * dt / 70; if (!m.ev && (m.ferme += dt) > 45) { m.ferme = 0; m.poire = 0; cale(m, 'Le moteur manque d’essence et cale. La nourrice s’est creusée.'); } if (m.ev) m.ferme = 0; if (m.st && m.T > 34 && (m.noy += dt / 14) > 1) { cale(m, 'Il fume, broute, et s’étouffe.'); } if (!m.st) m.noy = Math.max(0, m.noy - dt / 12); if (!m.cc) cale(m, 'Moteur coupé net.'); if (!m.bas && (m.sec = (m.sec || 0) + dt) > 25) { m.serre = true; cale(m, 'Hélice en l’air, sans eau pour le refroidir : il a serré.'); }
      }
    } else { if (!m.dem) m.tr += (0 - m.tr) * Math.min(1, dt * 3); m.T += (18 - m.T) * dt / 1300; if (m.serre && m.T < 62) m.serre = false; if (M.t === 'hb') m.noy = Math.max(0, m.noy - dt / 25); }
  });
  S.on = BD.mot.some(m => m.on && (M.t !== 'hb' || m.bas)); S.mk = BD.mot.map(m => m.on ? 1 : 0); if (S.mk.length < 2) S.mk = null;
  if (S.on && M.t === 'diesel' && BD.mot.some(m => m.on && debitE(m)) || S.on && M.t === 'hb') jetEau(dt);
}
// L'eau de refroidissement crache par à-coups à l'arrière : c'est le premier coup d'œil après le démarrage.
let jetT = 0; const _jv = new THREE.Vector3(), _jw = new THREE.Vector3(); function jetEau(dt) {
  if ((jetT += dt) % 1.1 > .55) return; const x = B.multi ? B.multi.x : B.b * .32, p = _jv.set(x, .22, B.zs + .02).applyMatrix4(boat.matrixWorld), sn = Math.sin(S.psi), cs = Math.cos(S.psi); for (let i = 0; i < 2; i++) { goutte(p, _jw.set(-sn * (1 + Math.random()) + (Math.random() - .5) * .3, .1 + Math.random() * .3, cs * (1 + Math.random()) + (Math.random() - .5) * .3), .07, .55, .1); }
}
function lanceur(m) {                                                          // hors-bord : une traction de lanceur
  if (m.on) return; const pt = Math.abs(levier(0)) < .05, froid = m.T < 34; if (!pt) return vois('Le lanceur est verrouillé : le moteur est en prise.'); m.tr = 500; clac(1); m.ti++;
  if (m.serre) return vois('Le lanceur ne tourne plus du tout.', 'bad'); if (!m.cc || !m.vg || m.poire < .7 || BD.gaz <= 0) return vois('Il tourne, mais ne tousse même pas.'); if (m.noy > 1) return vois('Ça sent l’essence. Il est noyé.'); if (froid && !m.st) { m.noy += .05; return vois(Math.random() < .5 ? 'Il tousse une fois, puis rien.' : 'Presque.'); } if (!froid && m.st) { m.noy += .5; return vois('Il broute et s’arrête.'); }
  if (m.ti >= 2 || Math.random() < .45) { m.on = true; m.ti = 0; m.fum = 5; journal('Hors-bord en route'); } else vois('Il est parti deux secondes, puis a calé.');
}

// ----- quais : segment d'accostage. (x, z) : milieu du bord, (dx, dz) : le long, (nx, nz) : vers l'eau, m : demi-longueur, y : hauteur -----
const QUAIS = [{ x: 675.5, z: VIS.z + VIS.hz, dx: 1, dz: 0, nx: 0, nz: 1, m: 34, y: .52, t0: -34, pas: 4, n: 'Ponton visiteurs' }, { x: 675.5, z: VIS.z - VIS.hz, dx: 1, dz: 0, nx: 0, nz: -1, m: 34, y: .52, t0: -34, pas: 4, n: 'Ponton visiteurs' }, { x: 610, z: 50.6, dx: 1, dz: 0, nx: 0, nz: -1, m: 13, y: .52, t0: -11, pas: 5.5, n: 'Ponton carburant', gaz: 1 }];
for (const o of HAVRES.slice(1)) for (const [q, n, ss] of [[o.pont[1], 'Ponton visiteurs', [1, -1]], ...(o.gaz ? [[o.pgaz, 'Ponton carburant', [-1]]] : [])]) for (const s of ss) { const [x, z] = monde(o, q[0], q[1] + s * q[3]); QUAIS.push({ x, z, dx: o.c, dz: o.sn, nx: -o.sn * s, nz: o.c * s, m: q[2] - 1.2, y: .52, t0: 1.5 - q[2], pas: 4, n: `${n}, ${o.n}`, gaz: q === o.pgaz ? 1 : 0, o }); }
// Ponton carburant, le long de la digue sud : la pompe, son auvent, et la passerelle vers le quai.
function pontonGaz(Mf, M) { const [x, z, a, b] = PGAZ; platelage(Mf, T(x, .42, z), a, b); for (const q of [-8, 8]) { M.add(cyl, '#5b6468', T(x + q, 1.2, z + b + .18, .2, 6, .2)); M.add(sph, '#f4f1e8', T(x + q, 4.25, z + b + .18, .24, .2, .24)); } for (let q = -11; q < 12; q += 5.5) taquetQuai(Mf, T(x + q, .51, z - b + .15)); Mf.add(box, '#d8dcd8', T(x + 2, 1.25, z, .7, 1.5, .5)); Mf.add(box, '#c8281a', T(x + 2, 2.05, z, .74, .16, .54)); Mf.add(box, '#14191c', T(x + 2, 1.6, z - .26, .5, .34, .03)); Mf.add(box, '#a59577', T(x - 10, .95, z + 4.2, 1.1, .12, 7)); }
const surQuai = (q, x, z) => { const ex = x - q.x, ez = z - q.z; return { u: ex * q.dx + ez * q.dz, d: ex * q.nx + ez * q.nz }; };
const flanc = () => { let r = null; for (const q of QUAIS) { const s = surQuai(q, S.x, S.z), al = Math.abs(Math.sin(S.psi) * q.dx - Math.cos(S.psi) * q.dz); if (Math.abs(s.u) > q.m + B.L * .3 || s.d < 0 || s.d > 60) continue; const d = s.d - lerp(B.L * .5, B.b, al ** 4); if (!r || d < r.d) r = { q, d, u: s.u, al }; } return r; };   // quai le plus proche : d = distance du bordé au quai
const mondeB = (x, z) => { const sn = Math.sin(S.psi), cs = Math.cos(S.psi); return [S.x + x * cs - z * sn, S.z + x * sn + z * cs]; };
const coteQuai = q => Math.sign(q.nx * -Math.cos(S.psi) + q.nz * -Math.sin(S.psi)) || 1;   // 1 : le quai est à tribord
// Les taquets d'amarrage du pont, à tribord : avant, milieu, arrière. [x, z], là où les modèles les portent.
function taquetsPont(b) {
  const Z = t => b.zs - b.L * t, h = z => halfB(b, clamp((b.zs - z) / b.L, 0, 1)), at = (z, d) => [Math.max(.10, h(z) - d), z]; if (b.multi?.tri) return [[b.multi.x, -7.6], [b.multi.x, -7.6], [b.multi.x, 8.5]]; if (b.multi) return [[b.multi.x, -6.2], at(-1, .15), at(4.42, .16)]; if (b.quille) return [at(-7.2, .17), at(-1.9, .17), at(8.1, .30)];
  if (b.dinghy) return [[.02, Z(.95)], null, at(Z(.10), .10)]; if (b.L < 8) return [[.02, -2.52], null, at(2.70, .12)]; const d = b.id === 'croiseur' ? .165 : .20; return [at(Z(.945), d), at(Z(.5), d), at(Z(.035), d)];
}
const yTaq = (b, x, z) => { const y = petit() ? -9 : surfY(b, x, z); return (y > -3 ? y : sheerB(b, clamp((b.zs - z) / b.L, 0, 1))) + .01; };
const AMR = () => { const L = B.L, z = t => B.zs - L * t, x = t => (B.multi ? halfB(B, t) : halfB(B, t)) - .06; return B.dinghy ? [['av', 'Bosse avant', z(.93), x(.93), .5], ['ar', 'Bosse arrière', z(.06), x(.06), -.5]] : [['av', 'Pointe avant', z(.90), x(.90), .16 * L], ['gm', 'Garde montante', z(.46), x(.46), .30 * L], ['gd', 'Garde descendante', z(.52), x(.52), -.30 * L], ['ar', 'Pointe arrière', z(.05), x(.05), -.14 * L]]; };
// Le taquet du quai qui convient : du bon côté, au plus près de l'angle voulu.
function taquetLibre(q, u, av) { const n = Math.floor((q.m * 2 + .8) / q.pas + 1e-6), s = Math.sign(av); let b = 1e9, r = u; for (let i = 0; i <= n; i++) { const v = q.t0 + i * q.pas; if (v > q.m + .5) break; const e = Math.abs(v - u - av) + ((v - u) * s < Math.abs(av) * .35 ? 6 : 0); if (e < b) { b = e; r = v; } } return r; }
function amarre(i, serre) {                                                     // frappe l'amarre i sur le quai, là où le bateau se trouve
  const f = flanc(), [id, n, bz, bx, av] = BD.amr[i], q = f?.q; if (!q) return 'Rien à portée où la frapper.'; const c = coteQuai(q), [wx, wz] = mondeB(c * bx, bz), s = surQuai(q, wx, wz); if (!serre && s.d > 3.6) return `Le ponton est trop loin : ${fr(s.d, 1)} m.`;
  const sn = Math.sin(S.psi), cs = Math.cos(S.psi), a = sn * q.dx - cs * q.dz, u = taquetLibre(q, s.u, Math.sign(a || 1) * av), x = q.x + q.dx * u - q.nx * .15, z = q.z + q.dz * u - q.nz * .15, d = hyp(x - wx, z - wz); BD.am[i] = { id, bx: c * bx, bz, x, z, y: q.y + .07, L: d + (serre ? .10 : .35), t: 'amarre', k: 2, q, dbl: !serre }; lignes(); return '';
}
// Le dessin des amarres : du taquet du pont au taquet du quai, par-dessus le liston, avec le mou qu'elles ont vraiment.
const tourTaq = k => { const P = []; for (let i = 0; i <= 14; i++) { const t = i / 14 * Math.PI * 2 - 2.2; P.push(V3(.074 * Math.cos(t), .018 + .010 * i / 14, .030 * Math.sin(t))); } for (let i = 1; i <= 44; i++) { const t = i / 44 * Math.PI * 5; P.push(V3(.105 * Math.sin(t), .062 + .026 * i / 44 + .012 * Math.cos(t * 2) , .034 * Math.sin(t * 2) + .004 * Math.sin(i))); } for (const v of P) v.multiplyScalar(k); return boutGeo(P, .0075, 6); };
let gTaq = null; const AM_C = '#1d3350', _am = new THREE.Matrix4();
function dessineAmarres() {
  const L = S.lines.filter(l => l.t === 'amarre'); if (BD.cof) { const c = BD.cof, y = Math.max(seaY(c.x, c.z, .5) - .05, MR ? hauteurR(c.x, c.z) - E.mar + .25 : -9) + .75; for (const s of [-1, 1]) L.push({ ...c, bx: s * .01, y, cof: 1 }); }   // l'amarre part d'un taquet d'étrave, passe dans l'anneau et revient sur l'autre
  let A = K.amr; if (!L.length && !A) return; if (!A) { gTaq ||= tourTaq(1.15); gTaq.userData.garde = true; A = K.amr = { v: new Vifs(12), t: new THREE.InstancedMesh(gTaq, cordage(AM_C), 8), p: taquetsPont(B) }; for (let q = 0; q < 12; q++) A.v.teinte(q, AM_C); A.t.frustumCulled = false; A.t.castShadow = true; boat.add(A.v.m, A.t); }
  A.v.m.visible = A.t.visible = L.length > 0; if (!L.length) return; const inv = _am.copy(boat.matrixWorld).invert(), r = .0062 + .00022 * B.L; let n = 0;
  for (let i = 0; i < 4; i++) {
    const l = L[i]; if (!l) { for (const k of [0, 4, 8]) A.v.cache(i + k); continue; } const sd = Math.sign(l.bx) || 1; let tq = null, b = 1e9; for (const t of A.p) if (t) { const e = Math.abs(t[1] - l.bz); if (e < b) { b = e; tq = t; } } const x = tq[0] * (tq[0] < .05 ? 0 : sd), z = tq[1], y = yTaq(B, x, z), c = V3(x, y + .055, z), q = V3(l.x, (l.y ?? .59) + .03, l.z).applyMatrix4(inv);
    let u = 1; const h = v => { const X = lerp(x, q.x, v), Z = lerp(z, q.z, v), t = (B.zs - Z) / B.L; return t < 0 || t > 1 ? 0 : Math.abs(X) - halfB(B, t); }; for (u = 0; u < 1 && h(u) < 0; u += .02); const ez = lerp(z, q.z, u), e = V3(lerp(x, q.x, u), Math.max(sheerB(B, clamp((B.zs - ez) / B.L, 0, 1)) + (B.L > 8 ? .055 : .02), 0), ez), D = e.distanceTo(q), mou = Math.max(.012, l.L - (l.D ?? l.L)), sag = clamp(Math.sqrt(.375 * D * mou), .01, D * .28);
    { const P = l.tr ||= Array.from({ length: 9 }, () => V3()); P[0].copy(c); for (let j = 1; j < 9; j++) { const v = (j - 1) / 7; P[j].lerpVectors(e, q, v); P[j].y -= sag * 4 * v * (1 - v); } }
    A.v.pose(i, c, e, r, 900, 0); A.v.pose(i + 4, e, q, r, D * D / (8 * sag), 0); if (l.dbl) A.v.pose(i + 8, e.clone().add(V3(0, 0, .03)), q.clone().add(V3(0, .012, .03)), r, D * D / (8 * sag * 1.12), 0); else A.v.cache(i + 8);
    const kt = B.dinghy ? .5 : B.L < 8 ? .72 : 1; A.t.setMatrixAt(n++, T(x, y, z, kt, kt, kt, Math.PI / 2)); if (!l.dbl && !l.cof) { const o = l.q || { dx: 1, dz: 0 }; A.t.setMatrixAt(n++, inv.clone().multiply(T(l.x, (l.y ?? .59) - .065, l.z, 1, 1, 1, Math.atan2(-o.dz, o.dx)))); }
  }
  A.t.count = n; A.t.instanceMatrix.needsUpdate = true; A.v.fini();
}
const lignes = () => { S.lines = [...BD.am.filter(Boolean), ...(BD.anc.l ? [BD.anc.l] : []), ...(BD.cof ? [BD.cof] : []), ...ligneHel()]; };
const borne = () => { const q = BD.qc; return q && [q.x + q.dx * BD.qcu - q.nx * .4, q.y + .9, q.z + q.dz * BD.qcu - q.nz * .4]; };
// ----- ancre -----
function mouillage(dt) {
  const a = BD.anc, l = a.l; if (a.sens) {
    const elec = !petit() && !B.dinghy; if (elec && !(BD.dj.gui && sousV())) { a.sens = 0; vois('Le guindeau ne répond pas.'); } else {
      const v = a.sens > 0 ? .9 : elec ? .36 : .5; if (a.sens < 0 && l && l.f > (elec ? 4200 : 900) * (B.L / 10)) { a.charge = 1; } else { a.charge = 0; a.L = clamp(a.L + a.sens * v * dt, 0, a.max); if (a.sens > 0 && a.L >= a.max || a.sens < 0 && a.L <= 0) { a.sens = 0; clac(1); } }
      if ((a.clic = (a.clic || 0) - dt) < 0) { a.clic = .16; bruit(180, .05); }
    }
  }
  const dehors = a.L > 1.2, [bx, bz] = bow(); if (!a.l && a.L > S.depth + 1.6 && S.depth > .4) { a.l = { bx: 0, bz: B.zq, x: bx, z: bz, y: -S.depth, L: a.L, t: 'ancre', k: .12 }; lignes(); journal('Ancre au fond'); } if (a.l) {
    a.l.L = a.L; const h = E.mar - H(a.l.x, a.l.z), r = a.L / (h + 1.2), tient = B.m * .55 * smooth(1.6, 5.5, r) + B.m * .05; if (a.l.f > tient && a.l.D > 0) { const [px, pz] = mondeB(0, B.zq), D = a.l.D, k = Math.min(.8, (a.l.f - tient) / tient) * dt; a.l.x += (px - a.l.x) / D * k; a.l.z += (pz - a.l.z) / D * k; a.der = (a.der || 0) + k; if (a.der > 3) { a.der = 0; vois('La chaîne tremble dans la main : l’ancre dérape.', 'bad'); } } a.l.y = -Math.max(.5, h); if (a.L < S.depth + 1.1) { a.l = null; lignes(); }
  }
  if (!dehors && a.l) { a.l = null; lignes(); }
}
