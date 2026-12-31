import fs from 'fs';import {MeshoptDecoder as D} from 'meshoptimizer';await D.ready;
const b=fs.readFileSync(process.argv[2]);const jl=b.readUInt32LE(12);const j=JSON.parse(b.subarray(20,20+jl));const bin=b.subarray(20+jl+8);
const dv=j.bufferViews.map(v=>{const e=v.extensions?.EXT_meshopt_compression||v.extensions?.KHR_meshopt_compression;if(!e)return bin.subarray(v.byteOffset||0,(v.byteOffset||0)+v.byteLength);
 const o=new Uint8Array(e.count*e.byteStride);D.decodeGltfBuffer(o,e.count,e.byteStride,bin.subarray(e.byteOffset||0,(e.byteOffset||0)+e.byteLength),e.mode,e.filter);return Buffer.from(o.buffer)});
const out=process.argv[3];const meta=[];let k=0;
for(const m of j.meshes)for(const p of m.primitives){const w=(i,n)=>{const a=j.accessors[i],v=j.bufferViews[a.bufferView];const e=v.extensions?.EXT_meshopt_compression||v.extensions?.KHR_meshopt_compression;fs.writeFileSync(`${out}.${k}.${n}`,dv[a.bufferView].subarray(a.byteOffset||0));return {ct:a.componentType,n:a.count,stride:e?.byteStride||v.byteStride||0,norm:a.normalized,t:a.type}};meta.push({pos:w(p.attributes.POSITION,'pos'),idx:w(p.indices,'idx')});k++}
fs.writeFileSync(out+'.json',JSON.stringify({meta,nodes:j.nodes}));console.log(JSON.stringify(meta),JSON.stringify(j.nodes));
