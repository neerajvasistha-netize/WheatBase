import json,re,gzip,csv,glob,os,sys,collections,statistics
sys.path.insert(0,'/mnt/user-data/uploads/WheatNHR_liftover');import liftover_atlas as L
import glob as _g
R=[]
for f in sorted(_g.glob('/home/claude/work/gem/out/g*.json')):
    for x in json.load(open(f)):
        def nf(v):
            try: return float(str(v).replace(',',''))
            except: return None
        s_,e_,p_=nf(x.get('start_mb')),nf(x.get('end_mb')),nf(x.get('peak_mb'))
        if 'umulative' in str(x.get('note') or '')+str(x.get('chunk')==105 and 'umulative'): s_=e_=p_=None
        R.append({'sheet':'gem','trait':x.get('trait'),'ctx':x.get('group'),'name':x.get('name'),'cls':{'gene':'MTA'}.get(x.get('cls'),x.get('cls')),'chr':x.get('chr'),
          'bp':None,'bp2':None,'mb':s_ if s_ is not None else p_,'mb2':e_ if s_ is not None else None,'cm':nf(x.get('cm')),'cm2':None,'marker':x.get('markers'),'lod':x.get('lod') or None,'pve':x.get('pve'),'p':x.get('p'),
          'cand':x.get('candidate_gene'),'ref':x.get('ref'),'doi':x.get('doi'),'note':(x.get('note') or '')+(' (cls gene)' if x.get('cls')=='gene' else ''),'study':None,
          'asm':{'RefSeq v2.1':'RefSeq v2.1'}.get(x.get('assembly'),'RefSeq v1.0') if x.get('assembly') in('RefSeq v1.0','RefSeq v2.1') else ('UNKNOWN' if (x.get('assembly') or 'unknown').startswith('unknown') else 'OTHER:'+str(x.get('assembly'))),'src':None,'chunk':x.get('chunk'),'fa':x.get('first_author'),'yr':x.get('year')})
CH=set('1A 1B 1D 2A 2B 2D 3A 3B 3D 4A 4B 4D 5A 5B 5D 6A 6B 6D 7A 7B 7D'.split())
c=json.load(open('/mnt/user-data/uploads/WheatNHR_liftover/output/_ref_cache.json'))
ref={g:tuple(v) for g,v in c['ref'].items()};v21={g:tuple(v) for g,v in c['v21'].items()}
anc=collections.defaultdict(list);[anc[ch].append((g,(ch,p))) for g,(ch,p) in ref.items()]
rev=collections.defaultdict(list);[rev[ch].append((g,(ch,p))) for g,(ch,p) in v21.items()]
MAXV1={ch:max(p for g,(c2,p) in ref.items() if c2==ch)+3 for ch in CH};MAXV2={ch:max(p for g,(c2,p) in v21.items() if c2==ch)+3 for ch in CH}
NAMES={"alchemy":"Alchemy","arinalrfor":"ArinaLrFor","jagger":"Jagger","julius":"Julius","kariega":"Kariega","lancer":"Lancer","landmark":"Landmark","mace":"Mace","mattis":"SY Mattis","norin61":"Norin 61","paragon":"Paragon","renan":"Renan","stanley":"Stanley"}
T={}
for f in sorted(glob.glob('/mnt/user-data/uploads/WheatNHR_liftover/pangenome/anchors_*.tsv')):
    k=re.sub(r'anchors_Triticum_aestivum_','',os.path.basename(f)).split('.')[0]
    if k in NAMES: T[NAMES[k]]={r['v11_gene']:(r['chr'],float(r['mid_Mb'])) for r in csv.DictReader(open(f),delimiter='\t')}
MP=json.load(gzip.open('/home/claude/wheatnhr-atlas/data/markerpos_all.json.gz'))
mk=lambda s:re.sub(r'[^a-z0-9]','',str(s).lower())
# ---------- study context ----------
EXCL=['Cabas-Lühmann','Tanin MJ','Synthetic hexaploid wheat multiple biotic']
CTX=[('Hussain, S.','Heat stress'),('Mourad','Drought stress'),('Schierenbeck','Drought stress'),('Gaur, A.','Drought stress'),('Gurbanova','Drought stress'),
 ('Akram S','Salinity stress'),('Hussain B','Salinity stress'),('Ilyas','Salinity stress'),('Fu C','Heat stress'),('Khan et al. (2022)','Heat stress'),('Devate','Drought stress'),
 ('Gahlaut','Drought stress'),('Arriagada','Drought stress'),('Habib et al. (2026)','Cold and frost stress'),('Xu F,','Root system architecture'),('Zhou Y, Tang','Pre-harvest sprouting and dormancy'),
 ('Rebetzke','Water-soluble carbohydrates'),('Assanga','Yield and yield components'),('Amalova A, Griffiths','Grain quality'),('Kale, S.','Grain quality'),('Pu, Y.','Grain quality'),
 ('Maccaferri','Root system architecture'),('Liu, X., Si','Cold and frost stress'),('Yu, R., Liu','Cold and frost stress'),('Würschum','Cold and frost stress'),('Vaitkevi','Cold and frost stress'),('Divashuk','Cold and frost stress'),
 ('Zeng, M.','Aluminium toxicity'),('Gangadharan','Aluminium toxicity'),('Xu, L., Zhao','Waterlogging stress'),('Ding et al.','Waterlogging stress'),('Yu et al. (2014)','Waterlogging stress'),('Khadka','Waterlogging stress'),('Xu et al. (2022)','Waterlogging stress'),
 ('Qiao et al. (2021)','Cadmium accumulation'),('Guo G','Pre-harvest sprouting and dormancy'),('Cao, L.','Pre-harvest sprouting and dormancy'),('Wang, Y., Liu, J.','Pre-harvest sprouting and dormancy'),('Begum','Pre-harvest sprouting and dormancy'),
 ('Singh et al. (year','Pre-harvest sprouting and dormancy'),('Edae','Drought stress'),('Ahmed MIY','Heat stress'),('Sharma D','Heat stress'),('Sharma et al. (2017)','Heat stress'),('Masoudi','Salinity stress'),('Teku','Salinity stress'),('Hu P','Salinity stress'),
 ('Chaurasia','Salinity stress'),('Nouraei','Drought stress'),('Ayalew','Drought stress'),('Rustamova, S., Jahangirov, A., Léon','Vegetation indices')]
import re as _re
_DISN=json.loads(_re.search(r'const DIS=(\[.*?\]\]);',open('/home/claude/wheatnhr-atlas/web/index.html').read()).group(1))
_DN=[d[0] for d in _DISN]
def ctx(r):
    g=r.get('ctx') or ''
    if g=='Disease resistance':
        t=str(r.get('trait') or '').lower()
        for d in sorted(_DN,key=len,reverse=True):
            if d.lower() in t: return d
        for k,d in [('yellow rust','Stripe rust'),('brown rust','Leaf rust'),('fhb','Fusarium head blight'),('scab','Fusarium head blight'),('septoria','Septoria tritici blotch'),('mildew','Powdery mildew'),('blotch','Spot blotch')]:
            if k in t: return d
        return None
    return g or None
def _ctx_old(r):
    if r['sheet']=='Wang lit': return 'Pre-harvest sprouting and dormancy'
    rf=str(r['ref'] or '')
    for k,v in CTX:
        if k in rf: return v
    if 'Amalova, A., Genievskaya' in rf:
        t=str(r['trait'] or '').lower()
        if re.search(r'heading|vegetation period|maturation',t): return 'Phenology'
        if 'height' in t: return 'Plant height'
        if re.search(r'germination|sprout',t): return 'Pre-harvest sprouting and dormancy'
        return 'Yield and yield components'
    return None
TRAITS=[("Drought stress","#c8811e","Abiotic"),("Heat stress","#d9381e","Abiotic"),("Salinity stress","#5b8fd1","Abiotic"),("Cold and frost stress","#3fa7c7","Abiotic"),
 ("Aluminium toxicity","#8f8f5a","Abiotic"),("Waterlogging stress","#2d6e9e","Abiotic"),("Cadmium accumulation","#6c5b7b","Abiotic"),
 ("Pre-harvest sprouting and dormancy","#9b6b43","Quality"),("Grain quality","#b8860b","Quality"),("Water-soluble carbohydrates","#c49a6c","Yield"),
 ("Phenology","#5f9e6e","Agronomic"),("Plant height","#7aa35a","Agronomic"),("Vegetation indices","#4caf7d","Agronomic"),("Yield and yield components","#a8762f","Yield"),("Root system architecture","#8a6d5a","Root"),("Nutrient use efficiency","#6a8f3a","Abiotic"),("Spike and grain morphology","#b0803a","Yield"),("Tillering and plant architecture","#7d9a4a","Agronomic"),("Grain colour and pigments","#9b4f6e","Quality"),("Insect resistance","#5e5e2f","Insect")]
def chrn(x):
    m=re.search(r'([1-7])\s*([ABD])',str(x or '').upper())
    if not m or ',' in str(x): return None
    return m.group(1)+m.group(2)
# ---------- sources ----------
SRC={};SK={}
def srckey(r):
    rf=str(r['ref'] or '').strip()
    k=rf[:70]
    if k in SK: return SK[k]
    m=re.match(r"\s*([A-ZÀ-Ž][A-Za-zÀ-žğıüşçö'’\-]+)",rf) or re.search(r"([A-Z][a-z]+)",rf)
    au=m.group(1) if m else 'Anon'
    if r['sheet']=='Wang lit':
        m2=re.search(r'\b[A-Z]\.(?:[A-Z]\.)*(?:-[A-Z]\.)?\s*([A-Z][A-Za-z\-]+)',rf);au=m2.group(1) if m2 else au
    yr=(re.findall(r'\((\d{4})\)',rf) or re.findall(r'\b(19\d\d|20[0-2]\d)\b',rf) or [''])[-1 if r['sheet']=='Wang lit' else 0]
    doi0=re.search(r'(10\.\d{4,9}/[^\s;,]+[^\s;,.)])',str(r.get('doi') or '')+' '+rf)
    if doi0:
        for kk,vv in SRC.items():
            if vv['url'].lower()=='https://doi.org/'+doi0.group(1).lower(): SK[k]=kk;return kk
    if r['sheet']=='Wang lit':
        for kk,vv in SRC.items():
            ini=(re.match(r'\s*([A-Z])\.',rf) or re.match(r'(.)',rf)).group(1)
            if vv['short']==f"{au} et al. ({yr})" and vv['url'] and re.match(re.escape(au)+r',?\s+'+ini,vv['citation']): SK[k]=kk;return kk
    base='GM_'+re.sub(r'[^A-Za-z]','',au)[:12]+yr;key=base;i=1
    while key in SRC: i+=1;key=base+chr(96+i)
    doi=re.search(r'(10\.\d{4,9}/[^\s;,]+[^\s;,.)])',str(r.get('doi') or '')+' '+rf)
    short=f"{au} et al. ({yr})" if yr else au
    SRC[key]={'citation':rf+('' if not doi or doi.group(1) in rf else ' https://doi.org/'+doi.group(1)),'url':'https://doi.org/'+doi.group(1) if doi else '','short':short}
    SK[k]=key;return key
def mpos(markers,ch):
    """markers string -> list of (pos, asm)"""
    out=[]
    for m in re.split(r'[;,/|]\s*|\s+-\s+|\s{2,}',str(markers or '')):
        m=m.strip()
        if not m or len(m)<3: continue
        keys=[mk(m),mk(re.sub(r'-[1-7][ABD]$','',m)),mk(re.sub(r'^X','',m))]
        for k in keys:
            e=MP.get(k)
            if e:
                hits=[x for x in e if x[0]==ch]
                if hits:
                    h=sorted(hits,key=lambda x:0 if x[2]=='RefSeq v1.0' else 1)[0];out.append((h[1],h[2],m));break
    return out
def flagname(res):return res['flag']
def lift_block(chv,lo,hi,asm,is_iv):
    a={}
    if asm=='RefSeq v2.1':
        back=L.lift(chv,lo,hi,rev,ref)
        if 'start' not in back: return a,None
        c1=back.get('chr',chv);s1,e1=back['start'],back['end']
        a['RefSeq v1.0']={'chr':c1,'flag':'converted from RefSeq v2.1',**({'start':s1,'end':e1} if is_iv else {'peak':s1})}
        v1=(c1,s1,e1)
    else:
        res=L.lift(chv,lo,hi,anc,v21);o={'chr':res.get('chr'),'flag':res['flag']}
        if 'start' in res: o.update({'start':res['start'],'end':res['end']} if is_iv else {'peak':res['start']})
        a['RefSeq v2.1']=o;v1=(chv,lo,hi)
    for name,tg in T.items():
        res=L.lift(v1[0],v1[1],v1[2],anc,tg);o={'chr':res.get('chr'),'flag':res['flag']}
        if 'start' in res: o.update({'start':res['start'],'end':res['end']} if is_iv else {'peak':res['start']})
        a[name]=o
    return a,v1
R.sort(key=lambda r:r['sheet']=='Wang lit')
out=[];stat=collections.Counter();seen=set();donor={};seen2=set()
EXDOI=set()
for f in glob.glob('/home/claude/wheatnhr-atlas/web/seed_*.json'):
    try:
        for v in json.load(open(f)).get('sources',{}).values():
            m=re.search(r'10\.\d{4,9}/\S+',(v.get('url') or '')+' '+(v.get('citation') or ''))
            if m: EXDOI.add(m.group(0).rstrip('.').lower())
    except Exception: pass
for r in R:
    rf=str(r['ref'] or '')
    if any(x in rf for x in EXCL) or r['sheet']=='Biotic MTAs': stat['excluded study']+=1;continue
    dd=str(r.get('doi') or '').strip().lower().replace('https://doi.org/','').rstrip('.')
    if dd and dd in EXDOI: stat['paper already in atlas']+=1;continue
    if str(r.get('name') or '').upper().startswith('MQTL'): stat['meta-QTL row']+=1;continue
    tr=ctx(r)
    if not tr: stat['no trait ctx']+=1;print('NOCTX',rf[:60]);continue
    chv=chrn(r['chr'])
    if not chv: stat['no chromosome']+=1;continue
    sk=srckey(r)
    dk=(sk,chv,str(r['name']),str(r['marker']),str(r['trait']),str(r['bp']),str(r['mb']),str(r['note'])[:40])
    if dk in seen: stat['duplicate']+=1;continue
    seen.add(dk)
    d2=(sk,chv,re.sub(r'\s+','',str(r['name'] or '')).lower(),str(r['trait'] or '').lower()[:30],str(r['marker'] or '')[:30],str(r['bp']),str(r['cm']),str(r['lod']))
    if r['sheet'] in('Mapping records','Batch 3 mapping','Wang lit','Cao') and d2 in seen2: stat['duplicate']+=1;continue
    seen2.add(d2)
    asm=r['asm'] or 'RefSeq v1.0';asmnote=''
    if asm=='UNKNOWN': asm='RefSeq v1.0';asmnote=' Reference assembly not stated in the extraction; RefSeq v1.0 assumed.'
    elif asm.startswith('OTHER:'): asmnote=f" Positions reported on {asm[6:]}; not used (marker placement only)."; r['mb']=r['bp']=None;asm='RefSeq v1.0'
    s=e=None
    if r['bp'] is not None: s=r['bp']/1e6;e=(r['bp2']/1e6) if r['bp2'] else None
    elif r['mb'] is not None: s=r['mb'];e=r['mb2']
    grade='B';how=''
    if s is not None:
        mx=(MAXV2 if asm!='RefSeq v1.0' else MAXV1)[chv]
        if s<0 or s>mx or (e is not None and e>mx): how=f' Reported position {s:.3f} Mb lies beyond the end of {chv}; not used.';s=e=None
    if s is None and r['marker']:
        P=mpos(r['marker'],chv)
        if P:
            asms=collections.Counter(p[1] for p in P);a0=asms.most_common(1)[0][0];ps=sorted(p[0] for p in P if p[1]==a0)
            if ps[-1]-ps[0]<=30 and len(ps)>1: s,e=ps[0],ps[-1]
            else: s,e=ps[0],None
            asm=a0;grade='C';how=f" Physical position from the marker{'s' if len(P)>1 else ''} ({', '.join(sorted(set(p[2] for p in P)))[:80]}) in the atlas marker table ({a0}); placed in silico."
    if s is None: grade='D'
    if e is not None and s is not None and e<s: s,e=e,s
    is_iv=e is not None and s is not None and e!=s
    rec={'id':None,'name':str(r['name'] or r['marker'] or '')[:80].strip(),'cls':r['cls'] if r['cls'] in('QTL','MTA','QTN') else ('MTA' if any(x in str(r['note'] or '')+str(r['p'] or '') for x in ['P =','MAF','FDR']) or r['sheet'] in ('Mapping records',) and not str(r['name'] or '').startswith('Q') else 'QTL'),
     'disease':tr,'chr':chv,'start':round(s,6) if is_iv else None,'end':round(e,6) if is_iv else None,'peak':round(s,6) if (s is not None and not is_iv) else None,'ref':asm if s is not None else 'RefSeq v1.0',
     'marker':str(r['marker'] or '')[:200],'pve':str(r['pve'] or ''),'stat':('LOD '+str(r['lod'])) if r['lod'] not in (None,'') else (str(r['p']) if r['p'] else ''),
     'source':sk,'grade':grade,'curation':'auto (owner-supplied Gemini table extractions, Dec 2026; not yet checked against the paper)',
     'evidence':str(r['trait'] or ''),'note':(f"Trait: {r['trait']}. " if r['trait'] else '')+str(r['note'] or '').strip()+(f" Candidate gene: {r['cand']}." if r['cand'] else '')+how+(asmnote if s is not None or 'not used' in asmnote else '')+' Source: Gemini table extraction supplied by the atlas owner.','asm':{}}
    if r['sheet']=='Mapping records' and rec['cls']=='QTL' and re.match(r'^Q\.',rec['name']): rec['cls']='QTN'
    if s is not None:
        a,v1=lift_block(chv,s,e if is_iv else s,'RefSeq v2.1' if asm in('RefSeq v2.1','CS-IAAS') else 'RefSeq v1.0',is_iv)
        rec['ref']='RefSeq v2.1' if asm in('RefSeq v2.1','CS-IAAS') else 'RefSeq v1.0';rec['asm']=a
    out.append(rec);stat['grade '+grade]+=1
    if rec['cls'] in('MTA','QTN'): donor[len(out)-1]=1
for i,r in enumerate(out): r['id']=f"GM-{i+1:05d}"
json.dump({'records':out,'sources':SRC,'donor':[out[i]['id'] for i in donor]},open('/home/claude/work/abio/built_gem.json','w'))
json.dump(TRAITS,open('/home/claude/work/abio/traits_gem.json','w'))
print(stat,len(out),len(SRC));print(collections.Counter(r['disease'] for r in out));print(collections.Counter(r['cls'] for r in out))
