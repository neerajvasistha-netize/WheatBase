import json,re,collections,sys,glob
sys.path.insert(0,'cmap/w');from nm import n2
d=json.load(open('s2/build98.json'))
need=collections.defaultdict(set)
for r in d['new']+d['upd']:
    if r.get('start') is None and r.get('peak') is None:
        for m in str(r.get('marker') or '').replace(' / ',', ').split(', '):
            if re.match(r'X?(gwm|wmc|barc|cfd|cfa|gdm|gpw|wms|psp|cnl|swes|ksum|bwm|cau)',m.strip(),re.I): need[n2(m)].add(r['chr'])
print('SSR needing',len(need))
P={}
for f in glob.glob('ssr/*primers*.json')+['/home/claude/wheatnhr-atlas/curation/graingenes_lookup_nov26/primers.json','cmap/w/somers_primers.json']:
    x=json.load(open(f))
    for k,v in (x.items() if isinstance(x,dict) else []):
        if isinstance(v,(list,tuple)) and len(v)>=2 and isinstance(v[0],str) and re.fullmatch(r'[ACGTNacgtn]{15,40}',v[0] or '') and re.fullmatch(r'[ACGTNacgtn]{15,40}',str(v[1]) or ''):
            P.setdefault(n2(k),(v[0].upper(),v[1].upper()))
        elif isinstance(v,dict):
            F=v.get('F') or v.get('f') or v.get('fwd');R=v.get('R') or v.get('r') or v.get('rev')
            if F and R: P.setdefault(n2(k),(F.upper(),R.upper()))
for r in json.load(open('cmap/all_now.json'))['reports']:
    pp=r.get('primers')
    if isinstance(pp,list):
        for p in pp:
            if isinstance(p,dict) and p.get('F') and p.get('R'): P.setdefault(n2(p['m']),(p['F'].upper(),p['R'].upper()))
import openpyxl
wb=openpyxl.load_workbook('/home/claude/wheatnhr-atlas/curation/marker_insilico_nov2026/SSR_marker_sequences.xlsx',read_only=True)
for ws in wb:
    rows=list(ws.iter_rows(values_only=True));h=[str(x or '') for x in rows[0]]
    fi=next((i for i,x in enumerate(h) if 'Forward' in x),None);ri=next((i for i,x in enumerate(h) if 'Reverse' in x),None)
    if fi is None: continue
    for r in rows[1:]:
        if r[0] and r[fi] and r[ri] and re.fullmatch(r'[ACGTNacgtn]{15,40}',str(r[fi])) and re.fullmatch(r'[ACGTNacgtn]{15,40}',str(r[ri])): P.setdefault(n2(r[0]),(str(r[fi]).upper(),str(r[ri]).upper()))
print('primers known',len(P))
base=lambda k: re.sub(r'(?<=\d)[a-e]$','',k)
have={k:P.get(k) or P.get(base(k)) for k in need if (k in P or base(k) in P)}
print('needing with primers',len(have),'without',sorted(k for k in need if k not in have)[:60])
job={k:[have[k][0],have[k][1],sorted(need[k])] for k in have}
json.dump(job,open('s2/epcr_job.json','w'));print(collections.Counter(c for v in job.values() for c in v[2]))
