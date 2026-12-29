// ===== Feux : rythmes des balises, feux de navigation, corne =====
// Rythme : couleur, période en secondes, allumages [début, fin, couleur]. Le même tableau sert aux dessins du permis et à la mer, la nuit.
const FCOL = { r: '#ff3b28', v: '#1fd17a', b: '#fff6dc', j: '#ffc62b', u: '#4d8dff' }, vite = (n, pas = 1) => Array.from({ length: n }, (_, i) => [i * pas, i * pas + .35 * pas]);
const RYT = { bab: ['r', 4, [[0, 1]]], tri: ['v', 4, [[0, 1]]], cN: ['b', 1, vite(1)], cE: ['b', 10, vite(3)], cS: ['b', 15, [...vite(6), [6.4, 8.4]]], cW: ['b', 15, vite(9)], dan: ['b', 5, [[0, .5], [1.2, 1.7]]], sai: ['b', 10, [[0, 2.5]]], spe: ['j', 4, [[0, 1]]], pbt: ['r', 10, [[0, .7], [1.5, 2.2], [4.8, 5.5]]], ptb: ['v', 10, [[0, .7], [1.5, 2.2], [4.8, 5.5]]], epa: ['u', 3, [[0, 1], [1.5, 2.5, 'j']]], phare: ['b', 10, [[0, .6], [2.2, 2.8]]], veuves: ['b', 20, [[0, .5], [3, 3.5], [6, 6.5]]], corbeau: ['b', 5, [[0, .6]]], pointe: ['b', 25, [[0, .5], [3, 3.5], [6, 6.5], [9, 9.5]]], sud: ['b', 4, [[0, 2]]], grande: ['b', 6, [[0, .4], [1.5, 1.9]]] };
const allume = (k, t) => { const [c, T0, on] = RYT[k], u = t % T0, e = on.find(q => u >= q[0] && u < q[1]); return e ? e[2] || c : null; };

// Feux d'un navire vus sous un angle : ang = direction de l'observateur par rapport à son étrave, en degrés, positif à tribord.
const feuxDe = (a, ang) => { if (a.et) return feuxEtat(a, ang); const o = [], b = Math.abs(ang), h = a.big ? 19 : a.motor ? 3.6 : 0; if (a.motor && b < 112.5) { o.push(['b', 0, h, a.big ? -9 : -.4]); if (a.L >= 50) o.push(['b', 0, h + 5, 12]); } if (ang > -1 && ang < 112.5) o.push(['v', a.b * .8, a.big ? 9 : 1.6, -a.L * .3]); if (ang < 1 && ang > -112.5) o.push(['r', -a.b * .8, a.big ? 9 : 1.6, -a.L * .3]); if (b > 112.5) o.push(['b', 0, a.big ? 7 : 1.3, a.L * .46]); return o; };
const NFE = 128, fG = new THREE.BufferGeometry(), fP = new Float32Array(NFE * 3), fC = new Float32Array(NFE * 3), fS = new Float32Array(NFE);
for (const [n, a, k] of [['position', fP, 3], ['color', fC, 3], ['s', fS, 1]]) fG.setAttribute(n, new THREE.BufferAttribute(a, k).setUsage(THREE.DynamicDrawUsage));
const fM = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { h: { value: 700 }, f: { value: .0005 }, z: { value: 1 } }, vertexShader: 'attribute vec3 color;attribute float s;varying vec3 vc;uniform float h,f,z;void main(){vec4 p=modelViewMatrix*vec4(position,1.);float d=-p.z;vc=color*exp(-pow(d*f*(s>2.?.3:s>1.5?.55:1.),1.4)*.8);gl_PointSize=clamp(h*s*z*(.018+.5/max(d,4.)),3.,h*.13);p.xyz*=1.-min(.5,(s>1.2?2.6:1.3)/d);gl_Position=projectionMatrix*p;}', fragmentShader: `varying vec3 vc;void main(){float d=length(gl_PointCoord-.5)*2.;float g=pow(max(0.,1.-d),2.2)*.8+smoothstep(.24,.08,d)*1.5;gl_FragColor=vec4(vc*g+vec3(smoothstep(.14,.0,d)*.5)*vc,g);${OUT}}` });
// Le point avance d'un ou deux mètres vers l'œil : sinon la lanterne, qui est modélisée, cache sa propre lumière.
const feuxM = new THREE.Points(fG, fM); feuxM.frustumCulled = false; feuxM.visible = false; feuxM.layers.enable(1); scene.add(feuxM);
const PHARE_Y = H(ISL.x, ISL.z) + 30.1, FCT = Object.fromEntries(Object.entries(FCOL).map(([k, c]) => [k, new THREE.Color(c)])), MK = { bab: 'bab', tri: 'tri', cardN: 'cN', cardW: 'cW', cardS: 'cS', cardE: 'cE', dan: 'dan', sai: 'sai', spe: 'spe', pbt: 'pbt', ptb: 'ptb', epa: 'epa' };
function majFeux(t) {
  majMarques(); const sg = feuxSignaux(t);
  feuxM.visible = O.amb === 'nuit' || O.amb === 'brume'; if (!feuxM.visible) return; let n = 0; fM.uniforms.h.value = sprM.uniforms.h.value; fM.uniforms.f.value = scene.fog.density; fM.uniforms.z.value = cam.fov < 20 ? 3.2 : 1.6;
  const pt = (x, y, z, c, s) => { if (n >= NFE || !c) return; fP.set([x, y, z], n * 3); const k = FCT[c]; fC.set([k.r, k.g, k.b], n * 3); fS[n++] = s; };
  for (const f of floats) if ((!MR || !f.mk) && MK[f.type] && (f.mk ? Math.hypot(f.x - S.x, f.z - S.z) < 6500 : f.m.visible)) pt(f.x, f.m.position.y + HF[f.type], f.z, allume(MK[f.type], t + f.i * .7), 1);
  for (const [p, c] of sg) pt(p.x, p.y, p.z, c, 1.5); if (MR) feuxReels(t, pt);
  const m = E.mar; if (!MR) { pt(ISL.x, PHARE_Y - m, ISL.z, allume('phare', t), 2.6); pt(571, 8.9 - m, -19, allume('bab', t + 1), 1.3); pt(571, 8.9 - m, 19, allume('tri', t + 1), 1.3); for (const p of PHARES) pt(p.x, p.y - m, p.z, allume(p.ry, t + p.h), 2.6); for (const o of HAVRES.slice(1)) for (const s of [-1, 1]) { const [x, z] = monde(o, -o.hx - 1, s * (o.ent + 3)); if (Math.hypot(x - S.x, z - S.z) < 9000) pt(x, 8 - m, z, allume(s < 0 ? 'bab' : 'tri', t + o.hx), 1.3); } }
  const nav = (a, y) => { const ang = wrap(Math.atan2(cam.position.x - a.x, -(cam.position.z - a.z)) - a.psi) / RAD, sn = Math.sin(a.psi), cs = Math.cos(a.psi); for (const [c, x, h, z] of feuxDe(a, ang)) pt(a.x + x * cs - z * sn, y + h, a.z + x * sn + z * cs, c, a.big || a.L > 40 ? 1.3 : 1); };
  for (const a of AIS) nav(a, a.y || 0); if (O.cam !== 1 && (!BD.on || BD.dj.feux && sousV())) nav({ x: S.x, z: S.z, psi: S.psi, L: B.L, b: B.b, motor: S.on }, pose.y);
  fG.setDrawRange(0, n); for (const k of ['position', 'color', 's']) fG.attributes[k].needsUpdate = true;
}

// ----- corne et cloche : un son bref dure 1 s, un son prolongé 4 s -----
let sonC; const dureeSon = m => m === 'cloche' ? 5 : [...m].reduce((s, c) => s + (c === '=' ? 8 : c === '-' ? 4 : 1) + .8, 0);
function corne(m, vol = .5, f = 155) {
  try {
    sonC ||= new (window.AudioContext || window.webkitAudioContext)(); sonC.resume(); let t = sonC.currentTime + .05; const note = (fr0, d, v, ty) => { const o = sonC.createOscillator(), g = sonC.createGain(), l = sonC.createBiquadFilter(); o.type = ty; o.frequency.value = fr0; l.type = 'lowpass'; l.frequency.value = 900; g.gain.setValueAtTime(0, t); o.connect(l).connect(g).connect(sonC.destination); if (ty === 'sine') { g.gain.linearRampToValueAtTime(v, t + .005); g.gain.exponentialRampToValueAtTime(.001, t + d); } else { g.gain.linearRampToValueAtTime(v, t + .09); g.gain.setValueAtTime(v, t + d - .12); g.gain.linearRampToValueAtTime(0, t + d); } o.start(t); o.stop(t + d + .02); };
    if (m === 'cloche') for (let i = 0; i < 12; i++) { note(880, .7, vol * .5, 'sine'); note(2217, .4, vol * .22, 'sine'); t += .42; } else for (const c of m) { const d = c === '=' ? 8 : c === '-' ? 4 : 1; note(f, d, vol * .3, 'sawtooth'); note(f * 1.26, d, vol * .22, 'sawtooth'); t += d + .8; }
  } catch (e) {}
}
