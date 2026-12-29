// ===== L'écran des leçons et de la navigation libre : presque rien. Une ligne en haut, un menu, deux commandes fines qui s'effacent =====
// Les paroles passent en sous-titres puis disparaissent. À bord, la roue et les winchs se prennent avec le doigt, là où ils sont.
const EC = { cal: 0, txt: '', t: 0, dits: new Map(), tt: '', tg: '', to: 0, li: 0, nb: 0, h: 0 }; try { EC.nb = +localStorage.getItem('voile-ecran') || 0; localStorage.setItem('voile-ecran', EC.nb + 1); } catch (e) {}
const LISTES = ['nav', 'chips', 'post'], fermeL = sauf => { for (const id of LISTES) if (id !== sauf) $(id).classList.remove('o'); };
// Une liste repliée ne montre que le choix en cours : la première touche l'ouvre, la suivante choisit. Rend vrai si elle vient de s'ouvrir.
const deplie = id => { const c = $(id).classList; if (c.contains('o')) { c.remove('o'); return false; } fermeL(id); c.add('o'); EC.li = 7; return true; };
addEventListener('pointerdown', e => { EC.cal = 0; const l = e.target.closest?.('#nav,#chips,#post'); fermeL(l?.id); }, true); addEventListener('pointermove', e => { if (e.buttons || e.pressure) EC.cal = 0; }, true);
$('bplus').onclick = () => deplie('nav'); $('nav').addEventListener('click', e => { const b = e.target.closest('button'); if (b && b.id !== 'bplus') $('nav').classList.remove('o'); });
$('top').onclick = () => $('hud').classList.toggle('det'); $('task').addEventListener('click', e => { if (e.target.closest('button')) return; if (EC.to > 0) EC.to = 0; else EC.to = 9; });
for (const [id, c] of [['til', 'tb'], ['sh', 'te']]) { $(id).addEventListener('pointerdown', () => $('hud').classList.add(c)); for (const n of ['pointerup', 'pointercancel']) $(id).addEventListener(n, () => $('hud').classList.remove(c)); }
const sansNb = t => t.replace(/[\d,]+/g, '#');
function majEcran(dt) {
  const h = $('hud').classList, c = $('coach'), t = c.textContent, k = c.className, q = $('task'), bad = k === 'bad'; EC.cal += dt; EC.h += dt; EC.t -= dt; EC.to -= dt; if (EC.li > 0 && (EC.li -= dt) <= 0) fermeL();
  h.toggle('calme', EC.cal > 4 && !held); h.toggle('aide', EC.nb < 3 && EC.h < 14); h.toggle('haut', O.cam === 2); h.toggle('roue', O.cam === 1 && !!B.wheel && !ST.id);
  // une parole reste le temps de la lire ; un reproche reste tant qu'il est vrai ; un compliment ne se répète pas
  const s = sansNb(t); if (s !== EC.txt) { EC.txt = s; const vu = EC.dits.get(s) ?? -99, ok = k === 'ok' && G.msgT <= 0; EC.t = ok && E.t - vu < 45 ? 0 : clamp(1.8 + t.length * .055, 2.4, 9); if (EC.t) EC.dits.set(s, E.t); } else if (EC.t < -16 && k !== 'ok') EC.t = 5;
  const o = bad || EC.t > 0 || G.msgT > 0 ? '1' : '0'; if (c.style.opacity !== o) c.style.opacity = o;
  if (!q.hidden) { const a = $('tt').textContent + G.demo, g = sansNb($('tg').textContent); if (a !== EC.tt) { EC.tt = a; EC.tg = g; EC.to = clamp(4 + g.length * .06, 6, 12); } else if (g !== EC.tg) { EC.tg = g; EC.to = Math.max(EC.to, 4.5); } q.classList.toggle('p', EC.to <= 0 && !G.demo); }
}
const basEntete = () => ($('task').hidden ? $('top') : $('task')).getBoundingClientRect().bottom;

// ----- à bord, on prend la chose elle-même : la roue, la barre franche, le winch devant soi -----
let priseL = null; const surBord = () => O.cam === 1 && !BD.on && !VR.on && !G.q && G.mode !== 'home' && !S.cap;
cv.addEventListener('pointerdown', e => {
  if (!surBord() || priseL) return; const x = e.clientX, y = e.clientY; let r = null;
  if (!ST.id) { const q = roueV(x, y), m = B.wheel ? null : K.crew[0]?.hand && ecranV(K.crew[0].hand); if (q && q[1] < 1.32 && q[1] > .25) r = { r: 'roue', a: q[0], cr: q[1] > .5 }; else if (y > Hh * .86 || m && Math.hypot(m[0] - x, m[1] - y) < 60) r = { r: 'roue' }; }
  else { const w = K.deck.win?.[ST.w], q = w && ST.rope && winchV(x, y, w); if (q && q[1] < 2.2) r = { r: 'winch', a: q[1] > .25 ? q[0] : null }; }
  if (!r) return; e.stopImmediatePropagation(); if (G.demo) return start(G.les); tapP = r.r === 'winch' ? [x, y] : null; priseL = Object.assign(r, { id: e.pointerId, x }); try { cv.setPointerCapture(e.pointerId); } catch (q) {} if (r.r === 'roue') { held = true; S.auto = null; S.lock = false; }
});
cv.addEventListener('pointermove', e => {
  const d = priseL; if (!d || d.id !== e.pointerId) return; e.stopImmediatePropagation(); const x = e.clientX, y = e.clientY, dx = x - d.x; d.x = x; if (tapP && hyp(x - tapP[0], y - tapP[1]) > 9) tapP = null;
  if (d.r === 'roue') { let c; const q = d.cr && roueV(x, y); if (q && q[1] > .3) { c = wrap(q[0] - d.a) / 2.2; d.a = q[0]; if (Math.abs(c) > .5) c = 0; } else c = dx * (B.wheel ? 1 : dirS()) / (B.wheel ? 190 : 140); S.cmd = clamp(S.cmd + c, -1, 1); return; }
  const w = K.deck.win?.[ST.w], q = w && winchV(x, y, w); if (!q || q[1] < .25) { d.a = null; return; } if (d.a != null) { const a = wrap(q[0] - d.a); if (Math.abs(a) < 1.6) { ST.wa = (ST.wa || 0) + a; haul(0, 'winch', a / (2 * Math.PI)); } } d.a = q[0];
});
for (const n of ['pointerup', 'pointercancel']) cv.addEventListener(n, e => { if (priseL?.id !== e.pointerId) return; if (priseL.r === 'roue') held = false; priseL = null; });
