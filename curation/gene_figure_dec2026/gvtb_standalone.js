/* Textbook-style gene diagram (Dec 2026): a schematic like the gene structure figures of textbooks (5' DNA 3' strand, regulatory region, transcription initiation, exons, introns, termination region, coding region bracket) that keeps every component of the all-components figure. Box widths are schematic, not to scale; the length of each box in bp is printed under it. */
const GVT={up:"#ffffff",caat:"#d6e5a0",tata:"#cc9090",tss:"#1f2937",u5:"#4f5fa8",atg:"#d1343a",cds:"#c4cdea",intron:"#f3dea8",donor:"#e8890c",acc:"#8b5cf6",stop:"#111827",u3:"#b4b4b4",pas:"#f59e0b",tail:"#d4a900",down:"#ffffff"};
function gvTextbook(gen,tr,cds,mrna,fl,hide,opt){
  hide=hide||new Set();opt=opt||{};const on=k=>!hide.has(k);
  const ex=tr.exons.map(x=>({s:x.start,e:x.end})).sort((a,b)=>a.s-b.s),L=gen.length;
  const up=fl&&fl.up?fl.up:"",down=fl&&fl.down?fl.down:"",A=up.length,B=down.length;
  const lenTxt=n=>n>=1000?(n%1000===0?n/1000:(n/1000).toFixed(1))+" kb":n+" bp";
  const tss=ex[0].s,tes=ex[ex.length-1].e;
  const m2g=p=>{let acc=0;for(const x of ex){const len=x.e-x.s+1;if(p<=acc+len)return x.s+(p-acc-1);acc+=len;}return tes;};
  const hasCds=!!(tr.cds&&cds),cs=hasCds?m2g(tr.cds.start):null,ce=hasCds?m2g(tr.cds.end):null;
  const startCodon=hasCds?cds.slice(0,3):"",stopCodon=hasCds?cds.slice(-3):"",isStop=/^(TAA|TAG|TGA)$/.test(stopCodon);
  const pieces=[];ex.forEach((x,i)=>{
    if(!hasCds){pieces.push({t:"cds",s:x.s,e:x.e,i});return;}
    [[x.s,Math.min(x.e,cs-1),"u5"],[Math.max(x.s,cs),Math.min(x.e,ce),"cds"],[Math.max(x.s,ce+1),x.e,"u3"]].forEach(([a,b,t])=>{if(a<=b)pieces.push({t,s:a,e:b,i});});});
  const introns=[];for(let i=0;i+1<ex.length;i++){const s=ex[i].e+1,e=ex[i+1].s-1;if(e>=s){const d=gen.slice(s-1,s+1),a=gen.slice(e-2,e);introns.push({s,e,after:i,len:e-s+1,d,a,canon:(d==="GT"||d==="GC")&&a==="AG"});}}
  let pas=null;if(hasCds){const u3=mrna.slice(tr.cds.end);
    for(const mo of ["AATAAA","ATTAAA","AATAAT","AATAAG","AATGAA","AATATA","TATAAA"]){const k=u3.lastIndexOf(mo);if(k>=0){pas={mo,mpos:tr.cds.end+k+1,dist:u3.length-k};break;}}
    if(pas)pas.g=m2g(pas.mpos);}
  let tata=null,caat=null;if(A){const rx=/TATA[AT]A[AT]/g;let mm;while((mm=rx.exec(up))){const rel=mm.index-A;if(rel>=-120&&rel<=-15)tata={rel,seq:mm[0]};}
    const rc=/CCAAT/g;while((mm=rc.exec(up))){const rel=mm.index-A;if(rel>=-300&&rel<=-40)caat={rel,seq:"CCAAT"};}}
  GV.present={up:A>0,down:B>0,caat:!!caat,tata:!!tata,pas:!!pas,atg:hasCds,stop:hasCds,u5:pieces.some(q=>q.t==="u5"),u3:pieces.some(q=>q.t==="u3"),cds:hasCds,intron:introns.length>0,donor:introns.length>0,acc:introns.length>0};
  /* layout from left to right: boxes of schematic width, 5' to 3' */
  const W=456,X0=38,X1=W-(B?26:44),clamp=(a,b,v)=>Math.max(a,Math.min(b,v)),minus=n=>"\u2212"+Math.abs(n);
  const mot=[];if(caat)mot.push({k:"caat",rel:caat.rel,t:`CAAT box (${minus(caat.rel)})`});if(tata)mot.push({k:"tata",rel:tata.rel,t:`TATA box (${minus(tata.rel)})`});mot.sort((a,b)=>a.rel-b.rel);
  const segs=[];
  if(A){if(mot.length){segs.push({k:"up",w:36,fx:1});mot.forEach(m=>{segs.push({k:m.k,w:22,fx:1,m});segs.push({k:"up",w:5,fx:1,gap:1});});}else segs.push({k:"up",w:56,fx:1});}
  ex.forEach((x,i)=>{pieces.filter(p=>p.i===i).forEach(p=>{p.len=p.e-p.s+1;segs.push({kind:"piece",k:p.t,p,w0:p.t==="cds"?clamp(20,76,17+0.055*p.len):clamp(15,50,13+0.042*p.len)});});
    const n=introns.find(q=>q.after===i);if(n)segs.push({kind:"intron",k:"intron",n,w0:clamp(10,28,9+0.018*n.len)});});
  if(B)segs.push({k:"down",w:46,fx:1});
  const fixed=segs.reduce((a,s)=>a+(s.fx?s.w:0),0),vari=segs.reduce((a,s)=>a+(s.fx?0:s.w0),0),f=clamp(0.12,2.6,(X1-X0-fixed)/Math.max(1,vari));
  let cx=X0;segs.forEach(s=>{if(!s.fx)s.w=Math.max(s.kind==="intron"?6:(s.k==="u5"||s.k==="u3")?14:8,s.w0*f);s.x=cx;cx+=s.w;});
  if(cx>X1){const q=(X1-X0)/(cx-X0);let c=X0;segs.forEach(s=>{s.w*=q;s.x=c;c+=s.w;});}
  const P=segs.filter(s=>s.kind==="piece"),Cp=P.filter(s=>s.k==="cds"&&hasCds),U5=P.filter(s=>s.k==="u5"),U3=P.filter(s=>s.k==="u3");
  const tssX=P[0].x,tesX=P[P.length-1].x+P[P.length-1].w;
  const atgX=Cp.length?Cp[0].x:null,stopX=Cp.length?Cp[Cp.length-1].x+Cp[Cp.length-1].w:null;
  let pasX=null;if(pas){const q=U3.find(z=>pas.g>=z.p.s&&pas.g<=z.p.e);if(q)pasX=Math.max(q.x,Math.min(q.x+q.w-8,q.x+(pas.g-q.p.s)/q.p.len*q.w));}
  /* labels with arrows, placed in rows so that no label covers another or an arrow */
  const labs=[],addL=(x,t,k)=>labs.push({x,t,k});
  if(on("labels")){
    if(on("tss"))addL(tssX+1.5,"Transcription initiation (TSS)","tss");
    mot.forEach(m=>{if(on(m.k)){const sg=segs.find(s=>s.m===m);addL(sg.x+sg.w/2,m.t,m.k);}});
    if(hasCds&&on("atg")&&atgX!=null)addL(atgX+1.5,`Start codon ${startCodon}`,"atg");
    if(hasCds&&on("stop")&&stopX!=null)addL(stopX-1.5,isStop?`Stop codon ${stopCodon}`:"End of CDS","stop");
    if(on("u5")&&U5.length)addL(U5[0].x+U5[0].w/2,"5\u2032 UTR","u5");
    if(on("u3")&&U3.length){const q=U3[U3.length-1];addL(q.x+q.w/2,"Termination region (3\u2032 UTR)","u3");}
    if(pas&&pasX!=null&&on("pas"))addL(pasX+4,`Poly(A) signal ${pas.mo}`,"pas");
    if(on("intron")&&introns.length<=40){const nI=introns.length;segs.filter(s=>s.kind==="intron").forEach(s=>{const j=introns.indexOf(s.n)+1;addL(s.x+s.w/2,nI<=6?`Intron ${j}`:`I${j}`,"intron");});}
  }
  const RH=13;labs.forEach(l=>{l.w=l.t.length*4.75+5;l.x0=l.x;});
  /* arrows that would touch each other are moved apart by a pixel or two (the tips stay inside their boxes) */
  {const q=labs.slice().sort((a,b)=>a.x-b.x),MIN=5.8;for(let it=0;it<30;it++){let moved=false;for(let i=1;i<q.length;i++){const d=q[i].x-q[i-1].x;if(d<MIN-0.01){const m=(MIN-d)/2;q[i-1].x-=m;q[i].x+=m;moved=true;}}if(!moved)break;}
   q.forEach(l=>{l.x=clamp(l.x0-4,l.x0+4,l.x);});}
  /* place the labels in rows by a search: no label covers another label or the arrow of a label in a higher row; the fewest rows win */
  const offs=l=>{const w=l.w,c=[clamp(2,W-2-w,l.x-w/2),clamp(2,W-2-w,l.x-w+1),clamp(2,W-2-w,l.x-1)];return c.filter((v,i)=>c.indexOf(v)===i);};
  const compat=(a,b)=>{if(a.r===b.r)return a.lx+a.w+4<=b.lx||b.lx+b.w+4<=a.lx;const lo=a.r<b.r?a:b,hi=a.r<b.r?b:a;return !(lo.lx-2<=hi.x&&hi.x<=lo.lx+lo.w+2);};
  const solve=(order,R,budget)=>{const asg=[];let nodes=0;
    const rec=i=>{if(i===order.length)return true;if(++nodes>budget)return false;const l=order[i];
      for(let r=0;r<R;r++)for(const lx of offs(l)){const c={x:l.x,w:l.w,lx,r};if(asg.every(o=>compat(c,o))){asg.push(c);l._c=c;if(rec(i+1))return true;asg.pop();if(nodes>budget)return false;}}
      return false;};
    return rec(0)?asg:null;};
  if(labs.length){const order=labs.slice().sort((a,b)=>b.w-a.w||a.x-b.x);let ok=false;
    for(let R=1;R<=14&&!ok;R++){ok=!!solve(order,R,60000);}
    if(!ok){/* fallback, never expected: a row of its own for every label */labs.slice().sort((a,b)=>a.x-b.x).forEach((l,i)=>{l._c={x:l.x,w:l.w,lx:offs(l)[0],r:i};});}
    labs.forEach(l=>{l.r=l._c.r;l.lx=l._c.lx;});}
  const nRows=labs.length?Math.max(...labs.map(l=>l.r))+1:0;
  /* vertical positions */
  const H=40,yt=nRows?38+nRows*RH+14:38,yb=yt+H,g=[];
  const BR="#6f9bbf",SER="'Times New Roman',Times,'Liberation Serif',serif";
  /* brackets with their titles */
  const reg=A&&on("up")?{a:segs[0].x,b:tssX,t:"Regulatory region"}:null,cod=hasCds&&on("cds")&&atgX!=null?{a:atgX,b:stopX,t:"Coding region"}:null;
  [reg,cod].filter(Boolean).forEach(o=>{o.w=o.t.length*6.7+4;o.lx=clamp(2,W-2-o.w,(o.a+o.b)/2-o.w/2);});
  if(reg&&cod&&cod.lx<reg.lx+reg.w+10)cod.lx=Math.min(W-2-cod.w,reg.lx+reg.w+10);
  [reg,cod].filter(Boolean).forEach(o=>g.push(`<path d="M${o.a.toFixed(1)} 30 V 22 H ${o.b.toFixed(1)} V 30" fill="none" stroke="${BR}" stroke-width="1.3"/>`,`<text x="${(o.lx+o.w/2).toFixed(1)}" y="14" font-size="12" font-weight="700" text-anchor="middle" fill="currentColor">${o.t}</text>`));
  /* boxes */
  const bh=H-2.4,by=yt+1.2,tip=(t)=>`<title>${t}</title>`;
  segs.forEach(s=>{
    if(s.kind==="piece"){const p=s.p,col=GVT[s.k]||GVT.cds;if(!on(s.k))return;
      const nm=s.k==="u5"?"5\u2032 UTR part":s.k==="u3"?"3\u2032 UTR part":hasCds?"coding part":"exon";
      g.push(`<rect x="${s.x.toFixed(2)}" y="${by}" width="${s.w.toFixed(2)}" height="${bh}" fill="${col}" stroke="${s.k==="u3"?"#8a8a8a":s.k==="u5"?"#4f5fa8":"#8d96bf"}" stroke-width="0.8">${tip(`Exon ${p.i+1}, ${nm}: +${p.s.toLocaleString()} to +${p.e.toLocaleString()} (${p.len.toLocaleString()} bp)`)}</rect>`);}
    else if(s.kind==="intron"){if(!on("intron"))return;const n=s.n;
      g.push(`<rect x="${s.x.toFixed(2)}" y="${by}" width="${s.w.toFixed(2)}" height="${bh}" fill="${GVT.intron}" stroke="#b79a4a" stroke-width="0.8">${tip(`Intron ${introns.indexOf(n)+1}: +${n.s.toLocaleString()} to +${n.e.toLocaleString()} (${n.len.toLocaleString()} bp), ${n.d}\u2026${n.a}${n.canon?"":" (non-canonical)"}`)}</rect>`);}
    else{if(s.k==="up"&&!on("up"))return;if(s.k==="down"&&!on("down"))return;if((s.k==="caat"||s.k==="tata")&&!on(s.k))return;
      const col=GVT[s.k];g.push(`<rect x="${s.x.toFixed(2)}" y="${by}" width="${s.w.toFixed(2)}" height="${bh}" fill="${col}" stroke="${s.k==="caat"?"#9fb35a":s.k==="tata"?"#a35f5f":"#9aa3af"}" stroke-width="0.8">${s.m?tip(`${s.m.t}: ${s.k==="tata"?tata.seq:"CCAAT"}, predicted`):""}</rect>`);}
  });
  /* strand lines on top of the boxes */
  g.push(`<line x1="${X0-6}" x2="${X1+6}" y1="${yt}" y2="${yt}" stroke="currentColor" stroke-width="2.4"/><line x1="${X0-6}" x2="${X1+6}" y1="${yb}" y2="${yb}" stroke="currentColor" stroke-width="2.4"/>`,
    `<text x="2" y="${yt+13}" font-size="13" font-family="${SER}" fill="currentColor">5\u2032</text><text x="2" y="${yt+29}" font-size="11" font-family="${SER}" fill="currentColor">DNA</text><text x="${W-2}" y="${yt+14}" font-size="13" font-family="${SER}" text-anchor="end" fill="currentColor">3\u2032</text>`);
  /* splice sites, codons, poly(A) signal */
  segs.filter(s=>s.kind==="intron").forEach(s=>{if(!on("intron"))return;
    if(on("donor"))g.push(`<rect x="${(s.x-1.1).toFixed(2)}" y="${yt}" width="2.2" height="${H}" fill="${GVT.donor}"/>`);
    if(on("acc"))g.push(`<rect x="${(s.x+s.w-1.1).toFixed(2)}" y="${yt}" width="2.2" height="${H}" fill="${GVT.acc}"/>`);});
  if(hasCds&&atgX!=null&&on("atg"))g.push(`<rect x="${(atgX-1).toFixed(2)}" y="${yt-7}" width="4" height="${H+14}" rx="1" fill="${GVT.atg}"><title>Start codon ${startCodon} at +${cs.toLocaleString()}</title></rect>`);
  if(hasCds&&stopX!=null&&on("stop"))g.push(`<rect x="${(stopX-3).toFixed(2)}" y="${yt-7}" width="4" height="${H+14}" rx="1" fill="${GVT.stop}"><title>${isStop?`Stop codon ${stopCodon} at +${(ce-2).toLocaleString()}`:"End of the annotated CDS"}</title></rect>`);
  if(pas&&pasX!=null&&on("pas"))g.push(`<rect x="${(pasX-1).toFixed(2)}" y="${yt+7}" width="8" height="${H-14}" rx="1.5" fill="${GVT.pas}" stroke="#92400e" stroke-width="0.8"><title>Poly(A) signal ${pas.mo}, ${pas.dist} nt upstream of the transcript end (predicted)</title></rect>`);
  /* text inside the boxes */
  const ty=yt+H/2+4.2,tx=(s,t,c,fs)=>g.push(`<text x="${(s.x+s.w/2).toFixed(1)}" y="${ty}" font-size="${fs||12}" font-family="${SER}" text-anchor="middle" fill="${c||"#1f2937"}">${t}</text>`);
  ex.forEach((x,i)=>{const ps=P.filter(s=>s.p.i===i&&on(s.k));if(!ps.length)return;const s=ps.find(q=>q.k==="cds")||ps.reduce((a,b)=>b.w>a.w?b:a);const c=s.k==="u5"?"#ffffff":"#1f2937";
    if(on("num")){if(s.w>=52)tx(s,`Exon ${i+1}`,c);else if(s.w>=(i+1>=10?30:23))tx(s,`E${i+1}`,c,11.5);else if(s.w>=(i+1>=10?17:12))tx(s,String(i+1),c,10.5);}
    else if(s.w>=34)tx(s,"Exon",c);});
  if(on("labels")){segs.forEach(s=>{if(s.kind||s.gap||s.m)return;if(s.k==="up"&&on("up")&&s.w>=52)tx(s,"Upstream","#6b7280",10);if(s.k==="down"&&on("down")&&s.w>=44)tx(s,"Downstream","#6b7280",8.5);});}
  /* labels with arrows */
  labs.forEach(l=>{const by=yt-20-l.r*RH,t=(l.k==="atg"||l.k==="stop")?yt-9:yt-2.5;
    g.push(`<text x="${(l.lx+l.w/2).toFixed(1)}" y="${by}" font-size="10.5" font-family="${SER}" text-anchor="middle" fill="currentColor">${l.t}</text>`,
      `<line x1="${l.x.toFixed(1)}" x2="${l.x.toFixed(1)}" y1="${by+3}" y2="${t-5}" stroke="currentColor" stroke-width="1"/><path d="M${(l.x-3.2).toFixed(1)} ${t-6.5} L${l.x.toFixed(1)} ${t} L${(l.x+3.2).toFixed(1)} ${t-6.5} Z" fill="currentColor"/>`);});
  /* direction of transcription, promoter bracket, poly(A) tail */
  if(on("tss")){const ay=yb+11,ax=tesX-4;g.push(`<line x1="${tssX.toFixed(1)}" x2="${ax.toFixed(1)}" y1="${ay}" y2="${ay}" stroke="currentColor" stroke-width="1.1"/><path d="M${(ax-7).toFixed(1)} ${ay-3.5} L${ax.toFixed(1)} ${ay} L${(ax-7).toFixed(1)} ${ay+3.5}" fill="none" stroke="currentColor" stroke-width="1.1"/>`);}
  if(mot.length&&on("labels")&&mot.some(m=>on(m.k))){const sg=segs.filter(s=>s.m&&on(s.k)),a=sg[0].x,b=sg[sg.length-1].x+sg[sg.length-1].w;
    g.push(`<path d="M${a.toFixed(1)} ${yb+4} v 6 H ${b.toFixed(1)} v -6" fill="none" stroke="${BR}" stroke-width="1.3"/><text x="${((a+b)/2).toFixed(1)}" y="${yb+23}" font-size="10.5" font-family="${SER}" text-anchor="middle" fill="currentColor">Promoter (predicted)</text>`);}
  if(on("tail")){g.push(`<path d="M${tesX.toFixed(1)} ${yb} q 4 11 12 11 h 18" fill="none" stroke="${GVT.tail}" stroke-width="4.5" stroke-linecap="round"/>`,`<text x="${(tesX+17).toFixed(1)}" y="${yb+30}" font-size="10" fill="#6b5a00">AAAA\u2026</text>`);}
  /* lengths under the boxes (a line lower when the promoter bracket has its title there) */
  const lenY=yb+(mot.length&&on("labels")&&mot.some(m=>on(m.k))?37:26);
  if(on("scale"))segs.forEach(s=>{if(!s.kind)return;if(s.kind==="piece"&&!on(s.k))return;if(s.kind==="intron"&&!on("intron"))return;
    const len=(s.kind==="piece"?s.p.len:s.n.len).toLocaleString(),w=len.length*4.4+3;if(s.w>=w)g.push(`<text x="${(s.x+s.w/2).toFixed(1)}" y="${lenY}" font-size="8" text-anchor="middle" fill="#6b7280">${len}</text>`);});
  /* legend */
  const items=[];if(A)items.push(["up","Upstream / regulatory region ("+lenTxt(A)+")"]);if(caat)items.push(["caat","CAAT box (predicted)"]);if(tata)items.push(["tata","TATA box (predicted)"]);
  items.push(["tss","Transcription initiation (TSS)"]);if(hasCds){if(GV.present.u5)items.push(["u5","5\u2032 UTR"]);items.push(["atg","Start codon"],["cds","Coding exon (CDS)"]);}else items.push(["cds","Exon"]);
  if(introns.length)items.push(["intron","Intron"],["donor","Splice donor (GT)"],["acc","Splice acceptor (AG)"]);
  if(hasCds){items.push(["stop","Stop codon"]);if(GV.present.u3)items.push(["u3","Termination region (3\u2032 UTR)"]);}if(pas)items.push(["pas","Poly(A) signal (predicted)"]);
  items.push(["tail","Poly(A) tail (post-transcriptional)"]);if(B)items.push(["down","Downstream ("+lenTxt(B)+")"]);
  let lx=12,ly=on("scale")?lenY+22:yb+(mot.length&&on("labels")&&mot.some(m=>on(m.k))?44:40);
  if(on("legend"))items.filter(([k])=>on(k)).forEach(([k,t])=>{const w=t.length*4.9+24;if(lx+w>W-4){lx=12;ly+=15;}
    g.push(k==="tss"?`<path d="M${lx+6} ${ly-9} v 6 M${lx+2.5} ${ly-4} l 3.5 4 l 3.5 -4" fill="none" stroke="currentColor" stroke-width="1.3"/>`:`<rect x="${lx}" y="${ly-9}" width="11" height="10" rx="1.5" fill="${GVT[k]}" stroke="#8d96a8" stroke-width="0.8"/>`,
      `<text x="${lx+16}" y="${ly}" font-size="9" fill="currentColor">${t}</text>`);lx+=w;});
  const Ht=on("legend")?ly+9:(on("scale")?lenY+8:yb+30);
  const svg=`<svg viewBox="0 0 ${W} ${Ht}" style="width:100%;max-width:${W}px;height:auto;color:var(--ink)" role="img" aria-label="Gene structure, textbook diagram with all components">${g.join("")}</svg>`;
  const nonCanon=introns.filter(n=>!n.canon).length;
  const fiveU=hasCds?mrna.slice(0,tr.cds.start-1).length:0,threeU=hasCds?mrna.length-tr.cds.end:0;
  const parts=[`TSS at +1 (transcript start)`,
    hasCds?`5\u2032 UTR ${fiveU.toLocaleString()} bp`:null,
    hasCds?`start codon ${startCodon} at +${cs.toLocaleString()}`:null,
    `${ex.length} exon${ex.length>1?"s":""}, ${introns.length} intron${introns.length===1?"":"s"}${introns.length?` (${introns.length-nonCanon} with canonical GT/GC\u2013AG splice sites${nonCanon?`, ${nonCanon} non-canonical`:""})`:""}`,
    hasCds?(isStop?`stop codon ${stopCodon} at +${(ce-2).toLocaleString()}`:`no stop codon at the end of the annotated CDS (${stopCodon})`):null,
    hasCds?`3\u2032 UTR ${threeU.toLocaleString()} bp`:null,
    pas?`poly(A) signal ${pas.mo} ${pas.dist} nt upstream of the transcript end`:(hasCds?"no canonical poly(A) signal found in the 3\u2032 UTR":null),
    tata?`TATA box ${tata.seq} at ${tata.rel}`:(A?"no TATA box found \u2212120 to \u221215":null),
    caat?`CAAT box at ${caat.rel}`:null].filter(Boolean);
  return `${svg}<p class="small">${parts.join(" \u00b7 ")}.</p>
    <p class="small muted">${opt.note||"Exons, UTRs, codons and introns follow the v1.1 gene model;"} positions are relative to the transcription start site (+1). This is a textbook-style diagram: box widths are schematic and not to scale, the number under a box is its length in bp, and hovering a box gives its coordinates. The to-scale drawing is under All components. TATA box, CAAT box and poly(A) signal are motif predictions. The poly(A) tail is added after transcription and is not encoded in the genome, so it is drawn symbolically.${A&&B?"":(!A&&!B?" Upstream and downstream regions are not available.":!A?" The upstream region is not available.":" The downstream region is not available.")}</p>`;
}
