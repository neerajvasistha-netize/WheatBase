/* ---- LD and haplotype viewer (Haploview-style), core statistics: no DOM ---- */
function ldErfc(x){if(x<0)return 2-ldErfc(-x);
  if(x<2.5){let sum=x,term=x,n=0;const x2=x*x;while(Math.abs(term/(2*n+1))>1e-17*Math.abs(sum)&&n<300){n++;term*=-x2/n;sum+=term/(2*n+1);}return 1-2/Math.sqrt(Math.PI)*sum;}
  let t=x;for(let k=80;k>=1;k--)t=x+(k/2)/t;return Math.exp(-x*x)/Math.sqrt(Math.PI)/t;}
function ldRng(seed){let a=seed>>>0;return()=>{a=(a+0x6D2B79F5)>>>0;let t=a;t=Math.imul(t^(t>>>15),t|1);t^=t+Math.imul(t^(t>>>7),t|61);return((t^(t>>>14))>>>0)/4294967296;};}
/* two-locus statistics from the lines called at both markers (g: 0 or 1, -1 missing) */
function ldPair(a,b,ns){
  let n00=0,n01=0,n10=0,n11=0;
  for(let k=0;k<ns;k++){const x=a[k],y=b[k];if(x<0||y<0)continue;if(x===0){if(y===0)n00++;else n01++;}else{if(y===0)n10++;else n11++;}}
  const N=n00+n01+n10+n11;if(N<10)return null;
  const pA=(n00+n01)/N,pB=(n00+n10)/N,qA=1-pA,qB=1-pB,den=pA*qA*pB*qB;if(den<=1e-12)return null;
  const D=n00/N-pA*pB,r2=Math.min(1,D*D/den),sg=D>=0?1:-1,dmax=sg>0?Math.min(pA*qB,qA*pB):Math.min(pA*pB,qA*qB);
  const dp=dmax>0?Math.min(1,Math.abs(D)/dmax):0;
  const e=[pA*pB,pA*qB,qA*pB,qA*qB],n=[n00,n01,n10,n11];
  let lod=0;for(let t=0;t<4;t++)if(n[t]>0)lod+=n[t]*Math.log10(n[t]/N/e[t]);if(lod<0)lod=0;
  const chi2=N*r2,p=chi2>0?ldErfc(Math.sqrt(chi2/2)):1;
  /* 90% interval of D' (Gabriel et al. 2002): likelihood over D' = 0 to 1 in steps of 0.01, flat prior */
  const L=new Float64Array(101);let mx=-Infinity;
  for(let k=0;k<=100;k++){const d=sg*dmax*k/100,pp=[e[0]+d,e[1]-d,e[2]-d,e[3]+d];let ll=0;
    for(let t=0;t<4;t++)if(n[t]>0){if(pp[t]<=1e-12){ll=-Infinity;break;}ll+=n[t]*Math.log(pp[t]);}
    L[k]=ll;if(ll>mx)mx=ll;}
  let tot=0;for(let k=0;k<=100;k++){L[k]=Math.exp(L[k]-mx);tot+=L[k];}
  let c=0,lo=0,hi=1,gotLo=false;for(let k=0;k<=100;k++){c+=L[k];if(!gotLo&&c>=0.05*tot){lo=k/100;gotLo=true;}if(c>=0.95*tot){hi=k/100;break;}}
  return {N,D,r2,dp,lod,chi2,p,lo,hi};
}
function ldCompute(mk,ns,maxD){
  const n=mk.length,R2=new Float32Array(n*n).fill(NaN),DP=new Float32Array(n*n).fill(NaN),LOD=new Float32Array(n*n).fill(NaN),
    PV=new Float64Array(n*n).fill(NaN),CL=new Float32Array(n*n).fill(NaN),CH=new Float32Array(n*n).fill(NaN),NN=new Int16Array(n*n),
    ST=new Uint8Array(n*n),RC=new Uint8Array(n*n);
  let tested=0,sigB=0,strong=0;
  let depth=1;
  for(let i=0;i<n-1;i++)for(let j=i+1;j<n;j++){if(maxD>0&&mk[j].pos-mk[i].pos>maxD)break;const q=ldPair(mk[i].g,mk[j].g,ns);if(!q)continue;const x=i*n+j;
    R2[x]=q.r2;DP[x]=q.dp;LOD[x]=q.lod;PV[x]=q.p;CL[x]=q.lo;CH[x]=q.hi;NN[x]=q.N;tested++;if((q.lod>=2||q.p<0.05||q.dp>=0.999)&&j-i>depth)depth=j-i;
    if(q.lo>0.70&&q.hi>=0.98){ST[x]=1;strong++;}else if(q.hi<0.90)RC[x]=1;}
  const alpha=tested?0.05/tested:0.05;for(let x=0;x<n*n;x++)if(PV[x]<alpha)sigB++;
  return {n,R2,DP,LOD,PV,CL,CH,NN,ST,RC,tested,alpha,sigB,strong,depth};
}
/* haplotype blocks by the confidence-interval rule of Gabriel et al. (2002): the two end markers are in strong LD
   and at least 95% of the informative pairs inside are in strong LD; the longest blocks are taken first */
function ldBlocks(n,ST,RC,pos,maxSpanBp){
  const m=n+1,PS=new Int32Array(m*m),PR=new Int32Array(m*m);
  for(let i=0;i<n;i++){let rs=0,rr=0;for(let j=0;j<n;j++){if(j>i){rs+=ST[i*n+j];rr+=RC[i*n+j];}PS[(i+1)*m+j+1]=PS[i*m+j+1]+rs;PR[(i+1)*m+j+1]=PR[i*m+j+1]+rr;}}
  const rect=(P,i,j)=>P[(j+1)*m+j+1]-P[i*m+j+1]-P[(j+1)*m+i]+P[i*m+i];
  const cand=[];
  for(let i=0;i<n-1;i++)for(let j=i+1;j<n;j++){if(!ST[i*n+j])continue;const span=pos[j]-pos[i];if(maxSpanBp>0&&span>maxSpanBp)continue;
    const s=rect(PS,i,j),r=rect(PR,i,j);if(s/(s+r)>=0.95)cand.push([i,j,span]);}
  cand.sort((a,b)=>b[2]-a[2]||(b[1]-b[0])-(a[1]-a[0]));
  const used=new Uint8Array(n),out=[];
  for(const [i,j] of cand){let ok=true;for(let k=i;k<=j;k++)if(used[k]){ok=false;break;}if(!ok)continue;for(let k=i;k<=j;k++)used[k]=1;out.push([i,j]);}
  return out.sort((a,b)=>a[0]-b[0]);
}
/* haplotypes over a set of markers, lines called at every marker */
function ldHaps(ms,ns){
  const idx=[];for(let k=0;k<ns;k++){let ok=true;for(const m of ms)if(m.g[k]<0){ok=false;break;}if(ok)idx.push(k);}
  const cnt=new Map();for(const k of idx){let s="";for(const m of ms)s+=m.g[k];cnt.set(s,(cnt.get(s)||0)+1);}
  return {N:idx.length,idx,rows:[...cnt.entries()].map(([h,c])=>({h,c})).sort((a,b)=>b.c-a.c||(a.h<b.h?-1:1))};
}
/* is the association among two or more loci larger than chance? statistic: N times the multi-information of the haplotype
   distribution (the haplotype counts against the product of the allele frequencies); null: every marker's genotypes
   shuffled across lines (allele frequencies kept, linkage broken), 2,000 shuffles, seed 12345 */
function ldMulti(ms,ns,B){
  B=B||2000;const H=ldHaps(ms,ns),N=H.N;if(ms.length<2)return {err:"Choose at least two markers."};if(N<10)return {err:"Fewer than 10 lines are called at all of these markers."};
  const k=ms.length,cols=ms.map(m=>{const a=new Int8Array(N);H.idx.forEach((l,i)=>a[i]=m.g[l]);return a;}),p1=cols.map(a=>{let s=0;for(let i=0;i<N;i++)s+=a[i];return s/N;});
  if(p1.some(p=>p<=0||p>=1))return {err:"A marker is monomorphic in the lines called at all markers."};
  let C=N*Math.log(N);for(const p of p1)C+=N*(p*Math.log(p)+(1-p)*Math.log(1-p));
  const stat=cc=>{const mp=new Map();for(let i=0;i<N;i++){let key=0;for(let m=0;m<k;m++)key=key*2+cc[m][i];mp.set(key,(mp.get(key)||0)+1);}let s=0;for(const c of mp.values())s+=c*Math.log(c);return s;};
  const S0=stat(cols),obs=S0-C;let ge=0;const rnd=ldRng(12345),sh=cols.map(a=>Int8Array.from(a));
  for(let b=0;b<B;b++){for(let m=0;m<k;m++){const a=sh[m];for(let i=N-1;i>0;i--){const j=Math.floor(rnd()*(i+1)),t=a[i];a[i]=a[j];a[j]=t;}}if(stat(sh)-C>=obs-1e-9)ge++;}
  const p=(ge+1)/(B+1);
  const rows=H.rows.map(r=>{let e=N;for(let m=0;m<k;m++)e*=r.h[m]==="1"?p1[m]:1-p1[m];return {h:r.h,c:r.c,f:r.c/N,e,oe:r.c/e};});
  return {N,k,stat:obs,G:2*obs,p,B,nHap:H.rows.length,rows,p1};
}
