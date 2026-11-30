import json,copy,re,collections
S='/tmp/claude-0/-home-claude/00583e43-a309-532b-9f1b-7957bcf4ea95/scratchpad/'
W='/home/claude/wheatnhr-atlas/web/'
A={r['id']:r for r in json.load(open(S+'cmap/all_now.json'))['reports']}
LIVE={r['id'] for r in json.load(open(W+'seed_live.json'))['reports']}
AG=json.load(open('agents.json'));L2=json.load(open('lod_s2e.json'));PP={p['id']:p for p in json.load(open('pos_props.json'))}
Q={r['Atlas ID']:r for r in json.load(open(S+'lod/qtl_nolod.json'))}
import os
PDFOF={r['Atlas ID']:r['PDF on MacBook (Downloads/WheatTraitMap_papers_to_check)'] for r in json.load(open(S+'lod/qtl_nolod.json'))+json.load(open(S+'lod/unpos.json'))}
_tc={}
def ptxt(i):
    f=str(PDFOF.get(i) or '')
    if not f.endswith('.pdf'): return None
    if f not in _tc:
        p=S+'papers/txt/'+f[:-4]+'.txt'; _tc[f]=open(p,errors='ignore').read() if os.path.exists(p) else None
    return _tc[f]
def intext(i,val):
    t=ptxt(i)
    if t is None: return True
    return bool(re.search(r'(?<![\d.])'+re.escape(val)+r'0*(?:\.0+)?(?![\d])',t))
def mkintext(i,m):
    t=ptxt(i)
    if t is None: return True
    k=re.sub(r'[^a-z0-9]','',m.lower()); k2=re.sub(r'^x','',k)
    return k2 in re.sub(r'[^a-z0-9]','',t.lower())
skipped=[]
out={};log=collections.Counter();rows=[]
def rec(i):
    if i not in out: out[i]=copy.deepcopy(A[i])
    return out[i]
def addnote(r,t): r['note']=re.sub(r'\s{2,}',' ',((r.get('note') or '')+' '+t).strip())
def fmt(v): return ('%g'%v)
TAG='(Nov 30 2026)'
# ---------- LOD ----------
for i,q in Q.items():
    if i not in A: continue
    g=AG.get(i);v=None
    if g and g.get('paper_matches') and g.get('lod_status')=='found' and isinstance(g.get('lod'),(int,float)):
        v=float(g['lod']);vals=g.get('lod_values') or [v]
        r=rec(i);r['stat']=f'LOD {fmt(v)}'
        addnote(r,f"LOD {fmt(v)} read from the paper {TAG}: {g.get('lod_where') or ''}"+(f"; highest of {len(vals)} values ({', '.join(fmt(x) for x in vals)})" if len(vals)>1 else '')+'.')
        if not (r.get('pve') or '').strip() and isinstance(g.get('pve'),(int,float)): r['pve']=fmt(g['pve'])
        log['LOD from paper reading']+=1;rows.append((i,'LOD',fmt(v),'paper'))
    elif i in L2 and L2[i]['lod'] is not None:
        x=L2[i];v=x['lod']
        if not intext(i,fmt(v)): skipped.append((i,'LOD',fmt(v),'value not found in the paper PDF in the folder'));continue
        r=rec(i);r['stat']=f'LOD {fmt(v)}'
        al=x['all']
        addnote(r,f"LOD {fmt(v)} taken from the owner's QTL tables (workbook Sheet2, table: {x['hits'][0]['hdr'][:90]}) {TAG}"+(f"; highest of the values {', '.join(fmt(a) for a in al)}" if len(al)>1 else '')+'.')
        log['LOD from Sheet2']+=1;rows.append((i,'LOD',fmt(v),'Sheet2'))
# ---------- positions ----------
V1=re.compile(r'v ?1(\.[01])?\b|ver\. ?1\b|RefSeq v1|IWGSC 2018|v1\.0',re.I)
def phys_ok(p):
    if p[0]=='agent':
        ph=p[1];a=str(ph.get('assembly') or '')
        if re.search(r'tauschii|TA1675|CSS|contig|Svevo|survey',a,re.I): return None
        s,e=ph.get('start'),ph.get('end') if ph.get('end') is not None else ph.get('start')
        if s is None: return None
        k=1e6 if ph.get('unit')=='bp' or s>5000 else 1
        s,e=s/k,e/k
        if re.search(r'v ?2',a,re.I): asm='RefSeq v2.1'
        elif V1.search(a): asm='RefSeq v1.0'
        else: return None
        return (asm,min(s,e),max(s,e),a)
    else:
        c=p[1]
        m=re.match(r'(.*?):\s*([\d.]+)\s*[–-]\s*([\d.]+)\s*$',c)
        if m and re.search(r'RefSeq v2\.1',m.group(1)): return ('RefSeq v2.1',float(m.group(2)),float(m.group(3)),m.group(1))
        if m and re.search(r'RefSeq v1\.0|CS v1\.0',m.group(1)): return ('RefSeq v1.0',float(m.group(2)),float(m.group(3)),m.group(1))
        return None
MAXL={'1A':594,'1B':690,'1D':496,'2A':781,'2B':802,'2D':652,'3A':751,'3B':831,'3D':616,'4A':745,'4B':674,'4D':510,'5A':710,'5B':714,'5D':567,'6A':618,'6B':721,'6D':474,'7A':737,'7B':751,'7D':639}
for i,p in PP.items():
    a=A[i];ch=a['chr'];done=False
    for ph in p['phys']:
        x=phys_ok(ph)
        if not x: continue
        asm,s,e,lab=x
        if e>MAXL.get(ch,9e9)+5: continue
        r=rec(i);r['ref']=asm;r['asm']={}
        if e-s<0.05: r['start']=r['end']=None;r['peak']=round(s,4);r['grade']='A'
        else: r['start'],r['end'],r['peak']=round(s,4),round(e,4),None;r['grade']='B'
        r['curation']='hand (paper full text, Nov 2026)' if ph[0]=='agent' else "auto (owner's QTL tables, Nov 2026)"
        src='the paper' if ph[0]=='agent' else "the owner's QTL tables (workbook Sheet2)"
        addnote(r,f"Physical position {s:g}"+(f"-{e:g}" if e-s>=0.05 else '')+f" Mb ({asm}; as printed: {lab}) read from {src} {TAG}.")
        log['position: physical from '+('paper' if ph[0]=='agent' else 'Sheet2')]+=1;rows.append((i,'position',f'{s:g}-{e:g} {asm}',ph[0]));done=True;break
    if done or p['status']!='placed': continue
    PV=[x for x in p['P'] if x[4]!='Sheet2' or mkintext(i,x[0])]
    if not PV: skipped.append((i,'position','','Sheet2 markers not found in the paper PDF'));continue
    if len(PV)<len(p['P']):
        lo,hi=min(x[1] for x in PV),max(x[2] for x in PV)
        if hi-lo>30: skipped.append((i,'position','','markers disagree'));continue
        p=dict(p,P=PV,lo=lo,hi=hi)
    lo,hi=p['lo'],p['hi'];r=rec(i)
    if hi-lo<0.05: r['start']=r['end']=None;r['peak']=round((lo+hi)/2,4)
    else: r['start'],r['end'],r['peak']=round(lo,4),round(hi,4),None
    r['ref']='RefSeq v1.0';r['grade']='C';r['asm']={};r['curation']='auto (in-silico from markers, Nov 2026)'
    how='; '.join(f"{m} {x:.2f}"+(f"-{y:.2f}" if y-x>=0.05 else '')+f" Mb ({s}; marker from {src})" for m,x,y,s,src in p['P'])
    mk=', '.join(dict.fromkeys(m for m,*_ in p['P']))
    if not (r.get('marker') or '').strip(): r['marker']=mk
    addnote(r,f"Placed in silico on RefSeq v1.0 {TAG} from markers read from the paper or the owner's QTL tables: {how}. Check by hand.")
    log['position: in silico from markers']+=1;rows.append((i,'position',f'{lo:.2f}-{hi:.2f} v1.0','markers'))
json.dump(skipped,open('skipped97.json','w'));print('skipped',collections.Counter(x[1] for x in skipped));print(log,len(out),'live',sum(1 for i in out if i in LIVE))
json.dump({'reports':list(out.values())},open(S+'s2/seed_ad97_pre.json','w'),ensure_ascii=False)
json.dump(rows,open('changes97.json','w'))
