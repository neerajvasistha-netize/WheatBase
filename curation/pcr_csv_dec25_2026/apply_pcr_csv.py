"""PCR primer design tool (Standard, Allele-specific, KASP compatible, GEAR, Dual-GEAR): a "Save primers (CSV)" button above every result.
Run from the repository root:  python3 -I curation/pcr_csv_dec25_2026/apply_pcr_csv.py web/index.html   (idempotent)"""
import sys
path = sys.argv[1]
s = open(path, encoding="utf-8").read()
n = 0
def rep(old, new):
    global s, n
    if new in s:
        return
    assert s.count(old) == 1, (old[:90], s.count(old))
    s = s.replace(old, new)
    n += 1
BTN = lambda i: '<p class="small"><button class="btn" id="%s" type="button">Save primers (CSV)</button></p>' % i

# helper
rep('function runPCR(){const o=$("#tpOut")', '''/* CSV of the primer results, every primer mode (Standard, Allele-specific, KASP compatible, GEAR, Dual-GEAR) */
const TM_NOTE="nearest-neighbour, SantaLucia 1998, 50 mM Na+, 250 nM primer";
function ppSave(name,head,rows){return saveText("WheatBase_"+name+".csv",toCSV([head].concat(rows)));}
function runPCR(){const o=$("#tpOut")''')

# Standard
rep('o.innerHTML=r.pairs.length?`<table class="tbl"><thead><tr><th>#</th>', 'o.innerHTML=r.pairs.length?`%s<table class="tbl"><thead><tr><th>#</th>' % BTN("tpCsv"))
rep('Widen the product size or change the target melting temperature (Tm).</p>`;},20);}',
    'Widen the product size or change the target melting temperature (Tm).</p>`;const cb=$("#tpCsv");if(cb)cb.onclick=()=>ppSave("PCR_primers",["pair","forward_5to3","forward_nt","forward_GC_percent","forward_Tm_C","reverse_5to3","reverse_nt","reverse_GC_percent","reverse_Tm_C","product_bp","position_start","position_end","Tm_method"],r.pairs.map((p,i)=>[i+1,p.f.p,p.f.L,gcp(p.f.p).toFixed(1),p.f.t.toFixed(1),p.r.p,p.r.L,gcp(p.r.p).toFixed(1),p.r.t.toFixed(1),p.size,p.f.pos+1,p.r.pos+1,TM_NOTE]));},20);}')

# KASP compatible
rep('o.innerHTML=r.res.map(x=>`<div class="panel" style="margin:8px 0"><b>Allele-specific primers on the ${esc(x.orient)}</b><table class="tbl" style="margin-top:6px"><tbody>',
    'o.innerHTML=`%s`+r.res.map(x=>`<div class="panel" style="margin:8px 0"><b>Allele-specific primers on the ${esc(x.orient)}</b><table class="tbl" style="margin-top:6px"><tbody>' % BTN("tkCsv"))
rep('is specific to the target sub-genome before ordering.</p>`;}',
    'is specific to the target sub-genome before ordering.</p>`;{const b=$("#tkCsv");if(b)b.onclick=()=>ppSave("KASP_compatible_primers",["design","primer","allele","tail","sequence_5to3_with_tail","gene_specific_5to3","gene_specific_nt","Tm_gene_specific_C","product_bp_without_tails","Tm_method"],r.res.flatMap(x=>[[x.orient,"allele-specific forward","Allele "+x.A1,"FAM",FAM+x.as.p1,x.as.p1,x.as.p1.length,x.as.t1.toFixed(1),x.cr.size,TM_NOTE],[x.orient,"allele-specific forward","Allele "+x.A2,"HEX",HEX+x.as.p2,x.as.p2,x.as.p2.length,x.as.t2.toFixed(1),x.cr.size,TM_NOTE],[x.orient,"common reverse","","",x.cr.p,x.cr.p,x.cr.p.length,x.cr.t.toFixed(1),x.cr.size,TM_NOTE]]));}}')

# Allele-specific
rep('o.innerHTML=r.res.map(x=>{const A=(a,p,t,g,v)=>', 'o.innerHTML=`%s`+r.res.map(x=>{const A=(a,p,t,g,v)=>' % BTN("apCsv"))
rep('doi:10.1186/1746-4811-8-34</a>.</p>`;}',
    '''doi:10.1186/1746-4811-8-34</a>.</p>`;{const b=$("#apCsv");if(b)b.onclick=()=>ppSave("allele_specific_primers",["design","primer","sequence_5to3","length_nt","GC_percent","Tm_C","second_mismatch","product_bp","Tm_method"],r.res.flatMap(x=>{const vs=(a,v)=>v.map(y=>[x.orient,"Allele "+a+" with second mismatch",y.q,y.q.length,y.gc.toFixed(0),y.t.toFixed(1),y.from+" to "+y.to+" at base "+x.site+" from the 3' end",x.cr.size,TM_NOTE]);return [[x.orient,"Allele "+x.A1,x.as.p1,x.as.p1.length,x.as.g1.toFixed(0),x.as.t1.toFixed(1),"",x.cr.size,TM_NOTE]].concat(mm?vs(x.A1,x.v1):[],[[x.orient,"Allele "+x.A2,x.as.p2,x.as.p2.length,x.as.g2.toFixed(0),x.as.t2.toFixed(1),"",x.cr.size,TM_NOTE]],mm?vs(x.A2,x.v2):[],[[x.orient,"Common primer",x.cr.p,x.cr.p.length,x.cr.gc.toFixed(0),x.cr.t.toFixed(1),"",x.cr.size,TM_NOTE]]);}));}}''')

# GEAR and Dual-GEAR
rep('o.innerHTML=panels+dnote+note+proto;}',
    '''o.innerHTML=`<p class="small"><button class="btn" id="${p}Csv" type="button">Save primers (CSV)</button></p>`+panels+dnote+note+proto;
  {const b=$("#"+p+"Csv");if(b)b.onclick=()=>ppSave((dual?"Dual-GEAR":"GEAR")+"_primers",["design","primer","tail_5prime","dye_tail","gene_specific_5to3","full_sequence_5to3","length_nt","Tm_gene_specific_C","product_with_common_reverse_bp","Tm_method"],r.res.flatMap(x=>{const al=[x.A1,x.A2],ps=[x.as.p1,x.as.p2],ts=[x.as.t1,x.as.t2],dye=["FAM","HEX"],dseq=[FAM,HEX],k=x.tailed-1,B=x.cr.size+(dual?dl:0);
    const tail=T.set?T.seq:"(tail not entered, "+tl+" nt)";return [0,1].map(i=>{const tl_=i===k?(T.set?T.seq:""):"",dy=dual?dseq[i]:"";return [x.orient,"Allele "+al[i]+" forward"+(i===k?" (tailed)":""),i===k?tail:"",dual?dye[i]+" "+dseq[i]:"",ps[i],tl_+dy+ps[i],ps[i].length+(dual?dl:0)+(i===k?tl:0),ts[i].toFixed(1),B+(i===k?tl:0),TM_NOTE];}).concat([[x.orient,"Common reverse","","",x.cr.p,x.cr.p,x.cr.p.length,x.cr.t.toFixed(1),"",TM_NOTE]]);}));}}''')
open(path, "w", encoding="utf-8").write(s)
print("replacements made:", n)
