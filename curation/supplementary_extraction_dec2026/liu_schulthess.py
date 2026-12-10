import pandas as pd, json, re, gzip, os, sys, collections, docx
sys.path.insert(0,'/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); cwd=os.getcwd(); os.chdir('/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'); import relift as R; os.chdir(cwd)
W='/home/claude/wheatnhr-atlas/web/'
M=json.load(gzip.open('/home/claude/wheatnhr-atlas/data/markerpos_all.json.gz','rt')); kk=lambda s: re.sub(r'[^a-z0-9]','',str(s).lower())
def mpos(n,ch):
    L=[x for x in M.get(kk(n),[]) if x[0]==ch]; v1=[x for x in L if x[2]=='RefSeq v1.0']; v2=[x for x in L if x[2]=='RefSeq v2.1']; return (v1 or v2 or [None])[0]
def put(rec,ch,mb,ref):
    rec['peak']=mb; rec['start']=rec['end']=None; rec['ref']=ref; rec['asm']={ref:{'chr':ch,'flag':'as_reported','peak':mb}}
    if ref=='RefSeq v1.0':
        res=R.L.lift(ch,mb,mb,R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
        if 'start' in res: o['peak']=res['start']
        rec['asm']['RefSeq v2.1']=o
reps=[]
# Liu et al. 2018: Data Sheet 1 tables S9-S13
D=docx.Document('/mnt/user-data/uploads/5019ebe1-Data_Sheet_1.docx')
TR={8:('Spike length','SL','Spike and grain morphology'),9:('Spikelet number','SN','Spike and grain morphology'),10:('Kernels per spike','KPS','Yield and yield components'),11:('Thousand kernel weight','TKW','Yield and yield components'),12:('Spike number per plant','SNPP','Yield and yield components')}
i=0
for ti,(full,ab,cat) in TR.items():
    for row in D.tables[ti].rows[1:]:
        c=[x.text.strip() for x in row.cells]
        if not re.fullmatch(r'[1-7][ABD]',c[1]): continue
        mb=float(re.sub(r'[^\d.]','',c[2])); i+=1
        rec={"id":f"SX-T{i:04d}","name":c[0],"cls":"MTA","disease":cat,"chr":c[1],"marker":c[0],"pve":str(round(float(c[5])*100,2)) if re.match(r'^[\d.]+$',c[5]) else c[5],"stat":f"-log10(P) {c[3]}",
          "source":"SX_LIU2018SPK","grade":"B","curation":"owner-supplied Data Sheet 1 (Supplementary Tables 9-13) of Liu et al. 2018 (Front Plant Sci); Dec 2026","evidence":f"{full} ({ab}); environment {c[6]}",
          "note":f"SNP associated with {full} ({ab}) reported by Liu et al. (2018) (192 Chinese wheat lines). Position {c[1]} {c[2]} Mb (RefSeq v1.0; the study's genes carry v1.0 IDs); -log10(P) {c[3]}, MAF {c[4]}, R2 {c[5]}, environment {c[6]}"+(f"; previously reported by {c[7]}" if len(c)>7 and c[7] else "")+". Source: Supplementary Tables 9-13."}
        put(rec,c[1],round(mb,6),'RefSeq v1.0'); reps.append(rec)
nL=len(reps)
# Schulthess et al. 2017: Tables S4-S9 (markers associated with GY and a second trait)
f='/mnt/user-data/uploads/1107f280-erx214_suppl_supplementary_tables_s4_s9.xlsx'
SEC={'GY':('Grain yield','Yield and yield components'),'PH':('Plant height','Plant height'),'HD':('Heading date','Phenology'),'TGW':('Thousand grain weight','Yield and yield components'),'TW':('Test weight','Grain quality'),'GPE':('Grains per ear','Yield and yield components'),'EW':('Ear weight','Yield and yield components')}
seen={};j=0;un=0
for s,t2 in (('Table_S4','PH'),('Table_S5','HD'),('Table_S6','TGW'),('Table_S7','TW'),('Table_S8','GPE'),('Table_S9','EW')):
    d=pd.read_excel(f,s,header=None,dtype=str)
    hdr=d.index[d.iloc[:,0].eq('Marker')][0]
    for _,r in d.iloc[hdr+1:].iterrows():
        m=str(r[0]).strip()
        if m in ('nan','') or not re.fullmatch(r'[1-7][ABD]',str(r[2]).strip()): continue
        ch=str(r[2]).strip()
        for tr,eff,r2,p in (('GY',r[4],r[6],r[9]),(t2,r[5],r[7],r[10])):
            key=(m,tr)
            if key in seen: seen[key]['note']+=f" Also listed in {s}."; continue
            full,cat=SEC[tr]; j+=1
            rec={"id":f"SX-H{j:04d}","name":m,"cls":"MTA","disease":cat,"chr":ch,"start":None,"end":None,"peak":None,"ref":"RefSeq v1.0","marker":m,"pve":str(r2) if str(r2)!='nan' else "",
              "stat":f"FDR-corrected P (Wald) {p}","source":"SX_SCHULTHESS2017","grade":"C","curation":"owner-supplied Supplementary Tables S4-S9 of Schulthess et al. 2017 (JXB); Dec 2026",
              "evidence":f"{full}; marker associated with grain yield and {SEC[t2][0].lower()}; pleiotropy test H0 p(1)=p(2): {r[18]}",
              "note":f"{r[1]} marker associated with {full} ({tr}) reported by Schulthess et al. (2017); listed in {s} among markers associated with both grain yield and {SEC[t2][0].lower()} (two-dimensional scan, pleiotropy vs close linkage test p = {r[18]}). Map position {ch} {r[3]} cM (Wang et al. 2014 map); main effect {eff}; R2 (genetic variance) {r2}%; FDR-corrected Wald P {p}. "}
            pp=mpos(m,ch)
            if pp: put(rec,ch,pp[1],pp[2]); rec['note']+=f"Placed in silico from the atlas marker table ({pp[2]}; {pp[3]})."
            else: un+=1; rec['grade']='D'; rec['note']+="Marker not in the atlas marker table; awaiting in silico placement."
            seen[key]=rec; reps.append(rec)
src={"SX_LIU2018SPK":{"citation":"Liu J, Xu Z, Fan X, Zhou Q, Cao J, Wang F, Ji G, Yang L, Feng B, Wang T (2018) A Genome-Wide Association Study of Wheat Spike Related Traits in China. Frontiers in Plant Science 9:1584. https://doi.org/10.3389/fpls.2018.01584","url":"https://doi.org/10.3389/fpls.2018.01584","short":"Liu et al. (2018)"},
     "SX_SCHULTHESS2017":{"citation":"Schulthess AW, Reif JC, Ling J, Plieske J, Kollers S, Ebmeyer E, Korzun V, Argillier O, Stiewe G, Ganal MW, Röder MS, Jiang Y (2017) The roles of pleiotropy and close linkage as revealed by association mapping of yield and correlated traits of wheat (Triticum aestivum L.). Journal of Experimental Botany 68(15):4089-4101. https://doi.org/10.1093/jxb/erx214","url":"https://doi.org/10.1093/jxb/erx214","short":"Schulthess et al. (2017)"}}
json.dump({"reports":reps,"sources":src},open(W+'seed_sx15.json','w'),ensure_ascii=False,separators=(',',':'))
print('Liu 2018',nL,'| Schulthess',len(reps)-nL,'unplaced',un)
