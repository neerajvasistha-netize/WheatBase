"""Collect marker -> RefSeq v1.0 chromosome/bp from supplementary tables in the owner's Downloads/Map:
 - File_D__WM-800 (sheet D1, SNP map: physical position Alaux 2018 = IWGSC RefSeq v1.0), 27,008 SNPs
 - 41598_2017_4028_MOESM2 (Table S3: genetic map of the 35K/660K Axiom markers with physical positions in genome assembly)
 - Table 1.XLSX sheet S2 (QTL hotspot flanking markers with bp in Chinese Spring)
Writes marker_positions_tables_refseq.tsv.gz (marker, chr, start, end, source). Usage: python3 -I build_tables.py <Map_dir>"""
import sys,gzip,re,openpyxl,xlrd,collections
M=sys.argv[1];out={}
def add(m,ch,s,e,src):
    ch=str(ch).replace('Chr','').replace('chr','').upper()
    if not m or not re.fullmatch(r'[1-7][ABD]',ch): return
    out.setdefault(str(m).strip().lower(),(ch,int(float(s)),int(float(e)),src))
ws=openpyxl.load_workbook(M+'/File_D__WM-800__HBs__HTs___singular_SNPs.xlsx',read_only=True)['D1. WM800 SNP map']
for i,r in enumerate(ws.iter_rows(values_only=True)):
    if i>=3 and r[1] and r[2] and r[3]:
        try: add(r[1],r[2],r[3],r[3],'WM-800 SNP map (Alaux 2018 RefSeq v1.0)')
        except: pass
n1=len(out)
wb=xlrd.open_workbook(M+'/41598_2017_4028_MOESM2_ESM.xls')
for si in (1,2):
    s=wb.sheet_by_index(si)
    for r in range(3,s.nrows):
        v=s.row_values(r)
        try:
            if v[0] and v[4] and v[5] not in ('',None): add(v[0],v[4],min(float(v[5]),float(v[6])),max(float(v[5]),float(v[6])),'Sci Rep 2017 Table S3 physical position')
        except: pass
n2=len(out)
ws=openpyxl.load_workbook(M+'/Table 1.XLSX',read_only=True)['Table S2']
for i,r in enumerate(ws.iter_rows(values_only=True)):
    if i>=2 and r[1]:
        for m,bp in ((r[3],r[5]),(r[6],r[8])):
            try: add(m,r[1],bp,bp,'QTL hotspot flanking marker (bp CS)')
            except: pass
print('WM-800',n1,'+ Sci Rep',n2-n1,'+ hotspot',len(out)-n2)
with gzip.open('curation/marker_tables_dec2026/marker_positions_tables_refseq.tsv.gz','wt') as f:
    f.write('marker\tchr\tstart\tend\tsource\n')
    for k,v in out.items(): f.write(f'{k}\t{v[0]}\t{v[1]}\t{v[2]}\t{v[3]}\n')
# agreement with the 660K table (Sun 2020, RefSeq v1.0) for AX- markers
ax={}
for i,l in enumerate(open(M+'/PBI-18-1354-s005.txt')):
    a=l.split()
    if i and len(a)>=3: ax[a[0].lower()]=(a[1].replace('chr',''),int(a[2]))
for src in sorted({v[3] for v in out.values()}):
    n=ok=0
    for k,v in out.items():
        if v[3]==src and k in ax:
            n+=1;ok+= (ax[k][0]==v[0] and abs(ax[k][1]-v[1])<50000)
    print(src,'AX in 660K:',n,'same position:',ok)
