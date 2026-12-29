import {MeshoptSimplifier as S} from 'meshoptimizer'; import fs from 'fs'; await S.ready;
const [d,n]=[process.argv[2],+process.argv[3]]; const r=(f,T)=>{const b=fs.readFileSync(f);return new T(b.buffer,b.byteOffset,b.length/4)};
const V=r(d+'/v.f32',Float32Array),I=r(d+'/i.u32',Uint32Array); const [o,e]=S.simplify(I,V,3,n*3,0.002); console.log(o.length/3,e); fs.writeFileSync(d+'/r.u32',Buffer.from(o.buffer,o.byteOffset,o.byteLength));
