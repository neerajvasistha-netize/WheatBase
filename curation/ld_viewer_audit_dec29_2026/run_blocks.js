// load example, decode window, compute with page code, dump markers + stats + blocks
const fs=require('fs');const m=require('./ldcore.js');
const text=fs.readFileSync(process.argv[2],'utf8');const chr=process.argv[3],lo=+process.argv[4],hi=+process.argv[5],maf=+process.argv[6]||0.05,miss=+process.argv[7]||0.2,cap=+process.argv[8]||200,maxD=+process.argv[9]||0;
const D=m.ldIndexFile(text,'ex');const W=m.ldDecode(D,chr,lo*1e6,hi*1e6,maf,miss);
const mk=m.ldThin(W.mk,cap);const R=m.ldCompute(mk,D.ns,maxD*1e6);const pos=mk.map(x=>x.pos);const bl=m.ldBlocks(R.n,R.LI,R.HI,R.NN,pos,0);
const geno=mk.map(x=>Array.from(x.g));
console.log(JSON.stringify({ns:D.ns,pos,geno,blocks:bl,tested:R.tested,sk:W.sk,n:mk.length}));
