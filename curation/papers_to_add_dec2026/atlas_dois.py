import json,glob,re
D={}
pat=re.compile(r'10\.\d{4,9}/[^\s"<>|]+',re.I)
norm=lambda d:d.lower().rstrip('.,;)]')
for s in glob.glob('/home/claude/wheatnhr-atlas/web/seed_*.json'):
    d=json.load(open(s))
    for k,v in d.get('sources',{}).items():
        for m in pat.findall(str(v.get('url',''))+' '+str(v.get('citation',''))): D.setdefault(norm(m),'in atlas (records)')
    for k,v in (d.get('papers') or {}).items():
        for m in pat.findall(json.dumps(v)): D.setdefault(norm(m),'papers list: '+str(v.get('status','')))
    for r in d.get('reports',[]):
        if r.get('id','').startswith('PA_'):
            for m in pat.findall(str(r.get('link',''))): D.setdefault(norm(m),'papers list: '+str(r.get('status','')))
for f in glob.glob('/home/claude/wheatnhr-atlas/curation/**/*.*',recursive=True):
    if f.endswith(('.csv','.tsv','.md','.txt','.bib','.json')) and 'pangenome' not in f and 'liftover' not in f:
        try: t=open(f,errors='ignore').read()
        except: continue
        if len(t)>30e6: continue
        for m in pat.findall(t): D.setdefault(norm(m),'curation lists (screened)')
json.dump(D,open('atlas_dois.json','w'))
import collections; print(len(D),collections.Counter(v.split(':')[0] for v in D.values()))
