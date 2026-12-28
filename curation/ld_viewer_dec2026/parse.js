/* ---- genotype file reading: VCF, HapMap and tables (no DOM) ---- */
function ldChrName(s){return String(s||"").trim().replace(/^"|"$/g,"").replace(/^chr/i,"").toUpperCase();}
function ldSplit(line,d){return d===" "?line.trim().split(/\s+/):line.split(d);}
function ldIndexFile(text,name){
  const D={name,fmt:null,delim:"\t",samples:[],cols:{},scols:[],text,lines:[],pos:[],chr:[],byChr:new Map(),ns:0};
  const L=text.length;let p=0;
  const next=()=>{if(p>=L)return null;let e=text.indexOf("\n",p);if(e<0)e=L;const a=p;let b=e;if(b>a&&text.charCodeAt(b-1)===13)b--;p=e+1;return [a,b];};
  let ln,hdrDone=false,K=0;
  while((ln=next())){
    if(ln[1]<=ln[0])continue;
    if(!hdrDone){const line=text.slice(ln[0],ln[1]);if(!line.trim()||line.startsWith("##"))continue;
      if(line.startsWith("#CHROM")){D.fmt="vcf";D.delim="\t";const h=line.split("\t");D.cols={chr:0,pos:1,id:2,ref:3,alt:4,fmt:8,s0:9};D.samples=h.slice(9);}
      else{const delim=line.indexOf("\t")>=0?"\t":line.indexOf(",")>=0?",":line.indexOf(";")>=0?";":" ";D.delim=delim;
        const h=ldSplit(line,delim).map(x=>x.trim().replace(/^"|"$/g,"")),low=h.map(x=>x.toLowerCase());
        if(low[0].replace(/#/g,"")==="rs"&&low.includes("alleles")){D.fmt="hapmap";const ch=low.indexOf("chrom"),ps=low.indexOf("pos");D.cols={id:0,al:1,chr:ch>=0?ch:2,pos:ps>=0?ps:3,s0:11};D.samples=h.slice(11);}
        else{D.fmt="table";const chr=low.findIndex(x=>/^(chr|chrom|chromosome)$/.test(x)),pos=low.findIndex(x=>/^(pos|position|bp|bp_pos|physical_position)$/.test(x)),
            id=low.findIndex(x=>/^(marker|snp|snpid|snp_id|id|rs|rs#|name|variant|marker_name)$/.test(x));
          if(chr<0||pos<0)throw new Error("The first line must name a chromosome column (chr) and a position column (pos).");
          D.cols={chr,pos,id:id>=0?id:-1};const skip=new Set([chr,pos,id,low.indexOf("alleles"),low.indexOf("ref"),low.indexOf("alt"),low.indexOf("strand")]);
          h.forEach((x,i)=>{if(!skip.has(i)){D.scols.push(i);D.samples.push(x);}});}}
      D.ns=D.samples.length;if(!D.ns)throw new Error("No sample columns found.");K=Math.max(D.cols.chr,D.cols.pos);hdrDone=true;continue;}
    if(text.charCodeAt(ln[0])===35)continue;
    let c,ps;
    if(D.delim===" "){const f=ldSplit(text.slice(ln[0],ln[1]),D.delim);c=f[D.cols.chr];ps=f[D.cols.pos];}
    else{let a=ln[0],ch,pp;for(let k=0;k<=K&&a<=ln[1];k++){let b=text.indexOf(D.delim,a);if(b<0||b>ln[1])b=ln[1];if(k===D.cols.chr)ch=text.slice(a,b);if(k===D.cols.pos)pp=text.slice(a,b);a=b+1;}c=ch;ps=pp;}
    const pn=+String(ps).replace(/[",\s]/g,"");if(!isFinite(pn)||c==null||c==="")continue;
    D.lines.push(ln);D.pos.push(pn);D.chr.push(ldChrName(c));}
  if(!D.fmt)throw new Error("No header line found.");
  if(!D.lines.length)throw new Error("No markers found.");
  const by=D.byChr;D.chr.forEach((c,i)=>{let a=by.get(c);if(!a)by.set(c,a=[]);a.push(i);});
  for(const a of by.values())a.sort((x,y)=>D.pos[x]-D.pos[y]);
  return D;
}
function ldLowerBound(a,pos,v){let lo=0,hi=a.length;while(lo<hi){const m=(lo+hi)>>1;if(pos[a[m]]<v)lo=m+1;else hi=m;}return lo;}
function ldCountWindow(D,c,loBp,hiBp){const a=D.byChr.get(c);if(!a)return 0;return ldLowerBound(a,D.pos,hiBp+1e-9)-ldLowerBound(a,D.pos,loBp);}
/* markers of one window as 0/1/-1 vectors. Inbred lines: a heterozygous call is set to missing. */
function ldDecode(D,c,loBp,hiBp,minMAF,maxMiss){
  const a=D.byChr.get(c)||[],ns=D.ns,out=[],sk={multi:0,nopass:0,mono:0,seen:0,hetCalls:0,calls:0};
  const i0=ldLowerBound(a,D.pos,loBp),i1=ldLowerBound(a,D.pos,hiBp+1e-9);
  const raw=[];let any2=false;
  for(let t=i0;t<i1;t++){const li=a[t],ln=D.lines[li],f=ldSplit(D.text.slice(ln[0],ln[1]),D.delim);sk.seen++;
    const g=new Int8Array(ns).fill(-1);let a0="0",a1="1",name=null,numeric=false;
    if(D.fmt==="vcf"){const ref=f[3],alt=f[4];if(!alt||alt==="."||alt.indexOf(",")>=0){sk.multi++;continue;}
      const fm=(f[8]||"").split(":"),gi=fm.indexOf("GT");if(gi<0)continue;if(ref.length===1&&alt.length===1){a0=ref.toUpperCase();a1=alt.toUpperCase();}
      name=f[2]&&f[2]!=="."?f[2]:null;
      for(let k=0;k<ns;k++){let s=f[9+k];if(s==null)continue;if(gi>0||s.indexOf(":")>=0)s=s.split(":")[gi]||".";
        const x=s.charAt(0),y=s.length>1?s.charAt(2):x;if(x==="."||y===".")continue;sk.calls++;if(x!==y){sk.hetCalls++;continue;}g[k]=x==="0"?0:x==="1"?1:-1;}}
    else if(D.fmt==="hapmap"){const al=(f[1]||"").toUpperCase().split("/");if(al.length!==2||al[0].length!==1||al[1].length!==1){sk.multi++;continue;}a0=al[0];a1=al[1];name=f[0];
      for(let k=0;k<ns;k++){const s=(f[11+k]||"").toUpperCase();if(!s||s==="N"||s==="NN"||s==="00"||s==="--"||s==="-"||s==="0")continue;sk.calls++;
        if(s.length>1&&s.charAt(0)!==s.charAt(1)){sk.hetCalls++;continue;}const x=s.charAt(0);g[k]=x===a0?0:x===a1?1:-1;}}
    else{name=D.cols.id>=0?f[D.cols.id]:null;const cell=k=>{const v=f[D.scols[k]];return v==null?"":String(v).trim().replace(/^"|"$/g,"");};
      let first="";for(let k=0;k<ns&&!first;k++){const v=cell(k);if(v&&!/^(na|nan|n|\.|-|--)$/i.test(v))first=v;}
      if(/^[ACGTacgt]{1,2}$/.test(first)){const cnt={};for(let k=0;k<ns;k++){const v=cell(k).toUpperCase();if(/^[ACGT]{1,2}$/.test(v)&&v.charAt(0)===v.charAt(v.length-1))cnt[v.charAt(0)]=(cnt[v.charAt(0)]||0)+1;}
        const ks=Object.keys(cnt).sort((x,y)=>cnt[y]-cnt[x]);if(ks.length<2){sk.mono++;continue;}a0=ks[0];a1=ks[1];
        for(let k=0;k<ns;k++){const v=cell(k).toUpperCase();if(!/^[ACGT]{1,2}$/.test(v))continue;sk.calls++;if(v.length>1&&v.charAt(0)!==v.charAt(1)){sk.hetCalls++;continue;}g[k]=v.charAt(0)===a0?0:v.charAt(0)===a1?1:-1;}}
      else{numeric=true;for(let k=0;k<ns;k++){const v=cell(k);if(v===""||/^(na|nan|n|\.|-|--|nn)$/i.test(v))continue;const x=+v;if(!isFinite(x)||x<0||x>2)continue;sk.calls++;g[k]=x;if(x===2)any2=true;}}}
    raw.push({li,g,a0,a1,name,numeric});}
  /* numeric tables: 0/1/2 dosage (1 = heterozygous, missing) or, when no 2 occurs in the window, 0/1 haploid coding */
  const haploid=!any2;
  for(const r of raw){const g=r.g;if(r.numeric){for(let k=0;k<ns;k++){const v=g[k];if(v<0)continue;if(v===2)g[k]=1;else if(v===1){if(haploid)g[k]=1;else{g[k]=-1;sk.hetCalls++;}}}}
    let n=0,c0=0;for(let k=0;k<ns;k++){if(g[k]>=0){n++;if(g[k]===0)c0++;}}
    if(n<10){sk.nopass++;continue;}const c1=n-c0;if(c0===0||c1===0){sk.mono++;continue;}
    const p0=c0/n,maf=Math.min(p0,1-p0),cr=n/ns;if(maf<minMAF||cr<1-maxMiss){sk.nopass++;continue;}
    const pos=D.pos[r.li];out.push({name:r.name||(c+"_"+pos),pos,g,a0:r.a0,a1:r.a1,maf,cr,n});}
  sk.haploid=haploid&&raw.some(r=>r.numeric);
  return {mk:out,sk};
}
function ldThin(mk,cap){if(mk.length<=cap)return mk;const o=[];for(let k=0;k<cap;k++)o.push(mk[Math.round(k*(mk.length-1)/(cap-1))]);return o;}
