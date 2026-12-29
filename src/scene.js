// ===== Base du rendu =====
const $ = i => document.getElementById(i), V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), fr = (n, d = 0) => n.toFixed(d).replace('.', ',');
const calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const AMB = {
  dore: { n: 'Fin de journée', az: -109, el: 10, sun: [1, .62, .3], si: 3.4, hor: [.86, .62, .43], zen: [.13, .25, .45], deep: [.006, .034, .046], scat: [.03, .13, .12], cov: .5, cl: [[.42, .36, .42], [1.25, .8, .52]], ws: 12, ex: .92, fog: .0002 },
  clair: { n: 'Grand soleil', az: 28, el: 40, sun: [1, .95, .86], si: 3.7, hor: [.56, .74, .88], zen: [.055, .2, .5], deep: [.004, .042, .068], scat: [.015, .19, .2], cov: .56, cl: [[.6, .68, .78], [1.15, 1.13, 1.1]], ws: 11, ex: .86, fog: .00013 },
  gros: { n: 'Gros temps', az: -128, el: 24, sun: [.8, .85, .88], si: 1.5, hor: [.5, .56, .58], zen: [.17, .22, .26], deep: [.008, .035, .04], scat: [.04, .15, .14], cov: .33, cl: [[.2, .235, .26], [.62, .66, .67]], ws: 23, ex: .95, fog: .0004 },
  brume: { n: 'Brume', az: 40, el: 34, sun: [.95, .97, 1], si: 1, hor: [.6, .645, .665], zen: [.55, .6, .63], deep: [.02, .05, .056], scat: [.05, .13, .13], cov: .3, cl: [[.58, .62, .64], [.68, .72, .74]], ws: 6, ex: .92, fog: .0105 },
  nuit: { n: 'Clair de lune', az: -106, el: 19, sun: [.6, .74, 1], si: .75, hor: [.045, .075, .12], zen: [.006, .013, .032], deep: [.001, .006, .012], scat: [.002, .014, .02], cov: .52, cl: [[.02, .028, .045], [.12, .15, .2]], ws: 10, ex: 1.25, fog: .0002 },
};
const O = { amb: 'dore', guide: true, wind: true, coach: true, tiller: true, sound: false, real: false, realU: false, mini: false, traffic: true, gps: true, bouts: true, exa: false, cam: 0, boat: 'quillard' };
const cv = $('c'), R = new THREE.WebGLRenderer({ canvas: cv, antialias: true, powerPreference: 'high-performance' });
R.toneMapping = THREE.ACESFilmicToneMapping; R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap; R.shadowMap.autoUpdate = false;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(50, 1, .15, 20000); scene.fog = new THREE.FogExp2(0xffffff, .0004);
let pr = Math.min(devicePixelRatio || 1, 1.75), fN = 0, eco = 0;
const sun = new THREE.DirectionalLight(0xffffff, 3); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.layers.enable(1); scene.add(sun, sun.target);

// ----- textures calculées -----
const rnd = (s => () => (s = (s * 16807) % 2147483647) / 2147483647)(4242), TS = 256;
const mk = d => { const t = new THREE.DataTexture(d, TS, TS, THREE.RGBAFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t; };
const texNoise = (() => {                                                    // R : nuages (fbm), G : dentelle d'écume (cellules)
  const d = new Uint8Array(TS * TS * 4), lat = []; for (let i = 0; i < 4096; i++) lat.push(rnd());
  const vn = (x, y, p) => { const X = x * p, Y = y * p, i = X | 0, j = Y | 0, s = (t => t * t * (3 - 2 * t)), u = s(X - i), v = s(Y - j), q = (a, b) => lat[((b % p) * 61 + (a % p) * 17 + p * 7) & 4095]; return lerp(lerp(q(i, j), q(i + 1, j), u), lerp(q(i, j + 1), q(i + 1, j + 1), u), v); };
  const pts = p => { const a = []; for (let i = 0; i < p * p; i++) a.push([rnd(), rnd()]); return a; }, P1 = pts(9), P2 = pts(21);
  const cell = (x, y, p, A) => { const X = x * p, Y = y * p, i = X | 0, j = Y | 0; let a = 9, b = 9; for (let m = -1; m < 2; m++) for (let n = -1; n < 2; n++) { const q = A[((j + n + p) % p) * p + (i + m + p) % p], e = Math.hypot(i + m + q[0] - X, j + n + q[1] - Y); if (e < a) { b = a; a = e; } else if (e < b) b = e; } return b - a; };
  for (let y = 0, o = 0; y < TS; y++) for (let x = 0; x < TS; x++, o += 4) { const u = x / TS, v = y / TS, wx = (u + .03 * vn(u, v, 8)) % 1, wy = (v + .03 * vn(v, u, 8)) % 1; d[o] = 255 * clamp((vn(u, v, 4) * .48 + vn(u, v, 8) * .27 + vn(u, v, 16) * .16 + vn(u, v, 32) * .09 - .5) * 1.9 + .5, 0, 1); d[o + 1] = 255 * clamp(1 - Math.min(cell(wx, wy, 9, P1) * 2.1, cell(wx, wy, 21, P2) * 2.6), 0, 1); d[o + 2] = 255 * vn(u, v, 48); d[o + 3] = 255; } return mk(d);
})();
const DM = { x: -900, z: -1000, s: 2000 }, texDepth = (() => { const d = new Uint8Array(TS * TS * 4); for (let j = 0, o = 0; j < TS; j++) for (let i = 0; i < TS; i++, o += 4) { const h = H(DM.x + (i + .5) / TS * DM.s, DM.z + (j + .5) / TS * DM.s); d[o] = clamp((4 - h) / 20 * 255, 0, 255); d[o + 1] = 255 * inPort(DM.x + (i + .5) / TS * DM.s, DM.z + (j + .5) / TS * DM.s); d[o + 3] = 255; } const t = new THREE.DataTexture(d, TS, TS, THREE.RGBAFormat); t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true; return t; })();

// ----- ciel -----
// Le soleil dans une surface très lisse dépasse ce que la photo des reflets sait garder : l'infini gagnait ensuite tout l'éclairage, et l'image devenait noire.
THREE.ShaderChunk.opaque_fragment = 'outgoingLight=vec3(isnan(outgoingLight.r)?0.:min(outgoingLight.r,200.),isnan(outgoingLight.g)?0.:min(outgoingLight.g,200.),isnan(outgoingLight.b)?0.:min(outgoingLight.b,200.));\n' + THREE.ShaderChunk.opaque_fragment;
const SKY = `
uniform vec3 uSun,uSunC,uHor,uZen,uCl0,uCl1; uniform float uCov,uCT; uniform sampler2D uNoise;
vec3 skyBase(vec3 d){ float y=max(d.y,0.); vec3 c=mix(uHor,uZen,1.-exp(-y*3.4)); float s=max(dot(d,uSun),0.),low=.45+.9*exp(-y*5.);
  return c+uSunC*(pow(s,4.)*.09+pow(s,34.)*.2)*low; }
float cn(vec2 p){ return texture2D(uNoise,p).r*.6+texture2D(uNoise,p*2.7+.31).r*.27+texture2D(uNoise,p*7.3+.7).r*.13; }
vec3 clouds(vec3 c,vec3 d,float hq){ float y=max(d.y,0.)+.09; vec2 p=d.xz/y*.13+vec2(uCT,uCT*.4); float n=cn(p),a=smoothstep(uCov,uCov+.2,n)*smoothstep(.0,.16,d.y);
  float lit=hq>.5?clamp(.5+(n-cn(p+normalize(uSun.xz+1e-4)*.012))*7.,0.,1.):.6; lit*=1.-.45*smoothstep(uCov+.1,uCov+.42,n);
  float s=pow(max(dot(d,uSun),0.),9.); return mix(c,mix(uCl0,uCl1,lit)+uSunC*s*.35*(1.-a*.6),a*.93); }`;
const U = { uSun: { value: V3(0, 1, 0) }, uSunC: { value: V3() }, uHor: { value: V3() }, uZen: { value: V3() }, uCl0: { value: V3() }, uCl1: { value: V3() }, uCov: { value: .5 }, uCT: { value: 0 }, uNoise: { value: texNoise } };
const OUT = '\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n';
const skyM = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, depthTest: false, uniforms: { ...U, uDisk: { value: 1 }, uStar: { value: 0 }, uEnv: { value: 0 }, uSea: { value: V3() } },
  vertexShader: 'varying vec3 vD;void main(){vD=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader: SKY + `varying vec3 vD;uniform float uDisk,uStar,uEnv;uniform vec3 uSea;
  void main(){ vec3 d=normalize(vD),c=skyBase(d);
   if(uStar>0.){ vec3 q=floor(d*170.); float h=fract(sin(dot(q,vec3(12.98,78.23,37.7)))*43758.5); vec3 f=fract(d*170.)-.5; c+=uStar*step(.9965,h)*smoothstep(.42,.0,length(f))*smoothstep(.02,.3,d.y)*(.4+fract(h*911.)); }
   float s=dot(d,uSun); c+=uDisk*uSunC*(smoothstep(.99972,.9999,s)*16.+pow(max(s,0.),900.)*1.6);
   c=clouds(c,d,1.); if(d.y<0.)c=uEnv>.5?mix(uHor*.55,uSea,smoothstep(0.,.35,-d.y)):mix(c,uHor,min(1.,-d.y*8.)); gl_FragColor=vec4(c,1.); ${OUT} }` });
const sky = new THREE.Mesh(new THREE.SphereGeometry(4000, 40, 24), skyM); sky.renderOrder = -10; sky.frustumCulled = false; scene.add(sky);

// ===== Houle =====
const NW = 8, WT = [[52, .12, .05, 2.3], [31, -.42, .1, 2], [19, .4, .13, 1.7], [12.5, -.3, .085, 1.35], [8.3, .8, .05, 1.25], [5.6, -.95, .032, 1.15], [3.7, .5, .02, 1.1], [2.5, -1.2, .012, 1]];
const waves = WT.map(([l], i) => { const k = 2 * Math.PI / l; return { x: 0, z: 0, k, l0: k, w: Math.sqrt(9.81 * k), A: 0, ph: i * 2.3 }; }), uW = waves.map(w => new THREE.Vector4(0, 0, w.k, 0)), uPh = new Float32Array(NW);
// kh : force de mer, en nœuds du vent qui l'aurait levée. En simulation elle suit le vent avec retard et dépend de la distance à la terre au vent. Quand le vent tourne, la phase est reprise au bateau : les vagues pivotent sans sauter.
function setSea(kn, kh = kn) { let s = 0; waves.forEach((w, i) => { if (w.l0 !== w.k) { w.k = w.l0; w.w = Math.sqrt(9.81 * w.k); w.ph = i * 2.3; } const a = E.twd + Math.PI + WT[i][1], x = Math.sin(a), z = -Math.cos(a); if (E.flux) w.ph += w.k * ((x - w.x) * S.x + (z - w.z) * S.z); w.x = x; w.z = z; w.A = WT[i][2] * Math.pow(kh / 12, WT[i][3]); s += w.k * w.A; uW[i].set(w.x, w.z, w.k, w.A); }); waves.forEach(w => w.Q = Math.min(1, .72 / s)); wu.uQ.value = waves[0].Q; wu.uMo.value = 1.25; wu.uRes.value = 1; wu.uKn.value = kn; wu.uWd.value.set(-Math.sin(E.twd), Math.cos(E.twd)); }
const calmK = (x, z) => (1 - .9 * inPort(x, z)) * lerp(.25, 1, smooth(0, .3, (E.mar - H(x, z)) / 16));                     // le port et les petits fonds amortissent la houle
function seaY(x, z, K = 1) { let px = x, pz = z, y = 0; const r = Math.hypot(x - S.x, z - S.z); for (let n = 0; n < 3; n++) { let dx = 0, dz = 0; y = 0; for (let i = 0; i < NW; i++) { const w = waves[i], l = 6.2832 / w.k, f = r < l * 5 ? K : K * (1 - smooth(l * 5, l * 11, r)); if (f <= 0) continue; const p = w.k * (w.x * px + w.z * pz) - uPh[i], c = Math.cos(p) * w.A * w.Q * f; dx += w.x * c; dz += w.z * c; y += w.A * f * Math.sin(p); } px = x - dx; pz = z - dz; } return y; }
const HB = `uniform vec4 uHB,uHK;uniform float uHA,uXC;uniform vec2 uWL;uniform vec3 uFo;
 float hb(float t){ return uHB.x*(t>uFo.x?pow(max(0.,1.-pow((t-uFo.x)/(1.-uFo.x),uFo.y)),uFo.z):1.-uHB.y*pow((uFo.x-t)/uFo.x,2.)); }
 float shr(float t){ return uHK.y+(uHK.z-uHK.y)*t*t; }
 float kbt(float t){ float a=clamp((.16-t)/.16,0.,1.),f=clamp((t-.82)/.18,0.,1.); return -uHK.x*pow(max(0.,1.-pow(abs(t-.5)/.5,2.4)),.8)+uHA*a*a+uHK.w*f*f; }`;

// ----- sillage : dessiné dans une carte puis lu par l'eau -----
const NNV = 4, TW = 120, trailRT = new THREE.WebGLRenderTarget(768, 768, { depthBuffer: false }), NT = 220, trail = [];
const tg = new THREE.BufferGeometry(), NV0 = NT * 8, tp = new Float32Array(NV0 * 3), td = new Float32Array(NV0 * 3), ti = [];
for (let b = 0; b < 4; b++) for (let i = 0; i < NT - 1; i++) { const o = (b * NT + i) * 2; ti.push(o, o + 1, o + 2, o + 1, o + 3, o + 2); }
tg.setAttribute('position', new THREE.BufferAttribute(tp, 3)); tg.setAttribute('d', new THREE.BufferAttribute(td, 3)); tg.setIndex(ti);
const trailM = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, uniforms: { c: { value: new THREE.Vector2() } },
  vertexShader: `attribute vec3 d;varying vec3 vd;uniform vec2 c;void main(){vd=d;gl_Position=vec4((position.x-c.x)/${TW / 2}.,(position.z-c.y)/${TW / 2}.,0.,1.);}`,
  fragmentShader: 'varying vec3 vd;void main(){float a=1.-vd.x*vd.x; if(vd.z<.5) gl_FragColor=vec4(vd.y*pow(a,.7),0.,0.,1.); else gl_FragColor=vec4(0.,vd.y*a*a,0.,1.);}' });
const trailS = new THREE.Scene(), tm = new THREE.Mesh(tg, trailM); tm.frustumCulled = false; trailS.add(tm); const tcam = new THREE.Camera(); let trT = 0;
function updTrail(dt) {
  trT -= dt; const sn = Math.sin(S.psi), cs = Math.cos(S.psi), a0 = B.zs * .92, sx = S.x - sn * a0, sz = S.z + cs * a0, mu = B.multi, xc = mu?.x || 0, q = (mu?.b || B.b) / 1.1;
  if (trT <= 0 || !trail.length) { trT = .16; trail.unshift({ x: sx, z: sz, nx: cs, nz: sn, a: 0, s: Math.abs(S.u), l: -S.side, v: S.leve || 0 }); if (trail.length > NT) trail.pop(); } else Object.assign(trail[0], { x: sx, z: sz, nx: cs, nz: sn, s: Math.abs(S.u), l: -S.side, v: S.leve || 0 });
  for (let i = 0; i < NT; i++) {
    const p = trail[Math.min(i, trail.length - 1)]; if (i < trail.length) p.a += dt; const k = i < trail.length ? 1 : 0, v = smooth(.5, 3.2, p.s);
    const put = (b, off, w, al, ty) => { const o = (b * NT + i) * 6; for (let e = 0; e < 2; e++) { const l = e ? 1 : -1, f = off + w * l; tp[o + e * 3] = p.x + p.nx * f; tp[o + e * 3 + 2] = p.z + p.nz * f; td[o + e * 3] = l; td[o + e * 3 + 1] = al; td[o + e * 3 + 2] = ty; } };
    const ec = k * v * (.95 * Math.exp(-p.a / 7) + .12 * Math.exp(-p.a / 22)); const tri = mu?.tri, cl = p.l * xc; if (tri) { put(0, 0, .5 * q + p.a * .09, ec * (1 - .9 * p.v), 0); put(3, cl, .5 * q + p.a * .09, ec * (.4 + .6 * p.v), 0); } else { put(0, xc, .5 * q + p.a * .09, ec, 0); put(3, -xc, .5 * q + p.a * .09, mu ? ec : 0, 0); }   // trimaran : la coque centrale et le flotteur sous le vent
    const off = (tri ? 0 : xc) + .75 * q + p.a * p.s * .31, al = k * v * .9 * Math.exp(-p.a / 9) * (.6 + .4 * Math.sin(p.a * 5.5)); put(1, (tri ? cl : 0) + off, .35 * q + p.a * .07, al, 1); put(2, (tri ? cl : 0) - off, .35 * q + p.a * .07, al, 1);
  }
  tg.attributes.position.needsUpdate = tg.attributes.d.needsUpdate = true; trailM.uniforms.c.value.set(S.x, S.z); R.setRenderTarget(trailRT); R.setClearColor(0, 1); R.clear(); R.render(trailS, tcam); R.setRenderTarget(null);
}
// ----- rose des allures projetée sur l'eau -----
const texGuide = (() => {
  const c = document.createElement('canvas'); c.width = c.height = 1024; const g = c.getContext('2d'); g.translate(512, 512);
  const sec = (a, b, col, r0 = 250, r1 = 470) => { g.beginPath(); g.arc(0, 0, r1, (a - 90) * RAD, (b - 90) * RAD); g.arc(0, 0, r0, (b - 90) * RAD, (a - 90) * RAD, true); g.closePath(); g.fillStyle = col; g.fill(); };
  sec(-40, 40, 'rgba(242,69,45,.62)', 120, 500); for (const s of [1, -1]) [[41, 54], [55, 79], [80, 104], [105, 129], [130, 164]].forEach(([a, b], i) => sec(s > 0 ? a : -b, s > 0 ? b : -a, `rgba(247,244,234,${i % 2 ? .2 : .34})`, 390, 470)); sec(165, 195, 'rgba(247,244,234,.34)', 390, 470);
  g.font = '600 40px "Barlow Condensed","Arial Narrow",sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#fff'; const txt = (s, a, r) => { const flip = Math.abs(a) > 100; g.save(); g.rotate(a * RAD); g.translate(0, -r); if (flip) g.rotate(Math.PI); g.fillText(s, 0, 0); g.restore(); };
  txt('face au vent', 0, 330); [['près', 47.5], ['bon plein', 67], ['travers', 92], ['largue', 117], ['grand largue', 147]].forEach(([s, a]) => { txt(s, a, 430); txt(s, -a, 430); }); txt('vent arrière', 180, 430);
  g.beginPath(); g.moveTo(0, -372); g.lineTo(0, -450); g.lineWidth = 9; g.strokeStyle = '#fff'; g.stroke(); g.beginPath(); g.moveTo(-26, -398); g.lineTo(0, -366); g.lineTo(26, -398); g.stroke(); const t = new THREE.CanvasTexture(c); t.anisotropy = 8; return t;
})();
// ----- eau -----
const reflRT = new THREE.WebGLRenderTarget(512, 512, { type: THREE.HalfFloatType }), reflM = new THREE.Matrix4();
const wu = { ...U, uW: { value: uW }, uPh: { value: uPh }, uQ: { value: 1 }, uMo: { value: 1.25 }, uRes: { value: 1 }, uRo: { value: Array.from({ length: 6 }, () => new THREE.Vector4()) }, uCla: { value: new THREE.Vector4(1.15, 1.15, 1.15, .75) }, uKn: { value: 12 }, uCam: { value: V3() }, uDeep: { value: V3() }, uScat: { value: V3() }, uT: { value: 0 }, uGx: { value: 0 }, uWd: { value: new THREE.Vector2(0, 1) }, uFog: { value: .0004 }, uVg: { value: texNoise }, uEc: { value: texNoise }, uTr: { value: trailRT.texture }, uRf: { value: reflRT.texture }, uZo: { value: 1 }, uRfM: { value: reflM }, uGd: { value: texGuide }, uGA: { value: 0 }, uGS: { value: 26 }, uBoat: { value: V3() }, uInv: { value: new THREE.Matrix4() }, uSp: { value: 0 }, uDp: { value: texDepth }, uDm: { value: V3(DM.x, DM.z, DM.s) }, uMar: { value: 0 }, uHB: { value: new THREE.Vector4() }, uHK: { value: new THREE.Vector4() }, uHA: { value: 0 }, uXC: { value: 0 }, uFo: { value: V3(...FO) }, uNa: { value: Array.from({ length: NNV }, () => new THREE.Vector4()) }, uNb: { value: Array.from({ length: NNV }, () => new THREE.Vector4()) }, uWL: { value: new THREE.Vector2(0, 1) } };
const SHEL = `uniform sampler2D uDp; uniform vec3 uDm; uniform float uMar; vec2 dps(vec2 p){ vec2 u=(p-uDm.xy)/uDm.z; if(u.x<0.||u.x>1.||u.y<0.||u.y>1.) return vec2(1.,0.); vec2 t=texture2D(uDp,u).rg; return vec2(clamp((t.r*20.-4.+uMar)/16.,0.,1.),t.g); } float dep(vec2 p){ return dps(p).x; }
 float shel(vec2 p){ vec2 q=dps(p); return (1.-.9*q.y)*mix(.25,1.,smoothstep(0.,.3,q.x)); }`;
const waterM = new THREE.ShaderMaterial({ uniforms: wu,
  vertexShader: `uniform vec4 uW[${NW}];uniform float uPh[${NW}];uniform float uQ;uniform vec3 uBoat;varying vec3 vP;varying vec2 v0;varying float vK;` + SHEL + `
  void main(){ vec2 p=position.xz+uBoat.xz; float r=length(position.xz); vec3 o=vec3(p.x,0.,p.y); vK=shel(p);
   for(int i=0;i<${NW};i++){ vec4 w=uW[i]; float l=6.2832/w.z,f=(1.-smoothstep(l*5.,l*11.,r))*vK,a=w.z*dot(w.xy,p)-uPh[i]; o.xz+=w.xy*cos(a)*w.w*uQ*f; o.y+=w.w*sin(a)*f; }
   vP=o; v0=p; gl_Position=projectionMatrix*viewMatrix*vec4(o,1.); }`,
  fragmentShader: `precision highp float;` + SKY + HB + SHEL + `
  uniform vec4 uW[${NW}];uniform float uPh[${NW}];uniform vec4 uCla,uRo[6];uniform float uQ,uMo,uRes,uT,uGx,uKn,uFog,uGA,uGS,uSp,uZo;uniform vec3 uCam,uDeep,uScat,uBoat;uniform vec2 uWd;uniform sampler2D uVg,uEc,uTr,uRf,uGd;uniform mat4 uRfM,uInv; uniform vec4 uNa[${NNV}],uNb[${NNV}];
  varying vec3 vP;varying vec2 v0;varying float vK;
  float gust(vec2 q){ float a=dot(q,uWd)-uGx,b=dot(q,vec2(-uWd.y,uWd.x)); float n=sin(a*.031+1.9*sin(b*.023+.7))*sin(b*.037+1.4*sin(a*.019+2.1)),m=sin(a*.083+2.3*sin(b*.061))*sin(b*.097+1.7*sin(a*.047+1.)); return clamp(n*.8+m*.35,-1.,1.); }
  // Petites vagues : une tuile de pentes (d'écart type 1), tournée de l'angle (c, s) et portée par le vent.
  vec2 vg(vec2 q,float c,float s,float l,float v){ mat2 m=mat2(c,s,-s,c); return (texture2D(uVg,(m*q-vec2(0.,uT*v))/l).xy-.5)*7.*m; }
  vec2 vf(vec2 q,float c,float s,float l,float v,float e){ mat2 m=mat2(c,s,-s,c); return (textureGrad(uVg,(m*q-vec2(0.,uT*v))/l,vec2(e/l,0.),vec2(0.,e/l)).zw-.5)*7.*m; }
  void main(){
   vec3 L=(uInv*vec4(vP,1.)).xyz; bool flo=false; if(uXC>0.) L.x=abs(L.x)-uXC; else if(uXC<0.&&abs(L.x)>-uXC*.5){ flo=true; L.x=abs(L.x)+uXC; L.y-=.52; } float t=(uHB.w-L.z)/uHB.z,edge=9.;
   if(t>-.25&&t<1.2){ float tc=clamp(t,0.,1.),h=hb(tc),kb=kbt(tc),sh=shr(tc);
     if(!flo&&t>0.&&t<1.&&abs(L.x)<h){ float s=pow(abs(L.x)/h,1.613),y=kb+(sh-kb)*pow(1.-sqrt(max(0.,1.-s*s)),1.05); if(L.y>y+.012) discard; }
     float c1=1.-pow(clamp(-kb/(sh-kb),0.,1.),.95),hw=kb<0.?h*pow(sqrt(max(0.,1.-c1*c1)),.62):0.; edge=abs(L.x)-hw; edge=max(edge,max(uWL.x-t,t-uWL.y)*uHB.z); if(uXC!=0.) edge=mix(edge,9.,1.-smoothstep(kb-.06,kb+.02,L.y)); }
   vec3 V=uCam-vP; float dist=length(V); V/=dist;
   vec2 sl=vec2(0.); float jac=1.,hh=0.,un=.0004;
   for(int i=0;i<${NW};i++){ vec4 w=uW[i]; float a=w.z*dot(w.xy,v0)-uPh[i],l=6.2832/w.z,f=1.-smoothstep(l*30.,l*110.,dist),k=w.z*w.w*vK; sl+=w.xy*k*cos(a)*f; un+=k*k*.25*(1.-f); jac-=uQ*k*sin(a); hh+=w.w*vK*sin(a); }
   // Pentes mesurées par Cox et Munk : leur variance grandit avec le vent. Ce que l'image ne peut plus montrer au loin (un) élargit le reflet.
   float g=gust(vP.xz),lv=.3+.7*vK,s2=.00245*uKn*(1.+.6*g)*lv*lv; vec2 wc=vec2(-uWd.y,uWd.x),q=vec2(dot(vP.xz,wc),dot(vP.xz,uWd));
   vec2 dx=dFdx(vP.xz),dy=dFdy(vP.xz); float fa=length(dx),fb=length(dy),e=max(max(fa,fb)/8.,min(fa,fb));
   vec4 k4=sqrt(s2*vec4(.15,.16,.12,.07)); vec2 dt=vg(q,.951,.309,17.,2.5)*k4.x; if(e<1.7) dt+=vg(q,.921,-.391,7.3,1.6)*k4.y; if(e<.45) dt+=vf(q,.978,-.208,2.4,.9,e)*k4.z; if(e<.15) dt+=vf(q,.899,.438,.9,.5,e)*k4.w;
   sl+=wc*dt.x+uWd*dt.y; un+=dot(k4*k4,smoothstep(vec4(.7,.3,.09,.03),vec4(4.,1.7,.45,.15),vec4(e)));
   vec2 tuv=(vP.xz-uBoat.xz)/${TW}.+.5; vec4 tr=vec4(0.); if(tuv.x>0.&&tuv.x<1.&&tuv.y>0.&&tuv.y<1.){ tr=texture2D(uTr,tuv); vec2 e=vec2(1.6/768.,0.); sl+=vec2(texture2D(uTr,tuv-e.xy).g-texture2D(uTr,tuv+e.xy).g,texture2D(uTr,tuv-e.yx).g-texture2D(uTr,tuv+e.yx).g)*-.38; }
   // Les autres navires : vague d'étrave, vagues en V et sillage blanc, à toute distance. uNa : place et cap ; uNb : demi-longueur, demi-largeur, vitesse, force.
   float ecn=0.; for(int i=0;i<${NNV};i++){ vec4 A=uNa[i],D=uNb[i]; if(D.w<=0.) break; vec2 d=vP.xz-A.xy,fw=vec2(A.z,-A.w); float f=dot(d,fw),r=d.x*A.w+d.y*A.z,a=D.x*.95-f,ar=-D.x*.95-f; if(a<-3.||a>D.z*150.+D.x*2.||abs(r)>D.y*2.+a*.45) continue; float sr=sign(r); r=abs(r); vec2 rt=vec2(A.w,A.z)*sr;
     float hw=D.y*.97*(1.-pow(clamp(1.-a/(D.x*.72),0.,1.),1.9)),h2=min(D.y,D.x*.2),kv=9.81/(D.z*D.z+.5),ex=exp(-a/(D.x*1.1+D.z*3.)),n1=texture2D(uNoise,vec2(a*.021-uT*.03*D.z,r*.06)).r;
     if(ar<0.) ecn=max(ecn,D.w*1.15*(1.-smoothstep(0.,.25+h2*.42*ex+a*.012,r-hw))*step(-.7,r-hw)*(.42+.75*exp(-a/(D.x*.5)))*smoothstep(-2.,.3,a));
     float cr=r-hw*.55-a*.33-.2,lg=.35+h2*.16+a*.035; ecn=max(ecn,D.w*1.05*exp(-cr*cr/(lg*lg))*ex*(.4+n1)*smoothstep(0.,2.,a));
     if(ar>0.){ float w=D.y*(.78+.25*n1)+ar*.022; ecn=max(ecn,D.w*(1.-smoothstep(w*.45,w,r))*(1.05*exp(-ar/(D.z*7.+1.))+.42*exp(-ar/(D.z*55.+1.)))*(.55+.75*n1)); }
     float co=smoothstep(0.,-a*.05-1.,cr),am=D.w*.085*exp(-a/(D.z*28.+D.x)); sl+=fw*cos(kv*a)*am*co*.7+(rt*.82-fw*.57)*sin(cr*kv*1.6)*am*1.5*exp(-cr*cr/(lg*lg*22.)); }
   vec3 N=normalize(vec3(-sl.x,1.,-sl.y)); float nv=dot(N,V); if(nv<.02){ N=normalize(N+V*(.02-nv)); nv=.02; }
   vec3 Rf=reflect(-V,N); Rf.y=sqrt(Rf.y*Rf.y+4.*un); Rf=normalize(Rf); float sg=sqrt(un);
   float F=.02+.98*pow(1.-nv,5.*exp(-2.69*sg))/(1.+22.7*pow(sg,1.5));             // reflet moyen d'une eau ridée (Bruneton)
   vec3 rc=clouds(skyBase(Rf),Rf,0.);
   // Reflet des bateaux et de la côte : net sur une eau lisse, étalé puis effacé par les rides.
   vec4 rp=uRfM*vec4(vP.x,0.,vP.z,1.); vec2 so=-sl+(wc*dt.x+uWd*dt.y)*.55,ruv=rp.xy/rp.w+so*vec2(.16,.34)*clamp(6./dist,.03,.6)*uZo;
   if(rp.w>0.&&ruv.x>.0&&ruv.x<1.&&ruv.y>0.&&ruv.y<1.){ vec4 b=texture2D(uRf,ruv); rc=mix(rc,b.rgb/max(b.a,.01),clamp(b.a,0.,1.)*exp(-(un+s2*.3)*85.)); }
   vec3 sh=normalize(vec3(uSun.x,.0,uSun.z)); float th=max(dot(-V,sh),0.),up=clamp(hh*1.1+.35,0.,1.6);
   float dp=dep(vP.xz),shal=1.-smoothstep(.02,.5,dp+(texture2D(uNoise,vP.xz*.012).r-.5)*.09); vec3 dc=mix(uDeep,uScat*uCla.rgb+uDeep,shal*uCla.a);
   vec3 body=dc+uScat*(.10+.42*up*pow(th,3.)*max(1.-N.y+.3,0.)*uSun.y*2.4+.28*up*nv*.6+.20*max(dot(N,uSun),0.));
   body=mix(body,(uHor*.22+uSunC*.12)*vec3(.62,.6,.42),pow(shal,3.)*.55*(1.-smoothstep(.0,.14,dp))); body*=1.-.18*g; body*=1.-.62*exp(-max(edge,0.)*1.9);
   vec3 c=mix(body,rc,F);
   vec3 HH=normalize(uSun+V); float nh=max(dot(N,HH),.01),va=un+.0007,t2=(1.-nh*nh)/(nh*nh),pp=exp(-.5*t2/va)/(6.2832*va*4.*max(nv,.06)*nh*nh*nh*nh),fs=.02+.98*pow(1.-max(dot(V,HH),0.),5.); c+=uSunC*min(pp*fs*2.2,14.);
   // Écume : la part de surface couverte est exacte, la texture est égalisée.
   float pat=texture2D(uNoise,q*.013+.2).r;
   float fk=smoothstep(9.,30.,uKn),cap=smoothstep(.5-.3*fk,.95-.36*fk,(1.-jac)*uMo+g*.08+(pat-.5)*.85+.1)*smoothstep(10.,16.,uKn)*vK*(1.-.45*smoothstep(80.,700.,dist)),str=uKn>20.?smoothstep(20.,34.,uKn)*vK*smoothstep(.72,1.,textureGrad(uEc,vec2(q.x/38.,q.y/210.),vec2(e/38.,0.),vec2(0.,e/38.)).b)*.35:0.;
   float w=tr.r,cv=max(max(cap*.92,str),max(w*1.25,ecn));
   float ring=(1.-smoothstep(.02,.16+.34*uSp,edge))*uSp*(.35+.65*smoothstep(.45,1.,t)+.5*smoothstep(.12,.0,t))*smoothstep(-.3,-.05,edge); cv=max(cv,ring*1.1);
   cv=max(cv,smoothstep(.075,.0,dp+sin(uT*.55+vP.x*.05+vP.z*.03)*.014)*vK*3.2*uRes);
   for(int i=0;i<6;i++){ vec4 ro=uRo[i]; if(ro.w>.01){ vec2 dr=vP.xz-ro.xy; float lr=length(dr)-ro.z*(1.+.22*sin(atan(dr.y,dr.x)*3.+ro.x)); cv=max(cv,ro.w*exp(-max(0.,lr)*(.75+.35*sin(uT*.7+ro.x)))*.9); } }   // la mer brise sur les roches
   cv=clamp(cv,0.,1.); if(cv>.01){ vec4 ec=textureGrad(uEc,q/6.1,vec2(e/6.1,0.),vec2(0.,e/6.1)),ed=textureGrad(uEc,q/1.45+.37,vec2(e/1.45,0.),vec2(0.,e/1.45)); float tx=ec.r*.62+ed.r*.38,fo=smoothstep(1.-cv,1.-cv+.3,tx)*smoothstep(0.,.08,cv),ep=smoothstep(1.02-cv,1.5-cv*.8,tx);     // fo : voile de bulles, ep : mousse épaisse
   c+=uScat*(cv*.55)*(1.-F);                                                       // bulles sous la surface : l'eau s'éclaircit autour de l'écume
   vec3 fc=(uHor*.5+uZen*.3)+uSunC*(.10+.30*max(dot(N,uSun),0.)); fc*=.78+.22*ec.g; c=mix(c,fc,clamp(fo*(.42+.55*ep),0.,1.)*mix(1.,.6,smoothstep(100.,900.,dist))); }
   if(uGA>0.){ vec2 d=vP.xz-uBoat.xz; vec2 uv=vec2(-dot(d,vec2(-uWd.y,uWd.x)),dot(d,-uWd))/uGS+.5; if(uv.x>0.&&uv.x<1.&&uv.y>0.&&uv.y<1.){ vec4 k=texture2D(uGd,uv); float lum=dot(uHor,vec3(.33)); c=mix(c,k.rgb*(.25+.75*lum),k.a*uGA*smoothstep(.2,.9,edge)); } }
   float fg=1.-exp(-pow(dist*uFog,1.4)*1.5); c=mix(c,skyBase(normalize(vec3(-V.x,.015,-V.z))),fg);
   gl_FragColor=vec4(c,1.); ${OUT} }` });
// Un disque de 40 m toujours dessiné, puis 24 secteurs jusqu'à l'horizon : on ne dessine que ceux que l'on regarde.
const NSM = 24, water = (() => {
  const na = 168, rs = [0]; let r = .35; while (r < 12000) { rs.push(r); r += r > 1200 ? r * .085 : Math.max(.2, r * .036); } const p = [], id = []; for (const q of rs) for (let a = 0; a < na; a++) p.push(Math.cos(a / na * 2 * Math.PI) * q, 0, Math.sin(a / na * 2 * Math.PI) * q);
  const k0 = rs.findIndex(q => q > 40), cell = (i, a) => { const b = (a + 1) % na, o = i * na, n = o + na; id.push(o + a, o + b, n + a, o + b, n + b, n + a); }; for (let i = 0; i < k0; i++) for (let a = 0; a < na; a++) cell(i, a); const n0 = id.length, w = na / NSM;
  for (let k = 0; k < NSM * 2; k++) for (let i = k0; i < rs.length - 1; i++) for (let a = 0; a < w; a++) cell(i, (k % NSM) * w + a); const at = new THREE.Float32BufferAttribute(p, 3), ix = new THREE.Uint32BufferAttribute(id, 1), M = [0, 1].map(() => { const g = new THREE.BufferGeometry(); g.setAttribute('position', at); g.setIndex(ix); const m = new THREE.Mesh(g, waterM); m.frustumCulled = false; return m; });
  M[0].geometry.setDrawRange(0, n0); M[0].add(M[1]); M[0].userData = { loin: M[1].geometry, n0, ns: (id.length - n0) / NSM / 2 }; return M[0];
})(); scene.add(water);
const _wd = new THREE.Vector3(); function secteursMer() {
  const { loin, n0, ns } = water.userData, d = cam.getWorldDirection(_wd), h = Math.hypot(d.x, d.z), D = Math.hypot(cam.position.x - wu.uBoat.value.x, cam.position.z - wu.uBoat.value.z), t = Math.tan(cam.fov * RAD / 2); let a = Math.PI;
  if (h > .72 && D < 34 && cam.position.y < 30) a = Math.min(Math.PI, Math.atan(t * Math.hypot(1.3, cam.aspect)) / h + Math.asin(D / 40) + .12); const c = Math.atan2(d.z, d.x), w = 2 * Math.PI / NSM; let i = Math.floor((c - a) / w), n = Math.min(NSM, Math.floor((c + a) / w) - i + 1); i = (i % NSM + NSM) % NSM; loin.setDrawRange(n0 + i * ns, n * ns);
}

// ===== Atelier de formes =====
const std = (c, r = .5, m = 0, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: r, metalness: m, ...o });
const canvasTex = (w, h, f) => { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const UP = V3(0, 1, 0), _v = V3(), _m = new THREE.Matrix4(), _q = new THREE.Quaternion();
const linkM = (a, b, r, rz = r) => { _v.subVectors(b, a); const l = _v.length() || .001; return new THREE.Matrix4().compose(a.clone().add(b).multiplyScalar(.5), new THREE.Quaternion().setFromUnitVectors(UP, _v.clone().divideScalar(l)), V3(r, l, rz)); };
const link = (m, a, b, r) => { m.position.copy(a).add(b).multiplyScalar(.5); _v.subVectors(b, a); const l = _v.length() || .001; m.scale.set(r, l, r); m.quaternion.setFromUnitVectors(UP, _v.divideScalar(l)); return m; };
const cylH = new THREE.CylinderGeometry(1, 1, 1, 22), cyl = new THREE.CylinderGeometry(1, 1, 1, 8), cylL = new THREE.CylinderGeometry(1, 1, 1, 5, 1, true), cylT = new THREE.CylinderGeometry(.6, 1, 1, 22), box = new THREE.BoxGeometry(1, 1, 1), sph = new THREE.SphereGeometry(1, 16, 10);
const T = (x, y, z, sx = 1, sy = sx, sz = sx, ry = 0) => new THREE.Matrix4().compose(V3(x, y, z), new THREE.Quaternion().setFromAxisAngle(UP, ry), V3(sx, sy, sz));
class Mesher {                                                               // regroupe des pièces colorées en une seule géométrie
  constructor() { this.p = []; this.n = []; this.c = []; this.i = []; }
  add(g, col, M) { const o = this.p.length / 3, P = g.attributes.position, N = g.attributes.normal, c = new THREE.Color(col), nm = M && new THREE.Matrix3().getNormalMatrix(M), v = V3(); for (let k = 0; k < P.count; k++) { v.fromBufferAttribute(P, k); M && v.applyMatrix4(M); this.p.push(v.x, v.y, v.z); v.fromBufferAttribute(N, k); M && v.applyMatrix3(nm).normalize(); this.n.push(v.x, v.y, v.z); this.c.push(c.r, c.g, c.b); } if (g.index) for (const k of g.index.array) this.i.push(o + k); else for (let k = 0; k < P.count; k++) this.i.push(o + k); return this; }
  bar(a, b, r, col, g = cyl) { return this.add(this.fin || g, col, linkM(a, b, r)); }   // fin : cylindre simple, pour ce qui reste loin
  geo() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3)); g.setIndex(this.i); return g; }
}
const matMerged = std('#ffffff', .45, 0, { vertexColors: true, side: THREE.DoubleSide }), matRough = std('#ffffff', .85, 0, { vertexColors: true, side: THREE.DoubleSide });
function bg(p, uv, id, norm = true) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); if (uv) g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); if (id) g.setIndex(id); if (norm) g.computeVertexNormals(); return g; }

// ----- coque -----
const Y0 = b => -b.Tc - .1, YH = b => b.fb[1] + b.Tc + .2;
function hullGeo(b, NS = 48, NQ = 18) {
  const p = [], uv = [], id = []; const sec = (t, q) => { const h = halfB(b, t), sh = sheerB(b, t), kb = keelB(b, t), a = q * Math.PI / 2; return [h * Math.pow(Math.sin(a), .62), kb + (sh - kb) * Math.pow(1 - Math.cos(a), 1.05)]; };
  for (const sd of [-1, 1]) { const o0 = p.length / 3; for (let i = 0; i <= NS; i++) for (let q = 0; q <= NQ; q++) { const t = i / NS, [x, y] = sec(t, q / NQ); p.push(sd * x, y, b.zs - b.L * t); uv.push(t, (y - Y0(b)) / YH(b)); } for (let i = 0; i < NS; i++) for (let q = 0; q < NQ; q++) { const o = o0 + i * (NQ + 1) + q, n = o + NQ + 1; sd > 0 ? id.push(o, n, o + 1, n, n + 1, o + 1) : id.push(o, o + 1, n, n, o + 1, n + 1); } }
  const tr = p.length / 3; p.push(0, (sheerB(b, 0) + keelB(b, 0)) / 2, b.zs); uv.push(0, ((sheerB(b, 0) + keelB(b, 0)) / 2 - Y0(b)) / YH(b)); for (const sd of [-1, 1]) for (let q = 0; q <= NQ; q++) { const [x, y] = sec(0, (sd < 0 ? NQ - q : q) / NQ); p.push(sd * x, y, b.zs); uv.push(0, (y - Y0(b)) / YH(b)); } const last = p.length / 3 - 1; for (let i = tr + 1; i < last; i++) id.push(tr, i, i + 1); id.push(tr, last, tr + 1); return bg(p, uv, id);
}
const hullTex = b => canvasTex(b.race ? 2048 : 1024, 512, (c, w, h) => { const Y = y => h - (y - Y0(b)) / YH(b) * h, k = Math.max(1, b.L / 8), C = b.c; c.fillStyle = C.hull; c.fillRect(0, 0, w, h); c.fillStyle = C.bot; c.fillRect(0, Y(.02 * k), w, h); c.fillStyle = C.boot; c.fillRect(0, Y(.02 * k + .1 * k), w, Y(.02 * k) - Y(.1 * k)); if (b.dinghy) { c.fillStyle = C.hull; c.fillRect(0, 0, w, Y(.12)); c.fillStyle = C.bot; c.fillRect(0, Y(.12), w, h); }
  if (b.race) {                                                                // livrée de course : grands aplats en biais, carène noire
    const m = w / 18.28, bas = Y(.10), biais = (x0, x1, cou, f = 1.1) => { c.fillStyle = cou; c.beginPath(); c.moveTo((x0 - f) * m, bas); c.lineTo((x0 + f) * m, 0); c.lineTo((x1 + f) * m, 0); c.lineTo((x1 - f) * m, bas); c.fill(); };
    c.fillStyle = C.hull; c.fillRect(0, 0, w, bas); biais(11.2, 24, C.line); biais(10.3, 10.85, C.boot); biais(9.75, 9.95, C.line); biais(-3, 1.3, C.boot); biais(1.6, 1.8, C.line); c.fillStyle = C.bot; c.fillRect(0, bas, w, h); c.fillStyle = 'rgba(255,255,255,.55)'; c.fillRect(0, bas - 5, w, 3); return;
  }
  c.fillStyle = C.line; c.beginPath(); for (let i = 0; i <= 60; i++) c.lineTo(i / 60 * w, Y(sheerB(b, i / 60) - .07 * k)); for (let i = 60; i >= 0; i--) c.lineTo(i / 60 * w, Y(sheerB(b, i / 60) - .125 * k)); c.fill(); });
// Numéro peint sur la coque, à l'endroit des deux bords. cadre : coin bas arrière, longueur et hauteur, en parts de la coque.
function numeroCoque(m, txt, cadre) {
  const t = canvasTex(512, 256, (c, w, h) => { c.clearRect(0, 0, w, h); c.fillStyle = '#15191c'; c.font = '800 italic 250px Barlow, Arial, sans-serif'; c.textAlign = 'center'; c.fillText(txt, w / 2, h * .86); }), av = m.onBeforeCompile;
  m.onBeforeCompile = s => { av(s); s.uniforms.uNum = { value: t }; s.uniforms.uCad = { value: new THREE.Vector4(...cadre) }; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying float vBord;').replace('#include <begin_vertex>', '#include <begin_vertex>\n vBord=position.x;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vBord; uniform sampler2D uNum; uniform vec4 uCad;').replace('#include <map_fragment>', '#include <map_fragment>\n { vec2 nq=(vMapUv-uCad.xy)/uCad.zw; if(vBord<0.) nq.x=1.-nq.x; vec4 nc=texture2D(uNum,clamp(nq,0.,1.)); if(nq.x>0.&&nq.x<1.&&nq.y>0.&&nq.y<1.) diffuseColor.rgb=mix(diffuseColor.rgb,nc.rgb/max(nc.a,.01),nc.a); }'); };
  m.customProgramCacheKey = () => 'creux-num'; m.addEventListener('dispose', () => t.dispose()); return m;
}
// ----- pont, cockpit, rouf : un loft par demi-section -----
const cabW = (b, t) => Math.max(.02, Math.min(halfB(b, t) - .42, b.b * .66) * (t > .5 && b.cb ? 1 - .35 * smooth(b.cb[1] - .2, b.cb[1], t) : 1));
// Hiloire du croiseur, comme dans blender/cockpit.py : elle naît du rouf, s'élargit sous le winch, s'abaisse vers l'arrière.
const cote = (b, z) => b.id === 'croiseur' ? .42 + .165 * (1 - smooth(1.93, 2.42, z)) - .04 * Math.exp(-(((z - 3.02) / .17) ** 4)) : .42, haut = (b, z) => b.id === 'croiseur' ? .24 * (1 - .74 * smooth(3.62, 4.42, z)) : .24;
const deckY = (b, t) => sheerB(b, t) + .04 * b.b;
function deckProf(b, t) {
  const h = halfB(b, t) * .985, s = sheerB(b, t), [c0, c1, fl, se] = b.co;
  if (t > c0 && t < c1) { if (b.dinghy) return [[h, s], [h - .07, s + .03], [h - .16, s + .035], [h - .27, s + .01], [h - .3, s - .03], [h - .33, .16], [h - .36, fl], [0, fl]]; const k = Math.min(1.25, b.b / 1.1), sw = .36 * k, z = b.zs - b.L * t, side = b.cb ? cote(b, z) : .24, co = b.cb ? haut(b, z) : .055, cw = b.cb ? .66 - side : .05; return [[h, s], [h - side, s + .02], [h - side - .02, s + co], [h - side - cw, s + co], [h - side - cw - .03, se], [h - side - cw - .03 - sw, se - .01], [h - side - cw - .05 - sw, fl], [0, fl]]; }
  for (const c of [b.cb, b.ab]) if (c && t > c[0] && t < c[1]) { const w = cabW(b, t), r = lerp(c[2], c[3] ?? c[2], (t - c[0]) / (c[1] - c[0])); return [[h, s], [lerp(h, w, .5), s + .015], [w + .03, s + .03], [w, s + .03], [w - .07, s + r], [w * .62, s + r + .055], [w * .3, s + r + .08], [0, s + r + .09]]; }
  return [[h, s], [h * .9, s + .011 * b.b], [h * .8, s + .018 * b.b], [h * .65, s + .027 * b.b], [h * .5, s + .033 * b.b], [h * .35, s + .037 * b.b], [h * .2, s + .04 * b.b], [0, s + .043 * b.b]];
}
function crease(g, lim = .72) {                                               // lisse les surfaces courbes, garde les arêtes
  const P = g.attributes.position, n = P.count, fn = [], map = new Map(), a = V3(), b = V3(), c = V3(), N = new Float32Array(n * 3); for (let i = 0; i < n; i += 3) { a.fromBufferAttribute(P, i); b.fromBufferAttribute(P, i + 1); c.fromBufferAttribute(P, i + 2); const q = b.clone().sub(a).cross(c.clone().sub(a)), l = q.length(); fn.push([l > 1e-9 ? q.clone().divideScalar(l) : V3(), l]); for (let k = 0; k < 3; k++) { const key = [P.getX(i + k), P.getY(i + k), P.getZ(i + k)].map(v => Math.round(v * 500)).join(); (map.get(key) || map.set(key, []).get(key)).push(i / 3); } }
  for (let i = 0; i < n; i++) { const key = [P.getX(i), P.getY(i), P.getZ(i)].map(v => Math.round(v * 500)).join(), f = fn[i / 3 | 0][0]; a.set(0, 0, 0); for (const q of map.get(key)) if (fn[q][0].dot(f) > lim) a.addScaledVector(fn[q][0], fn[q][1]); a.normalize(); N[i * 3] = a.x; N[i * 3 + 1] = a.y; N[i * 3 + 2] = a.z; } g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); return g;
}
// Catamaran : le dessus de chaque pièce, du poste de barre aux trampolines, comme dans blender/catamaran.py.
function solCata(b, x, z) {
  const a = Math.abs(x), t = clamp((b.zs - z) / b.L, 0, 1), h = coqueB(b, t), d = sheerB(b, t), toit = 3.10 + .05 * (1 - Math.min(1, a / 2.74) ** 2);
  if (Math.hypot(a - 1.90, z - 1.05) < .158) return 3.70;
  if (a < 1.86 && z > .02 && z < 3.35) { const e = Math.min(1.86 - a, 3.35 - z), av = z - .02; return e < .27 || av < .24 ? 3.728 : z > 1.38 && e < .882 ? 3.466 : 2.98; }
  if (a < 2.74 && z > -2.78 && z < 5.05) return toit; if (z < -3.35) { if (Math.abs(a - b.multi.x) < h) return d + .035 * (1 - ((a - b.multi.x) / h) ** 2); return z > -6.45 && a < b.multi.x ? 1.80 : -9; }
  return a < b.multi.x + h && z < 4.88 ? d + .035 : -9;
}
// Trimaran : trois coques, deux bras arqués, deux filets, un cockpit ovale, comme dans blender/trimaran.py.
const brasTri = (q, av) => ({ y: lerp(1.52, .98, q) + .66 * Math.sin(Math.PI * q ** 1.05) ** 1.1, z: av ? lerp(-.75, -2.35, q ** 1.25) : lerp(4.40, 5.95, q ** 1.25), c: lerp(.92, .60, q) / 2, e: lerp(.46, .32, q) / 2 });
function solTri(b, x, z) {
  const a = Math.abs(x), t = clamp((b.zs - z) / b.L, 0, 1), X = b.multi.x, h = Math.max(.05, (t < .32 ? 1.02 * (1 - .22 * ((.32 - t) / .32) ** 2) : t < .5 ? 1.02 : 1.02 * Math.max(0, 1 - ((t - .5) / .5) ** 2.3) ** .72) + .05 * Math.sqrt(clamp((z - b.zb) / .06, 0, 1))), D = q => sheerB(b, t) + .06 * (1 - Math.min(1, q / h) ** 2), dz = Math.abs(z - 6.40);
  if (dz < 1.80 && a < 1.85) { const dans = d => dz < 1.80 - d && (a / (1.85 - d)) ** 2.5 + (dz / (1.80 - d)) ** 2.5 < 1; if (dans(.52)) return 1.45; if (dans(.45)) return 1.60; if (dans(.02)) return 1.98 - .16 * (1 - smooth(4.6, 5.3, z)) * (1 - smooth(.62, .95, a)); }
  let y = -9; if (a < h + .02) y = D(a); if (z > .1 && z < 4.75) { const w = lerp(.30, .90, smooth(-.1, 2.4, z)); if (a < w) return D(a) + (D(0) - D(a) + .02 + .84 * smooth(0, 2.9, z)) * Math.sqrt(1 - (a / w) ** 6); }
  const tf = (9.35 - z) / 20.1, hf = tf > 0 && tf < 1 ? .42 * (1 - (Math.abs(tf - .42) / .58) ** (tf > .42 ? 2.4 : 3.2)) ** (tf > .42 ? .62 : .30) : 0, u = Math.abs(a - X) / Math.max(hf, .01);
  if (u < 1) { const k = .02 + .34 * clamp((tf - .62) / .38, 0, 1) ** 2.2 + .26 * clamp((.22 - tf) / .22, 0, 1) ** 2, c = 1.16 - .34 * clamp((tf - .70) / .30, 0, 1) ** 1.8 - .16 * clamp((.25 - tf) / .25, 0, 1) ** 2, m = lerp(k, c, .56); y = m + (c - m) * Math.sqrt(1 - u ** 2.7) ** .86; }
  if (a < X) { const q = a / X, f = brasTri(q, true), g = brasTri(q, false); for (const e of [f, g]) { const d = Math.abs(z - e.z) / e.c; if (d < 1) y = Math.max(y, e.y + e.e * (1 - d ** 2.4) ** .4); } const v = (g.z - g.c - z) / (g.z - g.c - f.z - f.c), w = (a - 1.07) / 6.39; if (y < 0 && v > 0 && v < 1 && w > -.05 && w < 1.05) y = lerp(1.44, 1.06, w) - .10 * Math.sin(Math.PI * clamp(w, 0, 1)) * Math.sin(Math.PI * v); }
  return y;
}
// IMOCA : pont bombé, toit en bulle, cockpit creusé, comme dans blender/imoca.py.
function solImoca(b, x, z) {
  const a = Math.abs(x), t = clamp((b.zs - z) / b.L, 0, 1), h = Math.max(.05, coqueB(b, t)), D = q => sheerB(b, t) + (.10 + .10 * smooth(-1.5, -6, z)) * (1 - Math.min(1, q / h) ** 2);
  if (a > h + .02) return -9; if (z > 6.62 && z < 6.88 && a < 2.16) return 1.625; if (z > 4.45 && a < 1.10) return .92; if (z > 4.45 && z < 6.62 && a < 1.60) return lerp(1.55, D(1.6), smooth(1.42, 1.6, a));
  if (z > -1 && z <= 4.45) { const w = lerp(.46, 1.50, smooth(-1.1, 1.7, z)); if (a < w) return D(a) + (D(0) - D(a) + .02 + .70 * smooth(-1, 1.8, z)) * Math.sqrt(1 - (a / w) ** 6); } return D(a);
}
const pointF = (b, q, z) => { if (b.multi?.tri && z > 5) return V3(q * (b.multi.x - .02), 1.22, 7.45); const c = DECK[b.id].car, t = clamp((b.zs - z) / b.L, .02, .95); return c ? V3(q * c[0], c[1], z) : V3(q * (halfB(b, t) - (b.L > 8 ? .3 : b.dinghy ? .11 : .18)), sheerB(b, t) + .1, z); };   // poulie d'écoute de foc
const surfY = (b, x, z) => { if (b.multi) return b.multi.tri ? solTri(b, x, z) : solCata(b, x, z); if (b.quille) return solImoca(b, x, z); const P = deckProf(b, clamp((b.zs - z) / b.L, 0, 1)), a = Math.abs(x); for (let i = 0; i < 7; i++) { const [x0, y0] = P[i], [x1, y1] = P[i + 1]; if (a <= x0 + 1e-6 && a >= x1 - 1e-6) return Math.abs(x0 - x1) < .04 ? Math.max(y0, y1) : lerp(y0, y1, (x0 - a) / (x0 - x1)); } return P[0][1]; };
function deckGeo(b, f, n = 44, eu = .384, ev = 1.536) {                        // eu, ev : taille d'une tuile de texture, en mètres
  const st = [], cut = [b.co[0], b.co[1], ...(b.cb ? [b.cb[0], b.cb[1]] : []), ...(b.ab ? [b.ab[0], b.ab[1]] : [])]; for (let i = 0; i <= n; i++) st.push(i / n); for (const c of cut) st.push(c - .0015, c + .0015); st.sort((a, c) => a - c); const p = [], uv = [];
  for (const sd of [-1, 1]) for (let i = 0; i < st.length - 1; i++) { if (st[i + 1] - st[i] < 1e-6) continue; const A = deckProf(b, st[i]), Bp = deckProf(b, st[i + 1]), za = b.zs - b.L * st[i], zb = b.zs - b.L * st[i + 1], tm = (st[i] + st[i + 1]) / 2; for (let k = 0; k < 7; k++) { if (!f(tm, k)) continue; const v = [[A[k], za], [Bp[k], zb], [A[k + 1], za], [Bp[k], zb], [Bp[k + 1], zb], [A[k + 1], za]]; if (sd < 0) { [v[1], v[2]] = [v[2], v[1]];[v[4], v[5]] = [v[5], v[4]]; } const vert = Math.abs(A[k][0] - A[k + 1][0]) < Math.abs(A[k][1] - A[k + 1][1]) * 1.2 || Math.abs(A[k][1] - Bp[k][1]) > .1; for (const [[x, y], z] of v) { p.push(sd * x, y, z); uv.push(vert ? .06 : sd * x / eu, z / ev); } } }
  return bg(p, uv);
}
const inCo = (b, t) => t > b.co[0] && t < b.co[1], woodF = b => (t, k) => b.dinghy ? false : inCo(b, t) ? k === 4 || k === 6 : (b.id === 'ketch' || b.id === 'goelette') && !(b.cb && t > b.cb[0] && t < b.cb[1] && k > 2) && !(b.ab && t > b.ab[0] && t < b.ab[1] && k > 2);
const skidF = b => (t, k) => { const rouf = [b.cb, b.ab].some(c => c && t > c[0] && t < c[1]); return b.dinghy ? inCo(b, t) && k === 6 : inCo(b, t) ? k === 0 : rouf ? k < 2 || k > 3 : k > 0; };   // antidérapant là où l'on marche
function winGeo(b, c) { const p = [], id = [], n = 24, a = c[0] + (c[1] - c[0]) * .1, z = c[0] + (c[1] - c[0]) * .82; for (const sd of [-1, 1]) for (let w = 0; w < (b.id === 'goelette' ? 5 : 3); w++) { const W = b.id === 'goelette' ? 5 : 3, t0 = lerp(a, z, w / W), t1 = lerp(a, z, (w + .82) / W); const o = p.length / 3; for (let i = 0; i <= n / 3; i++) { const t = lerp(t0, t1, i / (n / 3)), P = deckProf(b, t), [x0, y0] = P[3], [x1, y1] = P[4], q = v => [sd * (lerp(x0, x1, v) + .012), lerp(y0, y1, v), b.zs - b.L * t]; p.push(...q(.32), ...q(.78)); if (i) { const k = o + i * 2; id.push(k - 2, k - 1, k, k - 1, k + 1, k); } } } return bg(p, null, id); }

// ----- voiles -----
const shape = u => u < .42 ? 1 - ((.42 - u) / .42) ** 2 : 1 - ((u - .42) / .58) ** 2, mastX = (b, m, y) => b.masts[m].z + .05;
function fillSail(b, s, p, nu, nv, st, t) {                                  // st : ang, side, up, reef, furl, fill, flap, bub, tw
  const d = s, frac = d.t === 'boom' ? Math.sqrt(1 - .27 * st.reef) : 1, [T0, T1] = b.stay; let o = 0; const spi = d.t === 'spi', dep = (spi ? d.am ? .17 : .26 : d.t === 'stay' ? .135 : .12) * (1 + (st.cr || 0) * .75);
  for (let j = 0; j <= nv; j++) {
    const v = j / nv, vv = 1 - frac + v * frac; let c, x0 = 0, y0, z0, a = st.ang + st.side * st.tw * v * (1 - .3 * v);
    if (d.t === 'boom') { c = lerp(d.E, d.E * (d.tete || .12), Math.pow(vv, 1.08)) + d.ro * Math.sin(Math.PI * vv) ** .9 * (1 - .2 * vv) * (1 - st.reef * .12); y0 = d.yb + .06 + v * (d.P * frac) * Math.max(.02, st.up); z0 = mastX(b, d.m); }
    else if (d.t === 'stay') { const f = Math.max(.02, st.furl), q = .02 + v * .95 * lerp(.72, 1, f) * (d.gu || 1); c = lerp(d.foot, .05, v) * f; y0 = lerp(T0[0], T1[0], q); z0 = lerp(T0[1], T1[1], q); y0 = lerp(T0[0], y0, Math.max(.03, st.up)); }
    else { const bow = Math.sin(Math.PI * Math.pow(v, .85)); c = d.foot * (Math.pow(1 - v, .62) * .92 + .32 * bow); y0 = T0[0] + .25 + v * d.h * Math.max(.02, st.up); z0 = lerp(b.zb - .25, b.masts[0].z - .1, Math.pow(v, 1.5)) - bow * d.foot * .14; x0 = -st.side * bow * d.foot * .26 * st.fill; a -= st.side * bow * .25; if (d.am) { c = d.foot * (Math.pow(1 - v, .8) * .97 + .16 * bow + .03); y0 = lerp(d.am[0], d.tete[0], v * Math.max(.02, st.up)); z0 = lerp(d.am[1], d.tete[1], v) - bow * d.foot * .03; x0 = -st.side * bow * d.foot * .09 * st.fill; } }
    const dx = -Math.sin(a), dz = Math.cos(a), nx = -Math.cos(a) * st.side, nz = -Math.sin(a) * st.side;
    for (let i = 0; i <= nu; i++) { const u = i / nu, w = c * (st.fill * dep * (spi ? (.35 + .75 * Math.sin(Math.PI * Math.pow(v, .8))) : 1 - .25 * v) * (spi ? Math.sin(Math.PI * Math.pow(u, .85)) * 1.25 : shape(u)) + st.flap * (spi ? .2 : .13) * Math.pow(u, .8) * Math.sin(u * 7 - t * 15 + v * 4.2) + st.flap * .05 * Math.sin(u * 15 - t * 27 + v * 9) * u - st.bub * Math.exp(-(((u - .14) / .1) ** 2)) * (1 + Math.sin(t * 11 + v * 7))); p[o++] = x0 + dx * u * c + nx * w; p[o++] = y0 - (spi ? Math.sin(Math.PI * u) * d.h * .035 * (1 - v) * -1 : 0); p[o++] = z0 + dz * u * c + nz * w; }
  }
}
function gridIdx(nu, nv) { const id = []; for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const o = j * (nu + 1) + i, n = o + nu + 1; id.push(o, o + 1, n, o + 1, n + 1, n); } return id; }
const sailUni = { uSV: { value: V3() }, uSC: { value: V3() } };
const sailMat = map => { const m = new THREE.MeshStandardMaterial({ map, roughness: .62, side: THREE.DoubleSide, envMapIntensity: .75 }); m.onBeforeCompile = s => { Object.assign(s.uniforms, sailUni); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec3 uSV,uSC;').replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\n reflectedLight.directDiffuse+=diffuseColor.rgb*uSC*max(dot(-normal,uSV),0.)*.17;'); }; return m; };
const cloth = (b, s) => canvasTex(512, 1024, (c, w, h) => {
  const dark = b.id === 'goelette'; if (b.race && s.t === 'spi') {                                              // gennaker : laizes en éventail depuis les trois angles, grand aplat rouge
    c.fillStyle = '#f1f2f0'; c.fillRect(0, 0, w, h); c.fillStyle = b.c.acc; c.beginPath(); c.moveTo(0, h * .46); c.lineTo(w, h * .20); c.lineTo(w, h * .40); c.lineTo(0, h * .70); c.fill(); c.fillStyle = '#15191c'; c.beginPath(); c.moveTo(0, h * .73); c.lineTo(w, h * .43); c.lineTo(w, h * .46); c.lineTo(0, h * .77); c.fill();
    c.strokeStyle = 'rgba(30,40,50,.20)'; c.lineWidth = 1.6; for (const [x, y, a0, a1] of [[0, h, -1.5, -.05], [w, h, Math.PI + .05, Math.PI + 1.5], [w * .5, 0, .9, 2.24]]) for (let i = 0; i <= 9; i++) { const q = lerp(a0, a1, i / 9); c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(q) * h * .5, y + Math.sin(q) * h * .5); c.stroke(); } for (let i = 1; i < 10; i++) { c.beginPath(); c.moveTo(0, h * i / 10 + 8); c.quadraticCurveTo(w / 2, h * i / 10 - 8, w, h * i / 10 + 8); c.stroke(); } return; }
  if (s.t === 'spi') { const cs = b.id === 'quillard' ? ['#e23c22', '#f8f4e8', '#f2b21d'] : ['#143d5c', '#f8f4e8', '#4fa3c7']; c.fillStyle = cs[1]; c.fillRect(0, 0, w, h); c.fillStyle = cs[0]; c.beginPath(); c.moveTo(0, h); c.lineTo(w, h); c.lineTo(w, h * .62); c.quadraticCurveTo(w * .5, h * .5, 0, h * .7); c.fill(); c.fillStyle = cs[2]; c.beginPath(); c.moveTo(0, h * .7); c.quadraticCurveTo(w * .5, h * .5, w, h * .62); c.lineTo(w, h * .5); c.quadraticCurveTo(w * .5, h * .38, 0, h * .58); c.fill(); c.fillStyle = cs[0]; c.beginPath(); c.moveTo(0, 0); c.lineTo(w, 0); c.lineTo(w, h * .16); c.quadraticCurveTo(w * .5, h * .06, 0, h * .24); c.fill(); c.strokeStyle = 'rgba(20,30,40,.14)'; c.lineWidth = 1.5; for (let i = 1; i < 12; i++) { c.beginPath(); c.moveTo(0, h * i / 12 + 20); c.quadraticCurveTo(w / 2, h * i / 12 - 40, w, h * i / 12); c.stroke(); } return; }
  c.fillStyle = b.c.sail; c.fillRect(0, 0, w, h); c.strokeStyle = dark ? 'rgba(60,18,8,.4)' : 'rgba(90,96,90,.28)'; c.lineWidth = 1.5; const np = 6 + Math.round(b.masts[0].h / 1.6); if (dark) for (let i = 1; i < 9; i++) { c.beginPath(); c.moveTo(w * i / 9, 0); c.lineTo(w * i / 9, h); c.stroke(); } else for (let i = 1; i < np; i++) { c.beginPath(); c.moveTo(0, h * i / np + 9); c.quadraticCurveTo(w / 2, h * i / np - 5, w, h * i / np + 9); c.stroke(); }
  if (!dark) { c.fillStyle = 'rgba(16,49,61,.8)'; for (const y of [.25, .5, .75]) c.fillRect(0, h * y, w, 4); } if (s.t === 'boom') { c.fillStyle = dark ? 'rgba(60,18,8,.3)' : 'rgba(120,120,108,.35)'; for (const y of [.12, .32, .58, .84]) c.fillRect(0, h * y + 5, w, 6); for (let r = 1; r <= s.reefs; r++) { const yy = h * (1 - (1 - Math.sqrt(1 - .27 * r))); c.fillStyle = dark ? 'rgba(240,220,180,.55)' : 'rgba(60,70,80,.55)'; for (let i = 0; i < 14; i++) c.fillRect(w * (i + .4) / 14, yy, 9, 4); } }
  if (s.k === 'gv' && !dark) { c.fillStyle = b.c.acc; c.beginPath(); c.arc(w * .5, h * .2, 37, Math.PI, 0); c.fill(); c.fillStyle = '#10313d'; for (let k = 0; k < 2; k++) { c.beginPath(); for (let i = 0; i <= 40; i++) c.lineTo(w * .5 - 45 + i * 2.25, h * .2 + 10 + k * 13 + Math.sin(i / 40 * 4 * Math.PI) * 3.5); for (let i = 40; i >= 0; i--) c.lineTo(w * .5 - 45 + i * 2.25, h * .2 + 16 + k * 13 + Math.sin(i / 40 * 4 * Math.PI) * 3.5); c.fill(); } }
  if (s.t === 'stay' && !dark) { c.fillStyle = b.c.acc; c.beginPath(); c.moveTo(0, h); c.lineTo(w, h); c.lineTo(w, h * .93); c.quadraticCurveTo(w * .5, h * .955, 0, h * .9); c.fill(); if (b.motor) { c.fillRect(w * .93, 0, w * .07, h); } }
});

// ----- gréement et accastillage fixes -----
const tHaub = b => (b.zs - .55) / b.L;
const ailMat = (() => { const s = new THREE.Shape(); for (let i = 0; i <= 18; i++) { const a = i / 18 * 2 * Math.PI, u = (1 - Math.cos(a)) / 2, e = 1.45 * (Math.sqrt(u) - u * .55 - u * u * .45) * Math.sign(Math.sin(a) || 1); s[i ? 'lineTo' : 'moveTo'](e, u * 2 - 1); } const g = new THREE.ExtrudeGeometry(s, { depth: 1, bevelEnabled: false, steps: 1, curveSegments: 1 }).toNonIndexed(); g.translate(0, 0, -.5); g.rotateX(Math.PI / 2); return crease(g); })();       // section d'aile, bord d'attaque vers l'avant
function rigInto(M, b, lod) {
  if (b.multi?.tri) {                                                          // le mât-aile pivote : il est à part (buildBoat), sauf de loin. Haubans loin sur les flotteurs, losange sur le mât
    const m = b.masts[0], n = '#1b1f22', [T0, T1] = b.stay, y0 = 12.4; if (lod) M.add(cylT, n, T(0, (m.y + m.h) / 2, m.z, .15, m.h - m.y + .1, .15));
    for (const sd of [-1, 1]) { M.bar(V3(sd * b.multi.x, 1.22, 1.60), V3(sd * .10, T1[0], m.z + .05), .0105, n); M.bar(V3(sd * b.multi.x, 1.22, 1.56), V3(sd * .10, y0, m.z + .05), .0080, n); }
    M.bar(V3(0, T0[0], T0[1]), V3(0, T1[0], T1[1]), .0095, n); return;
  }
  if (b.multi) {                                                               // pas de pataras : les haubans partent loin sur l'arrière, et des losanges raidissent le mât
    const m = b.masts[0], al = '#c4c9ca', ac = '#b9c1c4', [T0, T1] = b.stay, by = 12.6, r = m.h * .0062 + .006; M.bar(V3(0, m.y - .1, m.z), V3(0, m.h + .1, m.z), r, al, cylT);
    for (const sd of [-1, 1]) { const a = V3(sd * 3.80, sheerB(b, tHaub(b)) + .1, .55), c = V3(sd * 1.35, by, -.80), u = c.clone().sub(a).normalize(); M.bar(a.clone().addScaledVector(u, .45), c, .0068, ac); M.bar(c, V3(0, T1[0], m.z), .0068, ac); M.bar(V3(sd * r, by - .05, m.z), c, .030, al); M.bar(V3(sd * r, m.y + .9, m.z + .02), c, .0055, ac); M.bar(a.clone().add(V3(0, 0, -.10)).addScaledVector(u, .02), V3(sd * r, by - .5, m.z), .0055, ac); }
    M.bar(V3(0, T0[0], T0[1]), V3(0, T1[0], T1[1]), .0085, ac); return;
  }
  if (b.quille) {                                                              // mât-aile en carbone, haubans écartés par deux arcs de pont, trinquette et grand foc roulé à l'étrave
    const m = b.masts[0], n = '#1b1f22', [XA, YA, ZA] = [4.05, 1.98, -.35], [T0, T1] = b.stay; M.add(lod ? cylT : ailMat, n, T(0, (m.y + m.h) / 2, m.z, .15, m.h - m.y + .1, lod ? .15 : .26));
    for (const sd of [-1, 1]) { M.bar(V3(sd * XA, YA + .06, ZA), V3(sd * .10, T1[0], m.z + .05), .0085, n); M.bar(V3(sd * XA, YA + .06, ZA - .03), V3(sd * .10, 12.4, m.z + .05), .0075, n); }
    M.bar(V3(0, T0[0], T0[1]), V3(0, T1[0], T1[1]), .0085, n); M.bar(V3(0, sheerB(b, .98) + .2, b.zb + .45), V3(0, 26.2, m.z - .2), .042, '#c8cccd'); return;
  }
  const spar = b.id === 'goelette' ? '#a8763e' : b.L > 8 ? '#c4c9ca' : '#23292d', steel = '#b9c1c4', lk = lod ? 1.8 : 1;
  b.masts.forEach((m, i) => { const r = m.h * .0062 + .006, bx = halfB(b, (b.zs - m.z - .1) / b.L) * .93, ty = i || b.id === 'goelette' ? m.h * .93 : b.stay[1][0]; M.bar(V3(0, b.dinghy ? .11 : m.y - .1, m.z), V3(0, m.h + .1, m.z), r, spar, cylT); const n = m.h > 12 ? 2 : 1, wr = .0045 * Math.sqrt(b.L / 6) * lk + .002; const lv = n === 2 ? [.4, .7] : [.52];
    for (const sd of [-1, 1]) { let a = V3(sd * bx, sheerB(b, (b.zs - m.z) / b.L), m.z + .25); for (const q of lv) { const y = lerp(m.y, ty, q), c = V3(sd * bx * (q < .5 ? .62 : .5), y, m.z + .1); M.bar(a, c, wr, steel); M.bar(c, V3(0, y - .04, m.z), .018 * Math.sqrt(b.L / 6), spar); a = c; } M.bar(a, V3(0, ty, m.z), wr, steel); if (n === 2 && !lod) M.bar(V3(sd * bx * .95, sheerB(b, .5), m.z + .7), V3(0, lerp(m.y, ty, .4), m.z), wr, steel); } });
  const [T0, T1] = b.stay, wr = .0055 * Math.sqrt(b.L / 6) * lk + .002; M.bar(V3(0, T0[0], T0[1]), V3(0, T1[0], T1[1]), wr, steel); if (b.masts[1]) M.bar(V3(0, b.masts[0].h * .98, b.masts[0].z), V3(0, b.masts[1].h * .96, b.masts[1].z), wr, steel); if (b.L > 8 && b.id !== 'ketch') { const m = b.masts[b.masts.length - 1]; M.bar(V3(0, m.h, m.z), V3(0, sheerB(b, 0) + .1, b.zs - .1), wr, steel); }
  if (b.id === 'goelette') { M.bar(V3(0, sheerB(b, 1) - .1, b.zb + .4), V3(0, sheerB(b, 1) + .28, b.zb - 1.5), .085, spar); M.bar(V3(0, sheerB(b, 1) + .28, b.zb - 1.45), V3(0, T1[0] + 1.2, T1[1]), wr, steel); }
}
function gearInto(M, b, neuf) {                                                    // filières, balcons, roue, capots, winchs
  const st = '#c2cacd', cY = t => sheerB(b, t); if (b.L > 8) { const n = Math.round(b.L / 1.55), hs = .62, P = []; for (let i = 0; i <= n; i++) { const t = lerp(.015, .955, i / n); for (const sd of [-1, 1]) { const x = sd * (halfB(b, t) - .07), a = V3(x, cY(t), b.zs - b.L * t), c = V3(x, cY(t) + hs, b.zs - b.L * t); M.bar(a, c, .014, st); (P[sd < 0 ? 0 : 1] ??= []).push(c); } } for (const L of P) for (let i = 1; i < L.length; i++) { M.bar(L[i - 1], L[i], .006, st); M.bar(L[i - 1].clone().setY(L[i - 1].y - .3), L[i].clone().setY(L[i].y - .3), .005, st); } const f = P.map(l => l[l.length - 1]), tip = V3(0, cY(1) + hs + .06, b.zb + .12); M.bar(f[0], tip, .016, st); M.bar(f[1], tip, .016, st); M.bar(P[0][0], P[1][0], .016, st); M.bar(P[0][0].clone().setY(P[0][0].y - .3), P[1][0].clone().setY(P[1][0].y - .3), .014, st); }
  if (b.cb && !neuf) { const [k0, k1, r0, r1] = b.cb, y = t => cY(t) + lerp(r0, r1, (t - k0) / (k1 - k0)) + .09, zz = t => b.zs - b.L * t; for (const q of b.id === 'goelette' ? [.2, .5, .8] : [.55, .85]) { const t = lerp(k0, k1, q); M.add(box, '#1c2b33', T(0, y(t) + .015, zz(t), .55, .06, .55)); } M.add(box, b.id === 'goelette' ? '#8a5a2c' : '#e4e0d4', T(0, y(k0 + .03) + .02, zz(k0 + .035), .75, .07, 1)); M.add(box, '#2a1c12', T(0, cY(k0) + r0 * .45, zz(k0) + .015, .6, r0 * .95, .03));
  }
}

// ===== Le bateau du joueur =====
const boat = new THREE.Group(); boat.rotation.order = 'YXZ'; scene.add(boat);
// Une voile est trop mince pour l'ombre fine du pont : elle la reçoit d'elle-même en moirage. Son ombre part donc 25 cm plus loin.
const uRecul = { value: 0 }, mOmbreVoile = new THREE.MeshDepthMaterial({ side: THREE.DoubleSide }); mOmbreVoile.onBeforeCompile = s => { s.uniforms.uRecul = uRecul; s.vertexShader = 'uniform float uRecul;\n' + s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n gl_Position.z+=uRecul;'); };
const add = (g, m, p = boat) => { const o = new THREE.Mesh(g, m); o.castShadow = o.receiveShadow = true; p.add(o); return o; };
const mRope = std('#f1ead9', .85), mRed = std('#e23c22', .85), mCar = std('#23292d', .34, .35), mAlu = std('#c4c9ca', .35, .4), mWood = std('#a8763e', .5); let K = null;
const lamp = (c, x, y, z, r = .04) => { const m = add(new THREE.SphereGeometry(r, 10, 8), new THREE.MeshBasicMaterial({ color: c })); m.position.set(x, y, z); m.castShadow = false; (K.lampes ||= []).push({ m, c }); };
function buildBoat() {
  sonde.due = true;
  boat.traverse(o => { if (o.isBatchedMesh) o.dispose(); if (o.geometry && !o.geometry.userData.garde && ![cyl, cylT, cylH, box, sph].includes(o.geometry)) o.geometry.dispose(); if (o.material?.map && !o.material.userData.garde && o.material.map !== mOmbre.map) { o.material.map.dispose(); o.material.dispose(); } }); boat.clear(); const b = B; K = { pres: [], b, sails: [], booms: [] }; const spar = b.id === 'goelette' ? mWood : b.L > 8 ? mAlu : mCar;
  const neuf = b.id === 'croiseur', fait = MOD[b.id]; K.bast = null; const mCoque = new THREE.MeshPhysicalMaterial({ map: hullTex(b), roughness: .28, clearcoat: .8, clearcoatRoughness: .12, side: fait?.coque ? THREE.FrontSide : THREE.DoubleSide, vertexColors: !!fait?.coque });
  if (fait?.coque) { fait.coque.material = b.race ? numeroCoque(creuser(mCoque), b.multi ? '21' : '118', b.multi ? [.560, .400, .050, .20] : [.345, .385, .085, .31]) : creuser(mCoque); fait.coque.castShadow = true; boat.add(fait.coque, fait.detail); K.pres.push(fait.detail); } else add(hullGeo(b, 56, 18), mCoque);
  const pont = (nom, f, ...e) => { const g = deckGeo(b, (t, k) => !(neuf && (t < .303 || t < .742 && k > 1)) && f(t, k), 44, ...e); if (g.attributes.position.count) add(crease(g), matiere(nom)); }, wf = woodF(b), sf = skidF(b);
  if (fait) boat.add(fait[b.id]); else { pont('teck', wf); pont('antiderapant', (t, k) => !wf(t, k) && sf(t, k), .048, .048); pont('gelcoat', (t, k) => !wf(t, k) && !sf(t, k)); } if (neuf) boat.add(MOD.cockpit.cockpit, MOD.rouf.rouf, MOD.pont.pont);
  if (b.cb && !neuf && !fait) add(winGeo(b, b.cb), std('#0d1a20', .12, .2, { side: THREE.DoubleSide }));
  const M = new Mesher(); rigInto(M, b); if (neuf) { const F = new Mesher(); gearInto(F, b, true); K.filieres = add(F.geo(), std('#ffffff', .38, .15, { vertexColors: true })); } else if (!fait) gearInto(M, b); add(M.geo(), std('#ffffff', .38, .15, { vertexColors: true, side: THREE.DoubleSide }));
  // penon de tête de mât
  const mt = b.masts.reduce((a, m) => m.h > a.h ? m : a), v = K.vane = new THREE.Group(), vk = Math.max(1, b.L / 8); v.position.set(0, mt.h + .3 * vk, mt.z); v.scale.setScalar(vk); boat.add(v); link(add(cyl, mCar), V3(0, mt.h, mt.z), V3(0, mt.h + .3 * vk, mt.z), .008); const s = new THREE.Shape(); s.moveTo(-.16, .1); s.lineTo(0, 0); s.lineTo(.16, .1); s.lineTo(.16, .24); s.lineTo(0, .16); s.lineTo(-.16, .24); const vm = new THREE.MeshBasicMaterial({ color: '#ff5136', side: THREE.DoubleSide }); add(new THREE.ShapeGeometry(s), vm, v).rotation.x = Math.PI / 2; const cn2 = add(new THREE.ConeGeometry(.05, .2, 8), vm, v); cn2.rotation.x = -Math.PI / 2; cn2.position.z = -.38; link(add(cyl, mCar, v), V3(0, 0, -.36), V3(0, 0, .2), .007);
  // safran, barre ou roue
  if (b.wheel) {                                                                // postes faits dans blender/barre.py, chacun avec son plan ; la goélette a sa roue et son habitacle à elle
    const F = MOD.barre, w = K.wheel = new THREE.Group(), p = new THREE.Group(), [po, ro] = { ketch: ['poste_ketch', 'roue_bois'], catamaran: ['pupitre', 'roue_cuir'] }[b.id] || ['poste', 'roue'], go = b.id === 'goelette', q = K.pb = go ? { ...JSON.parse(F.coffret.userData.plan), ...PBG } : JSON.parse(F[po].userData.plan);
    K.wr = q.r; w.position.set(0, b.co[2] + q.hy, b.wz + q.hz); p.position.set(0, b.co[2], b.wz); w.add(go ? fait.roue : F[ro]); boat.add(w, p); if (go) { const c = new THREE.Group(); c.position.set(q.tab[0], q.tab[1], q.tab[2]); c.add(F.coffret); p.add(c); } else p.add(F[po]); if (neuf) p.add(F.table);
  }
  else if (b.multi?.tri) {                                                     // trois safrans et une barre, un foil courbe par flotteur, un mât qui pivote
    const f = fait[b.id].userData, [x, y, z] = f.pivot, [xf, yf, zf] = f.pivot_f, [cx, cy] = f.foil_c, g = (px, py, pz, o, k = 1) => { const q = new THREE.Group(); q.position.set(px, py, pz); q.scale.x = k; q.add(o); boat.add(q); return q; }, ma = b.masts[0]; K.tl = 2.0; K.rud = g(x, y, z, fait.safran); K.ruds = [g(xf, yf, zf, fait.safran_f), g(-xf, yf, zf, fait.safran_f.clone())];
    const [ym, ...zm] = f.moulins; K.mou = { g: zm.map((q, i) => g(0, ym, q, i ? fait.moulin.clone() : fait.moulin)), a: 0, v: 0, y: ym, z: zm[0] }; K.fk = [0, 0]; K.foil = [g(cx, cy, 0, fait.foil), g(-cx, cy, 0, fait.foil.clone(), -1)]; const mg = ailMat.clone(); mg.translate(0, 0, -.35); K.mat = g(0, 0, ma.z, new THREE.Mesh(mg, std('#1b1f22', .38, .15))); const mo = K.mat.children[0]; mo.scale.set(.135, ma.h - ma.y + .15, .33); mo.position.y = (ma.y + ma.h) / 2; mo.castShadow = mo.receiveShadow = true;
    const L = new Mesher(), n = '#1b1f22'; for (const sd of [-1, 1]) { const c = V3(sd * 1.05, 12.4, -.30); L.bar(V3(sd * .06, 12.4, -.1), c, .032, n); L.bar(V3(sd * .10, ma.y + .5, -.1), c, .006, n); L.bar(c, V3(sd * .06, 23.2, -.1), .006, n); } g(0, 0, 0, new THREE.Mesh(L.geo(), matMerged)); const lo = boat.children.at(-1); boat.remove(lo); K.mat.add(lo); K.stick = add(cyl, mCar);
  } else if (b.quille) {                                                       // deux safrans et leurs barres, deux foils, la quille
    const { pivot: [x, y, z], axe_quille: aq } = fait[b.id].userData; K.tl = 1.85; [K.rud, K.rud2] = [1, -1].map(s => { const g = new THREE.Group(); g.position.set(s * x, y, z); g.add(s > 0 ? fait.safran : fait.safran.clone()); boat.add(g); return g; });
    K.foil = [1, -1].map(s => { const g = new THREE.Group(); g.scale.x = s; g.add(s > 0 ? fait.foil : fait.foil.clone()); boat.add(g); return g; }); const k = K.kq = new THREE.Group(); k.position.set(...aq); k.add(fait.quille); boat.add(k); K.stick = add(cyl, mCar);
  } else { const q = b.L / 6.2, r = K.rud = new THREE.Group(); r.position.set(0, sheerB(b, 0) + .06, b.zs + .05); boat.add(r); K.tl = 1.15 * q; if (fait) r.add(fait.safran); else { add(new THREE.BoxGeometry(.035, 1.25 * q, .3 * q), std('#f4f1e8', .35), r).position.set(0, -.62 * q, .1); add(new THREE.BoxGeometry(.07, .3 * q, .2), mCar, r).position.set(0, -.02, .03); link(add(cyl, mWood, r), V3(0, .1, .05), V3(0, .2, -K.tl), .022); } K.stick = add(cyl, mCar); }
  const q = b.L / 6.2; if (fait && b.L > 8) { const { feu: [x, y, z], poupe } = fait[b.id].userData; lamp('#ff2a1a', -x - .006, y, z - .012, .021); lamp('#10e07a', x + .006, y, z - .012, .021); lamp('#ffffff', ...poupe, .017); } else if (fait?.moteur) { const [x, y, z] = fait[b.id].userData.feu; lamp('#ff2a1a', -x, y, z, .017); lamp('#10e07a', x, y, z, .017); lamp('#ffffff', .22, sheerB(b, 0) - .05, b.zs + .012, .016); } else if (neuf) { const [x, y, z, y0] = MOD.pont.pont.userData.feu; lamp('#ff2a1a', -x - .016, y, z - .016, .021); lamp('#10e07a', x + .016, y, z - .016, .021); lamp('#ffffff', .30, y0, b.zs + .043, .017); } else if (!b.dinghy) { lamp('#ff2a1a', -.16 * q, sheerB(b, .97) + .08, b.zb + .12 * q, .04 * Math.sqrt(q)); lamp('#10e07a', .16 * q, sheerB(b, .97) + .08, b.zb + .12 * q, .04 * Math.sqrt(q)); lamp('#ffffff', 0, sheerB(b, 0) + .1, b.zs - .02, .04 * Math.sqrt(q)); } if (b.L > 8) K.steam = null;
  // voiles et bômes
  for (const sl of S.sl) { const d = sl.d, big = b.L > 8, nu = d.t === 'boom' ? 14 : 12, nv = big ? 24 : 20, p = new Float32Array((nu + 1) * (nv + 1) * 3), uv = []; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) uv.push(i / nu, j / nv); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(gridIdx(nu, nv)); const m = add(g, voileMat(b, d)); m.frustumCulled = false; m.customDepthMaterial = mOmbreVoile; const k = { sl, d, m, g, p, nu, nv, fill: 1, fr: 1, q: K.sails.length * 3 };
    if (d.t === 'boom') { const bo = k.boom = new THREE.Group(); bo.position.set(0, d.yb, b.masts[d.m].z); boat.add(bo); bo.add(k.esp = bomeDe(b, d, DECK[b.id].tv[d.k]?.[0] ?? d.E * .8)); k.roll = add(new THREE.CapsuleGeometry(1, 1, 4, 10), std(b.id === 'goelette' ? '#8f4128' : b.c.acc, .8), bo); } if (d.t === 'stay') k.furl = add(cyl, std(b.id === 'goelette' ? '#8f4128' : b.c.acc, .8)); K.sails.push(k); }
  K.vifs = new Vifs(S.sl.length * 3 + (b.race ? 2 : 0)); if (b.race) { K.bast = [1, -1].map((s, i) => ({ s, q: S.sl.length * 3 + i, k: s === S.side ? 1 : 0 })); for (const e of K.bast) K.vifs.teinte(e.q, '#20262a'); } boat.add(K.vifs.m); K.sails.forEach(k => [0, 1, 2].forEach(i => K.vifs.teinte(k.q + i, k.d.t === 'boom' ? i < 2 ? TEINTES[0] : '#2c6f9e' : i ? '#c23a22' : '#c23a22')));
  // penons
  const N = 9, G = 5, P = K.tp = new Float32Array(N * (G + 1) * 6), col = [], id = [], ca = new THREE.Color('#e0301a'), cb2 = new THREE.Color('#0c9a5c'); for (let k = 0; k < N; k++) for (let i = 0; i <= G; i++) for (let e = 0; e < 2; e++) { const c = k < 6 && k % 2 ? cb2 : ca; col.push(c.r, c.g, c.b); if (i < G && !e) { const o = (k * (G + 1) + i) * 2; id.push(o, o + 1, o + 2, o + 1, o + 3, o + 2); } } const tg2 = K.tg = new THREE.BufferGeometry(); tg2.setAttribute('position', new THREE.BufferAttribute(P, 3)); tg2.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); tg2.setIndex(id); const tm2 = new THREE.Mesh(tg2, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide })); tm2.frustumCulled = false; boat.add(tm2);
  boat.traverse(o => { o.layers.enable(1); o.layers.enable(2); }); buildDeck(b); if (fait && !b.dinghy) for (const o of fait[b.id].children) { const n = o.material.name; o.castShadow = (b.race ? 'gelcoat' : 'gelcoat teck noir vernis').includes(n); o.layers.set(0); if (n === 'gelcoat' || n === 'vernis') { o.layers.enable(1); o.layers.enable(2); } if (n === 'teck') o.layers.enable(2); } if (fait?.detail) for (const o of fait.detail.children) { o.layers.set(0); o.castShadow = !b.race && o.material.name === 'noir'; } buildCrew(); for (const o of Object.values(MOD.barre)) o.visible = true; for (const o of Object.values(MOD.barre)) if (o.isMesh) { o.layers.set(0); o.castShadow = !['corde', 'rouge'].includes(o.material.name); } if (neuf) { boat.add(MOD.loin.loin); MOD.loin.loin.traverse(o => { o.layers.set(0); o.layers.enable(1); }); K.pres.push(MOD.cockpit.cockpit, MOD.rouf.rouf, MOD.pont.pont, MOD.barre.roue, MOD.barre.poste, MOD.barre.table); } if (neuf) for (const [q, ombre, sonde] of [[MOD.cockpit.cockpit, 'gelcoat', 'gelcoat teck'], [MOD.rouf.rouf, 'gelcoat toile teck noir', 'gelcoat toile'], [MOD.pont.pont, 'inox gelcoat', '']]) for (const o of q.children) { const n = o.material.name; o.castShadow = ombre.includes(n); o.layers.set(0); if (sonde && sonde.split(' ').includes(n)) o.layers.enable(2); } if (neuf) monterCabine();   // ni l'intérieur ni l'équipement ne se voient dans l'eau
  // paramètres du shader d'eau et des ombres
  if (b.multi?.tri) { wu.uHB.value.set(.60, b.tr, b.L, b.zs); wu.uHK.value.set(b.Tc, .40, .40, b.oh[1]); } else if (b.multi) { wu.uHB.value.set(b.multi.b * .76, b.tr, b.L, b.zs); wu.uHK.value.set(b.Tc, .38, .38, b.oh[1]); } else if (b.quille) { wu.uHB.value.set(b.b * .8, b.tr, b.L, b.zs); wu.uHK.value.set(b.Tc, 1, 1, b.oh[1]); } else { wu.uHB.value.set(b.b, b.tr, b.L, b.zs); wu.uHK.value.set(b.Tc, b.fb[0], b.fb[1], b.oh[1]); } wu.uXC.value = (b.multi?.x || 0) * (b.multi?.tri ? -1 : 1); wu.uFo.value.set(...b.fo || FO); wu.uHA.value = b.oh[0]; let a = 0, z = 1; while (keelB(b, a) > 0 && a < .4) a += .005; while (keelB(b, z) >= 0 && z > .6) z -= .005; wu.uWL.value.set(a, z); wu.uGS.value = Math.max(26, b.L * 3.6);
  const hm = mt.h, sc = sun.shadow.camera, e = hm * .72; Object.assign(sc, { left: -e, right: e, top: e, bottom: -e, near: 1, far: hm * 5 }); sc.updateProjectionMatrix(); sun.shadow.bias = -.02 / (hm * 5); sun.shadow.normalBias = .02; uRecul.value = .5 / (hm * 5); K.hm = hm; K.q = q;
}
// Le détail du croiseur ne se dessine que de près ; au-delà de 11 m, la pièce légère le remplace.
function majPres() { if (!K.pres.length) return; const loin = O.cam !== 1 && cam.position.distanceTo(boat.position) > (B.multi || B.quille ? 15 : 11); for (const o of K.pres) o.visible = !loin && !(CAB.ded && o.userData.haut); if (K.filieres) MOD.loin.loin.visible = K.filieres.visible = loin; }
const solPont = b => (x, z) => z > b.zs || z < b.zb ? -9 : surfY(b, x, z);                       // une écoute molle se pose sur le pont
function updBoat(t) {
  const b = B, sd = S.side; K.vane.rotation.y = -S.awa; if (K.wheel) K.wheel.rotation.z = -S.helm * 2.6; else K.rud.rotation.y = S.helm * 36 * RAD; if (b.multi?.tri) {
    let v = 0; for (const w of Object.values(K.deck.win)) { v += Math.abs(w.a - (w.am ?? w.a)); w.am = w.a; } K.mou.v = v; K.mou.a += Math.min(v * 1.4, .28); for (const g of K.mou.g) g.rotation.x = -K.mou.a;   // une écoute bordée fait tourner le moulin
    for (const g of K.ruds) g.rotation.y = K.rud.rotation.y; K.mat.rotation.y = -sd * Math.min(1, .45 + .4 * Math.abs(S.sl[0].ang)); K.foil.forEach((g, i) => { const s = i ? -1 : 1; K.fk[i] += ((s === -sd ? S.fo : 0) - K.fk[i]) * .03; g.rotation.z = s * (1 - K.fk[i]) * 45 * RAD; });   // le foil sous le vent seul travaille ; le mât s'aligne sur le vent
  }
  if (b.quille) { K.rud2.rotation.y = K.rud.rotation.y; const [fx, fy] = MOD.imoca.imoca.userData.foil_dir, d = (1 - S.fo) * -1.9; K.foil.forEach((g, i) => { g.position.set((i ? -1 : 1) * fx * d, fy * d, 0); }); K.kq.rotation.z = S.q * b.quille.a; } let o = 0; const P = K.tp, att = {}; let pull = V3(0, sheerB(b, .4), 0);
  for (const k of K.sails) {
    const s = k.sl, d = k.d, vis = s.up > .02 && (d.t !== 'stay' || s.furl > .04); k.m.visible = vis; const al = s.alpha, want = s.back ? -.8 : clamp((al - (d.t === 'spi' ? 6 : 0)) / 9, d.t === 'spi' ? .15 : -1, 1) * (S.cap ? 0 : 1); k.fill += (want - k.fill) * .2; const lo = d.t === 'spi' ? 14 : 7, sc = b.L > 8 ? .6 : 1, st = { ang: s.ang, side: sd, up: s.up, reef: s.reef, furl: s.furl, fill: k.fill, flap: S.cap ? 0 : clamp(1 - Math.abs(al) / lo, 0, 1) * clamp(S.aws / 6, .2, 1.5) * sc + (s.up < .95 ? .25 : 0), bub: clamp(1 - Math.abs(al - 8) / 6, 0, 1) * .05 * sc, cr: s.cr, tw: (s.vr || 0) * RAD * .9 + lerp(.09, .34, clamp(Math.abs(s.ang) / 1.3, 0, 1)) + (d.t === 'stay' ? .05 : 0) };
    if (vis) { fillSail(b, d, k.p, k.nu, k.nv, st, t * sc + (d.m || 0) * 3); k.g.attributes.position.needsUpdate = true; k.g.computeVertexNormals(); const f = d.t === 'boom' ? Math.sqrt(1 - .27 * s.reef) : 1; if (Math.abs(f - k.fr) > .003) { k.fr = f; const uv = k.g.attributes.uv; for (let j = 0, q = 0; j <= k.nv; j++) for (let i = 0; i <= k.nu; i++, q++) uv.setY(q, 1 - f + j / k.nv * f); uv.needsUpdate = true; } }
    const cl = V3(k.p[k.nu * 3], k.p[k.nu * 3 + 1], k.p[k.nu * 3 + 2]); att[s.k] = k;
    if (d.t === 'boom') { const m = b.masts[d.m], an = s.ang; k.boom.rotation.order = 'YXZ'; k.boom.rotation.y = -an; k.boom.rotation.x = s.bal == null ? 0 : (1 - smooth(.5, .95, s.up)) * (1 - s.bal) * .16; const ro = .03 + .075 * Math.sqrt(d.E / 3) * (1 - s.up * (1 - s.reef * .42)); k.roll.visible = s.up < .98 || s.reef > .05; k.roll.position.set(0, .05 + ro * .8, d.E * .5); k.roll.rotation.x = Math.PI / 2; k.roll.scale.set(ro, d.E * .31, ro * 1.25); const tv = K.tv[s.k], e = tv.e, bx = V3(-Math.sin(an) * e, d.yb - k.esp.bas, m.z + Math.cos(an) * e), tr = V3(clamp(-Math.sin(an) * tv.w * 1.4, -tv.w, tv.w), tv.y, tv.z); tv.car.position.set(tr.x, tv.y - (tv.h || .035), tv.z); const T = hyp(s.fx, s.fs) * .22, mou = Math.abs(s.ang) < limit(d, s.sheet) - .03, tn = vis ? mou ? 4 : 30 + T : 60, V = K.vifs, bt = vis && mou ? .05 * st.flap : 0; V.pose(k.q, bx, tr, .006, tn, t, bt); V.pose(k.q + 1, bx.clone().add(V3(0, 0, -.09)), tr.clone().add(b.dinghy ? V3(.012, -.045, 0) : V3(.05, 0, -.06)), .006, tn, t, bt); V.pose(k.q + 2, V3(0, m.y + .1, m.z + .1), V3(-Math.sin(an) * d.E * .33, d.yb - k.esp.bas, m.z + Math.cos(an) * d.E * .33), b.L > 8 ? .0075 : .0035, 20 + T * 2 * (s.hb ?? .6), t); if (s.k === 'gv') pull = tr; }
    else { const tz = d.t === 'spi' ? b.zs - b.L * .06 : K.carZ, fa = q => pointF(b, q, tz), bk = s.back ? -1 : 1; const V = K.vifs, T = hyp(s.fx, s.fs) * .5, r = b.L > 8 ? .0065 : .0045; if (!vis) { V.cache(k.q); V.cache(k.q + 1); } else { V.pose(k.q, cl, fa(-sd * bk), r, 6 + T * (1 - st.flap * .8), t, .16 * st.flap); if (d.t === 'stay') V.pose(k.q + 1, cl, fa(sd * bk), r, 5, t, .05 + .3 * st.flap, solPont(b)); else V.pose(k.q + 1, V3(k.p[0], k.p[1], k.p[2]), V3(0, sheerB(b, .97), b.zb + .1), r, 40 + T, t); } }
    if (k.furl) { const f = 1 - s.furl; k.furl.visible = s.up > .5 && f > .02; const [T0, T1] = b.stay; link(k.furl, V3(0, T0[0] + .15, T0[1]), V3(0, lerp(T0[0], T1[0], .95), lerp(T0[1], T1[1], .95)), .02 + .055 * Math.sqrt(f) * Math.sqrt(b.L / 10)); }
  }
  // Bastaques : celle au vent tient le mât vers l'arrière, l'autre est larguée et ramenée au pied des haubans pour laisser passer la bôme.
  if (K.bast) for (const e of K.bast) { e.k += ((e.s === S.side ? 1 : 0) - e.k) * .04; const u = smooth(0, 1, e.k); if (b.multi) { K.vifs.pose(e.q, V3(e.s * .08, b.stay[1][0], b.masts[0].z + .1), V3(e.s * b.multi.x, 1.22, lerp(2.2, 7.6, u)), .0075, lerp(60, 900, u), t); continue; } const z = lerp(.2, 7.95, u), x = lerp(coqueB(b, clamp((b.zs - z) / b.L, 0, 1)) - .12, 2.06, u); K.vifs.pose(e.q, V3(e.s * .08, b.stay[1][0], b.masts[0].z + .15), V3(e.s * x, surfY(b, e.s * x, z) + .14, z), .0065, lerp(60, 900, u), t); }
  K.vifs.fini();
  const strip = (k, u, v, ns, ang, at, L) => { const h = .008 * K.q ** .5; if (!k?.m.visible) { for (let e = 0; e < 36; e++) P[o++] = 0; return; } const i = Math.round(u * k.nu), j = Math.round(v * k.nv), a = (j * (k.nu + 1) + i) * 3, nx = -Math.cos(ang) * ns * .03, nz = -Math.sin(ang) * ns * .03, q0 = 1 - at; for (let q = 0; q <= 5; q++) { const f = q / 5 * L, wob = Math.sin(t * 17 + q * 1.7 + v * 9 + ns), x = k.p[a] + nx - Math.sin(ang) * f * (1 - q0 * .5) + nx * 4 * q0 * wob * q / 5, y = k.p[a + 1] + q0 * f * (.75 + .25 * wob) - (1 - q0) * f * .05, z = k.p[a + 2] + nz + Math.cos(ang) * f * (1 - q0 * .5) + nz * 4 * q0 * wob * q / 5; for (const e of [-h, h]) { P[o++] = x; P[o++] = y + e; P[o++] = z; } } };
  const F = att.foc, M = att.gv, Lq = .36 * K.q ** .6, aj = F.sl.alpha, wi = smooth(2, 9, aj), le = 1 - smooth(22, 32, aj); for (const v of [.2, .42, .64]) { strip(F, .22, v, 1, F.sl.ang + sd * .1, sd > 0 ? le : wi, Lq); strip(F, .22, v, -1, F.sl.ang + sd * .1, sd > 0 ? wi : le, Lq); } for (const v of [.3, .55, .8]) strip(M, 1, v, 1, M.sl.ang + sd * .2 * v, smooth(3, 8, M.sl.alpha) * (1 - smooth(26, 36, M.sl.alpha)), Lq * .85); K.tg.attributes.position.needsUpdate = true;
  let tip = V3(); if (K.rud) { const a = S.helm * 36 * RAD; tip = V3(-Math.sin(a) * K.tl, K.rud.position.y + .2, K.rud.position.z - Math.cos(a) * K.tl); } const s0 = K.crew[0].s; if (b.multi?.tri) { const sg = s0 < 0 ? -1 : 1; tip.y -= .13; poseCrew(V3(sg * 1.26 + tip.x * .4, 2.36, 6.92), pull, t); } else if (b.quille) { const sg = s0 < 0 ? -1 : 1, x = K.rud.position.x * sg; tip.y -= .10; tip.x += x; poseCrew(V3(sg * 1.12 + (tip.x - x) * .4, 2.02, 6.28), pull, t); } else poseCrew(tip.clone().add(V3(s0 * .4, .12, -.08)), pull, t); if (K.stick) { K.stick.visible = K.crew[0].g.visible && (K.crew[0].role || 'barre') !== 'debout' && !!K.crew[0].hand; K.stick.visible && link(K.stick, tip, K.crew[0].hand, .011); } updDeck(t);
}
