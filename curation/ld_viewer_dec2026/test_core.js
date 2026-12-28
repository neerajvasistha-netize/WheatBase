const fs=require("fs");const X=new Function(fs.readFileSync(__dirname+"/core.js","utf8")+";return {ldErfc,ldPair,ldCompute,ldBlocks,ldMulti,ldRng,ldHaps};")();
const {ldErfc,ldPair,ldCompute,ldBlocks,ldMulti,ldRng}=X;
console.log('erfc',[0,0.5,1,2,2.4999,2.5,3,5].map(x=>[x,ldErfc(x)]));
// chi2(1) p for 3.841459 -> 0.05
console.log('p(3.841)',ldErfc(Math.sqrt(3.841459/2)),'p(10.83)',ldErfc(Math.sqrt(10.828/2)),'p(200)',ldErfc(Math.sqrt(100)));
// fixture: write for python comparison
const rnd=ldRng(7);const ns=120,nm=14;const mk=[];
const hap=[[0,0,0,0,0,0,1,1,1,1,0,1,0,1],[1,1,1,1,1,1,0,0,0,0,1,0,0,0],[0,0,0,0,1,1,1,0,0,0,0,0,1,1]];
const g0=[];for(let k=0;k<ns;k++){const h=hap[Math.floor(rnd()*3)];g0.push(h);}
for(let m=0;m<nm;m++){const g=new Int8Array(ns);for(let k=0;k<ns;k++){let v=g0[k][m];if(rnd()<0.05)v=1-v;if(rnd()<0.04)v=-1;g[k]=v;}mk.push({g,pos:1e6+m*1e4});}
fs.writeFileSync(__dirname+'/fixture.json',JSON.stringify(mk.map(m=>Array.from(m.g))));
const t0=Date.now();const R=ldCompute(mk,ns);console.log('tested',R.tested,'alpha',R.alpha,'sig',R.sigB,'strong',R.strong,'ms',Date.now()-t0);
const pairs=[];for(let i=0;i<nm;i++)for(let j=i+1;j<nm;j++){const x=i*nm+j;pairs.push([i,j,R.NN[x],R.DP[x],R.R2[x],R.LOD[x],R.PV[x],R.CL[x],R.CH[x]]);}
fs.writeFileSync(__dirname+'/js_pairs.json',JSON.stringify(pairs));
const B=ldBlocks(nm,R.ST,R.RC,mk.map(m=>m.pos),0);console.log('blocks',JSON.stringify(B));
const ml=ldMulti([mk[0],mk[1],mk[2]],ns,500);console.log('multi sig',ml.N,ml.G.toFixed(2),ml.p,ml.nHap);
const ml2=ldMulti([mk[0],mk[6],mk[12]],ns,500);console.log('multi mixed',ml2.N,ml2.G.toFixed(2),ml2.p,ml2.nHap);
// null: independent markers
const ind=[];for(let m=0;m<4;m++){const g=new Int8Array(ns);for(let k=0;k<ns;k++)g[k]=rnd()<0.4?1:0;ind.push({g});}
const ml3=ldMulti(ind,ns,500);console.log('multi null',ml3.N,ml3.G.toFixed(2),ml3.p);
// timing for n=250
const big=[];for(let m=0;m<250;m++){const g=new Int8Array(286);for(let k=0;k<286;k++)g[k]=rnd()<0.3?1:0;big.push({g,pos:m*1e4});}
const t1=Date.now();const RB=ldCompute(big,286);console.log('n=250 compute ms',Date.now()-t1,'tested',RB.tested);
