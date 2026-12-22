"""Resolve 'Phenology (trait not stated)' from the owner's full-paper table (22 Dec 2026). python3 -I this.py [--apply]"""
import json,glob,re,sys
APPLY='--apply' in sys.argv
def R(ids,cls,trait): return {i:(cls,trait) for i in ids}
M={}
M.update(R(['DX-06460','DX-06461','DX-06462','DX-06463','DX-06464','DX-06465','DX-06466','DX-06467','DX-06468'],'Days to heading','Heading time (HD), TaHd loci, multiple environments'))
M.update(R(['DX-06377','DX-06378','DX-06379','DX-06380','DX-06381'],'Days to heading','Days to heading (DTH) under autumn sowing'))
M.update(R(['DX-06595','DX-06596','DX-06597','DX-06598','DX-06599'],'Days to flowering','Flowering time (FT), 8-founder MAGIC population'))
M.update(R(['DX-06669','DX-06670','DX-06671'],'Days to heading','Time to ear emergence/heading (winter short-day photoperiod response)'))
M.update(R(['DX-06471','DX-06472','DX-06473'],'Earliness per se','Flowering date (earliness per se)'))
M.update(R(['DX-06478','DX-06479'],'Leaf colour','Leaf colour'))
M['DX-06459']=('Days to heading','Days to heading, days to maturity and grain-filling duration')
M.update(R(['EXB089577','EXB089578'],'Grain filling period','Duration of the earing-ripening period'))
M.update(R(['DX-06452'],'Grain filling rate','Grain-filling rate (GFR, GFR4, GFRmean, GFRmax); co-associated with grain weight'))
M.update(R(['DX-06453'],'Grain filling rate','Grain-filling rate (GFR, GFR4, GFRmean, GFRmax); co-associated with thousand grain weight'))
M.update(R(['DX-06454','DX-06455','DX-06456','DX-06457','DX-06458'],'Grain filling rate','Grain-filling rate (GFR, GFR4, GFRmean, GFRmax)'))
M['DX-06325']=('Days to anthesis','Days to anthesis, leaf starch, biomass and leaf length')
M['DX-06326']=('Grain number (unit not stated)','Grain number')
M['DX-06327']=('Grain protein content','Grain protein content')
M.update(R(['DX-06243'],'Days to heading','x')); M.pop('DX-06243')
M.update(R(['DX-C0243','DX-C0244','DX-C0246','DX-C0247'],'Days to heading','Days to heading and days to maturity (DH/DM), candidate gene'))
M['DX-C0245']=('Thousand grain weight','Thousand grain weight (TKW), candidate gene')
M.update(R(['DX-06446','DX-06447','DX-06448'],'Spike fertility index (fruiting efficiency)','Spike fertility index (fruiting efficiency)'))
M.update(R(['DX-06530','DX-06531','DX-06532','DX-06533','DX-06534'],'Spike density','Spikelet density (SD)'))
M.update(R(['EXB030776','EXB030777','EXB030778'],'Pre-harvest sprouting','Pre-harvest sprouting resistance and grain colour (a/L ratio)'))
M.update(R(['DX-06685','DX-06686'],'Male sterility and cytoplasmic male sterility','Fertility in the photo-thermo-sensitive genic male sterile (PTGMS) line BS366'))
M['DX-06698']=('Grain width','Kernel width')
M['DX-06699']=('Grain weight per plant','Kernel weight per plant')
NEW=[['Leaf colour','#5fa34a','Agronomic'],['Spike fertility index (fruiting efficiency)','#8a5fc4','Spike'],['Grain weight per plant','#c49a3a','Grain']]
n=0;left=set(M)
for fn in sorted(glob.glob('web/seed_*.json')):
    raw=open(fn,encoding='utf-8').read(); d=json.loads(raw); ch=False
    compact=json.dumps(d,ensure_ascii=False,separators=(',',':'))==raw.rstrip('\n')
    for r in d['reports']:
        t=M.get(r['id'])
        if t and r.get('disease')=='Phenology (trait not stated)' and not str(r['id']).startswith('PA_'):
            r['_disease_was']=r['disease']; r['disease']=t[0]; r['trait']=t[1]; r['trait_kind']='named'
            r['curation']=(r.get('curation') or '')+' | trait resolved from the full paper (Dec 2026): '+t[1]; ch=True; n+=1; left.discard(r['id'])
    if ch and APPLY: open(fn,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,separators=(',',':')) if compact else json.dumps(d,ensure_ascii=False))
print('changed',n,'unmatched',left)
if APPLY:
    p='web/index.html'; t=open(p,encoding='utf-8').read(); mm=re.search(r'const DIS=(\[.*?\]);\n',t,re.S); D=json.loads(mm.group(1)); have={e[0] for e in D}
    D+=[e for e in NEW if e[0] not in have]
    open(p,'w',encoding='utf-8').write(t[:mm.start(1)]+json.dumps(D,ensure_ascii=False,separators=(',',':'))+t[mm.end(1):])
