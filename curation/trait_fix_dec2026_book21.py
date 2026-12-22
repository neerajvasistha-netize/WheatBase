"""Book21.xlsx trait corrections (Dec 2026): Kiseleva 2023, Sukumaran 2016, Han 2023.
Usage: python3 -I curation/trait_fix_dec2026_book21.py [--apply]"""
import json,glob,re,sys,collections
APPLY='--apply' in sys.argv
NEWDIS=[["Straw phosphorus (P)","#c46a3a","Macronutrient"],["Straw potassium (K)","#3aa6c4","Macronutrient"],
 ["Nitrogen accumulation","#6fae4a","Macronutrient"],["Phosphorus accumulation","#b8503a","Macronutrient"],["Potassium accumulation","#3a9a8c","Macronutrient"],
 ["Phosphorus use efficiency","#c0504d","Use efficiency"],["Potassium use efficiency","#2f8f9d","Use efficiency"]]
S_KIS,S_SUK,S_HAN='DX_WB_B9_0403','DX_WB_B23_1090','DX_WB_B27_1298'
suk={ # record id -> (class, trait)
'DX-06541':('Days to heading','Days to heading, days to anthesis and days to maturity (V1P1, VRN-A1 locus)'),
'DX-06542':('Plant height','Plant height (V1P1)'),
'DX-06543':('Days to heading','Days to heading and days to anthesis (V1P2, VRN-A1 locus)'),
'DX-06544':('Earliness per se','Days to maturity (V1P2, Eps locus)'),
'DX-06545':('Plant height','Plant height (V1P2)'),
'DX-06546':('Days to maturity','Days to maturity (V2P1)'),
'DX-06547':('Plant height','Plant height (V2P1)'),
'DX-06548':('Earliness per se','Days to heading and days to anthesis (V2P2, Eps locus)'),
'DX-06549':('Earliness per se','Days to maturity (V2P2, Eps locus)'),
'DX-06550':('Plant height','Plant height (V2P2)')}
for i in range(6551,6562): suk['DX-0%d'%i]=('Earliness per se','Earliness per se flowering time (Eps locus, 1D; TaELF3 candidate region)')
han={'gnc':('Nitrogen content','Grain nitrogen concentration'),'gpc':('Grain phosphorus (P)','Grain phosphorus concentration'),
'gkc':('Grain potassium (K)','Grain potassium concentration'),'stnc':('Nitrogen content','Straw nitrogen concentration'),
'stpc':('Straw phosphorus (P)','Straw phosphorus concentration'),'stkc':('Straw potassium (K)','Straw potassium concentration'),
'gna':('Nitrogen accumulation','Grain nitrogen accumulation'),'gpa':('Phosphorus accumulation','Grain phosphorus accumulation'),
'gka':('Potassium accumulation','Grain potassium accumulation'),'stna':('Nitrogen accumulation','Straw nitrogen accumulation'),
'stpa':('Phosphorus accumulation','Straw phosphorus accumulation'),'stka':('Potassium accumulation','Straw potassium accumulation'),
'gnue':('Nitrogen use efficiency','Grain nitrogen use efficiency'),'gpue':('Phosphorus use efficiency','Grain phosphorus use efficiency'),
'gkue':('Potassium use efficiency','Grain potassium use efficiency'),'stnue':('Nitrogen use efficiency','Straw nitrogen use efficiency'),
'stpue':('Phosphorus use efficiency','Straw phosphorus use efficiency'),'stkue':('Potassium use efficiency','Straw potassium use efficiency')}
import openpyxl
GENE={}
_ws=openpyxl.load_workbook('/mnt/user-data/uploads/1c85b4b9-Book21.xlsx').active; _t=None
for _r in _ws.iter_rows(min_row=5,max_row=77,values_only=True):
    if _r[0]: _t=_r[0].split('/')[0].lower()
    if _r[3]: GENE.setdefault(_r[3],_t)
def target(r):
    s=r.get('source')
    if s==S_KIS: return ('Days to maturity','Days to maturity')
    if s==S_SUK: return suk.get(r['id'])
    if s==S_HAN:
        nm=(r.get('name') or '')
        if r['id']=='DX-06641': return han['gkue']
        m=re.match(r'Q(st)?(g|n)?',nm,re.I); m=re.match(r'Q([A-Za-z]+)-',nm)
        if m: return han.get(m.group(1).lower())
        g=GENE.get(nm) or GENE.get(r.get('marker') or '')
        return han.get(g) if g else None
out=collections.Counter()
for fn in sorted(glob.glob('web/seed_*.json')):
    raw=open(fn,encoding='utf-8').read(); d=json.loads(raw); ch=False
    compact=json.dumps(d,ensure_ascii=False,separators=(',',':'))==raw.rstrip('\n')
    for r in d['reports']:
        if str(r['id']).startswith('PA_') or r.get('source') not in (S_KIS,S_SUK,S_HAN): continue
        t=target(r)
        if not t: out['unmapped']+=1; print('unmapped',r['id'],r.get('name')); continue
        if r['disease']!=t[0]: r.setdefault('_disease_was',r['disease']); r['disease']=t[0]
        r['trait']=t[1]; r['trait_kind']='named'
        note=' | trait stated in the source tables (Book21 check, Dec 2026): '+t[1]
        if note not in (r.get('curation') or ''): r['curation']=(r.get('curation') or '')+note
        ch=True; out[r['source']]+=1
    if ch and APPLY:
        open(fn,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,separators=(',',':')) if compact else json.dumps(d,ensure_ascii=False))
print(dict(out))
if APPLY:
    p='web/index.html'; t=open(p,encoding='utf-8').read()
    m=re.search(r'const DIS=(\[.*?\]);\n',t,re.S); D=json.loads(m.group(1)); have={e[0] for e in D}
    add=[e for e in NEWDIS if e[0] not in have]; D+=add
    t=t[:m.start(1)]+json.dumps(D,ensure_ascii=False,separators=(',',':'))+t[m.end(1):]
    open(p,'w',encoding='utf-8').write(t); print('DIS added',[e[0] for e in add])
