import {MeshoptSimplifier as S} from '/home/user/w/n/node_modules/meshoptimizer/index.js'; import fs from 'fs'; await S.ready;
const [,,a,alvo,peso]=process.argv; const j=JSON.parse(fs.readFileSync(a+'.json')); const b=(f,T)=>{const x=fs.readFileSync(f);return new T(x.buffer,x.byteOffset,x.byteLength/T.BYTES_PER_ELEMENT)};
const P=b(a+'.p',Float32Array),N=b(a+'.n',Float32Array),I=b(a+'.i',Uint32Array); const w=+peso;
const [r,e]=S.simplifyWithAttributes(I,P,3,N,3,[w,w,w],null,+alvo*3,1,[]); fs.writeFileSync(a+'.o',Buffer.from(r.buffer,r.byteOffset,r.byteLength)); console.log('faces',I.length/3,'->',r.length/3,'erro',e);
