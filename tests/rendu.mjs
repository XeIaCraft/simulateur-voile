// Chaque bateau navigue, puis change d'ambiance. Un reflet trop fort déborde dans la sonde de lumière, qui se remplit de « pas un nombre » et noircit toute l'image :
// on lit donc la sonde elle-même, puis on regarde l'image et son coût.
import { ouvrir } from './navigateur.mjs';
const { nav, page, erreurs } = await ouvrir({ largeur: 900, hauteur: 600 }); let rates = 0;
for (const b of (process.argv[2] || 'deriveur,quillard,croiseur,ketch,goelette,catamaran,imoca,trimaran').split(',')) {
  const r = await page.evaluate(b => {
    const v = window.voile, R = v.R, gl = R.getContext(), c = document.createElement('canvas'), x = c.getContext('2d', { willReadFrequently: true }); c.width = 90; c.height = 60;
    const av = n => { for (let i = 0; i < n; i++) v.frame(1 / 30); }, dessine = n => { for (let i = 0; i < n; i++) v.draw(); };
    const noir = () => { dessine(2); x.drawImage(R.domElement, 0, 0, 90, 60); const d = x.getImageData(0, 0, 90, 60).data; let n = 0; for (let i = 0; i < d.length; i += 4) if (d[i] + d[i + 1] + d[i + 2] < 12) n++; return n / 54; };
    const sonde = () => {                                                          // valeurs « pas un nombre » dans les reflets du ciel et du métal
      const T = new Set(); let s = v.boat, mal = 0, lus = 0; while (s.parent) s = s.parent; if (s.environment) T.add(s.environment); v.boat.traverse(o => { if (o.isMesh && o.material.envMap) T.add(o.material.envMap); });
      for (const t of T) { const p = R.properties.get(t).__webglTexture, W = t.image?.width || t.source.data?.[0]?.width || t.image?.[0]?.width || 0; if (!p || !W || !t.isCubeTexture) continue; for (let f = 0; f < 6; f++) { const fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_CUBE_MAP_POSITIVE_X + f, p, 0); if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) === gl.FRAMEBUFFER_COMPLETE) { const a = new Float32Array(W * W * 4); gl.readPixels(0, 0, W, W, gl.RGBA, gl.FLOAT, a); lus += W * W; for (const q of a) if (q !== q || q === Infinity) mal++; } gl.deleteFramebuffer(fb); } }
      gl.bindFramebuffer(gl.FRAMEBUFFER, null); R.resetState(); return [mal, lus];
    };
    v.home(); v.setPlayer(b); v.setAmb('clair'); v.free(false); v.O.traffic = false; v.setWind(16); v.place(75, 7, .6); v.S.auto = v.S.psi; v.S.sl.forEach(s => s.man = false); let mal = 0, lus = 0; const lit = () => { const q = sonde(); mal += q[0]; lus += q[1]; };
    av(600); dessine(2); lit(); v.O.cam = 1; v.C.az = -.62; v.C.el = .16; av(30); dessine(3); lit(); const a = noir(); v.setAmb('clair'); lit(); dessine(8); lit(); const z = noir(); return [a, z, R.info.render.calls, R.info.render.triangles, mal, lus];
  }, b), ok = r[5] > 0 && !r[4] && r[1] < Math.max(12, r[0] + 6) && r[2] < 200 && r[3] < 430000; if (!ok) rates++;
  console.log(`${ok ? 'OK   ' : 'ÉCHEC'} ${b.padEnd(10)} sonde : ${r[4]} valeurs fausses sur ${r[5]} points ; noir ${r[0].toFixed(0)} % puis ${r[1].toFixed(0)} % ; ${r[2]} appels, ${r[3]} triangles`);
}
await nav.close(); if (erreurs.length) console.log(erreurs.slice(0, 3).join('\n')); process.exit(rates || erreurs.length ? 1 : 0);
