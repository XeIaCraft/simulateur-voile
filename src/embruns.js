// ===== L'eau qui vole : gerbes de la coque dans la vague, embruns portés par le vent, pont mouillé =====
// Chaque goutte du tableau `spr` est un petit nuage d'eau : p place, v vitesse, l vie (1 à 0), d durée, t taille au départ, m part de brume (0 grosses gouttes, 1 brouillard).
const NP = 170, spr = Array.from({ length: NP }, () => ({ l: 0, d: 1, t: .1, m: 0, g: 0, v: V3(), p: V3() })), MOUIL = { m: 0, choc: 0, tp: 0, sec: 0, y: 0, vy: 0 }; let spi = 0; const sauP = [0, 0];
// Quatre éclaboussures dessinées goutte à goutte. R : les gouttes, V : la brume autour, B : l'ordre dans lequel les gouttes se séparent et tombent.
const goutteT = (() => {
  const N = 256, a = (s => () => (s = (s * 16807) % 2147483647) / 2147483647)(991), g2 = () => (a() + a() + a() - 1.5) / 1.5, t = canvasTex(N * 2, N * 2, c => {
    c.fillStyle = '#000'; c.fillRect(0, 0, N * 2, N * 2); c.globalCompositeOperation = 'lighter';
    for (let q = 0; q < 4; q++) {
      c.save(); c.beginPath(); c.rect(q % 2 * N, (q >> 1) * N, N, N); c.clip(); c.translate((q % 2 + .5) * N, ((q >> 1) + .5) * N);
      for (let i = 0; i < 26; i++) { const x = g2() * 46, y = g2() * 58, r = 22 + a() * 34, s = c.createRadialGradient(x, y, 0, x, y, r); s.addColorStop(0, 'rgba(0,255,0,.12)'); s.addColorStop(1, 'rgba(0,255,0,0)'); c.fillStyle = s; c.fillRect(x - r, y - r, r * 2, r * 2); }
      const D = []; for (let i = 0; i < 1150; i++) { const x = g2() * 84, y = g2() * 104 + 6, d = Math.hypot(x, y) / 100, r = .42 + 1.55 * a() ** 5; if (Math.abs(x) > 122 || Math.abs(y) > 122) continue; D.push([x, y]); c.fillStyle = `rgba(255,0,${Math.round(255 * clamp(.12 + .55 * d + .4 * (a() - .4) + r * .10, 0, 1))},${.55 + .45 * a()})`; c.beginPath(); c.ellipse(x, y, r, r * (1.2 + a() * 1.8), 0, 0, 7); c.fill(); }
      for (let i = 0; i < D.length; i += 3) for (let k = 1; k < 4; k++) { const [x, y] = D[i], [u, v] = D[(i + k * 37) % D.length], d = Math.hypot(u - x, v - y); if (d > 15 || Math.hypot(x, y) > 62) continue; c.strokeStyle = `rgba(210,0,30,.55)`; c.lineWidth = .5 + a() * .8; c.beginPath(); c.moveTo(x, y); c.lineTo(u, v); c.stroke(); }
      c.restore();
    }
  }); t.colorSpace = THREE.NoColorSpace; return t;
})();
const sprG = new THREE.InstancedBufferGeometry(), sprP = new Float32Array(NP * 4), sprV = new Float32Array(NP * 4), sprS = new Float32Array(NP * 2); sprG.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); sprG.setIndex([0, 1, 2, 0, 2, 3]); for (const [n, a, k] of [['aP', sprP, 4], ['aV', sprV, 4], ['aS', sprS, 2]]) sprG.setAttribute(n, new THREE.InstancedBufferAttribute(a, k)); sprG.instanceCount = 0;
const sprM = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { ...U, uG: { value: goutteT }, h: { value: 700 } },
  vertexShader: `attribute vec4 aP,aV;attribute vec2 aS;varying vec2 vU;varying vec3 vA,vW;
  void main(){ vec4 p=viewMatrix*vec4(aP.xyz,1.); vec2 d=(viewMatrix*vec4(aV.xyz,0.)).xy; float L=length(d); d=L>.2?d/L:vec2(0.,1.); float s=fract(aS.x*7.31)<.5?-1.:1.,e=1.+min(1.2,L*.07);
   p.xy+=(d*position.y*e+vec2(d.y,-d.x)*position.x*s)*aP.w; vec2 c=vec2(fract(aS.x*4.)<.5?0.:.5,fract(aS.x*2.)<.5?0.:.5); vU=c+(position.xy*.5+.5)*.5; vA=vec3(aV.w,aS.y,smoothstep(.12,.75,-p.z)*(1.-smoothstep(60.,110.,-p.z))); vW=(vec4(aP.xyz,1.)).xyz-cameraPosition; gl_Position=projectionMatrix*p; }`,
  fragmentShader: `varying vec2 vU;varying vec3 vA,vW;uniform sampler2D uG;uniform vec3 uSun,uSunC,uHor,uZen;
  void main(){ vec3 t=texture2D(uG,vU).rgb; float age=1.-vA.x,g=t.r*smoothstep(age*1.05-.22,age*1.05+.06,t.b+.08),a=g*mix(.95,.45,vA.y)*smoothstep(0.,.16,vA.x)+t.g*mix(.30,.85,vA.y)*vA.x; a*=vA.z; if(a<.008) discard;
   float f=pow(max(dot(normalize(vW),uSun),0.),7.); gl_FragColor=vec4(uHor*.62+uZen*.22+uSunC*(.20+.9*f),min(a,.95)); ${OUT} }` });
const sprO = new THREE.Mesh(sprG, sprM); sprO.frustumCulled = false; sprO.renderOrder = 4; scene.add(sprO);
function goutte(p, v, t, d, m) { const s = spr[spi++ % NP]; s.l = 1; s.d = d; s.t = t; s.m = m; s.g = Math.random(); s.p.copy(p); s.v.copy(v); return s; }
// Là où la coque rencontre l'eau : [x, z, hauteur du livet, part d'étrave].
const LEAU = { id: '', L: [] }; function ligneEau() {
  if (LEAU.id === B.id) return LEAU.L; const L = []; for (const t of [.985, .93, .85, .74, .6, .42]) { const h = coqueB(B, t), z = B.zs - B.L * t, y = sheerB(B, t), k = smooth(.55, .95, t); if (B.multi && !B.multi.tri) for (const c of [-1, 1]) for (const s of [-1, 1]) L.push({ x: c * B.multi.x + s * h, n: s, z, y, k, h0: null }); else for (const s of [-1, 1]) L.push({ x: s * h, n: s, z, y, k, h0: null }); }
  if (B.multi?.tri) for (const t of [.95, .8]) for (const s of [-1, 1]) L.push({ x: s * B.multi.x, n: s, z: B.zs - B.L * t, y: .9, k: .8, h0: null }); LEAU.id = B.id; return LEAU.L = L;
}
const _gp = new THREE.Vector3(), _gv = new THREE.Vector3(), _gi = new THREE.Matrix4(), _gq = new THREE.Vector3();
function updSpray(dt) {
  const M = boat.matrixWorld, sn = Math.sin(S.psi), cs = Math.cos(S.psi), R_ = Math.random, wx = -Math.sin(E.twd) * S.tws, wz = Math.cos(E.twd) * S.tws, g8 = clamp(B.L / 10, .45, 1.5), vite = dt > 0 && dt < .2 && !(BD.on && TPS.k > 1) && !S.cap; let gros = 0;
  // Un saut de position (retour dans l'application, temps accéléré) n'est pas une vague : on repart de zéro.
  const sau = !vite || Math.hypot(S.x - sauP[0], S.z - sauP[1]) > 1 + 25 * dt; sauP[0] = S.x; sauP[1] = S.z; if (sau) for (const q of ligneEau()) q.h0 = null;
  if (vite) for (const q of ligneEau()) {
    const gi = clamp(S.phi * q.n, -.9, .9), p = _gp.set(q.x * (gi < 0 ? 1 + gi * .55 : 1.04), .1, q.z).applyMatrix4(M), w = seaY(p.x, p.z, pose.k), h = w - p.y - Math.sin(gi) * Math.abs(q.x) * .9, mt = q.h0 == null ? 0 : (h - q.h0) / dt; q.h0 = h; if (h < -.5 || h > q.y + .9 || Math.abs(mt) > 9) continue;
    // Vitesse à laquelle l'eau monte le long du bordé, plus ce que l'étrave pousse en avançant.
    const c = clamp(mt, -4, 6) + Math.abs(S.u) * (.05 + .15 * q.k) - .86 * lerp(.55, 1, smooth(4, 9, B.L)), plan = q.k > .8 ? Math.max(0, S.u - 2.9 * Math.sqrt(B.L / 6.2)) * .1 : 0, F = Math.max(0, c) + plan; if (F <= .02) continue; if (q.k > .3) gros = Math.max(gros, c); const n = Math.min(4, (F * F * 90 + F * 22) * dt * (BUD.k < .75 ? .6 : 1) * (.5 + .5 * q.k)), v = Math.sqrt(F);
    for (let i = Math.floor(n + R_()); i > 0; i--) { p.y = w + .04; const o = (.6 + 2.4 * R_()) * v, u = (1.6 + 6.2 * R_() ** 1.3) * v * (.35 + .65 * q.k), br = R_() < .38, zz = (R_() - .5) * B.L * .07; _gv.set(cs * q.n * o + sn * S.u * .8, u, sn * q.n * o - cs * S.u * .8); goutte(_gq.set(p.x - sn * zz, p.y, p.z + cs * zz), _gv, (br ? .28 + .5 * R_() * v : .16 + .40 * R_() * v) * g8, .9 + .9 * R_() * v, br ? .9 : .1 + .2 * R_()); }
  }
  // Le foil fend l'eau : une gerbe fine et continue sous le vent.
  if (vite && B.quille && S.vole > .06 && S.u > 5) { const f = -S.side; for (let i = R_() < dt * 26 ? 1 : 0; i--;) { const p = _gp.set(f * (B.b + 1.1 + R_() * .7), 0, B.zs - B.L * .53).applyMatrix4(M); p.y = seaY(p.x, p.z, pose.k) + .05; goutte(p, _gv.set(cs * f * 1.4 * R_() + sn * S.u * .35, 1 + 2.2 * R_(), sn * f * 1.4 * R_() - cs * S.u * .35), .3 + .3 * R_(), .7 + .4 * R_(), .5); } }
  if (gros > 1.05 && (MOUIL.tp -= dt) < 0) { MOUIL.tp = .9 + R_(); paquet(gros); } else MOUIL.tp -= dt;
  _gi.copy(M).invert(); let n = 0, mouille = 0; const bas = pose.y - 1.2;
  for (const s of spr) {
    if (s.l <= 0) continue; s.l -= dt / s.d; const age = 1 - s.l, k = lerp(1.1, 4.2, s.m) * dt, y8 = clamp(.55 + s.p.y * .07, .5, 1); s.v.y -= 9.81 * dt * lerp(.95, .3, s.m); s.v.x += (wx * y8 - s.v.x) * Math.min(1, k); s.v.z += (wz * y8 - s.v.z) * Math.min(1, k); s.v.y -= s.v.y * Math.min(1, k * .5); s.p.addScaledVector(s.v, dt); if (s.l <= 0 || s.p.y < bas) { s.l = 0; continue; }
    if (s.v.y < 0) { const q = _gp.copy(s.p).applyMatrix4(_gi), t = (B.zs - q.z) / B.L; if (t > 0 && t < 1 && Math.abs(q.x) < halfB(B, t)) { const y = surfY(B, q.x, q.z); if (q.y < y + .05 && q.y > y - .7) { mouille += s.t; if (BD.on && Math.abs(q.x) < .42 && q.z > 1.0 && q.z < 2.3) entrerEau(s.t * s.t * 7 * trouDes()); s.l = Math.min(s.l, .12); s.v.multiplyScalar(.1); } } }
    const o = n * 4; sprP[o] = s.p.x; sprP[o + 1] = s.p.y; sprP[o + 2] = s.p.z; sprP[o + 3] = s.t * (.7 + 2.3 * age ** .8); sprV[o] = s.v.x; sprV[o + 1] = s.v.y; sprV[o + 2] = s.v.z; sprV[o + 3] = Math.max(0, s.l); sprS[n * 2] = s.g; sprS[n * 2 + 1] = s.m; n++;
  }
  sprG.instanceCount = n; sprO.visible = n > 0; if (n) for (const a of ['aP', 'aV', 'aS']) sprG.attributes[a].needsUpdate = true;
  // Le pont se mouille d'un coup et sèche lentement, plus vite au soleil et au vent. Le livet dans l'eau, tout ruisselle.
  const pl = BD.on ? MET.pluie : 0, livet = Math.abs(S.phi) > .5 && !S.cap ? dt * .25 : 0, sec = (.0022 + .0065 * clamp(U.uSunC.value.y, 0, 1) * smooth(.05, .5, U.uSun.value.y) + .0006 * S.aws) * (1 - smooth(0, .15, pl));
  MOUIL.m = clamp(MOUIL.m + mouille * .010 / g8 + pl * dt * .12 + livet - sec * dt, 0, 1); if (S.cap) MOUIL.m = 1; uMouil.value = MOUIL.m; uMouT.value = E.t % 1000; MOUIL.choc *= Math.exp(-dt * 5);
}
// Un paquet de mer : la coque tape, le bateau ralentit, tout tremble.
function paquet(f) {
  secousse(f); MOUIL.choc = Math.min(1, (f - .8) * .5); MOUIL.vy -= 1.6 * MOUIL.choc; if (BD.on && f > 1.5) entrerEau((f - 1.4) * 22 * trouDes() * Math.random(), 'Une gerbe entre par la descente et dévale l’échelle.'); if (BD.on && B.L < 30) S.u *= 1 - Math.min(.10, (f - 1) * .045); if (!ac || !O.sound) return; const n = ac.currentTime, h = Math.random, v = clamp((f - .8) * .28, .04, .6) * (CAB.ded ? 1.5 : 1);
  if (!pB) return; const bruitE = (f0, f1, q, d, g, ret) => { const s = ac.createBufferSource(), l = ac.createBiquadFilter(), e = ac.createGain(); s.buffer = pB.b; l.type = q ? 'bandpass' : 'lowpass'; if (q) l.Q.value = q; l.frequency.setValueAtTime(f0, n + ret); l.frequency.exponentialRampToValueAtTime(f1, n + ret + d); e.gain.setValueAtTime(1e-4, n + ret); e.gain.exponentialRampToValueAtTime(g, n + ret + .025); e.gain.exponentialRampToValueAtTime(1e-4, n + ret + d); s.connect(l).connect(e).connect(ac.destination); s.start(n + ret, h() * .4, d + .05); };
  bruitE(CAB.ded ? 170 : 260, 60, 0, .34, v * 1.6, 0); if (!CAB.ded) bruitE(1900 + 900 * h(), 700, .7, .85 + .5 * h(), v * .42, .10 + .15 * h());   // le coup sourd, puis l'eau qui retombe
}
