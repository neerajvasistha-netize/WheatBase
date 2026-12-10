import docx, json, re, gzip, os, sys
sys.path.insert(0,'/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); cwd=os.getcwd(); os.chdir('/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); import relift as R; os.chdir(cwd)
W='/home/claude/wheatnhr-atlas/web/'
M=json.load(gzip.open('/home/claude/wheatnhr-atlas/data/markerpos_all.json.gz','rt')); kk=lambda s: re.sub(r'[^a-z0-9]','',str(s).lower())
def mpos(n,ch):
    L=[x for x in M.get(kk(n),[]) if x[0]==ch]; v1=[x for x in L if x[2]=='RefSeq v1.0']; v2=[x for x in L if x[2]=='RefSeq v2.1']; return (v1 or v2 or [None])[0]
D=docx.Document('/mnt/user-data/uploads/ba3b7f78-11032_2017_759_MOESM1_ESM.docx')
T=[('S2','Plant height','PH','Plant height'),('S3','Grain protein content','GPC','Grain quality'),('S4','Thousand kernel weight','TKW','Yield and yield components'),('S5','SDS sedimentation volume','SSV','Grain quality')]
reps=[];un=0
for t,(s,full,ab,cat) in zip(D.tables[1:5],T):
    for row in t.rows[1:]:
        c=[x.text.strip() for x in row.cells]; star=c[0].endswith('*'); n=c[0].rstrip('*').strip()
        if not re.fullmatch(r'[1-7][ABD]',c[1]): continue
        rec={"id":f"SX-L{len(reps)+1:04d}","name":n,"cls":"MTA","disease":cat,"chr":c[1],"start":None,"end":None,"peak":None,"ref":"RefSeq v1.0","marker":n,"pve":"","stat":f"-log10(P) {c[3]}",
          "source":"DX_WB_B31_1496","grade":"C","curation":"owner-supplied ESM1 (Supplementary Tables S2-S5) of Liu et al. 2018 (Mol Breeding); Dec 2026","evidence":f"{full} ({ab}); environment {c[4]}",
          "note":f"SNP associated with {full} ({ab}) in 192 southwest Chinese wheat lines (Liu et al. 2018, Supplementary Table {s}). -log10(P) {c[3]}, environment {c[4]}"+("; region with two or more significant SNPs" if star else "")+f". Position given in the table: {c[2]} (not a chromosome coordinate of RefSeq v1.0 or v2.1, so not used). "}
        p=mpos(n,c[1])
        if p:
            rec.update(ref=p[2],peak=p[1]); rec['asm']={p[2]:{'chr':c[1],'flag':'as_reported','peak':p[1]}}
            if p[2]=='RefSeq v1.0':
                res=R.L.lift(c[1],p[1],p[1],R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
                if 'start' in res: o['peak']=res['start']
                rec['asm']['RefSeq v2.1']=o
            rec['note']+=f"Placed in silico from the atlas marker table ({p[2]}; {p[3]})."
        else: un+=1; rec['grade']='D'; rec['note']+="Marker not in the atlas marker table; awaiting in silico placement."
        reps.append(rec)
json.dump({"reports":reps,"sources":{}},open(W+'seed_sx22.json','w'),ensure_ascii=False,separators=(',',':')); print(len(reps),'unplaced',un)
