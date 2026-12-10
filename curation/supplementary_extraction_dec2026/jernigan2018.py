import pandas as pd, json, re, gzip, os, sys
sys.path.insert(0,'/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); cwd=os.getcwd(); os.chdir('/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); import relift as R; os.chdir(cwd)
W='/home/claude/wheatnhr-atlas/web/'
M=json.load(gzip.open('/home/claude/wheatnhr-atlas/data/markerpos_all.json.gz','rt')); kk=lambda s: re.sub(r'[^a-z0-9]','',str(s).lower())
def mpos(ns,ch):
    for n in ns:
        L=[x for x in M.get(kk(n),[]) if x[0]==ch]; v1=[x for x in L if x[2]=='RefSeq v1.0']; v2=[x for x in L if x[2]=='RefSeq v2.1']
        if v1 or v2: return (v1 or v2)[0]
d=pd.read_excel('/mnt/user-data/uploads/94bf340d-Table_4.xlsx',header=None,dtype=str).iloc[8:]
reps=[];un=0;cls=None
for _,r in d.iterrows():
    c=[str(x).strip() if str(x)!='nan' else '' for x in r.tolist()]
    if c[0]: cls=c[0]
    if not re.fullmatch(r'[1-7][ABD]',c[4]): continue
    rec={"id":f"SX-JG{len(reps)+1:04d}","name":c[2],"cls":"MTA","disease":"Grain quality","chr":c[4],"start":None,"end":None,"peak":None,"ref":"RefSeq v1.0","marker":f"{c[2]} ({c[3]})","pve":c[8][:6],"stat":f"P {c[7][:8]}",
      "source":"DX_WB_B28_1365","grade":"C","curation":"owner-supplied Supplementary Table 4 of Jernigan et al. 2018 (Front Plant Sci); Dec 2026","evidence":f"End-use quality: {cls} class, trait {c[1]}",
      "note":f"MTA for end-use quality trait {c[1]} ({cls} characteristics) in adapted soft white winter wheat (Jernigan et al. 2018). SNP {c[2]} ({c[3]}), {c[4]} {c[5]} cM; alleles {c[6]}; P {c[7]}; r2 {c[8]}. "}
    p=mpos([c[2],c[3]],c[4])
    if p:
        rec.update(ref=p[2],peak=p[1]); rec['asm']={p[2]:{'chr':c[4],'flag':'as_reported','peak':p[1]}}
        if p[2]=='RefSeq v1.0':
            res=R.L.lift(c[4],p[1],p[1],R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
            if 'start' in res: o['peak']=res['start']
            rec['asm']['RefSeq v2.1']=o
        rec['note']+=f"Placed in silico from the atlas marker table ({p[2]}; {p[3]})."
    else: un+=1; rec['grade']='D'; rec['note']+="Marker not in the atlas marker table; awaiting in silico placement."
    reps.append(rec)
json.dump({"reports":reps,"sources":{}},open(W+'seed_sx21.json','w'),ensure_ascii=False,separators=(',',':')); print(len(reps),'unplaced',un)
