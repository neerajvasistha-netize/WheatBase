import json,glob,re,collections,os,sys
W='web/fast/'
T=json.load(open(W+'core01.json'))['tab']['disease']
UMB=['Other agronomic traits','Phenology (trait not stated)','Yield components (trait not stated)',
 'Spike and grain traits (trait not stated)','Grain number (unit not stated)','Grain quality',
 'Vegetation indices','Wheat insect pests','Tillering and plant architecture','Root system architecture',
 'Nutrient use efficiency','Grain area and shape','Grain colour and pigments','Spike compactness and density',
 'Grain micronutrients (several elements)','Leaf spot complex','Multiple rusts','Water-soluble carbohydrates']
idx={T.index(v):v for v in UMB if v in T}
rec={}
srcT=json.load(open(W+'core01.json'))['tab']['source']
for f in sorted(glob.glob(W+'core0*.json')):
    C=json.load(open(f))
    for i,d in enumerate(C['dis']):
        if d in idx: rec[C['id'][i]]={'lab':idx[d],'name':C['name'][i],'src':srcT[C['src'][i]] if C['src'][i] is not None else ''}
# placeholder category names that are not real traits
PLACE=re.compile(r'^(agronomic\s*/\s*complex trait|mineral\s*/\s*heavy metal trait|grain & flour quality|'
 r'spike & grain morphology|insect/pest resistance|root architecture traits|quality trait|'
 r'grain quality traits|abiotic stress tolerance|biotic stress resistance|other|unknown|n/?a|'
 r'complex trait|agronomic trait|yield( and)? components?|phenology)$',re.I)
CODE=re.compile(r'^[0-9A-Z][0-9A-Za-z_\-/\.]{0,14}$')          # bare abbreviation or code
PATS=[re.compile(p) for p in [
 r'\bfor ([A-Za-z][^.;(]{2,70}?)\s*\(trait as reported',
 r'reported by [^.]{0,60}? for ([A-Za-z][^.;]{2,70}?)\.',
 r'^Trait:\s*([^.;]{2,70})',
 r'\bQTL for ([a-z][^(;.]{2,70}?)\s*\(',
]]
out=[]
tally=collections.Counter(); byexp=collections.Counter()
for f in sorted(glob.glob(W+'det*.json')):
    D=json.load(open(f))
    for k,v in D.items():
        if k not in rec: continue
        note=v.get('note') or ''; ev=v.get('evidence') or ''
        m=re.search(r'trait as reported:\s*([^;]+)',ev)
        raw=(m.group(1).strip() if m else '')
        exp=''
        for p in PATS:
            mm=p.search(note)
            if mm:
                c=mm.group(1).strip()
                if not PLACE.match(c) and not CODE.match(c): exp=c; break
        if not exp and raw and not PLACE.match(raw) and not CODE.match(raw): exp=raw
        if not exp:
            # evidence may carry "ABBR; Expansion"
            parts=[s.strip() for s in ev.split(';')]
            for s in parts[1:]:
                s=re.sub(r'^trait as reported:\s*','',s)
                if s and not PLACE.match(s) and not CODE.match(s) and not s.lower().startswith('environments'):
                    exp=s; break
        kind='expansion' if exp else ('code' if raw else 'none')
        tally[(rec[k]['lab'],kind)]+=1
        if exp: byexp[exp.strip().rstrip('.')]+=1
        out.append((k,rec[k]['lab'],rec[k]['src'],raw,exp,kind))
os.makedirs('curation/trait_elaboration_dec2026',exist_ok=True)
with open('curation/trait_elaboration_dec2026/harvest.tsv','w') as fh:
    fh.write('id\tumbrella\tsource\traw_trait\texpansion\tkind\n')
    for r in sorted(out): fh.write('\t'.join(x.replace('\t',' ') for x in r)+'\n')
print('records in umbrella labels:',len(rec),' harvested:',len(out))
for lab in UMB:
    e=tally.get((lab,'expansion'),0);c=tally.get((lab,'code'),0);n=tally.get((lab,'none'),0)
    if e+c+n: print(f"{lab:46s} expansion {e:6d}  code {c:6d}  none {n:6d}")
print('\nTOP EXPANSIONS',len(byexp),'distinct')
for s,n in byexp.most_common(60): print(f"{n:6d}  {s[:70]}")
