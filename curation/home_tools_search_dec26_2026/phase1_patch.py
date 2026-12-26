import re,sys,json
P='/home/claude/wheatnhr-atlas/web/index.html'
s=open(P,encoding='utf-8').read()
orig_len=len(s)

# ---------- A. rename Locus viewer -> Map viewer (not Mega locus viewer) ----------
s,nren=re.subn(r'(?<!Mega )(?<!mega )Locus viewer','Map viewer',s)
print('renamed',nren)

# ---------- B. icon sprite ----------
DT='fill="currentColor" fill-opacity=".18"'
def ic(name,body):
    return f'<symbol id="mgi-{name}" viewBox="0 0 24 24"><g fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{body}</g></symbol>'
def dot(cx,cy,r=1.25,op=1):
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="currentColor" fill-opacity="{op}" stroke="none"/>'
def sq(x,y,op):
    return f'<rect x="{x}" y="{y}" width="5" height="5" rx="1.3" fill="currentColor" fill-opacity="{op}" stroke="none"/>'
def bar(y,w,op):
    return f'<rect x="3" y="{y}" width="{w}" height="3.6" rx="1.8" fill="currentColor" fill-opacity="{op}" stroke="none"/>'
Q='M4 18v-4.5C4 10 5.5 8 8.5 7.2L9 8.7C7.5 9.3 6.8 10.3 6.8 11.8H9.5V18z'
I={}
I['map']=f'<path {DT} d="M3.5 6.5 9 4l6 2.5L20.5 4v13.5L15 20l-6-2.5-5.5 2.5z"/><path d="M9 4v13.5M15 6.5V20"/>'
I['mqtl']=f'<rect {DT} x="4" y="4.5" width="9" height="3.4" rx="1.7"/><rect {DT} x="8" y="10.3" width="12" height="3.4" rx="1.7"/><rect {DT} x="5" y="16.1" width="8.5" height="3.4" rx="1.7"/><path d="M11 3v18" stroke-dasharray="1.6 2.6"/>'
I['mgwas']='<path d="M3 20.5h18"/><path d="M3 11.5h18" stroke-dasharray="2 2.4"/>'+''.join(dot(x,y,r) for x,y,r in [(5,17,1.25),(7.5,15,1.25),(9,18.5,1.25),(11.5,16.5,1.25),(12.5,12.8,1.25),(15,17.5,1.25),(19.5,16,1.25),(12.5,7.8,1.7),(17.5,5.2,1.7),(17.5,9.5,1.7)])
I['layers']=f'<path {DT} d="M12 3.5 20.5 8 12 12.5 3.5 8z"/><path d="M3.5 12 12 16.5 20.5 12"/><path d="M3.5 16 12 20.5l8.5-4.5"/>'
I['cand']=f'<circle {DT} cx="10.5" cy="10.5" r="6.5"/><path d="M15.4 15.4 20.5 20.5"/><path d="M7.7 10.5h5.3M11.3 8.3l2 2.2-2 2.2"/>'
I['ruler']=f'<rect {DT} x="3" y="7.5" width="18" height="9" rx="2.2"/><path d="M7 7.5v3.2M10.5 7.5v4.8M14 7.5v3.2M17.5 7.5v4.8"/>'
I['pin']=f'<path {DT} d="M12 3.5a5.2 5.2 0 0 1 5.2 5.2c0 3.7-5.2 8-5.2 8s-5.2-4.3-5.2-8A5.2 5.2 0 0 1 12 3.5z"/><circle cx="12" cy="8.7" r="1.7"/><path d="M3.5 20.5h17"/>'
I['tag']=f'<path {DT} d="M3.8 4.8a1 1 0 0 1 1-1h6.9a1 1 0 0 1 .7.3l7.9 7.9a1 1 0 0 1 0 1.4l-6.9 6.9a1 1 0 0 1-1.4 0L4.1 12.4a1 1 0 0 1-.3-.7z"/><circle cx="8.3" cy="8.3" r="1.5"/>'
I['star']=f'<path {DT} d="M12 3.3l2.6 5.4 5.9.8-4.3 4.1 1 5.9-5.2-2.8-5.2 2.8 1-5.9L3.5 9.5l5.9-.8z"/>'
I['helix']='<path d="M7.5 3c0 5.5 9 5.5 9 9s-9 3.5-9 9"/><path d="M16.5 3c0 5.5-9 5.5-9 9s9 3.5 9 9"/><path d="M8.6 4.6h6.8M8 12h8M8.6 19.4h6.8"/>'
I['seqdoc']=f'<path {DT} d="M6 3h8.5L19 7.5V21H6z"/><path d="M14 3v5h5"/><path d="M9 12.5h7M9 15.5h7M9 18.5h4"/>'
I['gene']=f'<rect {DT} x="3" y="9" width="5" height="6" rx="1.2"/><rect {DT} x="10" y="9" width="4" height="6" rx="1.2"/><path {DT} d="M16 9h2.6l2.9 3-2.9 3H16z"/><path d="M8 12h2M14 12h2"/>'
I['pcr']=f'<rect {DT} x="3" y="10.5" width="18" height="3" rx="1.5"/><path d="M4 6.5h11M12.5 4l2.7 2.5L12.5 9"/><path d="M20 17.5H9M11.5 15l-2.7 2.5 2.7 2.5"/>'
I['scissors']=f'<circle {DT} cx="6" cy="6.5" r="2.6"/><circle {DT} cx="6" cy="17.5" r="2.6"/><path d="M8 8.2l12.5 9.6M8 15.8L20.5 6.2"/>'
I['crispr']=f'<circle {DT} cx="12" cy="12" r="6.5"/><path d="M12 2.8v4M12 17.2v4M2.8 12h4M17.2 12h4"/>'+dot(12,12,1.3)
I['heat']=''.join(sq(x,y,o) for (x,y,o) in [(3,3,.85),(9.5,3,.3),(16,3,.55),(3,9.5,.4),(9.5,9.5,.9),(16,9.5,.25),(3,16,.65),(9.5,16,.45),(16,16,.8)])
I['bars']=bar(4,17,.85)+bar(10.2,12,.55)+bar(16.4,7,.3)
I['net']=f'<path d="M8.4 7.6l7.2-1.2M7.3 10l3.8 5.8M17 8.2l-3.4 7.4M15 17.2l3.5-1.2"/><circle {DT} cx="6" cy="8" r="2.4"/><circle {DT} cx="18" cy="6" r="2.4"/><circle {DT} cx="12.5" cy="18" r="2.6"/><circle {DT} cx="20" cy="15.5" r="1.6"/>'
I['hairpin']=f'<path {DT} d="M8 21V10a4 4 0 0 1 8 0v11"/><path d="M8 14.5h8M8 18h8"/>'
I['mirtgt']=f'<path d="M2.8 12c1.2-4 2.4-4 3.6 0s2.4 4 3.6 0"/><path d="M11.3 12h4.8"/><circle {DT} cx="19.2" cy="12" r="2.6"/>'
I['promo']=f'<rect {DT} x="3" y="15.5" width="7.5" height="5" rx="1.5"/><path d="M6.7 15.5V8.5a2 2 0 0 1 2-2H18M15.2 3.7l3.1 2.8-3.1 2.8"/>'
I['leaf']=f'<path {DT} d="M5 19C4.5 10.5 10 4.5 19.5 4.5 19.5 14 14 19.5 5 19z"/><path d="M5 19 13 11"/>'
I['swap']='<path d="M4 8h15M15.5 4.5 19 8l-3.5 3.5"/><path d="M20 16H5M8.5 12.5 5 16l3.5 3.5"/>'
I['book']=f'<path {DT} d="M12 6.5C10 5 7 4.5 3.5 5v13.5c3.5-.5 6.5 0 8.5 1.5 2-1.5 5-2 8.5-1.5V5C17 4.5 14 5 12 6.5z"/><path d="M12 6.5V20"/>'
I['download']=f'<path d="M12 3.5v11M7.5 10.5 12 15l4.5-4.5"/><path {DT} d="M4 15.5v3a1.5 1.5 0 0 0 1.5 1.5h13a1.5 1.5 0 0 0 1.5-1.5v-3z"/>'
I['info']=f'<circle {DT} cx="12" cy="12" r="8.8"/><path d="M12 11v5.5"/>'+dot(12,7.9,1)
I['filepl']=f'<path {DT} d="M6 3h8l4.5 4.5V21H6z"/><path d="M14 3v4.5h4.5"/><path d="M12.2 11.5v6M9.2 14.5h6"/>'
I['quote']=f'<path {DT} d="{Q}"/><path {DT} transform="translate(9.8 0)" d="{Q}"/>'
I['shield']=f'<path {DT} d="M12 3l7.5 3v5.5c0 4.5-3 8-7.5 9.5-4.5-1.5-7.5-5-7.5-9.5V6z"/><path d="M8.6 12l2.4 2.4 4.4-4.6"/>'
I['alert']=f'<path {DT} d="M12 4 21 19.5H3z"/><path d="M12 10v4.5"/>'+dot(12,16.9,.9)
I['compass']=f'<circle {DT} cx="12" cy="12" r="8.8"/><path d="M15.6 8.4l-2 5.2-5.2 2 2-5.2z"/>'
I['search']=f'<circle {DT} cx="10.5" cy="10.5" r="6.5"/><path d="M15.4 15.4l5.1 5.1"/>'
I['table']=f'<rect {DT} x="3.5" y="5" width="17" height="14" rx="2.5"/><path d="M3.5 10h17M9.5 10v9"/>'
I['chat']=f'<path {DT} d="M4 5.5A2.5 2.5 0 0 1 6.5 3h11A2.5 2.5 0 0 1 20 5.5v8a2.5 2.5 0 0 1-2.5 2.5H11l-4.5 4v-4h0A2.5 2.5 0 0 1 4 13.5z"/>'
I['home']=f'<path {DT} d="M4 11 12 4l8 7v8.5a1 1 0 0 1-1 1h-4.5v-6h-5v6H5a1 1 0 0 1-1-1z"/>'
sprite='<svg id="mgSprite" width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">'+''.join(ic(k,v) for k,v in I.items())+'</svg>\n'
assert 'id="mgSprite"' not in s
s=s.replace('<!-- mghome:start -->\n','<!-- mghome:start -->\n'+sprite,1)

# ---------- C. tiles ----------
a=s.find('<div class="mgtiles" data-pane="quick"')
b=s.find('<div class="mgcards">')
old=s[a:b]
panes={}
for m in re.finditer(r'<div class="mgtiles" data-pane="(\w+)"( hidden)?>(.*?)(?=<div class="mgtiles"|$)',old,re.S):
    panes[m.group(1)]=m.group(3)
def parse(blk):
    out=[]
    for m in re.finditer(r'<a class="mgtile([^"]*)"[^>]*data-go="([^"]*)"[^>]*>(.*?)</a>',blk,re.S):
        inner=m.group(3)
        lab=re.sub(r'<span class="mgic".*?</span>(?=<span)','',re.sub(r'^<span class=mgnew>New</span>','',inner),flags=re.S)
        labs=re.findall(r'<span>([^<]*)</span>',lab)
        sm=re.findall(r'<small>([^<]*)</small>',inner)
        out.append(dict(hot='hot' in m.group(1),go=m.group(2),label=labs[0],small=sm[0] if sm else None,new='mgnew' in inner))
    return out
def tile(cat,go,label,icon,small=None,hot=False,new=False):
    return (f'<a class="mgtile c-{cat}{" hot" if hot else ""}" role="link" tabindex="0" data-go="{go}">'
            +('<span class=mgnew>New</span>' if new else '')
            +f'<span class="mgic"><svg viewBox="0 0 24 24" aria-hidden="true"><use href="#mgi-{icon}"/></svg></span><span>{label}</span>'
            +(f'<small>{small}</small>' if small else '')+'</a>')
GEN=[("v:locus","Map viewer","map","map and records",True,True),
 ("t:genetic:pmq","Meta-QTL","mqtl"),("t:genetic:pmg","Meta-GWAS","mgwas"),
 ("v:region","Genomic interval search","ruler"),("v:finemap","Candidate gene mapping","cand"),
 ("t:genetic:markers","Marker mapping","pin"),("t:genetic:anno","Annotate GWAS/QTL hits","tag"),
 ("t:genetic:sgene","Major genes explorer","star"),("t:genetic:pmi","Mega locus viewer","layers")]
GNM=[("v:sequence","Genome browser and BLAST","helix"),("t:genomic:seqkit","Sequence toolkit","seqdoc"),
 ("t:genomic:genes","Genes","gene"),("t:genomic:pcr","PCR primer design","pcr"),
 ("t:genomic:caps","CAPS enzyme finder","scissors"),("t:genomic:conv","Coordinate converter","swap"),
 ("t:genomic:enrich","Enrichment","bars"),("t:genomic:netmap","Network and response map","net"),
 ("t:genomic:expr","In-silico expression","heat","DEGs"),("t:genomic:mirfind","miRNA finder","hairpin"),
 ("t:genomic:mirtgt","miRNA targets","mirtgt"),("t:genomic:promo","Promoter finder","promo"),
 ("t:genomic:vigs","VIGS / HIGS design","leaf"),("t:genomic:crispr","CRISPR site finder","crispr")]
# sanity: every old quick tile is still present
oldq={t['go'] for t in parse(panes['quick'])}
newq={g[0] for g in GEN+GNM}
assert oldq<=newq,(oldq-newq)
def sech(cat,title,desc,n):
    return f'<h3 class="mgsech c-{cat}"><i></i>{title}<small>{desc}</small><em>{n} tools</em></h3>'
quick=('<div class="mgtiles" data-pane="quick">'
  +sech('gen','Genetic tools','where loci lie: records, QTL, GWAS and genes',len(GEN))
  +''.join(tile('gen',g[0],g[1],g[2],g[3] if len(g)>3 else None,g[4] if len(g)>4 else False,g[5] if len(g)>5 else False) for g in GEN)
  +sech('gnm','Genomic tools','sequence, primers, expression and functional design',len(GNM))
  +''.join(tile('gnm',g[0],g[1],g[2],g[3] if len(g)>3 else None) for g in GNM)
  +'</div>')
RES={'Papers to curate':'book','Downloads':'download','About and changes':'info','Contribute data':'filepl','How to cite':'quote','Data use':'shield','Curation notice':'alert','Guided tour':'compass'}
TSK={'Find loci for a trait':'map','Look up a gene, marker or region':'search','See what lies in a region':'ruler','Combine QTL into meta-QTL':'mqtl','Annotate my GWAS hits':'tag','Pick candidate genes':'cand','Design primers':'pcr','Browse a table of records':'table'}
def pane(key,cat,mp):
    ts=parse(panes[key]); assert len(ts)==len(mp),(key,len(ts),len(mp))
    return (f'<div class="mgtiles" data-pane="{key}" hidden>'+''.join(tile(cat,t['go'],t['label'],mp[t['label']],t['small']) for t in ts)+'</div>\n')
new=quick+pane('res','res',RES)+pane('task','tsk',TSK)
s=s[:a]+new+s[b:]

# ---------- D. tile + heading CSS (replace old .mgtiles .. .mgnew rules) ----------
c0=s.find('.mgtiles{display:grid;grid-template-columns:repeat(4')
c1=s.find('.mgdbh{margin:22px 0 8px')
assert 0<c0<c1
css='''.mgtiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(148px,1fr));gap:8px 10px}
.c-gen{--ic:#0f7a4f}.c-gnm{--ic:#1a74a0}.c-res{--ic:#a3701a}.c-tsk{--ic:#c2452d}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .c-gen{--ic:#5cc28e}:root:not([data-theme="light"]) .c-gnm{--ic:#6bb8dc}:root:not([data-theme="light"]) .c-res{--ic:#e3b341}:root:not([data-theme="light"]) .c-tsk{--ic:#f2847c}}
:root[data-theme="dark"] .c-gen{--ic:#5cc28e}:root[data-theme="dark"] .c-gnm{--ic:#6bb8dc}:root[data-theme="dark"] .c-res{--ic:#e3b341}:root[data-theme="dark"] .c-tsk{--ic:#f2847c}
.mgsech{grid-column:1/-1;display:flex;flex-wrap:wrap;align-items:center;gap:2px 10px;margin:12px 0 2px;padding:0 2px 8px;border-bottom:1px solid var(--line);font:800 14.5px/1.2 var(--display);color:var(--ink)}
.mgtiles>.mgsech:first-child{margin-top:0}
.mgsech i{flex:none;width:10px;height:10px;border-radius:3px;background:var(--ic)}
.mgsech small{font:400 12.5px/1.3 var(--body);color:var(--muted)}
.mgsech em{margin-left:auto;font:700 11.5px/1 var(--body);font-style:normal;color:var(--ic);background:color-mix(in srgb,var(--ic) 12%,var(--surface));border-radius:999px;padding:4px 9px}
.mgtile{position:relative;display:flex;flex-direction:column;align-items:center;gap:8px;padding:13px 8px 11px;min-height:112px;border:1px solid transparent;border-radius:14px;
  text-align:center;font:600 13px/1.25 var(--body);color:var(--ink);text-decoration:none;cursor:pointer;transition:background .15s,border-color .15s,box-shadow .15s}
.mgtile:hover,.mgtile:focus-visible{background:var(--surface);border-color:var(--line);box-shadow:var(--shadow)}
.mgtile.hot{background:var(--accent-soft);border-color:color-mix(in srgb,var(--accent) 28%,var(--line));box-shadow:var(--shadow)}
.mgic{flex:none;width:52px;height:52px;border-radius:16px;display:grid;place-items:center;color:var(--ic);background:color-mix(in srgb,var(--ic) 11%,var(--surface));border:1px solid color-mix(in srgb,var(--ic) 22%,transparent);transition:background .15s,color .15s,transform .15s,box-shadow .15s,border-color .15s}
.mgic svg{width:28px;height:28px;display:block}
.mgtile:hover .mgic,.mgtile:focus-visible .mgic{background:linear-gradient(145deg,color-mix(in srgb,var(--ic) 88%,#0a1a14),color-mix(in srgb,var(--ic) 62%,#0a1a14));color:#fff;border-color:transparent;transform:translateY(-2px);box-shadow:0 6px 14px color-mix(in srgb,var(--ic) 34%,transparent)}
.mgtile small{display:block;margin-top:-4px;font:400 11.5px/1.3 var(--body);color:var(--muted)}
.mgtile .mgnew{position:absolute;top:7px;right:9px;font:800 9.5px/1 var(--body);letter-spacing:.07em;text-transform:uppercase;background:var(--brand2);color:#fff;border-radius:999px;padding:3px 7px}
'''
s=s[:c0]+css+s[c1:]

# ---------- E. expose go() and add the Everything scope ----------
old_go='''    if(p[0]!=="a")setTimeout(function(){window.scrollTo(0,0);},60);}
  root.addEventListener("click",function(e){'''
assert old_go in s
s=s.replace(old_go,'''    if(p[0]!=="a")setTimeout(function(){window.scrollTo(0,0);},60);}
  window.WTM_go=go;
  root.addEventListener("click",function(e){''',1)
old_s='''    var q=Q("#mgsIn").value.trim(),sc=Q("#mgsScope").value;if(!q)return;
    if(sc==="records"){'''
assert old_s in s
s=s.replace(old_s,'''    var q=Q("#mgsIn").value.trim(),sc=Q("#mgsScope").value;if(!q)return;
    if(sc==="all"){if(window.WTM_searchAll){window.WTM_searchAll(q);return;}sc="records";}
    if(sc==="records"){''',1)
old_opt='''<select id="mgsScope" aria-label="What to search">
          <option value="records">Loci and records</option>'''
assert old_opt in s
s=s.replace(old_opt,'''<select id="mgsScope" aria-label="What to search">
          <option value="all" selected>Everything</option>
          <option value="records">Loci and records</option>''',1)
s=s.replace('placeholder="Search loci, QTL, genes, markers, traits, papers ..."','placeholder="Search everything: loci, genes, traits, tools, papers, regions ..."',1)

# ---------- F. news ----------
oldn='''<ul class="mgnews">
          <li>'''
assert oldn in s
s=s.replace(oldn,'''<ul class="mgnews">
          <li><time>26 Dec 2026</time><b>The Locus viewer is now the Map viewer. Home tools are grouped into Genetic tools and Genomic tools with new icons, and the search box looks through everything: loci, genes, traits, tools and papers.</b></li>
          <li>''',1)
open(P,'w',encoding='utf-8').write(s)
print('size',orig_len,'->',len(s))
