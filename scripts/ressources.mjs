// Prépare les modèles pour le téléphone : blender/sorties/*.glb et les textures qui se répètent -> ressources/
// Géométrie compactée (meshopt) et textures KTX2, que la puce graphique lit sans les décompresser en mémoire.
//   node scripts/ressources.mjs [winch]
import { readFileSync as lire, writeFileSync as ecrire, readdirSync, mkdirSync, statSync } from 'node:fs';
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS, KHRTextureBasisu } from '@gltf-transform/extensions'; import { dedup, prune, weld, reorder, quantize, meshopt } from '@gltf-transform/functions'; import { MeshoptEncoder, MeshoptDecoder } from 'meshoptimizer'; import { encodeToKTX2 } from 'ktx2-encoder'; import png from 'pngjs';
await MeshoptEncoder.ready; const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder }), D = 'blender/sorties/', seul = process.argv[2];
const imageDecoder = async b => { const p = png.PNG.sync.read(Buffer.from(b)); return { width: p.width, height: p.height, data: new Uint8Array(p.data) }; };
// Relief et rugosité demandent de la précision (UASTC) ; la couleur supporte une compression plus forte (ETC1S). La lumière cuite, lisse et sombre, ne supporte aucune perte.
const ktx = (b, sorte) => encodeToKTX2(new Uint8Array(b), { imageDecoder, generateMipmap: true, enableDebug: false, ...(sorte === 'couleur' ? { isUASTC: false, qualityLevel: 230, compressionLevel: 3, isPerceptual: true, isSetKTX2SRGBTransferFunc: true } : { isUASTC: true, needSupercompression: true, isPerceptual: false, isSetKTX2SRGBTransferFunc: false, enableRDO: sorte !== 'lumiere', rdoQualityLevel: sorte === 'relief' ? .8 : 1.4, isNormalMap: sorte === 'relief' }) });
mkdirSync('ressources', { recursive: true }); const ko = f => (statSync(f).size / 1024).toFixed(0) + ' Ko';
for (const f of readdirSync(D)) {
  const nom = f.replace(/\.\w+$/, ''); if (seul && !f.startsWith(seul)) continue;
  if (/^(cordage|teck|antiderapant|cuir|toile|skipper|equipiere|cheveux|mer|bois|plancher|cabine)_.*png$/.test(f)) { ecrire(`ressources/${nom}.ktx2`, await ktx(lire(D + f), nom.split('_')[1])); console.log(nom, ko(`ressources/${nom}.ktx2`)); }
  if (!f.endsWith('.glb')) continue;
  const doc = await io.read(D + f); if (nom !== 'winch') for (const t of doc.getRoot().listTextures()) t.dispose();   // le jeu y met ses matières, par leur nom
  await doc.transform(dedup(), prune({ keepAttributes: true, keepLeaves: true }), weld()); for (const m of doc.getRoot().listMaterials()) m.setDoubleSided(false); let tri = 0; for (const m of doc.getRoot().listMeshes()) for (const p of m.listPrimitives()) tri += p.getIndices().getCount() / 3;
  doc.createExtension(KHRTextureBasisu).setRequired(true); const tex = [];
  for (const m of doc.getRoot().listMaterials()) for (const [t, s] of [[m.getBaseColorTexture(), 'couleur'], [m.getNormalTexture(), 'relief'], [m.getMetallicRoughnessTexture(), 'orm']]) if (t && t.getMimeType() !== 'image/ktx2') { t.setImage(await ktx(t.getImage(), s)).setMimeType('image/ktx2'); tex.push(`${s} ${(t.getImage().length / 1024).toFixed(0)} Ko`); }
  await doc.transform(meshopt({ encoder: MeshoptEncoder, level: 'medium' })); await io.write(`ressources/${f}`, doc); console.log(nom, `${tri} triangles,`, ko(`ressources/${f}`), `(${tex.join(', ')})`);
}
