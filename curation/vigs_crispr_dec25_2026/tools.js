/* vgcr:start */
/* ---- VIGS / HIGS compatible fragment design and CRISPR site finder (WheatBase, 25 Dec 2026).
   Built into this page: no external server or program is used at run time. ---- */
const VC={K:21};
VC.EXTRA=[["PacI","TTAATTAA"],["BsaI","GGTCTC"],["BbsI","GAAGAC"],["NheI","GCTAGC"],["AscI","GGCGCGCC"],["SbfI","CCTGCAGG"]];
VC.clean=s=>String(s||"").toUpperCase().replace(/U/g,"T").replace(/[^ACGTN]/g,"N");
VC.parse=function(txt){const out=[];let cur=null;const flush=()=>{if(cur&&cur.raw.length)out.push(cur);};
  for(const line of String(txt||"").split(/\r?\n/)){const l=line.trim();if(!l)continue;
    if(l[0]===">"){flush();const full=l.slice(1).trim();cur={name:full.split(/\s+/)[0]||("sequence "+(out.length+1)),full,raw:""};}
    else{if(!cur)cur={name:"pasted sequence",full:"pasted sequence",raw:""};cur.raw+=l.replace(/[^A-Za-z]/g,"");}}
  flush();out.forEach(r=>{r.seq=VC.clean(r.raw);});return out;};
VC.IU={A:"A",C:"C",G:"G",T:"T",R:"AG",Y:"CT",S:"CG",W:"AT",K:"GT",M:"AC",B:"CGT",D:"AGT",H:"ACT",V:"ACG",N:"ACGT"};
VC.pamOK=(s,pam)=>{for(let i=0;i<pam.length;i++){const a=VC.IU[pam[i]];if(!a||a.indexOf(s[i])<0)return false;}return true;};
VC.enzList=function(txt){const sites=[],unk=[];
  for(const tok of String(txt||"").split(/[\s,;]+/).filter(Boolean)){const lo=tok.toLowerCase();
    const f=ENZ.find(e=>e[0].toLowerCase().split("/").includes(lo))||VC.EXTRA.find(e=>e[0].toLowerCase()===lo);
    if(f)sites.push({name:f[0],site:f[1]});else if(/^[ACGTNacgtn]{4,12}$/.test(tok))sites.push({name:tok.toUpperCase(),site:tok.toUpperCase()});else unk.push(tok);}
  return {sites,unk};};
/* Ui-Tei et al. 2004 (Nucleic Acids Res 32:936-948) rules for a 19-nt sense strand: G/C at its 5' end, A/U at the 5' end of the
   antisense strand, at least 5 A/U in the 5'-terminal 7 nt of the antisense strand, and no G/C stretch longer than 9 nt */
VC.ui=w=>{if(!/^[ACGT]{19}$/.test(w))return false;if(!/[GC]/.test(w[0]))return false;if(!/[AT]/.test(w[18]))return false;
  let at=0;for(let i=12;i<19;i++)if(w[i]==="A"||w[i]==="T")at++;if(at<5)return false;return !/[GC]{10,}/.test(w);};
/* for every K-nt start in t: 1 if that stretch matches c (either strand) with at most mm mismatches.
   Exhaustive: with mm mismatches a K-mer always contains one of mm+1 exact chunks, which are looked up in an index of c. */
VC.hits=function(t,c,K,mm){const n=t.length-K+1;const H=new Uint8Array(Math.max(n,0));if(n<=0||c.length<K)return H;
  const S=c+"#"+revc(c),cl=Math.floor(K/(mm+1)),idx=new Map();
  for(let p=0;p+cl<=S.length;p++){const w=S.substr(p,cl);if(w.indexOf("#")>=0||w.indexOf("N")>=0)continue;let a=idx.get(w);if(!a)idx.set(w,a=[]);a.push(p);}
  for(let i=0;i<n;i++){const w=t.substr(i,K);if(w.indexOf("N")>=0)continue;
    outer:for(let q=0;q<=mm;q++){const a=idx.get(w.substr(q*cl,cl));if(!a)continue;
      for(const p of a){const j=p-q*cl;if(j<0||j+K>S.length)continue;let bad=0;
        for(let x=0;x<K;x++){const ch=S.charCodeAt(j+x);if(ch!==w.charCodeAt(x)){if(ch===35){bad=99;break;}if(++bad>mm)break;}}
        if(bad<=mm){H[i]=1;break outer;}}}}
  return H;};
VC.pre=a=>{const p=new Int32Array(a.length+1);for(let i=0;i<a.length;i++)p[i+1]=p[i]+a[i];return p;};
VC.design=function(o){const t=o.t,T=t.length,L=o.L,K=VC.K,nkw=L-K+1;
  if(!(L>=60&&L<=2000))return {err:"Choose a fragment length between 60 and 2,000 bp."};
  if(T<L)return {err:`The target is ${T.toLocaleString()} bp, which is shorter than the fragment length (${L} bp).`};
  const nk=T-K+1,W=T-L+1,pre=VC.pre;
  const hb=o.cmps.map(c=>VC.hits(t,c.seq,K,o.mm)),Ph=hb.map(pre);
  const any=new Uint8Array(nk);hb.forEach(h=>{for(let i=0;i<nk;i++)if(h[i])any[i]=1;});const Pa=pre(any);
  const gcA=new Uint8Array(T),nA=new Uint8Array(T);for(let i=0;i<T;i++){const ch=t[i];gcA[i]=(ch==="G"||ch==="C")?1:0;nA[i]=ch==="N"?1:0;}
  const Pg=pre(gcA),Pn=pre(nA);
  const hp=new Uint8Array(T);for(let i=0;i+8<=T;i++){const c0=t[i];if(c0!=="N"&&t.substr(i,8)===c0.repeat(8))hp[i]=1;}const Ph8=pre(hp);
  const fr=new Uint8Array(Math.max(T-18,0));for(let i=0;i+19<=T;i++){const w=t.substr(i,19);if(w.indexOf("N")>=0)continue;fr[i]=(VC.ui(w)||VC.ui(revc(w)))?1:0;}const Pf=pre(fr);
  const sites=[];for(const e of o.enz)for(const sq of new Set([e.site,revc(e.site)]))for(const i of sitesOf(t,sq))sites.push({a:i,b:i+sq.length,name:e.name});
  const dB=new Int32Array(W+1);for(const s of sites){const lo=Math.max(0,s.b-L),hi=Math.min(s.a,W-1);if(lo<=hi){dB[lo]++;dB[hi+1]--;}}for(let i=1;i<=W;i++)dB[i]+=dB[i-1];
  const cons=o.goal==="cons",wins=[],prof=new Float32Array(W).fill(NaN);
  for(let s=0;s<W;s++){const e=s+L;if(Pn[e]-Pn[s]>0)continue;
    const gc=100*(Pg[e]-Pg[s])/L,off=Pa[s+nkw]-Pa[s],per=Ph.map(p=>p[s+nkw]-p[s]),fc=100*(Pf[s+L-18]-Pf[s])/(L-18);
    let pen=0;const fl=[];
    if(gc<35||gc>65){pen+=15;fl.push(`GC ${gc.toFixed(0)}%`);}else if(gc<40||gc>60)pen+=7;
    if(Ph8[s+L-7]-Ph8[s]>0){pen+=10;fl.push("run of 8 or more identical bases");}
    if(dB[s]>0){pen+=30;fl.push("contains a kept-out enzyme site");}
    let score,mean=0,covs=[];
    if(cons){covs=per.map(x=>100*x/nkw);mean=covs.length?covs.reduce((a,b)=>a+b,0)/covs.length:100;score=(covs.length?Math.min(...covs):100)-pen;}
    else score=100*(1-off/nkw)-pen;
    score=Math.max(0,score);prof[s]=score;wins.push({s,gc,off,per,covs,mean,score,fc,fl});}
  const ord=wins.slice().sort((a,b)=>b.score-a.score||(cons?b.mean-a.mean:0)||b.fc-a.fc||a.s-b.s),top=[];
  for(const w of ord){if(top.length>=o.n)break;if(top.every(x=>Math.abs(x.s-w.s)>=o.sep))top.push(w);}
  top.forEach(w=>{w.sites=[...new Set(sites.filter(z=>z.a>=w.s&&z.b<=w.s+L).map(z=>z.name))];});
  return {T,L,K,nkw,W,wins,top,prof,sites};};
VC.endPrimer=function(seq,fromStart,target){let best=null;
  for(let n=18;n<=25;n++){if(n>seq.length)break;const p=fromStart?seq.slice(0,n):revc(seq.slice(seq.length-n));if(/N/.test(p))continue;const T=tm(p);if(T==null)continue;
    const g=gcp(p),sc=Math.abs(T-target)+((g<40||g>65)?5:0)+(/[GC]$/.test(p)?0:1.5);if(!best||sc<best.sc)best={p,n,t:T,g,sc};}
  return best;};
/* ---- CRISPR ---- */
VC.NUC={spcas9:{name:"SpCas9",pam:"NGG",side:3,L:20,cut:17,pamTxt:"NGG, 3′ of the 20-nt protospacer; cuts 3 bp from the PAM"},
  spng:{name:"SpCas9-NG",pam:"NG",side:3,L:20,cut:17,pamTxt:"NG, 3′ of the 20-nt protospacer; cuts 3 bp from the PAM"},
  sacas9:{name:"SaCas9",pam:"NNGRRT",side:3,L:21,cut:18,pamTxt:"NNGRRT, 3′ of the 21-nt protospacer; cuts 3 bp from the PAM"},
  cas12a:{name:"Cas12a",pam:"TTTV",side:5,L:23,cut:18,pamTxt:"TTTV, 5′ of the 23-nt protospacer; staggered cut, 18 nt (non-target strand) and 23 nt (target strand) from the PAM"}};
VC.scan=function(seq,nuc){const out=[],T=seq.length,L=nuc.L,P=nuc.pam.length,U=L+P;
  for(const strand of ["+","−"]){const s=strand==="+"?seq:revc(seq);
    for(let p=0;p+U<=T;p++){let a,pam,sp;
      if(nuc.side===3){a=p;sp=s.substr(a,L);pam=s.substr(a+L,P);}else{pam=s.substr(p,P);a=p+P;sp=s.substr(a,L);}
      if(!VC.pamOK(pam,nuc.pam)||sp.indexOf("N")>=0)continue;
      const cutS=a+nuc.cut;
      out.push({strand,start:strand==="+"?a+1:T-(a+L)+1,end:strand==="+"?a+L:T-a,spacer:sp,pam,cutB:strand==="+"?cutS:T-cutS,gc:gcp(sp)});}}
  return out;};
VC.code=c=>c==="A"?0:c==="C"?1:c==="G"?2:3;
/* other sites with at most maxmm mismatches (PAM required) in the target (counts) and the best site in every comparison sequence */
VC.offtargets=function(guides,refs,nuc,maxmm){const L=nuc.L,R=refs.map(r=>VC.scan(r,nuc));
  const E=R.map(sites=>{const a=new Uint8Array(sites.length*L);sites.forEach((x,i)=>{for(let k=0;k<L;k++)a[i*L+k]=VC.code(x.spacer[k]);});return a;});
  const key=x=>x.strand+x.start,tix=new Map();R[0].forEach((x,i)=>tix.set(key(x),i));
  return guides.map(g=>{const gi=tix.get(key(g)),gc=E[0].subarray(gi*L,gi*L+L),tgt=new Array(maxmm+1).fill(0),cmp=[];
    for(let r=0;r<R.length;r++){const n=R[r].length,Er=E[r];let best=99;
      for(let j=0;j<n;j++){if(r===0&&j===gi)continue;let mm=0;const o=j*L;
        for(let k=0;k<L;k++){if(Er[o+k]!==gc[k]){if(++mm>maxmm)break;}}
        if(mm<=maxmm){if(r===0)tgt[mm]++;if(mm<best)best=mm;}}
      if(r>0)cmp.push(best);}
    return {tgt,cmp};});};
VC.cutEnz=function(seq,cutB){const a=Math.max(0,cutB-8),w=seq.slice(a,cutB+8),b=cutB-a,out=[];
  for(const [name,site] of ENZ){const re=new RegExp("(?=("+site.replace(/N/g,"[ACGT]")+"))","g");let m;while((m=re.exec(w))){if(m.index<b&&m.index+site.length>b){out.push(name);break;}re.lastIndex=m.index+1;}}
  return out;};
VC.gene=async function(id){id=String(id||"").trim();if(!/^TraesCS/i.test(id))throw new Error("Enter a gene ID such as TraesCS3B02G086000.");id="TraesCS"+id.slice(7).toUpperCase();
  const m=await gvModel(id),g0=await gvGenomic(m,0),tr=m.tr;if(!tr||!tr.exons||!tr.exons.length)throw new Error("No transcript structure is available for this gene.");
  const gen=g0.sq,mrna=tr.exons.map(x=>gen.slice(x.start-1,x.end)).join(""),cds=tr.cds?mrna.slice(tr.cds.start-1,tr.cds.end):"";
  const arr=gen.toLowerCase().split("");tr.exons.forEach(x=>{for(let i=x.start-1;i<x.end&&i<arr.length;i++)arr[i]=gen[i];});
  return {id,m,tr,mrna,cds,genomic:gen,genomicExons:arr.join("")};};
VC.inClaude=()=>!!(window.claude&&window.claude.use);
VC.fa=(name,seq,w=60)=>`>${name}\n${seq.replace(new RegExp(`(.{${w}})`,"g"),"$1\n").trim()}\n`;
VC.msgErr=(el,err,id)=>{const web=typeof GV_SITE!=="undefined"?GV_SITE:"";
  el.innerHTML=VC.inClaude()?`Gene sequences come from online services that this preview inside Claude cannot reach. ${web?`<a href="${web}" target="_blank" rel="noopener">Open the WheatBase website</a> to load a gene by its ID, or paste the sequence.`:"Paste the sequence instead."}`:`Could not load ${esc(id||"the gene")}: ${esc(String(err&&err.message||err))}`;};
VC.cp=async txt=>{try{await navigator.clipboard.writeText(txt);return true;}catch(e){return false;}};
VC.fmt=n=>Number(n).toLocaleString();
VC.profileSVG=function(prof,T,L,top){const W=900,ml=54,mr=14,mb=44,pw=W-ml-mr,ph=136,n=prof.length,X0=w=>ml+pw*w.s/Math.max(T-1,1),X1=w=>ml+pw*(w.s+L)/Math.max(T-1,1);
  /* rank numbers: each goes on the first of up to 6 rows where it is at least 16 px from the previous number on that row, so none overlap */
  const last=[],lev=top.map(()=>-1);top.map((w,i)=>[i,(X0(w)+X1(w))/2]).sort((a,b)=>a[1]-b[1]).forEach(([i,cx])=>{let k=0;while(k<6&&last[k]!==undefined&&cx-last[k]<16)k++;if(k<6){lev[i]=k;last[k]=cx;}});
  const nl=Math.max(1,lev.reduce((m,v)=>Math.max(m,v+1),0)),mt=10+15*nl,H=mt+ph+mb;
  const x=i=>ml+pw*(i+L/2)/Math.max(T-1,1),y=v=>mt+ph*(1-v/100);
  let d="",pen=false;for(let i=0;i<n;i++){const v=prof[i];if(Number.isNaN(v)){pen=false;continue;}d+=(pen?"L":"M")+x(i).toFixed(1)+","+y(v).toFixed(1);pen=true;}
  const xt=[0,.25,.5,.75,1].map(f=>Math.round(f*T));
  const bands=top.map((w,i)=>{const x0=X0(w),x1=X1(w);
    return `<rect x="${x0.toFixed(1)}" y="${mt}" width="${Math.max(x1-x0,1.5).toFixed(1)}" height="${ph}" fill="#d9a521" opacity=".16"/>`+(lev[i]>=0?`<text x="${((x0+x1)/2).toFixed(1)}" y="${mt-4-lev[i]*15}" text-anchor="middle" font-size="11" fill="#6b4e00">${i+1}</text>`:"");}).join("");
  return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Score of every fragment window along the target" style="width:100%;max-width:900px;height:auto;display:block">
   <rect x="${ml}" y="${mt}" width="${pw}" height="${ph}" fill="#fff" stroke="#c9c3b3"/>
   ${[0,50,100].map(v=>`<line x1="${ml}" x2="${ml+pw}" y1="${y(v)}" y2="${y(v)}" stroke="#e8e3d5"/><text x="${ml-6}" y="${y(v)+3}" text-anchor="end" font-size="11" fill="#333">${v}</text>`).join("")}
   ${bands}<path d="${d}" fill="none" stroke="#1d6b5f" stroke-width="1.4"/>
   ${xt.map((v,i)=>{const px=ml+pw*v/Math.max(T-1,1);return `<line x1="${px}" x2="${px}" y1="${mt+ph}" y2="${mt+ph+4}" stroke="#333"/><text x="${px}" y="${mt+ph+16}" text-anchor="${i===0?"start":i===4?"end":"middle"}" font-size="11" fill="#333">${VC.fmt(v)}</text>`;}).join("")}
   <text x="${ml+pw/2}" y="${H-6}" text-anchor="middle" font-size="12" fill="#333">Window centre (nucleotide along the target)</text>
   <text x="13" y="${mt+ph/2}" text-anchor="middle" font-size="12" fill="#333" transform="rotate(-90 13 ${mt+ph/2})">Score</text></svg>`;};
VC.mapSVG=function(T,guides,mask){const W=900,H=130,ml=30,mr=30,pw=W-ml-mr,base=64,x=p=>ml+pw*(p-1)/Math.max(T-1,1);
  const col=g=>g.score>=70?"#1d6b5f":g.score>=40?"#d9a521":"#9a9a9a";
  const ex=mask?(()=>{let o="",a=-1;for(let i=0;i<=T;i++){const on=i<T&&mask[i];if(on&&a<0)a=i;if(!on&&a>=0){o+=`<rect x="${x(a+1).toFixed(1)}" y="${base-5}" width="${Math.max(x(i+1)-x(a+1),1).toFixed(1)}" height="10" fill="#c9c3b3"/>`;a=-1;}}return o;})():"";
  const xt=[0,.25,.5,.75,1].map(f=>Math.max(1,Math.round(f*T)));
  return `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Guide sites along the target sequence" style="width:100%;max-width:900px;height:auto;display:block">
   ${ex}<line x1="${ml}" x2="${ml+pw}" y1="${base}" y2="${base}" stroke="#333"/>
   ${guides.map(g=>`<line x1="${x((g.start+g.end)/2).toFixed(1)}" x2="${x((g.start+g.end)/2).toFixed(1)}" y1="${g.strand==="+"?base-30:base+8}" y2="${g.strand==="+"?base-8:base+30}" stroke="${col(g)}" stroke-width="1.6"/>`).join("")}
   ${xt.map((v,i)=>`<line x1="${x(v)}" x2="${x(v)}" y1="${base+34}" y2="${base+38}" stroke="#333"/><text x="${x(v)}" y="${base+51}" text-anchor="${i===0?"start":i===4?"end":"middle"}" font-size="11" fill="#333">${VC.fmt(v)}</text>`).join("")}
   <text x="${ml}" y="14" font-size="11" fill="#333">+ strand sites above the line, − strand sites below; green = score 70 or more, amber 40–69, grey below 40${mask?"; grey boxes on the line = exons":""}</text></svg>`;};
/* ---- VIGS / HIGS pane ---- */
VC.vgState=null;
VC.vgMode=function(){const m=$("#vgMode").value,h=m==="higs";
  $("#vgIntro").innerHTML=h?`Design double-stranded RNA fragments of a <b>pathogen or pest gene</b> for host-induced gene silencing (HIGS): the fragment is expressed in wheat (for example from a virus vector or a transgene) and the small RNAs made from it silence the gene in the invader. Fragments are ranked so that they share no 21-nt stretch with the <b>wheat sequences</b> you list below, which must not be silenced.`:
   `Design fragments of a <b>wheat transcript</b> for virus-induced gene silencing (VIGS), for example in a Barley stripe mosaic virus (BSMV) vector. Each window of the chosen length is scored for GC content, runs of one base, restriction sites you want to keep out, and 21-nt stretches shared with the comparison sequences (the 21–24-nt small RNAs made from the insert can silence any gene that shares such a stretch).`;
  $("#vgOffL").textContent=h?"Wheat sequences that must not be silenced (FASTA; paste the wheat genes most similar to the target, for example its best BLASTN hits in wheat)":"Comparison sequences (FASTA; for example the homoeologs and close paralogs of the target)";
  $("#vgGoalW").style.display=h?"none":"";$("#vgGeneRow").style.display=h?"none":"";
  $("#vgSeqL").textContent=h?"Pathogen or pest target sequence (FASTA or plain; transcript or CDS)":"Wheat target sequence (FASTA or plain; transcript or CDS, not genomic)";};
VC.runVG=function(){const o=$("#vgOut"),h=$("#vgMode").value==="higs";
  const tp=VC.parse($("#vgSeq").value);if(!tp.length||tp[0].seq.length<100){o.innerHTML=`<p class="msg err">Paste a target sequence of at least 100 bp.</p>`;return;}
  const tg=tp[0],cmps=VC.parse($("#vgOff").value).filter(c=>c.seq.length>=21),mm=+$("#vgMM").value,L=Math.round(+$("#vgLen").value||300);
  const goal=h?"spec":$("#vgGoal").value,ez=VC.enzList($("#vgEnz").value),nTop=Math.max(1,Math.min(30,Math.round(+$("#vgN").value||10)));
  if(tg.seq.length>40000){o.innerHTML=`<p class="msg err">The target is ${VC.fmt(tg.seq.length)} bp; use a transcript or CDS (up to 40,000 bp).</p>`;return;}
  o.innerHTML=`<p class="small muted">Scanning every window…</p>`;
  setTimeout(()=>{try{const R=VC.design({t:tg.seq,cmps,L,K:21,mm,goal,enz:ez.sites,n:nTop,sep:Math.max(30,Math.round(L/2))});
    if(R.err){o.innerHTML=`<p class="msg err">${esc(R.err)}</p>`;return;}
    if(!R.top.length){o.innerHTML=`<p class="msg err">No window without unknown bases (N) of this length was found.</p>`;return;}
    const ori=$("#vgOri").value,tf=($("#vgTF").value||"").replace(/[^ACGTacgt]/g,"").toUpperCase(),tr=($("#vgTR").value||"").replace(/[^ACGTacgt]/g,"").toUpperCase();
    const cons=goal==="cons";
    R.top.forEach(w=>{w.seq=tg.seq.substr(w.s,L);w.ins=ori==="as"?revc(w.seq):w.seq;w.pf=VC.endPrimer(w.ins,true,60);w.pr=VC.endPrimer(w.ins,false,60);});
    VC.vgState={R,tg,cmps,cons,h,ori,tf,tr,mm,L,ez};
    const head=cons?`<th>Silences the comparison sequences: 21-nt stretches shared (%)</th>`:`<th>21-nt stretches shared with comparison sequences</th>`;
    const row=(w,i)=>`<tr><td>${i+1}</td><td class="num">${VC.fmt(w.s+1)}–${VC.fmt(w.s+L)}</td><td class="num">${w.gc.toFixed(1)}</td>
      <td class="small">${cons?(cmps.length?cmps.map((c,j)=>`${esc(c.name)}: <b>${w.covs[j].toFixed(0)}%</b>`).join("<br>"):"no comparison sequences"):(cmps.length?`<b>${w.off}</b> of ${R.nkw}${cmps.length>1?`<div class="muted">${cmps.map((c,j)=>esc(c.name)+" "+w.per[j]).join(" · ")}</div>`:""}`:"not assessed")}</td>
      <td class="num">${w.fc.toFixed(0)}%</td><td class="small">${w.fl.concat(w.sites.length?[]:[]).map(esc).join("; ")||'<span class="muted">none</span>'}${w.sites.length?`<div class="muted">sites inside: ${w.sites.map(esc).join(", ")}</div>`:""}</td><td class="num"><b>${w.score.toFixed(1)}</b></td></tr>
      <tr><td></td><td colspan="6" class="small"><div class="seqbox mono">${esc(w.seq)}</div>
       <div class="small" style="margin-top:4px">${ori==="as"?"Antisense insert (cloned as the reverse complement)":"Insert as in the transcript"}: forward primer <span class="mono">${esc(tf)}${w.pf?esc(w.pf.p):"–"}</span>${w.pf?` (${w.pf.t.toFixed(1)} °C)`:""}, reverse primer <span class="mono">${esc(tr)}${w.pr?esc(w.pr.p):"–"}</span>${w.pr?` (${w.pr.t.toFixed(1)} °C)`:""}; product ${L+tf.length+tr.length} bp</div>
       <button class="btn" type="button" data-vgcp="${i}" data-w="seq">Copy fragment</button> <button class="btn" type="button" data-vgcp="${i}" data-w="as">Copy antisense</button> <button class="btn" type="button" data-vgcp="${i}" data-w="pr">Copy primers</button></td></tr>`;
    const note=[];if(ez.unk.length)note.push(`Enzyme names not recognised and ignored: ${esc(ez.unk.join(", "))}.`);
    if(!cmps.length)note.push(h?"No wheat sequences were given, so specificity to wheat was not assessed.":"No comparison sequences were given, so specificity was not assessed.");
    if(tp.length>1)note.push(`Only the first sequence (${esc(tg.name)}) was used as the target.`);
    o.innerHTML=`<p class="small"><b>${esc(tg.name)}</b>: ${VC.fmt(tg.seq.length)} bp, ${VC.fmt(R.W)} windows of ${L} bp. ${cmps.length?`${cmps.length} comparison sequence${cmps.length>1?"s":""} (${cmps.map(c=>esc(c.name)).join(", ")}); a 21-nt stretch counts as shared when it differs in at most ${mm} base${mm===1?"":"s"}, on either strand.`:""} ${note.join(" ")} <button class="btn" id="vgCsv" type="button">Save candidates (CSV)</button></p>
     ${VC.profileSVG(R.prof,R.T,L,R.top)}
     <p class="small muted">Score of every window (shaded bands and numbers: the ranked candidates below; they are at least half a fragment apart).</p>
     <div class="tscroll"><table class="tbl"><thead><tr><th>#</th><th>Position (nt)</th><th>GC %</th>${head}<th>siRNA-friendly 19-mers</th><th>Flags</th><th>Score</th></tr></thead><tbody>${R.top.map(row).join("")}</tbody></table></div>
     <p class="small muted">${cons?"Score = the lowest percentage of the window's 21-nt stretches that are shared with any comparison sequence (so the fragment can silence all of them), minus penalties.":"Score = 100 × (1 − share of the window's 21-nt stretches that are shared with a comparison sequence), minus penalties."} Penalties: GC below 35% or above 65% (15), below 40% or above 60% (7), a run of 8 or more identical bases (10), a kept-out enzyme site (30). Windows with unknown bases are skipped. <i>siRNA-friendly</i> = share of 19-nt windows that meet the four rules of <a href="https://doi.org/10.1093/nar/gkh247" target="_blank" rel="noopener">Ui-Tei et al. 2004</a> on either strand (a rough guide that was developed on mammalian cells; it only breaks ties here).</p>
     <p class="small muted"><b>How this is made.</b> WheatBase code in this page (no outside server or program). Every 21-nt stretch of each window is looked up on both strands of each comparison sequence with an exact seed-chunk index, so all matches with up to ${mm} mismatch${mm===1?"":"es"} are found. Rules behind the choices: fragments of 200–400 nt are favoured by the <a href="https://doi.org/10.1016/j.molp.2014.11.024" target="_blank" rel="noopener">SGN VIGS tool</a>, BSMV inserts of 120–500 bp are used in cereals (<a href="https://doi.org/10.1104/pp.108.128702" target="_blank" rel="noopener">Scofield and Nelson 2009</a>), a 21-nt stretch with at least 3 mismatches to another gene did not silence it (<a href="https://doi.org/10.1186/s13007-017-0210-6" target="_blank" rel="noopener">Zhou and Zeng 2017</a>), and long runs of one base should be avoided in inserts (<a href="https://doi.org/10.1186/1746-4811-4-5" target="_blank" rel="noopener">Liu and Page 2008</a>). Related software for plants: <a href="https://doi.org/10.3389/fpls.2019.01023" target="_blank" rel="noopener">si-Fi (Lück et al. 2019)</a>. ${h?`Host-induced gene silencing is reviewed by <a href="https://doi.org/10.1093/plcell/koac165" target="_blank" rel="noopener">Zand Karimi and Innes 2022</a>. `:""}This page cannot search the whole wheat transcriptome: check the chosen fragment against all wheat transcripts (for example with BLASTN) before ordering it, and test silencing in the plant.</p>`;
    o.querySelectorAll("[data-vgcp]").forEach(b=>b.onclick=async()=>{const w=R.top[+b.dataset.vgcp],k=b.dataset.w,S=VC.vgState;
      const txt=k==="seq"?w.seq:k==="as"?revc(w.seq):`F ${S.tf}${w.pf?w.pf.p:""}\nR ${S.tr}${w.pr?w.pr.p:""}`;
      const ok=await VC.cp(txt);const old=b.textContent;b.textContent=ok?"Copied":"Copy not possible here";setTimeout(()=>b.textContent=old,1500);});
    $("#vgCsv").onclick=()=>saveText("WheatBase_"+(h?"HIGS":"VIGS")+"_candidates.csv",toCSV([["rank","start_nt","end_nt","length_bp","GC_pct",cons?"min_shared_21mer_pct":"shared_21mers","of_21mers","siRNA_friendly_19mer_pct","score","flags","fragment_sense","fragment_antisense","forward_primer","reverse_primer"]].concat(R.top.map((w,i)=>[i+1,w.s+1,w.s+L,L,w.gc.toFixed(1),cons?(w.covs.length?Math.min(...w.covs).toFixed(1):""):w.off,R.nkw,w.fc.toFixed(1),w.score.toFixed(1),w.fl.concat(w.sites.map(s=>"site "+s)).join("; "),w.seq,revc(w.seq),tf+(w.pf?w.pf.p:""),tr+(w.pr?w.pr.p:"")]))));
  }catch(err){o.innerHTML=`<p class="msg err">${esc(String(err&&err.message||err))}</p>`;}},30);};
/* ---- CRISPR pane ---- */
VC.crState=null;
VC.runCR=function(){const o=$("#crOut"),nuc=VC.NUC[$("#crNuc").value]||VC.NUC.spcas9,prom=$("#crProm").value,pref=$("#crPref").value;
  const tp=VC.parse($("#crSeq").value);if(!tp.length||tp[0].seq.length<nuc.L+nuc.pam.length+5){o.innerHTML=`<p class="msg err">Paste a target sequence (FASTA or plain), or load a region or gene first.</p>`;return;}
  const tg=tp[0],T=tg.seq.length,cmps=VC.parse($("#crOff").value).filter(c=>c.seq.length>=nuc.L+nuc.pam.length);
  if(T>60000){o.innerHTML=`<p class="msg err">The target is ${VC.fmt(T)} bp; use a region of up to 60,000 bp.</p>`;return;}
  const mixed=/[a-z]/.test(tg.raw)&&/[A-Z]/.test(tg.raw),mask=mixed?Array.from(tg.raw).map(c=>c>="A"&&c<="Z"):null,onlyEx=mixed&&$("#crExon").checked;
  o.innerHTML=`<p class="small muted">Searching both strands…</p>`;
  setTimeout(()=>{try{let G=VC.scan(tg.seq,nuc);const nAll=G.length;
    if(onlyEx)G=G.filter(g=>mask[g.cutB-1]&&mask[g.cutB]);
    const pre=g=>{let s=100;if(g.gc<30||g.gc>80)s-=30;else if(g.gc<40||g.gc>70)s-=10;if(/TTTT/.test(g.spacer))s-=40;
      if(prom==="u6"&&g.spacer[0]!=="G")s-=15;if(prom==="u3"&&g.spacer[0]!=="A")s-=15;return s;};
    G.forEach(g=>g.pre=pre(g));
    const CAP=6000;let capped=false;if(G.length>CAP){capped=true;G.sort((a,b)=>b.pre-a.pre||a.start-b.start);G=G.slice(0,CAP);}
    const OT=VC.offtargets(G,[tg.seq].concat(cmps.map(c=>c.seq)),nuc,3);
    G.forEach((g,i)=>{g.ot=OT[i];let s=g.pre;const t=g.ot.tgt;s-=Math.min(60,30*t[0]+20*t[1]+10*t[2]+4*t[3]);
      g.ot.cmp.forEach(b=>{if(pref==="all"&&b>0)s-=b>=99?25:15;if(pref==="spec"&&b<=2)s-=20;});
      g.score=Math.max(0,s);g.enz=VC.cutEnz(tg.seq,g.cutB);
      g.fl=[];if(/TTTT/.test(g.spacer))g.fl.push("TTTT (stops U6/U3 transcription)");if(g.gc<40||g.gc>70)g.fl.push(`GC ${g.gc.toFixed(0)}%`);
      if(prom==="u6"&&g.spacer[0]!=="G")g.fl.push("add 5′ G");if(prom==="u3"&&g.spacer[0]!=="A")g.fl.push("add 5′ A");
      g.clone=(prom==="u6"&&g.spacer[0]!=="G")?"G"+g.spacer:(prom==="u3"&&g.spacer[0]!=="A")?"A"+g.spacer:g.spacer;});
    G.sort((a,b)=>b.score-a.score||a.start-b.start);
    VC.crState={G,tg,cmps,nuc,prom,pref,T};
    const ovF=($("#crOvF").value||"").replace(/[^ACGTacgt]/g,"").toUpperCase(),ovR=($("#crOvR").value||"").replace(/[^ACGTacgt]/g,"").toUpperCase();
    const show=G.slice(0,60),nm=cmps.map(c=>esc(c.name));
    const oligo=g=>ovF||ovR?`<div class="small mono seqc">F ${ovF}${g.clone}<br>R ${ovR}${revc(g.clone)}</div>`:"";
    const rows=show.map((g,i)=>`<tr><td>${i+1}</td><td class="num small">${VC.fmt(g.start)}–${VC.fmt(g.end)} (${g.strand})</td>
      <td class="mono seqc">${nuc.side===5?`<span class="muted">${g.pam}</span>`:""}${g.spacer}${nuc.side===3?`<span class="muted">${g.pam}</span>`:""}${oligo(g)}</td><td class="num">${g.gc.toFixed(0)}</td><td class="num">${VC.fmt(g.cutB)}</td>
      <td class="num small">${g.ot.tgt.join(" / ")}</td>${cmps.length?`<td class="small">${g.ot.cmp.map((b,j)=>`${nm[j]}: ${b>=99?"4 or more":b}`).join("<br>")}</td>`:""}
      <td class="small">${g.enz.length?esc(g.enz.slice(0,6).join(", ")):"–"}</td><td class="small">${g.fl.map(esc).join("; ")||'<span class="muted">none</span>'}</td><td class="num"><b>${g.score.toFixed(0)}</b></td></tr>`).join("");
    const w=[];if(capped)w.push(`More than ${VC.fmt(CAP)} sites were found: only the ${VC.fmt(CAP)} with the best sequence features were checked for other sites.`);
    if(onlyEx)w.push(`Only sites whose cut lies in upper-case (exon) sequence are listed (${VC.fmt(G.length)} of ${VC.fmt(nAll)}).`);
    if(tp.length>1)w.push(`Only the first sequence (${esc(tg.name)}) was used as the target.`);
    o.innerHTML=`<p class="small"><b>${esc(tg.name)}</b>: ${VC.fmt(T)} bp, <b>${VC.fmt(G.length)}</b> ${esc(nuc.name)} sites on both strands (PAM ${esc(nuc.pamTxt)}). ${w.join(" ")} <button class="btn" id="crCsv" type="button">Save all sites (CSV)</button></p>
     ${VC.mapSVG(T,G,onlyEx||mixed?mask:null)}
     <div class="tscroll"><table class="tbl"><thead><tr><th>#</th><th>Position (strand)</th><th>Guide (5′→3′) and PAM</th><th>GC %</th><th>Cut after nt</th><th>Other sites in target (0 / 1 / 2 / 3 mismatches)</th>${cmps.length?"<th>Fewest mismatches in comparison sequences</th>":""}<th>Enzyme sites over the cut</th><th>Flags</th><th>Score</th></tr></thead><tbody>${rows}</tbody></table></div>
     ${G.length>60?`<p class="small muted">The best 60 of ${VC.fmt(G.length)} sites are shown; the CSV file has all of them.</p>`:""}
     <p class="small muted"><b>Score</b> (0–100) is a rule-based design score, <b>not</b> a prediction of cutting efficiency: 100 minus penalties for GC outside 40–70%, TTTT in the guide, a first base that does not suit the promoter (${prom==="u6"?"U6 needs G":prom==="u3"?"U3 needs A":"none chosen"}), other sites in the target with up to 3 mismatches (a perfect other site costs 30), and the preference you chose for the comparison sequences. <b>Other sites</b> counts only the sequences on this page; a genome-wide search needs a tool that holds the wheat genome. <b>Enzyme sites over the cut</b> (from the CAPS enzyme list) can be used to screen for edits by cut-resistance of the PCR product.</p>
     <p class="small muted"><b>How this is made.</b> WheatBase code in this page (no outside server or program): both strands are scanned for the PAM of the chosen nuclease (SpCas9 NGG: <a href="https://doi.org/10.1126/science.1225829" target="_blank" rel="noopener">Jinek et al. 2012</a>; SpCas9-NG NG: <a href="https://doi.org/10.1126/science.aas9129" target="_blank" rel="noopener">Nishimasu et al. 2018</a>; SaCas9 NNGRRT: <a href="https://doi.org/10.1038/nature14299" target="_blank" rel="noopener">Ran et al. 2015</a>; Cas12a TTTV: <a href="https://doi.org/10.1016/j.cell.2015.09.038" target="_blank" rel="noopener">Zetsche et al. 2015</a>), and every guide is compared with every PAM-valid site of the given sequences (up to 3 mismatches, all positions counted alike). Guides that cut all three wheat homoeologs, or only one, were both used in wheat (<a href="https://doi.org/10.1186/s12870-018-1433-z" target="_blank" rel="noopener">Howells et al. 2018</a>): paste the homoeologs as comparison sequences and choose the preference above.</p>`;
    $("#crCsv").onclick=()=>saveText("WheatBase_CRISPR_sites.csv",toCSV([["rank","nuclease","start","end","strand","guide_5to3","PAM","cloning_spacer","GC_pct","cut_after_nt","other_sites_0mm","other_sites_1mm","other_sites_2mm","other_sites_3mm"].concat(cmps.map(c=>"min_mismatch_"+c.name),["enzyme_sites_over_cut","flags","score"])].concat(G.map((g,i)=>[i+1,nuc.name,g.start,g.end,g.strand,g.spacer,g.pam,g.clone,g.gc.toFixed(1),g.cutB].concat(g.ot.tgt,g.ot.cmp.map(b=>b>=99?">3":b),[g.enz.join(" "),g.fl.join("; "),g.score.toFixed(0)])))));
  }catch(err){o.innerHTML=`<p class="msg err">${esc(String(err&&err.message||err))}</p>`;}},30);};
/* ---- wiring ---- */
VC.hooked=false;
function hookVC(){if(VC.hooked)return;const ok=$("#vgGo")&&$("#crGo");if(!ok)return;VC.hooked=true;
  $("#vgMode").onchange=VC.vgMode;VC.vgMode();
  $("#vgGo").onclick=VC.runVG;$("#crGo").onclick=VC.runCR;
  $("#vgEx").onclick=()=>{$("#vgMode").value="vigs";VC.vgMode();$("#vgSeq").value=VC.EXSEQ.replace(">TraesCS3B02G086000 genomic (Chinese Spring, RefSeq v1.0 3B)",">TraesCS3B02G086000 genomic sequence (demonstration only: use the transcript or CDS for a real design)");$("#vgOff").value="";$("#vgGene").value="TraesCS3B02G086000";$("#vgEnz").value="NotI PacI";};
  $("#crEx").onclick=()=>{$("#crSeq").value=VC.EXSEQ;$("#crOff").value="";};
  $("#crLoad").onclick=()=>loadRegionSeq($("#crChr").value,num($("#crFrom").value)??0,num($("#crTo").value)??0,$("#crSeq"),$("#crMsg"));
  $("#vgLoad").onclick=async()=>{const id=$("#vgGene").value.trim(),msg=$("#vgMsg");msg.textContent="Loading…";
    try{const g=await VC.gene(id),part=$("#vgPart").value,seq=part==="cds"?g.cds:g.mrna;if(!seq)throw new Error("this gene has no "+(part==="cds"?"CDS":"transcript")+" in the annotation");
      $("#vgSeq").value=VC.fa(`${g.id} ${part==="cds"?"CDS":"mRNA"} (${g.tr.id}) RefSeq v1.1`,seq);msg.textContent=`Loaded ${VC.fmt(seq.length)} bp.`;}
    catch(e){VC.msgErr(msg,e,id);}};
  $("#vgSim").onclick=async()=>{const id=$("#vgGene").value.trim(),msg=$("#vgMsg"),m=id.match(/TraesCS(\d[ABD]|U)02G(\d{6})/i);if(!m){msg.textContent="Enter a wheat gene ID first.";return;}
    msg.textContent="Loading similar genes…";
    try{const d=await gvSimLoad(m[1].toUpperCase()),hs=(d[m[2]]||[]).slice(0,8);if(!hs.length){msg.textContent="No other gene has a coding sequence at least 85% identical over half its length.";return;}
      const part=$("#vgPart").value;let txt="",n=0;
      for(const [g,idn] of hs){try{const x=await VC.gene("TraesCS"+g),seq=part==="cds"?x.cds:x.mrna;if(seq){txt+=VC.fa(`TraesCS${g} (coding-sequence identity ${idn.toFixed(1)}%)`,seq);n++;}}catch(e){}}
      if(!n)throw new Error("none of the similar genes could be loaded");$("#vgOff").value=($("#vgOff").value?$("#vgOff").value.trim()+"\n":"")+txt;msg.textContent=`Added ${n} similar gene${n>1?"s":""} (up to 8, best identity first) as comparison sequences.`;}
    catch(e){VC.msgErr(msg,e,id);}};
  $("#crGeneGo").onclick=async()=>{const id=$("#crGene").value.trim(),msg=$("#crMsg");msg.textContent="Loading…";
    try{const g=await VC.gene(id);$("#crSeq").value=VC.fa(`${g.id} genomic, exons in capitals (${g.tr.id}) RefSeq v1.0 gene strand`,g.genomicExons);$("#crExon").checked=true;msg.textContent=`Loaded ${VC.fmt(g.genomic.length)} bp; exons in capitals, introns in lower case.`;}
    catch(e){VC.msgErr(msg,e,id);}};}
/* vgcr:end */
