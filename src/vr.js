// ===== VR sur téléphone : casque en carton (image double) ou simple regard au gyroscope =====
const VR = { on: false, gyro: false, has: false, raw: new THREE.Quaternion(), q: new THREE.Quaternion(), yaw0: null, yaw: 0, pit: 0, dw: 0, sel: -1, lock: 0, items: [], mode: '' };
const _ve = new THREE.Euler(), _vq = new THREE.Quaternion(-Math.SQRT1_2, 0, 0, Math.SQRT1_2), _vz = new THREE.Quaternion(), ZZ = V3(0, 0, 1);
const scrAng = () => (VR.ang ?? screen.orientation?.angle ?? window.orientation ?? 0) * RAD;
function onOri(e) { if (e.beta == null && e.gamma == null) return; VR.has = true; VR.raw.setFromEuler(_ve.set((e.beta || 0) * RAD, (e.alpha || 0) * RAD, -(e.gamma || 0) * RAD, 'YXZ')).multiply(_vq).multiply(_vz.setFromAxisAngle(ZZ, -scrAng())); }
const heading = q => { const f = V3(0, 0, -1).applyQuaternion(q); return Math.atan2(f.x, -f.z); }, recenter = () => { VR.yaw0 = VR.has ? heading(VR.raw) : 0; C.az = -.62; C.el = .16; };
function headCam() {                                                         // tête du joueur dans le repère du bateau ; l'horizon reste vrai, c'est le pont qui bouge
  if (VR.has) { if (VR.yaw0 == null) recenter(); VR.q.setFromAxisAngle(UP, VR.yaw0 - S.psi).multiply(VR.raw); }
  else VR.q.setFromEuler(_ve.set(-(C.el - .16) * 1.4 - (VR.on ? .06 : 0), -S.psi - (C.az + .62), 0, 'YXZ'));
  cam.quaternion.copy(VR.q); cam.position.add(V3(0, .07, -.09).applyQuaternion(VR.q)).add(V3(0, -.07, 0)); const f = V3(0, 0, -1).applyQuaternion(VR.q); VR.yaw = wrap(Math.atan2(f.x, -f.z) - S.psi); VR.pit = Math.asin(clamp(f.y, -1, 1));
  if (VR.on) { cam.clearViewOffset(); cam.fov = 2 * Math.atan(TAN) / RAD; cam.aspect = 1; cam.updateProjectionMatrix(); }
}
// ----- rendu des deux yeux, puis déformation inverse de celle des lentilles -----
const TAN = 1.18, MM = .157, eyeC = new THREE.PerspectiveCamera(), vrRT = new THREE.WebGLRenderTarget(16, 16, { type: THREE.HalfFloatType, samples: 2 }), vrS = new THREE.Scene();
const vrM = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { t: { value: vrRT.texture }, s: { value: new THREE.Vector2() }, lx: { value: 31 } }, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy*2.,0.,1.);}',
  fragmentShader: `varying vec2 v;uniform sampler2D t;uniform vec2 s;uniform float lx;void main(){ vec2 p=(v-.5)*s;float e=step(0.,p.x);vec2 d=(p-vec2(mix(-lx,lx,e),0.))/39.;float r=dot(d,d);vec2 q=d*(1.+.2*r+.05*r*r)/${(2 * TAN).toFixed(3)}+.5;
   vec2 b=smoothstep(vec2(0.),vec2(.035),q)*smoothstep(vec2(0.),vec2(.035),1.-q); gl_FragColor=vec4(texture2D(t,vec2((clamp(q.x,.001,.999)+e)*.5,q.y)).rgb*b.x*b.y*step(1.2,abs(p.x)),1.); ${OUT} }` });
{ const q = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), vrM); q.frustumCulled = false; vrS.add(q); }
function drawVR(k) {
  const n = Math.round(clamp(Hh * pr * 1.2, 480, eco ? 760 : 1080)); if (vrRT.width !== n * 2) vrRT.setSize(n * 2, n); fN++; if (fN % 2) { sun.shadow.needsUpdate = true; R.shadowMap.needsUpdate = true; } else reflect(pose.y * .5); sailUni.uSV.value.copy(U.uSun.value).transformDirection(cam.matrixWorldInverse);
  eyeC.projectionMatrix.makePerspective(-TAN * .08, TAN * .08, TAN * .08, -TAN * .08, .08, 9000); eyeC.projectionMatrixInverse.copy(eyeC.projectionMatrix).invert(); eyeC.quaternion.copy(cam.quaternion); vrRT.scissorTest = true; R.setClearColor(0, 1);
  for (const e of [0, 1]) { eyeC.position.copy(cam.position).add(V3((e - .5) * .063, 0, 0).applyQuaternion(cam.quaternion)); vrRT.viewport.set(e * n, 0, n, n); vrRT.scissor.set(e * n, 0, n, n); R.setRenderTarget(vrRT); R.render(scene, eyeC); }
  R.setRenderTarget(null); const w = W * MM; vrM.uniforms.s.value.set(w, Hh * MM); vrM.uniforms.lx.value = Math.min(31, w * .25); R.render(vrS, tcam);
}
// ----- commandes au regard : fixer un panneau une seconde, ou toucher l'écran -----
const vrG = new THREE.Group(), lab = (w, h) => { const c = document.createElement('canvas'); c.width = 384; c.height = 384 * h / w | 0; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthTest: false, depthWrite: false, fog: false, toneMapped: false })); m.renderOrder = 50; m.userData = { c, t, s: '' }; vrG.add(m); return m; };
const paintLab = (m, txt, bg2, sub = '') => { const k = txt + bg2 + sub, u = m.userData; if (u.s === k) return; u.s = k; const g = u.c.getContext('2d'), w = u.c.width, h = u.c.height; g.clearRect(0, 0, w, h); g.fillStyle = bg2; g.beginPath(); g.roundRect(3, 3, w - 6, h - 6, 34); g.fill(); g.fillStyle = bg2 === '#f7f4ea' ? '#08242d' : '#f7f4ea'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `700 ${sub ? 62 : 58}px "Barlow Condensed","Arial Narrow",sans-serif`; g.fillText(txt, w / 2, sub ? h * .36 : h / 2, w - 36); if (sub) { g.font = '600 42px "Barlow Condensed","Arial Narrow",sans-serif'; g.fillText(sub, w / 2, h * .72, w - 36); } u.t.needsUpdate = true; };
const vrB = Array.from({ length: 6 }, () => lab(.325, .125)), vrI = lab(.62, .2), retR = new THREE.Mesh(new THREE.RingGeometry(.011, .0145, 28), new THREE.MeshBasicMaterial({ color: '#ffffff', depthTest: false, transparent: true, opacity: .75, fog: false, toneMapped: false })), retD = new THREE.Mesh(new THREE.CircleGeometry(.0145, 28), new THREE.MeshBasicMaterial({ color: '#f2452d', depthTest: false, transparent: true, fog: false, toneMapped: false })); retR.renderOrder = retD.renderOrder = 60; vrG.visible = retR.visible = retD.visible = false; scene.add(vrG, retR, retD);
const turn = d => { const s = Math.sign(S.twa) || 1; S.auto = wrap(S.auto + d); const t = wrap(E.twd - S.auto) / RAD; if (Math.abs(t) < 46) S.auto = wrap(E.twd - s * 46 * RAD); }, nextPost = () => { const L = ST.list, i = L.findIndex(p => p.id === (ST.id || 'barre')); goPost(L[(i + 1) % L.length].id); };
function vrItems() {
  const s = S.side, up = d => () => turn(d * 10 * RAD), rest = ST.list.length > 1 ? [['Autre poste', nextPost]] : [];
  if (ST.id && ST.rope) return [['Mollir', dt => haul(dt, 'mollir'), 1], ['Border', dt => haul(dt, 'winch', (ST.rope.load() < 950 * winK() ? 1 : -1) * dt * .9), 1], ...(O.bouts ? [[MOTS[tenue(ST.rope)][etat(ST.rope.k).f ? 0 : 1], () => basculer(ST.rope.k)]] : []), ...(ST.post.r.length > 1 ? [['Autre bout', () => { const r = ST.post.r; selRope(r[(r.indexOf(ST.rope.k) + 1) % r.length]); }]] : []), ...rest, ['Recentrer', recenter]];
  return [['10° à gauche', up(-1)], [Math.abs(S.twa) < Math.PI / 2 ? 'Virer de bord' : 'Empanner', () => { S.auto = wrap(E.twd + Math.sign(S.twa) * clamp(Math.abs(S.twa), 50 * RAD, 150 * RAD)); }], ['10° à droite', up(1)], ...rest, ['Recentrer', recenter]];
}
function vrMenu(dt, tap) {
  const L = vrItems(), n = L.length, show = VR.pit < -.12 || VR.sel >= 0; vrG.visible = true; vrG.position.copy(cam.position); vrG.rotation.set(0, -S.psi, 0); let near = -1, bd = .16; const el = -.5;
  vrB.forEach((m, i) => { m.visible = i < n && show; if (i >= n) return; const a = (i - (n - 1) / 2) * .295, d = 1.35; m.position.set(Math.sin(a) * Math.cos(el) * d, Math.sin(el) * d, -Math.cos(a) * Math.cos(el) * d); m.lookAt(vrG.localToWorld(V3())); const q = Math.hypot(wrap(VR.yaw - a) * .85, (VR.pit - el) * 1.35); if (show && q < bd) { bd = q; near = i; } });
  if (near !== VR.sel) { VR.sel = near; VR.dw = 0; } vrB.forEach((m, i) => i < n && paintLab(m, L[i][0], i === near ? '#f7f4ea' : 'rgba(8,36,45,.86)')); if (near >= 0) { if (L[near][2]) L[near][1](dt); else { VR.dw += dt / 1.1; if (VR.dw >= 1 || tap) { VR.dw = -.9; L[near][1](dt); } } } else if (tap) recenter();
  vrI.visible = show; vrI.position.set(0, Math.sin(-.29) * 1.4, -Math.cos(-.29) * 1.4); vrI.lookAt(vrG.localToWorld(V3())); const r = ST.rope; paintLab(vrI, ST.id && r ? r.n : `${allure(Math.abs(twa()))}, ${fr(kn(), 1)} nds`, 'rgba(8,36,45,.8)', ST.id && r ? `${fr(r.get() * 100)} %, ${r.load() > 1e5 ? 'bloquée' : fr(r.load() / 10) + ' daN'}` : `vent ${fr(S.tws * KN)} nds, gîte ${fr(Math.abs(S.phi / RAD))}°`);
  const f = V3(0, 0, -1.2).applyQuaternion(cam.quaternion).add(cam.position); for (const m of [retR, retD]) { m.visible = show || m === retR; m.position.copy(f); m.quaternion.copy(cam.quaternion); } const k = near >= 0 && !L[near][2] ? clamp(VR.dw, 0, 1) : near >= 0 ? .6 : 0; retD.scale.setScalar(Math.max(.001, k)); retD.visible = k > 0;
}
let vrTap = false;
// ----- entrée et sortie -----
const APP = !!window.Capacitor?.isNativePlatform?.(), orienter = async o => { const p = window.Capacitor?.Plugins?.ScreenOrientation; if (APP && p) return o ? p.lock({ orientation: o }) : p.unlock(); if (o) await screen.orientation?.lock?.(o); };   // application Android ou simple page web
const vrSay = t => { $('vrs').textContent = t; };
async function askMotion() {
  addEventListener('deviceorientation', onOri); const wait = ms => new Promise(r => setTimeout(r, ms)); let ios = null; try { ios = window.DeviceOrientationEvent?.requestPermission?.(); } catch (e) {} vrSay('Lecture des capteurs…'); try { await ios; } catch (e) {} await wait(700); if (VR.has) return true;
  try { const p = await Promise.race([window.claude?.use?.('permissions'), wait(5000)]); if (p) { const st = await p.state?.('motion'); if (st !== 'unavailable') { vrSay('Autorise l’accès aux mouvements, la page va se recharger, puis appuie de nouveau.'); await p.request(['motion']); } } } catch (e) {} await wait(1200); return VR.has;
}
async function vrStart(mode, force) {
  VR.mode = mode; if (!force && !VR.has && !await askMotion()) { vrSay(APP ? 'Aucun capteur d’orientation trouvé sur ce téléphone.' : 'Les capteurs ne répondent pas ici. L’app Claude les bloque : copie le lien de cette page dans Chrome ou Safari, puis reviens sur ce bouton.'); $('vrf').hidden = false; return; }
  vrSay(''); $('vrf').hidden = true; $('vr').hidden = true; if (mode === 'duo') { try { if (!APP) await document.documentElement.requestFullscreen?.({ navigationUI: 'hide' }); await orienter('landscape'); } catch (e) {} try { VR.wl = await navigator.wakeLock?.request('screen'); } catch (e) {} }
  if (G.mode !== 'free') free(false); O.cam = 1; VR.yaw0 = null; C.az = -.62; C.el = .16; if (mode === 'duo') { goPost('barre'); S.sl.forEach(s => s.man = false); S.auto = S.psi; VR.on = true; VR.gyro = false; document.body.classList.add('vr'); vrTurn(); } else { VR.gyro = true; posts(); say('Bouge le téléphone pour regarder autour de toi.', 'ok', 4); }
}
function vrStop() { if (!VR.on) return; VR.on = false; document.body.classList.remove('vr'); vrG.visible = retR.visible = retD.visible = false; orienter(null)?.catch?.(() => {}); try { VR.wl?.release(); document.fullscreenElement && document.exitFullscreen(); } catch (e) {} S.auto = null; goPost('barre'); S.auto = null; ST.pil = false; man('gv'); C.init = false; size(); chips(); }
const vrTurn = () => { $('vrt').hidden = !(VR.on && innerWidth < innerHeight); };
$('bvr').onclick = () => { $('vrs').textContent = ''; $('vrf').hidden = true; $('home').hidden = true; $('vr').hidden = false; }; $('vrb').onclick = () => { $('vr').hidden = true; if (G.mode === 'home') $('home').hidden = false; }; $('vr1').onclick = () => vrStart('duo'); $('vr2').onclick = () => vrStart('gyro'); $('vrf').onclick = () => vrStart(VR.mode, true); $('vrx').onclick = vrStop;
addEventListener('resize', vrTurn); document.addEventListener('fullscreenchange', () => { if (!document.fullscreenElement && VR.on && VR.fs) vrStop(); VR.fs = !!document.fullscreenElement; });
cv.addEventListener('pointerup', e => { if (VR.on && !(VR.pd && Math.hypot(e.clientX - VR.pd[0], e.clientY - VR.pd[1]) > 10)) vrTap = true; }); cv.addEventListener('pointerdown', e => { VR.pd = [e.clientX, e.clientY]; });
