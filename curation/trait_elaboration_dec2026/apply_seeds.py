import json,glob,re,os,collections,sys
A=json.load(open('curation/trait_elaboration_dec2026/assign.json'))
WU='EX_10_1186_S12870_022_03874_5'; RENS='EX_10_1007_S00122_025_04929_5'
PLACE=re.compile(r'(Mineral\s*/\s*heavy metal trait|Agronomic\s*/\s*complex trait|Grain & flour quality|'
 r'Spike & grain morphology|Insect/pest resistance|Root architecture traits|Grain quality traits|'
 r'Grain yield & components|Quality trait)')
ASM=re.compile(r'asm')
files=[f for f in glob.glob('web/seed_*.json') if not ASM.search(os.path.basename(f)) and 'fields' not in f]
stat=collections.Counter(); touched={}
for f in files:
    try: D=json.load(open(f))
    except Exception: continue
    reps=D.get('reports') or []
    hit=False
    for r in reps:
        a=A.get(r.get('id'))
        if not a: continue
        t=a['trait']
        if t.startswith('__CODE__'):
            code=t[8:]
            r['trait']=code; r['trait_kind']='code'      # the paper's own abbreviation, undefined in the extraction
            stat['code']+=1
        else:
            r['trait']=t; r['trait_kind']='named'; stat['named']+=1
        if a.get('disease') and r.get('disease')!=a['disease']:
            r['_disease_was']=r.get('disease'); r['disease']=a['disease']; stat['disease']+=1
        if r.get('source') in (WU,RENS) and not t.startswith('__CODE__'):
            n=r.get('note') or ''
            if PLACE.search(n):
                r['note']=PLACE.sub(t,n,count=1).rstrip()
                if r['source']==RENS:
                    r['note']+=(' The trait was re-read from the column label in the source table; the extraction '
                      'workbook had filed every locus of this paper as a mineral/heavy-metal trait in error.')
                else:
                    r['note']+=' GlutoPeak parameter, as defined in the paper.'
                stat['note']+=1
            ev=r.get('evidence') or ''
            if PLACE.search(ev): r['evidence']=PLACE.sub(t,ev,count=1); stat['ev']+=1
        hit=True
    if hit: touched[f]=D
for f,D in touched.items():
    json.dump(D,open(f,'w'),ensure_ascii=False,separators=(',',':'))
print('files written:',len(touched)); print(dict(stat))
