import pandas as pd, json, re, os, sys
sys.path.insert(0,'/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); cwd=os.getcwd(); os.chdir('/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); import relift as R; os.chdir(cwd)
W='/home/claude/wheatnhr-atlas/web/'; f='/tmp/fan/Supplemantary files/Supplemantary Tables S1-S12.xlsx'
mp=pd.read_excel(f,'Table S2',header=None,dtype=str).iloc[3:]
MAP={str(r[0]).strip():(str(r[4]).strip(),int(r[3])/1e6) for _,r in mp.iterrows() if str(r[3]).isdigit()}
ph=pd.read_excel(f,'Table S5',header=None,dtype=str)[0].dropna().tolist()
FN={}
for t in ph:
    m=re.match(r'^(.+?)\s*[\(（]\s*([A-Za-z]+)',t)
    if m: FN[m.group(2)]=m.group(1).strip().replace('hardnee','hardness')
def cat(ab):
    a=ab.upper()
    if a=='PH': return 'Plant height'
    if a in ('HD','MD','FT'): return 'Phenology'
    if a in ('GY','TKW','TGW','GPW','GNS','SN','KNS','GWS','GNPS'): return 'Yield and yield components'
    if a in ('GL','GW','SL','SPS','KL','KW','GWW','GLW','GLWR'): return 'Spike and grain morphology'
    return 'Grain quality'
reps=[];un=0
def add(q,ab,interval,pos,rng,stats,env,tab):
    global un
    ch=re.search(r'-(\d[ABD])',q).group(1); full=FN.get(ab,ab)
    fm=[m.strip().lstrip('*') for m in re.split(r'[–-](?=\*?[A-Za-z])',interval)]
    P=[MAP[m] for m in fm if m in MAP and MAP[m][0]==ch]
    rec={"id":f"SX-F{len(reps)+1:04d}","name":q,"cls":"QTL","disease":cat(ab),"chr":ch,"start":None,"end":None,"peak":None,"ref":"RefSeq v1.0","marker":interval,"pve":stats.get('pve',''),"stat":stats.get('stat',''),
      "source":"DX_WB_B25_1206","grade":"B","curation":"owner-supplied Data Sheet 1 (Tables S6-S7, map Table S2) of Fan et al. 2022 (Front Genet); Dec 2026","evidence":f"{full} ({ab}); {tab}"+(f"; environment {env}" if env else ""),
      "note":f"Additive QTL for {full} ({ab}) in the Zhongkemai138 x Kechengmai2 RIL population with the Wheat55K map (Fan et al. 2022, {tab}). Marker interval {interval}; position {pos} cM (range {rng}); "+'; '.join(f"{k} {v}" for k,v in stats.get('txt',{}).items())+(f"; environment {env}" if env else "")+". "}
    if P:
        s,e=min(p[1] for p in P),max(p[1] for p in P)
        rec.update(start=s,end=e); rec['asm']={'RefSeq v1.0':{'chr':ch,'flag':'as_reported','start':s,'end':e}}
        res=R.L.lift(ch,s,e,R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
        if 'start' in res: o['start'],o['end']=res['start'],res['end']
        rec['asm']['RefSeq v2.1']=o; rec['note']+=f"Physical interval from the flanking markers' positions in the paper's own map (Table S2; {len(P)} of {len(fm)} markers)."
    else: un+=1; rec['grade']='D'; rec['note']+="Flanking markers without physical position in the paper's map; awaiting in silico placement."
    reps.append(rec)
tr=None
for _,r in pd.read_excel(f,'TableS6',header=None,dtype=str).iloc[2:].iterrows():
    c=[str(x).strip() if str(x)!='nan' else '' for x in r.tolist()]
    if c[0]: tr=c[0]
    if c[1].startswith('Q'): add(c[1],tr,c[2],c[3],c[4],{'pve':c[6],'txt':{'additive effect':c[5],'H2 (%)':c[6]}},'','Table S6, QTLNetwork 2.1')
tr=None
for _,r in pd.read_excel(f,'Table S7',header=None,dtype=str).iloc[2:].iterrows():
    c=[str(x).strip() if str(x)!='nan' else '' for x in r.tolist()]
    if c[0]: tr=c[0]
    if c[1].startswith('Q'): add(c[1],tr,c[2],c[3],c[4],{'pve':c[6][:6],'stat':f"LOD {c[5][:6]}",'txt':{'LOD':c[5][:6],'PVE (%)':c[6][:6],'additive effect':c[7]}},c[8],'Table S7, ICIMapping 4.1')
json.dump({"reports":reps,"sources":{}},open(W+'seed_sx24.json','w'),ensure_ascii=False,separators=(',',':'))
import collections; print(len(reps),'unplaced',un,collections.Counter(r['disease'] for r in reps)); print({k:v for k,v in FN.items()})
