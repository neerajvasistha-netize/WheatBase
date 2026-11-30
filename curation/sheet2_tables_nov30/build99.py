import json,re,collections,sys,copy,unicodedata
S='/tmp/claude-0/-home-claude/00583e43-a309-532b-9f1b-7957bcf4ea95/scratchpad/'
sys.path.insert(0,S+'cmap/w');sys.path.insert(0,S+'p26')
import os;os.chdir(S+'cmap/w')
from nm import n2; from look2 import pos; import interp as I
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): import place_records as PR
os.chdir(S+'s2')
AL=json.load(open(S+'cmap/all_now.json'));SRC=AL['sources'];A={r['id']:r for r in AL['reports']}
LO=json.load(open('loci4.json'));NEWSRC=json.load(open('attr4.json'))['NEW'];SRC.update(NEWSRC)
def an(s): return unicodedata.normalize('NFKD',str(s)).encode('ascii','ignore').decode()
def nz(s): return re.sub(r'[^a-z0-9]','',an(s).lower())
DISC=[('Stripe rust',r'^yr'),('Leaf rust',r'^lr'),('Stem rust',r'^sr'),('Powdery mildew',r'^pm'),('Fusarium head blight',r'^(fhb|fhs|fhi|fdk|f?don|fdr|fsev|finc|ifa)'),
 ('Fusarium crown rot',r'^(fcr|crs?)$'),('Septoria nodorum blotch',r'^(snl|snb|sng|snn|tox|sn)$'),('Septoria tritici blotch',r'^stb'),('Tan spot',r'^(ts|tsn|yls)$'),
 ('Spot blotch',r'^sb$'),('Black point',r'^bp$'),('Common bunt',r'^(cbt|bt)$'),('Sharp eyespot',r'^(ses|se)$'),('Eyespot',r'^(pch|ep|eye)$'),('Bacterial leaf streak',r'^(bls)$'),
 ('Cereal cyst nematode',r'^(cre|ccn)'),('Wheat blast',r'^(wb|bl|blast)$')]
AGC=re.compile(r'^(ht|nue|nute|nupe|sl|agbm|hi|hgt|pht|hd|ph|ft|dta|dth|dtm|ad|gy|tkw|tgw|kps|gns|pl|fl|sn|tn|gpc|tw|ks|kl|kw|sd|chl|ndvi|lai|ma|pm25|rlnn|rlnt)$')
TRD=[('Fusarium head blight',r'fhb|\bdon\b|fdk|scab|fusarium head|\btype ii'),('Stripe rust',r'stripe|yellow rust|\byr\b'),('Leaf rust',r'leaf rust|brown rust|\blr\b'),('Stem rust',r'stem rust|\bsr\b'),
 ('Powdery mildew',r'powdery|mildew'),('Septoria tritici blotch',r'\bstb\b|tritici blotch|zymoseptoria'),('Septoria nodorum blotch',r'\bsnb\b|nodorum|sntox|\bsnn'),('Tan spot',r'tan spot|ptr ?tox|pyrenophora'),
 ('Spot blotch',r'spot blotch|bipolaris'),('Wheat blast',r'blast|pyricularia'),('Fusarium crown rot',r'crown rot'),('Bacterial leaf streak',r'leaf streak|\bbls\b'),('Sharp eyespot',r'sharp eyespot'),('Eyespot',r'eyespot')]
def disease(L,paperdis):
    m=re.match(r'Q\.?([A-Za-z]+)',L['name'])
    if m:
        c=m.group(1).lower()
        for d,rx in DISC:
            if re.search(rx,c): return d
        if AGC.match(c): return None
    g=re.match(r'^(Lr|Yr|Sr|Pm|Stb|Snn|Tsn|Fhb|Rmg)\d',L['name'])
    if g: return {'Lr':'Leaf rust','Yr':'Stripe rust','Sr':'Stem rust','Pm':'Powdery mildew','Stb':'Septoria tritici blotch','Snn':'Septoria nodorum blotch','Tsn':'Tan spot','Fhb':'Fusarium head blight','Rmg':'Wheat blast'}[g.group(1)]
    t=re.sub(r'[_\-]',' ',' '.join(L['traits'])+' '+' '.join(L['rows'][:1])).lower()
    if t:
        if re.search(r'\b(hd|ph|height|heading|yield|tkw|anthesis|maturity)\b',t) and not re.search(r'fhb|rust|blotch|mildew|sev|inc|disease|it\b|ds\b|auda?pc',t): return None
        for d,rx in TRD:
            if re.search(rx,t): return d
    return paperdis
import glob as _g
XEP={}
for f in _g.glob('ep98_*.json')+_g.glob('ep98b_*.json'):
    ch_=f.split('_')[-1][:-5]
    for m,h in json.load(open(f)).items():
        h=[x for x in h if x[3]+x[4]<=4]
        if len(h)==1 or (h and len({round(x[0]/1e5) for x in h})==1): XEP[(m,ch_)]=round(h[0][0]/1e6,4)
def place(m,ch):
    if (n2(m),ch) in XEP: return (XEP[(n2(m),ch)],XEP[(n2(m),ch)],'in-silico PCR of the published primer pair (this update)')
    _b=re.sub(r'(?<=\d)[a-e]$','',n2(m))
    if (_b,ch) in XEP and _b!=n2(m): return (XEP[(_b,ch)],XEP[(_b,ch)],'in-silico PCR of the published primer pair (this update)')
    try: p=pos(m,ch)
    except Exception: p=None
    if p and p[2]=='RefSeq v1.0' and p[0]==ch: return (p[1],p[1],p[3])
    k=(n2(m),ch)
    if k in PR.EP: x=PR.EP[k];return (x,x,'in-silico PCR')
    try: q=I.interp(m,ch)
    except Exception: q=None
    if q and q[0]!='conflict': return (q[0],q[1],'interpolated on the '+q[2])
    return None
MAXL={'1A':594,'1B':690,'1D':496,'2A':781,'2B':802,'2D':652,'3A':751,'3B':831,'3D':616,'4A':745,'4B':674,'4D':510,'5A':710,'5B':714,'5D':567,'6A':618,'6B':721,'6D':474,'7A':737,'7B':751,'7D':639}
# paper -> sources
byurl=collections.defaultdict(list);byshort=collections.defaultdict(list)
for k,s in SRC.items(): byurl[str(s.get('url','')).lower().rstrip('/')].append(k);byshort[s.get('short','')].append(k)
recs_by_src=collections.defaultdict(list)
TONG=[r for r in AL['reports'] if r.get('source')=='Tong2024TAG']
NAMEIDX=collections.defaultdict(list)
for _r in AL['reports']: NAMEIDX[(re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',str(_r.get('name',''))).encode('ascii','ignore').decode().lower()),_r.get('chr'))].append(_r)
for r in AL['reports']: recs_by_src[r.get('source')].append(r)
out_upd={};out_new=[];log=collections.Counter();unplaced=[];report=[]
nid=0
def fmt(v): return '%g'%v
TAG='(owner QTL tables, Sheet2, 30 Nov 2026)'
for pk,loci in LO.items():
    ref=SRC[pk].get('short','');doi=str(SRC[pk].get('url',''))
    srcs=[pk]+list(dict.fromkeys((byurl.get(doi.lower().rstrip('/'),[]) if doi else [])+[k for k in byshort.get(ref,[]) if k.startswith('CGS') or not SRC[k].get('url') or str(SRC[k].get('url')).lower().rstrip('/')==doi.lower().rstrip('/')]))
    srcs=list(dict.fromkeys(srcs))
    ex=[r for s in srcs for r in recs_by_src[s]]
    pdis=collections.Counter(r.get('disease') for r in ex).most_common(1)
    pdis=pdis[0][0] if pdis else None
    if not pdis:
        ct=SRC[pk].get('citation','').lower()
        for dd,rx in TRD:
            if re.search(rx,ct): pdis=dd;break
    src=pk
    _ex=[]
    for L in loci:
        if ' & ' in L['name']:
            for part in L['name'].split(' & '):
                m=re.search(r'([1-7][ABD])',part)
                if re.match(r'Q',part.strip()) and m: _ex.append(dict(L,name=part.strip(),chr=m.group(1)))
        else: _ex.append(L)
    for L in _ex:
        ch=L['chr']
        if re.match(r'(TraesCS|ENSRNA|Other|Various|Several|Total|Unknown|Candidate|Novel)',L['name'],re.I) or ' ' in L['name'].strip() and not re.match(r'Q',L['name']):
            mk=[m for m in L['markers'] if not re.match(r'TraesCS|\d+$',m)]
            if not mk: log['skip unnamed row']+=1;continue
            L=dict(L,name=mk[0])
        if ch not in MAXL: log['skip chromosome']+=1;continue
        dis=disease(L,pdis)
        if not dis: log['skip not a disease locus']+=1;continue
        k=nz(L['name']);mks={nz(m) for m in L['markers'] if len(nz(m))>=5}
        hit=None
        for r in ex:
            if r.get('chr')!=ch: continue
            if nz(r.get('name',''))==k or (k and len(k)>=6 and (nz(r.get('name','')).startswith(k) or k.startswith(nz(r.get('name',''))) and len(nz(r.get('name','')))>=6)): hit=r;break
        if not hit and len(L['name'])>=6:
            hit=next((r for r in ex if r.get('chr')==ch and re.search(r'(?<![\w.])'+re.escape(L['name'])+r'(?![\w.])',(r.get('note') or '')+' '+(r.get('evidence') or ''))),None)
        if not hit and k and len(k)>=6:
            _sur=nz(ref.split()[0])
            hit=next((r for r in NAMEIDX.get((k,ch),[]) if nz(SRC.get(r.get('source'),{}).get('short','').split(' ')[0] if SRC.get(r.get('source'),{}).get('short') else '')==_sur),None)
        if not hit and k and len(k)>=6:
            hit=next((r for r in TONG if r.get('chr')==ch and nz(r.get('name',''))==k),None)
        if not hit and mks:
            for r in ex:
                if r.get('chr')!=ch: continue
                rm={nz(x) for x in re.split(r'[\s/,;–—]+|-(?=[A-Za-z])',str(r.get('marker') or '')) if len(nz(x))>=5}|{nz(r.get('name',''))}
                if rm&mks: hit=r;break
        lod=max(L['lod']) if L['lod'] else None
        pve=max(L['pve']) if L['pve'] else None
        # position
        posn=None;how=''
        for lo,hi,asm,hdr in L['phys']:
            if asm=='svevo' or hi>MAXL[ch]+5 or lo<=0.05 or hi-lo>60: continue
            if asm=='v2': posn=(lo,hi,'RefSeq v2.1');how=f'physical position printed in the paper ({hdr[:50]}, read as RefSeq v2.1)';break
            if asm=='v1': posn=(lo,hi,'RefSeq v1.0');how=f'physical position printed in the paper ({hdr[:50]}, RefSeq v1.0)';break
        P=[]
        if not posn:
            seen=set()
            for m in L['markers'][:8]:
                if n2(m) in seen: continue
                seen.add(n2(m));q=place(m,ch)
                if q: P.append((m,)+q)
            if P:
                lo=min(p[1] for p in P);hi=max(p[2] for p in P)
                if hi-lo>30: P=P[:1];lo,hi=P[0][1],P[0][2]
                arm=(L['arms'][0] if len(L['arms'])==1 else None);c=PR.CEN[ch]
                if arm and ((arm=='S' and lo>c+15) or (arm=='L' and hi<c-15)): log['marker position on wrong arm, rejected']+=1;P=[]
                else:
                    # unknown-assembly physical value agreeing with markers -> use it
                    posn=(lo,hi,'RefSeq v1.0');how='in silico from markers: '+'; '.join(f"{m} {a:.2f}"+(f"-{b:.2f}" if b-a>=0.05 else '')+f" Mb ({s})" for m,a,b,s in P)
        def setpos(r):
            lo,hi,asm=posn
            if hi-lo<0.05: r['start']=r['end']=None;r['peak']=round((lo+hi)/2,4)
            else: r['start'],r['end'],r['peak']=round(lo,4),round(hi,4),None
            r['ref']=asm;r['asm']={}
            r['grade']='C' if how.startswith('in silico') else ('A' if hi-lo<0.05 else 'B')
        if hit:
            r=out_upd.get(hit['id']) or copy.deepcopy(hit);ch_=[]
            if lod and not re.search(r'LOD',str(r.get('stat') or '')): r['stat']=f'LOD {fmt(lod)}';ch_.append('LOD')
            if pve and not str(r.get('pve') or '').strip(): r['pve']=fmt(pve);ch_.append('PVE')
            if L['markers'] and not str(r.get('marker') or '').strip(): r['marker']=', '.join(L['markers'][:6]);ch_.append('markers')
            haspos=r.get('start') is not None or r.get('peak') is not None
            if posn and not haspos: setpos(r);ch_.append('position');r['curation']="auto (owner QTL tables, Nov 2026)"
            if ch_:
                r['note']=re.sub(r'\s{2,}',' ',((r.get('note') or '')+f" {', '.join(ch_)} added from the owner's QTL tables (Sheet2, 30 Nov 2026)"+(f": {how}" if 'position' in ch_ else '')+'.').strip())
                out_upd[r['id']]=r;log['existing record updated']+=1;report.append((r['id'],ref,L['name'],ch,'updated: '+', '.join(ch_)))
            else: log['already in atlas, nothing new']+=1
            continue
        if not src:
            log['paper not in atlas sources']+=1
        nid+=1
        cls='QTL' if re.match(r'Q',L['name']) else ('DG' if re.match(r'^(Lr|Yr|Sr|Pm|Stb|Snn|Tsn|Fhb|Rmg)\d',L['name']) else 'MTA')
        r={'id':f'SH-{nid:04d}','name':L['name'],'cls':cls,'disease':dis,'chr':ch,'start':None,'end':None,'peak':None,'ref':'RefSeq v1.0',
           'marker':', '.join(L['markers'][:6]),'pve':fmt(pve) if pve else '','stat':f'LOD {fmt(lod)}' if lod else '','source':src or 'SH_'+nz(ref)[:20],
           'grade':'D','curation':'auto (owner QTL tables, Nov 2026)','asm':{},
           'evidence':' || '.join(L['rows'][:2])[:400],
           'note':f"Added from the owner's QTL tables (workbook Sheet2, summary of {ref}) on 30 Nov 2026"+(f"; arm {ch}{L['arms'][0]}" if len(L['arms'])==1 else '')+(f"; LOD is the highest of {len(L['lod'])} values" if len(L['lod'])>1 else '')+'.'}
        if posn: setpos(r);r['note']+=' Position: '+how+('. Check by hand.' if how.startswith('in silico') else '.')
        else: unplaced.append((r['id'],ch,L['markers']));r['note']+=' No physical position yet: '+('markers have no known position.' if L['markers'] else 'no marker given in the table.')
        if not src: r['_newsource']={'short':ref,'url':doi}
        out_new.append(r);log['new record']+=1;log['new placed' if posn else 'new unplaced']+=1;report.append((r['id'],ref,L['name'],ch,'new'+(' (placed)' if posn else '')))
# ---- redundancy: same paper, chromosome and disease, positions within 1 Mb ----
def mid(r):
    if r.get('peak') is not None: return float(r['peak'])
    if r.get('start') is not None: return (float(r['start'])+float(r['end']))/2
pool=collections.defaultdict(list)
for r in list(AL['reports'])+list(out_upd.values()):
    if mid(r) is not None: pool[(r.get('source'),r.get('chr'),r.get('disease'),r.get('ref'))].append(r)
keep=[];merged=collections.Counter()
rank=lambda r:(0 if r['cls']=='QTL' else 1, -(float(r['stat'][4:]) if r['stat'].startswith('LOD') else 0))
for r in sorted(out_new,key=rank):
    m=mid(r)
    if m is None: keep.append(r);continue
    k=(r['source'],r['chr'],r['disease'],r['ref'])
    o=next((x for x in pool[k] if abs(mid(x)-m)<1.0),None)
    if o is None: pool[k].append(r);keep.append(r);continue
    tgt=out_upd.get(o['id']) or (o if o['id'].startswith('SH-') else copy.deepcopy(o))
    extra=[x for x in r['marker'].split(', ') if x and x not in str(tgt.get('marker') or '')]
    if extra:
        tgt['note']=re.sub(r'\s{2,}',' ',(tgt.get('note') or '')+f" Same locus in the owner's QTL tables as {r['name']} ({', '.join(extra[:4])}).")
    if r['stat'] and not re.search('LOD',str(tgt.get('stat') or '')): tgt['stat']=r['stat']
    if not tgt['id'].startswith('SH-'): out_upd[tgt['id']]=tgt
    merged['redundant row merged into '+('existing' if not o['id'].startswith('SH-') else 'new')+' record']+=1
log.update(merged);log['new record (after merging)']=len(keep);out_new=keep
print(log)
json.dump({'upd':list(out_upd.values()),'new':out_new,'unplaced':unplaced,'report':report},open('build99.json','w'),ensure_ascii=False)
