"""Srinivasa J (Jayasudha) et al. 2014 TAG 127:1643-1651 (doi 10.1007/s00122-014-2327-6), owner's 'Jayasudha et al. 2014'.
QTL table supplied by the owner (srinivasa2014_table.tsv, 10 Dec 2026): one record per QTL; statistics from the 'Mean over all Env.'
row, every environment listed in the note. Flanking DArT/SNP markers placed from the atlas marker table on the QTL's chromosome; a
marker aligned to another chromosome is not used; markers more than 30 Mb apart leave the QTL unplaced."""
import json,gzip,os,sys,re,collections
P='/home/claude/wheatnhr-atlas/curation/pangenome_anchors_dec2026'; sys.path.insert(0,P); cwd=os.getcwd(); os.chdir(P); import relift as R; os.chdir(cwd)
W='/home/claude/wheatnhr-atlas/web/'
M=json.load(gzip.open('/home/claude/wheatnhr-atlas/data/markerpos_all.json.gz','rt'))
rows=[l.rstrip('\n').split('\t') for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'srinivasa2014_table.tsv'),encoding='utf-8')][1:]
G=collections.OrderedDict()
for r in rows:
    if len(r)<13: continue
    G.setdefault(r[1],[]).append(r)
reps=[]
for q,L in G.items():
    r0=L[0]; tr,ch,cm,ci,fl,dirn,qlod,qr2=r0[0],r0[2],r0[3],r0[4],r0[5],r0[6],r0[7],r0[8]
    mean=[r for r in L if r[9].startswith('Mean')]; m=mean[0] if mean else max(L,key=lambda r:float(r[10]))
    envs=[r for r in L if not r[9].startswith('Mean')]
    el,dis=('zinc','Grain zinc (Zn)') if tr=='Zn' else ('iron','Grain iron (Fe)')
    mks=[x.strip() for x in fl.split(',')]
    rec={"id":f"SX-SR{len(reps)+1:03d}","name":q,"cls":"QTL","disease":dis,"chr":ch,"start":None,"end":None,"peak":None,"ref":"RefSeq v1.0","marker":" - ".join(mks),
         "pve":m[11],"stat":f"LOD {m[10]}","source":"SX_SRINIVASA2014","grade":"B","curation":"QTL table of Srinivasa et al. 2014 (TAG) supplied by the owner, Dec 2026",
         "evidence":f"Grain {el} concentration; detected in {len(envs)} of 7 environments"+("; mean over all environments" if mean else ""),
         "note":f"QTL for grain {el} concentration in the Triticum spelta x T. aestivum (HUW 234) RIL population (Srinivasa et al. 2014). Map position {ch} {cm} cM, CI {ci} cM; flanking markers {', '.join(mks)}; increasing allele from {dirn}. "
                f"{'Mean over all environments' if mean else 'Strongest environment ('+m[9]+')'}: LOD {m[10]}, R2 {m[11]}%, additive {m[12]}. QEI LOD {qlod}, QEI R2 {qr2}. Environments: "+"; ".join(f"{r[9]} LOD {r[10]}, R2 {r[11]}%" for r in envs)+". "}
    if q.startswith('Zn.'): rec['note']+="Name as printed in the table (QZn prefix missing). "
    pos=[];used=[];bad=[]
    for mk in mks:
        k=mk.split('|')[0]; Lm=[x for x in M.get(k,[]) if x[2]=='RefSeq v1.0']
        S=[x for x in Lm if x[0]==ch]
        if S: pos.append(S[0][1]); used.append(f"{mk} {S[0][1]:.3f} Mb ({S[0][3]})")
        elif Lm: bad.append(f"{mk} aligns to {Lm[0][0]}")
    if bad: rec['note']+="Not used for placement: "+"; ".join(bad)+". "
    if pos and (max(pos)-min(pos))<=30:
        s,e=min(pos),max(pos); a={'chr':ch,'flag':'as_reported'}
        if s==e: rec['peak']=s; a['peak']=s
        else: rec['start'],rec['end']=s,e; a['start'],a['end']=s,e
        res=R.L.lift(ch,s,e,R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
        if 'start' in res:
            if s==e: o['peak']=res['start']
            else: o['start'],o['end']=res['start'],res['end']
        rec['asm']={'RefSeq v1.0':a,'RefSeq v2.1':o}
        rec['note']+="Placed from the flanking markers in the atlas marker table (RefSeq v1.0): "+"; ".join(used)+"."
    else:
        rec['grade']='D'; rec['note']+=("Flanking markers more than 30 Mb apart ("+"; ".join(used)+"); " if len(pos)>1 else "")+"awaiting placement."
    reps.append(rec)
src={"SX_SRINIVASA2014":{"citation":"Srinivasa J, Arun B, Mishra VK, Singh GP, Velu G, Babu R, Vasistha NK, Joshi AK (2014) Zinc and iron concentration QTL mapped in a Triticum spelta × T. aestivum cross. Theoretical and Applied Genetics 127:1643-1651. https://doi.org/10.1007/s00122-014-2327-6","url":"https://doi.org/10.1007/s00122-014-2327-6","short":"Srinivasa et al. (2014)"}}
json.dump({"reports":reps,"sources":src},open(W+'seed_sx28.json','w'),ensure_ascii=False,separators=(',',':'))
for r in reps: print(r['name'],r['chr'],r['grade'],r.get('peak'),r.get('start'),r.get('end'),r['pve'])
