import pandas as pd, json, re, gzip, os, sys
sys.path.insert(0,'/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); cwd=os.getcwd(); os.chdir('/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); import relift as R; os.chdir(cwd)
W='/home/claude/wheatnhr-atlas/web/'; f='/mnt/user-data/uploads/dc43af1d-122_2021_3971_MOESM2_ESM.xlsx'
M=json.load(gzip.open('/home/claude/wheatnhr-atlas/data/markerpos_all.json.gz','rt')); kk=lambda s: re.sub(r'[^a-z0-9]','',str(s).lower())
def mpos(n,ch):
    L=[x for x in M.get(kk(n),[]) if x[0]==ch]; v1=[x for x in L if x[2]=='RefSeq v1.0']; v2=[x for x in L if x[2]=='RefSeq v2.1']; return (v1 or v2 or [None])[0]
pr=pd.read_excel(f,'S3',header=None,dtype=str).iloc[2:]; PR={str(r[0]).strip():(r[1],r[2]) for _,r in pr.iterrows()}
CAT={'PH':'Plant height','PHT':'Plant height','HD':'Phenology'}
reps=[];un=0;tabs={'S7':'Table S7 (stable QTL)','S9':'Table S9 (putative QTL)'}
for s,lab in tabs.items():
    d=pd.read_excel(f,s,header=None,dtype=str).iloc[2:]; trait=None;q=None
    for _,r in d.iterrows():
        c=[str(x).strip() if str(x)!='nan' else '' for x in r.tolist()]
        m=re.match(r'^(.+?)\s*\((\w+)\)$',c[0])
        if m and not c[1]: trait=(m.group(1).strip(),m.group(2)); continue
        if c[0].startswith('Q'): q=c[0]
        if not q or not c[1] or not c[3]: continue
        ch=re.search(r'-(\d[ABD])',q).group(1); full,ab=trait
        cat=CAT.get(ab,'Spike and grain morphology')
        rec={"id":f"SX-X{len(reps)+1:04d}","name":q,"cls":"QTL","disease":cat,"chr":ch,"start":None,"end":None,"peak":None,"ref":"RefSeq v1.0","marker":c[2],"pve":c[6][:6],"stat":f"LOD {c[4][:6]}",
          "source":"SX_XU2022TAG","grade":"B","curation":"owner-supplied ESM2 (Tables S7 and S9) of Xu et al. 2022 (TAG); Dec 2026","evidence":f"{full} ({ab}); environment {c[1]}; positive allele {c[8]}",
          "note":f"QTL for {full} ({ab}) from the D genome of natural (TAA10) and resynthetic (XX329) allohexaploid wheat RILs (Xu et al. 2022), {lab}, environment {c[1]}. Nearest marker {c[2]} at {round(float(c[3]),2)} cM, CI {c[7]} cM; LOD {c[4][:6]}; additive {c[5]}; R2 {c[6][:6]}%; positive allele from {c[8]}. "}
        p=mpos(c[2],ch)
        if p:
            rec.update(ref=p[2],peak=p[1]); rec['asm']={p[2]:{'chr':ch,'flag':'as_reported','peak':p[1]}}
            if p[2]=='RefSeq v1.0':
                res=R.L.lift(ch,p[1],p[1],R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
                if 'start' in res: o['peak']=res['start']
                rec['asm']['RefSeq v2.1']=o
            rec['note']+=f"Placed in silico from the atlas marker table ({p[2]}; {p[3]})."
        else:
            un+=1; rec['grade']='D'
            rec['note']+=(f"Marker primers (Table S3): {PR[c[2]][0]} / {PR[c[2]][1]}; awaiting in silico PCR placement." if c[2] in PR else "Marker not in the atlas marker table; awaiting in silico placement.")
        reps.append(rec)
src={"SX_XU2022TAG":{"citation":"Xu H, Zhang R, Wang M, Li L, Yan L, Wang Z, Zhu J, Chen X, Zhao A, Su Z, Xing J, Sun Q, Ni Z (2022) Identification and characterization of QTL for spike morphological traits, plant height and heading date derived from the D genome of natural and resynthetic allohexaploid wheat. Theoretical and Applied Genetics 135:389-403. https://doi.org/10.1007/s00122-021-03971-3","url":"https://doi.org/10.1007/s00122-021-03971-3","short":"Xu et al. (2022)"}}
json.dump({"reports":reps,"sources":src},open(W+'seed_sx17.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(reps),'unplaced',un, sorted({r['evidence'].split(';')[0] for r in reps}))
