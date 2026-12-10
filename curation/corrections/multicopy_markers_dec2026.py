"""Flag records placed from the atlas marker table (or in silico) whose marker has 2+ positions >1 Mb apart on the record's own
chromosome (copies >10 Mb apart, and the record position sits on one copy): list every copy in the note and lower the grade to C (position not unique). Positions are not changed."""
import json,gzip,re,collections,sys
M=json.load(gzip.open('../data/markerpos_all.json.gz','rt')); kk=lambda s: re.sub(r'[^a-z0-9]','',str(s).lower())
h=open('index.html').read(); seeds=list(dict.fromkeys(re.findall(r'"(seed_[a-z0-9_]+\.json)"',h)))
out=[];changed=collections.Counter()
for s in seeds:
    try: raw=open(s).read(); d=json.loads(raw)
    except: continue
    hit=False
    for r in d.get('reports',[]):
        note=str(r.get('note',''))+str(r.get('curation',''))
        if not re.search(r'marker table|in silico|in-silico',note,re.I) or (r.get('peak') is None and r.get('start') is None): continue
        if 'positions on this chromosome' in str(r.get('note','')): continue
        mks=[m for m in re.split(r'\s*[-–;,/]\s*(?=[A-Za-z])|\s+\(|\)',str(r.get('marker',''))) if m.strip()]
        for mk in mks:
            k=kk(mk); L=M.get(k) or (M.get(k[1:]) if k.startswith('x') else None) or []
            ok=False
            for ref in sorted({x[2] for x in L}):
                same=sorted({round(x[1],2) for x in L if x[0]==r['chr'] and x[2]==ref})
                ends=[v for v in (r.get('peak'),r.get('start'),r.get('end')) if v is not None]
                on=[x for x in same if any(abs(x-v)<=0.5 for v in ends)]
                if len(same)>1 and max(same)-min(same)>10 and on:
                    used=on[0]
                    r['note']=str(r.get('note','')).rstrip()+f" Caution: marker {mk.strip()} has {len(same)} positions on this chromosome {r['chr']} in the atlas marker table ({ref}: "+', '.join(f'{x} Mb' for x in same)+f"); the position used ({used} Mb) is one of them, and the locus may lie at another copy."
                    if r.get('grade') in ('A','B'): r['grade']='C'
                    out.append((s,r['id'],r['source'],mk.strip(),r['chr'],ref,used,same)); changed[s]+=1; hit=ok=True; break
            if ok: break
    if hit:
        c='\n' not in raw.strip(); json.dump(d,open(s,'w'),ensure_ascii=False,**({'separators':(',',':')} if c else {}))
open('../curation/corrections/multicopy_markers_dec2026.tsv','w').write('seed\tid\tsource\tmarker\tchr\tassembly\tposition_used_Mb\tall_positions_Mb\n'+''.join('\t'.join(map(str,o[:7]))+'\t'+'; '.join(map(str,o[7]))+'\n' for o in out))
print(sum(changed.values()),dict(changed)); print([o[1] for o in out if o[0]=='seed_live.json'])
