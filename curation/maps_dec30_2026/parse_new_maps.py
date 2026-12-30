"""Parse the genetic maps the owner downloaded on 30 Dec 2026 into one table (map, chr, marker, cM).
Consensus_map_2026.txt: MapChart-style, chr=1..21 in the order 1A,1B,1D,2A,2B,2D,...,7D (checked against the encoded marker names S1A_*, 1A_*).
Maccaferri et al. 2015 (Plant Biotechnol J 13:648, Table S2 'tetraploid consensus map v1'): durum SNP/SSR map, A and B genomes.
Wen et al. 2017 Table S2 (consensus map with flanking sequences) carries the same cM positions as Table S6, which an earlier module used."""
import re,sys,collections,pandas as pd
U='/mnt/user-data/uploads/Downloads/'
ORDER=[f'{n}{g}' for n in range(1,8) for g in 'ABD']
rows=[]
# 1. Consensus_map_2026.txt
ch=None
for ln in open(U+'All_Final/Consensus_map_2026.txt',encoding='utf-8',errors='replace'):
    ln=ln.rstrip('\n'); 
    m=re.match(r'^chr=(\d+)',ln)
    if m: ch=ORDER[int(m.group(1))-1]; continue
    p=ln.split('\t')
    if ch and len(p)>=3 and re.match(r'^\d+$',p[0]):
        try: rows.append(('Consensus2026',ch,p[1].strip(),float(p[2])))
        except: pass
# 2. Maccaferri 2015
x=pd.read_excel(U+'Map/pbi12288-sup-0005-tables2.xlsx',sheet_name=0,header=None).iloc[8:]
for _,r in x.iterrows():
    chn=str(r[8]).strip().upper()
    if not re.match(r'^[1-7][AB]$',chn): continue
    try: cm=float(r[9])
    except: continue
    for k in {str(r[2]).strip(),str(r[3]).strip()}:
        if k and k not in ('-','nan'): rows.append(('Maccaferri2015',chn,k,cm))
df=pd.DataFrame(rows,columns=['map','chr','marker','cM'])
df.to_csv('/home/claude/work/m30/maps_parsed.tsv',sep='\t',index=False)
print(df.groupby(['map']).size(), df.groupby('chr').size().to_dict())
