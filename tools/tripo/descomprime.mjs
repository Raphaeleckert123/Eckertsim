import {NodeIO} from '@gltf-transform/core'; import {ALL_EXTENSIONS} from '@gltf-transform/extensions'; import {dequantize} from '@gltf-transform/functions'; import {MeshoptDecoder} from 'meshoptimizer';
await MeshoptDecoder.ready; const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder});
const d=await io.read(process.argv[2]); await d.transform(dequantize()); for(const e of d.getRoot().listExtensionsUsed()){console.log(e.extensionName); if(/meshopt|quantization/.test(e.extensionName)) e.dispose();}
for(const t of d.getRoot().listTextures()) console.log(t.getName(),t.getMimeType(),t.getSize());
for(const m of d.getRoot().listMeshes()) for(const p of m.listPrimitives()) console.log(m.getName(),p.listSemantics(),p.getIndices().getCount()/3,p.getAttribute('POSITION').getCount());
await io.write(process.argv[3],d);
