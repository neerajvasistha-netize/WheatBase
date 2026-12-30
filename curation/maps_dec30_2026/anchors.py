"""Marker name -> RefSeq v1.0 position (Mb) from every marker position table already in the repo (all aligned or looked up earlier, none new)."""
import gzip,json,csv,re,collections,os
R='/home/claude/wheatnhr-atlas/curation/'
norm=lambda s: re.sub(r'[^a-z0-9]','',str(s).lower())
def keys(t):
    t=str(t).strip();n=norm(t);k={n}
    if n.startswith('x'): k.add(n[1:])
    b=re.sub(r'_\d+$','',t.lower());k.add(norm(b))
    if norm(b).startswith('x'): k.add(norm(b)[1:])
    m=re.match(r'^x?([a-z]+)(\d+)(?:[.\-][\dab]+)?$',b)
    if m: k.add(m.group(1)+m.group(2))
    return {x for x in k if len(x)>2}
def build():
    A=collections.defaultdict(set)   # key -> {(chr, Mb, source)}
    def add(name,ch,bp,src):
        ch=str(ch).upper().replace('CHR','')
        if not re.match(r'^[1-7][ABD]$',ch): return
        try: mb=round(float(bp)/1e6,4)
        except: return
        for k in keys(name): A[k].add((ch,mb,src))
    for l in gzip.open(R+'axiom_positions_dec2026/axiom_positions_refseq_v1.tsv.gz','rt'):
        p=l.rstrip('\n').split('\t'); add(p[0],p[1],p[2],'Axiom 660K table')
    for f,src in [('dart_positions_dec2026/snp_probe_positions_refseq_v1.tsv.gz','90K/35K probe alignment'),('dart_positions_dec2026/dart_extra_positions_refseq_v1.tsv.gz','DArTseq alignment'),('dart_positions_nov25/dart_marker_positions_refseq_v1.tsv.gz','DArT alignment')]:
        for r in csv.DictReader(gzip.open(R+f,'rt'),delimiter='\t'):
            if str(r.get('Status','')).startswith('unique'): add(r['Marker'],r['RefSeq v1.0 chromosome'],r['Start (bp)'],src)
    for l in list(gzip.open(R+'marker_tables_dec2026/marker_positions_tables_refseq.tsv.gz','rt'))[1:]:
        k,ch,s,e,src=l.rstrip('\n').split('\t'); add(k,ch,(int(s)+int(e))/2,'WM-800/hotspot table')
    for r in csv.DictReader(open(R+'fhb_metaqtl_cropj2021_esm/consensus_marker_positions_refseq_v1.tsv'),delimiter='\t'):
        if r['pos_bp']: add(r['marker'],r['chr'],r['pos_bp'],'Crop J 2021 consensus table')
    for k,v in json.load(open(R+'marker_anchor_dec2026/anchor_loci.json')).items():
        for ch,mb,kind in v: add(k,ch,mb*1e6,'marker sequence anchor')
    for m,ch,s,e,*_ in json.load(open(R+'marker_insilico_dec2026/products_refseq_v1.json')): add(m,ch,(s+e)/2,'in-silico PCR')
    p=R+'marker_catalogue_dec2026/results_dec2026/phys_positions.tsv'
    for l in open(p):
        q=l.rstrip('\n').split('\t')
        if len(q)>=5:
            for part in q[0].split('/'): add(part,q[1],(int(q[2])+int(q[3]))/2,'catalogue '+q[4])
    for r in csv.DictReader(gzip.open(R+'consensus_maps_nov25/consensus_maps_anchored.tsv.gz','rt'),delimiter='\t'):
        if r['Mb']: add(r['marker'],r['chr'],float(r['Mb'])*1e6,'consensus map anchor ('+r['map']+')')
    return A
ENC=[re.compile(r'^(?:chr|S)?(\d[ABD])_(\d{4,9})$',re.I),re.compile(r'^(\d[ABD])_(\d{5,9})$',re.I)]
def encoded(name):
    for p in ENC:
        m=p.match(str(name).strip())
        if m: return m.group(1).upper(),int(m.group(2))/1e6
    return None
if __name__=='__main__':
    A=build();print(len(A),'keys',sum(len(v) for v in A.values()),'positions')

# ---- physical tables from the files downloaded on 30 Dec 2026 (converted to RefSeq v1.0 where they are on v2.1; checked against the older tables first)
def new_tables(A,report=True):
    import sys,statistics
    sys.path.insert(0,R+'liftover_tools'); import liftover_atlas as L
    import new_physical as NP
    c=json.load(gzip.open(R+'liftover_tools/_ref_cache.json.gz','rt'))
    v1={g:tuple(v) for g,v in c['ref'].items()};a21=collections.defaultdict(list)
    for g,(ch,p) in c['v21'].items(): a21[ch].append((g,(ch,p)))
    for ch in a21: a21[ch].sort(key=lambda x:x[1][1])
    out={}
    for fn in (NP.liu2024,NP.datasheet3,NP.hu2021):
        rows=fn();conv=[];bad=0
        for name,ch,bp,asm,src in rows:
            if not re.match(r'^[1-7][ABD]$',ch): continue
            mb=bp/1e6
            if asm=='RefSeq v2.1':
                res=L.lift(ch,mb,mb,a21,v1)
                if res.get('flag')!='ok' or res.get('chr')!=ch: bad+=1;continue
                mb=res['start']
            conv.append((name,ch,mb,src))
        # agreement with the older tables for markers present in both (same chromosome, within 5 Mb)
        agree=tot=0
        for name,ch,mb,src in conv:
            old=[x for k in keys(name) for x in A.get(k,()) if x[2] not in (src,)]
            if not old: continue
            tot+=1
            if any(o[0]==ch and abs(o[1]-mb)<=5 for o in old): agree+=1
        rate=agree/tot if tot else 0
        if report: print(f'{fn.__name__}: {len(rows)} rows, {len(conv)} converted ({bad} not liftable), agree with older tables {agree}/{tot} = {rate:.3f}')
        out[fn.__name__]=(conv,rate,tot)
    return out
