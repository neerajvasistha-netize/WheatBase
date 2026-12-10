import pandas as pd, json, os, sys, collections
sys.path.insert(0,'/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); cwd=os.getcwd(); os.chdir('/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); import relift as R; os.chdir(cwd)
W='/home/claude/wheatnhr-atlas/web/'; f='/mnt/user-data/uploads/f803076e-Data_Sheet_1_3.xlsx'
rows=[]
for t,eff in (('Table S4',None),('Table S5','Table S6'),('Table S7','Table S8'),('Table S9','Table S10')):
    d=pd.read_excel(f,t,dtype=str); d.columns=['marker','chr','pos','dataset','p','sig']; d['tab']=t; d['efftab']=eff; rows.append(d)
Q=pd.concat(rows,ignore_index=True).dropna(subset=['marker','chr','pos']); Q['trait']=Q.dataset.str.split().str[0]; Q['pv']=pd.to_numeric(Q.p,errors='coerce')
E_={}
for t in ('Table S6','Table S8','Table S10'):
    e=pd.read_excel(f,t,dtype=str); e.columns=['marker','p','add','pve']
    for _,r in e.iterrows(): E_.setdefault(r.marker,[]).append((t,r['add'],r.pve))
reps=[];i=0
for (m,tr),g in Q.groupby(['marker','trait'],sort=False):
    b=g.loc[g.pv.idxmin()]; ch=b.chr.strip(); bp=int(float(b.pos)); mb=round(bp/1e6,6); i+=1
    bon=any('Significant after Bonferroni' in str(x) for x in g.sig)
    eff=E_.get(m,[]); pve='; '.join(sorted({str(x[2]) for x in eff if str(x[2])!='nan'})); add='; '.join(sorted({str(x[1]) for x in eff if str(x[1])!='nan'}))
    full={'Zinc':'Grain zinc concentration','Iron':'Grain iron concentration'}.get(tr,tr)
    rec={"id":f"SX-J{i:04d}","name":m,"cls":"MTA","disease":"Grain quality","chr":ch,"start":None,"end":None,"peak":mb,"ref":"RefSeq v1.0","marker":m,"pve":pve,
      "stat":f"P = {b.p}"+(" (Bonferroni significant)" if bon else ""),"source":"SX_JULIANA2022","grade":"B",
      "curation":"owner-supplied Data Sheet 1 (Tables S4-S10) of Juliana et al. 2022 (Front Plant Sci); Dec 2026","evidence":f"{full}; datasets: {len(set(g.dataset))}",
      "note":f"Marker associated with {full} reported by Juliana et al. (2022) (CIMMYT bread wheat lines). Best P {b.p} ({b.dataset}); detected in {len(set(g.dataset))} dataset(s): {'; '.join(sorted(set(g.dataset)))}. "+("Significant after Bonferroni correction. " if bon else "Significant in several datasets (Tables S5/S7/S9). ")+(f"Additive effect {add}; PVE {pve}. " if eff else "")+f"Position {bp:,} bp on {ch}; the tables do not name the assembly, taken as RefSeq v1.0 (check). Sources: {', '.join(sorted(set(g.tab)))}."}
    rec['asm']={'RefSeq v1.0':{'chr':ch,'flag':'as_reported','peak':round(mb,3)}}
    res=R.L.lift(ch,mb,mb,R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
    if 'start' in res: o['peak']=res['start']
    rec['asm']['RefSeq v2.1']=o; reps.append(rec)
src={"SX_JULIANA2022":{"citation":"Juliana P, Govindan V, Crespo-Herrera L, Mondal S, Huerta-Espino J, Shrestha S, Poland J, Singh RP (2022) Genome-Wide Association Mapping Identifies Key Genomic Regions for Grain Zinc and Iron Biofortification in Bread Wheat. Frontiers in Plant Science 13:903819. https://doi.org/10.3389/fpls.2022.903819","url":"https://doi.org/10.3389/fpls.2022.903819","short":"Juliana et al. (2022)"}}
json.dump({"reports":reps,"sources":src},open(W+'seed_sx12.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(Q),'rows ->',len(reps),'records',collections.Counter(r['evidence'].split(';')[0] for r in reps))
