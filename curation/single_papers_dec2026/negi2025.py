"""Negi et al. 2025 Plants 14:3472 (doi 10.3390/plants14223472): Table 3 (GCaC and GMgC MTAs, WAMI panel, 2021-22 and 2022-23),
supplied by the owner on 10 Dec 2026 (negi2025_table3.txt). One record per marker per trait. Positions in Mb as given; they agree with
RefSeq v1.0 (e.g. IAAV565 652.4 Mb), so taken as v1.0 and lifted to v2.1. Replaces the 58 earlier records of this paper (seed_dx03),
which had no trait. Ref [21]/[22] = reported earlier (paper's references), PNF = potentially new finding."""
import re,json,os,sys
P='/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'; sys.path.insert(0,P); cwd=os.getcwd(); os.chdir(P); import relift as R; os.chdir(cwd)
W='/home/claude/wheatnhr-atlas/web/'
L=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'negi2025_table3.txt'),encoding='utf-8').read().splitlines()[3:]
rows=[]
for l in L:
    if l.startswith('#'): break
    t=l.split('\t')
    if len(t)>2 and re.fullmatch(r'[1-7][ABD]',t[1].strip()): rows.append(l)
    elif rows: rows[-1]+='\t'+l
TRN={'Ca':('Grain calcium (Ca)','grain calcium content (GCaC)'),'Mg':('Grain magnesium (Mg)','grain magnesium content (GMgC)')}
reps=[]
for row in rows:
    tok=[x for x in re.split(r'[\t ]+',row.replace('−','-')) if x]
    mk,ch,cm,mb=tok[0],tok[1],tok[2],float(tok[3])
    ti=next(i for i,x in enumerate(tok) if x.rstrip(',') in ('Ca','Mg') and i>3)
    effects=tok[4:ti]; j=ti; traits=[]
    while j<len(tok) and tok[j].rstrip(',') in ('Ca','Mg'): traits.append(tok[j].rstrip(',')); j+=1
    years=[];
    while j<len(tok) and re.fullmatch(r'20\d\d[–-]20\d\d,?',tok[j]): years.append(tok[j].rstrip(',')); j+=1
    ref=tok[-1]; mafs=tok[j:-1]
    for tr in traits:
        dis,full=TRN[tr]
        prev="reported earlier (paper's reference "+ref+")" if ref.startswith('[') else "potentially new finding (PNF)"
        rec={"id":f"SX-NG{len(reps)+1:03d}","name":mk,"cls":"MTA","disease":dis,"chr":ch,"start":None,"end":None,"peak":mb,"ref":"RefSeq v1.0","marker":mk,"pve":"",
             "stat":"effect "+", ".join(effects) if effects else "","source":"DX_WB_B5_0225","grade":"B","curation":"Table 3 of Negi et al. 2025 (Plants) supplied by the owner, Dec 2026",
             "evidence":f"{full}; {', '.join(years)}"+("; also associated with "+"/".join(x for x in traits if x!=tr) if len(traits)>1 else ""),
             "note":f"MTA for {full} in 105 lines of the WAMI panel (Negi et al. 2025, Table 3), year(s) {', '.join(years)}. Position {ch} {cm} cM and {mb} Mb (RefSeq v1.0); "
                    +(f"allele effect {', '.join(effects)}; " if effects else "")+f"MAF {', '.join(mafs)}; {prev}."}
        res=R.L.lift(ch,mb,mb,R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
        if 'start' in res: o['peak']=res['start']
        rec['asm']={'RefSeq v1.0':{'chr':ch,'flag':'as_reported','peak':mb},'RefSeq v2.1':o}
        reps.append(rec)
json.dump({"reports":reps,"sources":{}},open(W+'seed_sx29.json','w'),ensure_ascii=False,separators=(',',':'))
import collections; print(len(rows),'markers',len(reps),'records',collections.Counter(r['disease'] for r in reps))
for r in reps:
    if r['name'] in ('Kukri_c11327_977','wsnp_Ex_c2718_5038582','wsnp_Ex_c34597_42879718','Tdurum_contig28802_213'): print(r['name'],r['disease'],r['stat'],'|',r['evidence'],'|',r['note'][-90:])
