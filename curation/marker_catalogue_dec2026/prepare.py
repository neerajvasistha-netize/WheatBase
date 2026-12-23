"""Prepare the marker work for the owner's Wheat_Marker_Catalogue.xlsx (Downloads/Map) and the other SSR/probe tables there.
Reads a dump of st.reports (dump_dir/part*.json), finds the unplaced records' marker tokens and writes, in the current directory:
  phys_positions.tsv      name, chr, start, end, sheet - catalogue sheets 'Physical SSR/MAS/DArT' (RefSeq v1.0 coordinates from the catalogue's GFF files)
  q.fa                    probe/tag sequences (catalogue 'Consensus 90K', 'Consensus DArT', 'Consensus PCR') for tokens named by unplaced records, header name|chromosomes
  primers_new.json        SSR primer pairs not yet scanned (catalogue 'SSR', 'SSR reference'; durum consensus map Table S2; SSR_marker_sequences.xlsx)
python3 -I prepare.py <dump_dir> <Map_dir> <primers_all.json>"""
import sys,re,json,glob,collections,openpyxl
DUMP,MAP,OLD=sys.argv[1:4]
norm=lambda s: re.sub(r'[^a-z0-9]','',str(s).lower())
def keys(t):
    t=str(t).strip();k={norm(t)};n=norm(t)
    if n.startswith('x'): k.add(n[1:])
    b=re.sub(r'_\d+$','',t.lower()); k.add(norm(b)); 
    if norm(b).startswith('x'): k.add(norm(b)[1:])
    m=re.match(r'^x?([a-z]+)(\d+)(?:[.\-][\dab]+)?$',b)
    if m: k.add(m.group(1)+m.group(2))
    return {x for x in k if len(x)>2}
R=[]
for f in sorted(glob.glob(DUMP+'/part*.json')): R+=json.load(open(f))
def placed(r):
    a=(r.get('asm') or {}).get('RefSeq v2.1') or {}
    return a.get('peak') not in (None,'') or a.get('start') not in (None,'')
tok=collections.defaultdict(set)   # key -> set of chromosomes of unplaced records
for r in R:
    if str(r['id']).startswith('PA_') or placed(r) or not r.get('chr'): continue
    for t in re.split(r'[\s,;/–|()+]+',str(r.get('marker') or '')+' '+str(r.get('name') or '')):
        if not t: continue
        for x in [t]+(re.split(r'-(?=x?[a-z]+\d)',t,flags=re.I) if re.match(r'^x?[a-z]+\d+[a-z]*-x?[a-z]+\d',t,flags=re.I) else []):
            for k in keys(x): tok[k].add(r['chr'])
print('unplaced-record token keys',len(tok))
wb=openpyxl.load_workbook(MAP+'/Wheat_Marker_Catalogue.xlsx',read_only=True)
S={ws.title:list(ws.iter_rows(min_row=2,values_only=True)) for ws in wb.worksheets if ws.title not in ('Coverage','Genetic map records')}
# 1 physical positions
n=0
with open('phys_positions.tsv','w') as o:
    for sh in ('Physical SSR','Physical MAS','Physical DArT'):
        for r in S[sh]:
            if not r[0] or not r[1]: continue
            ks=set()
            for part in re.split(r'/',str(r[0])): ks|=keys(part)
            if sh=='Physical DArT': ks|={norm('d'+str(r[0])),norm(str(r[0]))}
            if ks&tok.keys():
                o.write(f"{r[0]}\t{str(r[1]).replace('chr','')}\t{r[2]}\t{r[3]}\t{sh}\n");n+=1
print('physical rows kept',n)
# 2 sequences
seen=set();nq=0
with open('q.fa','w') as o:
    for sh,cols in (('Consensus 90K',(0,4)),('Consensus DArT',(0,4)),('Consensus PCR',(0,4))):
        for r in S[sh]:
            nm,seq=r[0],r[4]
            if not nm or not seq or str(seq)=='None' or len(str(seq))<25: continue
            seq=re.sub(r'\[[ACGT]/[ACGT]\]','N',str(seq)).upper()
            seq=seq.replace('N','') if seq.count('N')>2 else seq
            ks=keys(nm);hit=ks&tok.keys()
            if not hit or nm in seen: continue
            chs=set()
            for k in hit: chs|=tok[k]
            seen.add(nm);o.write(f">{nm}|{','.join(sorted(chs))}\n{seq}\n");nq+=1
print('sequences for alignment',nq)
# 3 primers
old={norm(k) for k in json.load(open(OLD))}|{norm(re.sub(r'^x','',k,flags=re.I)) for k in json.load(open(OLD))}
P={}
def addp(nm,f,r,src):
    f,r=re.sub(r'[^ACGT]','',str(f).upper()),re.sub(r'[^ACGT]','',str(r).upper())
    if len(f)<15 or len(r)<15: return
    ks=keys(nm)
    if not (ks&tok.keys()) or (ks&old): return
    P.setdefault(str(nm),[f,r,src])
for sh in ('SSR','SSR reference'):
    for r in S[sh]:
        if r[0] and r[1] and r[2]: addp(r[0],r[1],r[2],'catalogue '+sh)
for r in openpyxl.load_workbook(MAP+'/pbi12288-sup-0005-tables2.xlsx',read_only=True).worksheets[0].iter_rows(values_only=True):
    if len(r)>7 and r[2] and r[6] and r[7] and not str(r[2]).startswith(('IWB','=')): addp(r[2],r[6],r[7],'durum consensus map Table S2')
wb2=openpyxl.load_workbook(MAP+'/SSR_marker_sequences.xlsx',read_only=True)
for ws in wb2.worksheets:
    for r in ws.iter_rows(min_row=2,values_only=True):
        if ws.title.startswith(('GWM','BARC')) and r[0] and r[1] and r[2]: addp(r[0],r[1],r[2],'SSR_marker_sequences '+ws.title)
print('new primer pairs',len(P),collections.Counter(v[2] for v in P.values()))
json.dump({k:v[:2] for k,v in P.items()},open('primers_new.json','w'))
json.dump({k:v[2] for k,v in P.items()},open('primers_new_src.json','w'))
