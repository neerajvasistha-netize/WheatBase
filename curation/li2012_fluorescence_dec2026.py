"""Li et al. 2012 JIPB 54:33-44 Table 4: chlorophyll fluorescence QTL during dark-induced senescence (DH, Hanxuan 10 x Lumai 14).
Updates the 10 existing records (source DX_WB_B29_1384) and adds the 9 missing Fv/Fm and Fv/Fo QTL. python3 -I this.py"""
import json,gzip,copy,re,sys,os
sys.path.insert(0,'curation/liftover_tools'); import liftover_atlas as L
SRC='DX_WB_B29_1384'; FN='web/seed_dx02.json'
CL={'Fo':'Minimum chlorophyll fluorescence (Fo)','Fm':'Maximum chlorophyll fluorescence (Fm)',
    'Fv/Fm':'Maximum photochemical efficiency of PSII (Fv/Fm)','Fv/Fo':'Potential photochemical efficiency of PSII (Fv/Fo)'}
TR={'Fo':'Minimum fluorescence level (Fo) during dark-induced senescence','Fm':'Maximum fluorescence level (Fm) during dark-induced senescence',
    'Fv/Fm':'Maximum photochemical efficiency of PSII (Fv/Fm) during dark-induced senescence','Fv/Fo':'Potential photochemical efficiency of PSII (Fv/Fo) during dark-induced senescence'}
# trait, QTL, chr, nearest marker, trial, LOD, add, R2
T=[('Fo','QFo.igdb-1D','1D','CWM170',2,3.78,-18.0,9.5),('Fo','QFo.igdb-6A','6A','Xgwm169',2,3.15,18.9,11.3),
('Fm','QFm.igdb-2A.1','2A','WMC453.2',2,7.94,-268.7,19.4),('Fm','QFm.igdb-2A.2','2A','P2478.2',1,3.18,-97.4,8.2),
('Fm','QFm.igdb-2B','2B','Xgwm630',3,3.24,-89.2,7.7),('Fm','QFm.igdb-3D','3D','WMC529.1',1,5.17,-115.8,11.6),
('Fm','QFm.igdb-6A','6A','Xpsp3071',3,4.15,105.9,10.2),('Fm','QFm.igdb-6B','6B','Xgwm193',3,3.64,-108.6,7.9),
('Fm','QFm.igdb-7A.1','7A','P2071',2,6.26,-177.0,15.2),('Fm','QFm.igdb-7A.2','7A','WMC9',3,4.05,-96.2,7.8),
('Fv/Fm','QFv/Fm.igdb-2A','2A','WMC453.2',2,3.45,-0.057,9),('Fv/Fm','QFv/Fm.igdb-2B','2B','Xgwm630',3,3.94,-0.038,10.9),
('Fv/Fm','QFv/Fm.igdb-5D','5D','Xgdm43',2,3.54,-0.055,8),('Fv/Fm','QFv/Fm.igdb-6A','6A','Xpsp3071',3,3.39,0.038,9.9),
('Fv/Fm','QFv/Fm.igdb-6B','6B','Xgwm193',3,4.09,-0.044,10.1),('Fv/Fm','QFv/Fm.igdb-7A','7A','P2071',2,3.39,-0.056,7.5),
('Fv/Fo','QFv/Fo.igdb-2B','2B','Xgwm630',3,3.76,-0.26,9.7),('Fv/Fo','QFv/Fo.igdb-3D','3D','WMC529.1',1,4.81,-0.36,15),
('Fv/Fo','QFv/Fo.igdb-6B','6B','Xgwm193',3,4.66,-0.31,10.1)]
mp=json.load(gzip.open('data/markerpos_all.json.gz'))
c=json.load(gzip.open('curation/liftover_tools/_ref_cache.json.gz','rt'))
import collections
anc=collections.defaultdict(list)
for g,(ch,p) in c['ref'].items(): anc[ch].append((g,(ch,p)))
v21={g:tuple(v) for g,v in c['v21'].items()}
def pos(m,ch):
    k=re.sub(r'\.\d+$','',m.lower()); k=k[1:] if k.startswith('xg') or k.startswith('xp') or k.startswith('xw') else k
    for key in (k,k.replace('xgwm','gwm'),k):
        for e in mp.get(key,[]) or []:
            if e[0]==ch and e[2]=='RefSeq v1.0': return e[1]
    return None
raw=open(FN,encoding='utf-8').read(); d=json.loads(raw)
compact=json.dumps(d,ensure_ascii=False,separators=(',',':'))==raw.rstrip('\n')
by={r['name']:r for r in d['reports'] if r.get('source')==SRC and not str(r['id']).startswith('PA_')}
tmpl=next(iter(by.values())); n=0; new=[]
for i,(t,q,ch,m,tr,lod,add,r2) in enumerate(T):
    r=by.get(q)
    if r is None:
        r=copy.deepcopy(tmpl); r['id']='DX-LI12-%02d'%(i+1); r['name']=q; r['chr']=ch; r['asm']={}; r.pop('_disease_was',None); new.append(r)
    r['_disease_was']=r.get('_disease_was') or r['disease']
    r['disease']=CL[t]; r['trait']=TR[t]; r['trait_kind']='named'; r['cls']='QTL'
    r['marker']=m; r['pve']=str(r2); r['stat']='LOD %s'%lod
    r['effect']='additive effect %s (%s)'%(add,'increasing allele from Hanxuan 10' if add>0 else 'increasing allele from Lumai 14')
    r['donor']='Hanxuan 10' if add>0 else 'Lumai 14'
    p=pos(m,ch); posn='no physical position: marker %s is not in the atlas marker table; chromosome only.'%m
    if p is not None:
        r['ref']='RefSeq v1.0'; r['peak']=p
        res=L.lift(ch,p,p,anc,v21)
        r['asm']={'RefSeq v1.0':{'chr':ch,'flag':'as_reported','peak':p}}
        if 'start' in res: r['asm']['RefSeq v2.1']={'chr':res.get('chr',ch),'flag':'converted from RefSeq v1.0','peak':res['start']}
        posn='nearest marker %s placed from the atlas marker table (RefSeq v1.0, %s Mb on %s).'%(m,p,ch)
    r['note']='QTL for %s reported by Li et al. (2012), Table 4, trial %d, doubled haploid population Hanxuan 10 x Lumai 14; %s Source: Table 4 and its footnote (Fo, Fm, Fv/Fm, Fv/Fo).'%(TR[t],tr,posn)
    r['curation']='trait and values taken from Table 4 (Dec 2026)'
    n+=1
d['reports']+=new
open(FN,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,separators=(',',':')) if compact else json.dumps(d,ensure_ascii=False))
print('updated',n,'new',len(new))
# classes
p='web/index.html'; t=open(p,encoding='utf-8').read()
mm=re.search(r'const DIS=(\[.*?\]);\n',t,re.S); D=json.loads(mm.group(1)); have={e[0] for e in D}
add=[[CL['Fo'],'#2f9e8f','Physiology'],[CL['Fm'],'#3b8fc4','Physiology'],[CL['Fv/Fm'],'#7a5fc4','Physiology'],[CL['Fv/Fo'],'#c45f9a','Physiology']]
D+=[e for e in add if e[0] not in have]
open(p,'w',encoding='utf-8').write(t[:mm.start(1)]+json.dumps(D,ensure_ascii=False,separators=(',',':'))+t[mm.end(1):])
