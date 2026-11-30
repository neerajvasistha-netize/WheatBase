import openpyxl,json,collections,re
D='/tmp/claude-0/-home-claude/00583e43-a309-532b-9f1b-7957bcf4ea95/scratchpad/'
A=json.load(open(D+'tag219/atlas.json'));ids={r['id'] for r in A['reports']}
assert not any(i.startswith('WY6-') for i in ids)
wb=openpyxl.load_workbook(D+'tag219/in.xlsx',data_only=True)
rows=[r for r in wb['Supplemental Table 6'].iter_rows(min_row=3,values_only=True) if r[0]]
SRC={'Cheng':'CHENG2024NAT','Wu':'WU2025NG'}
sources={'CHENG2024NAT':{'citation':'Cheng S, Feng C, Wingen LU, Cheng H, Riche AB, Jiang M, Leverington-Waite M, Huang Z, Collier S, Orford S et al. (2024) Harnessing landrace diversity empowers wheat breeding. Nature 632:823–831. https://doi.org/10.1038/s41586-024-07682-9','url':'https://doi.org/10.1038/s41586-024-07682-9','short':'Cheng et al. (2024)'},
 'WU2025NG':{'citation':'Wu J, Ma S, Niu J, Sun W, Dong S, Zheng S, Zhao J, Liu S, Yu R, Li Y et al. (2025) Genomics-driven discovery of superior alleles and genes for yellow rust resistance in wheat. Nature Genetics 57:2017–2027. https://doi.org/10.1038/s41588-025-02259-2','url':'https://doi.org/10.1038/s41588-025-02259-2','short':'Wu et al. (2025)'}}
for k in sources: assert k not in A['sources']
nm=collections.Counter(r[0] for r in rows)
recs=[];n=0;seen=set()
for q,ch,s,e,ref,co in rows:
    au=ref.split()[0];src=SRC[au]
    s=float(s);e=float(e)
    if nm[q]>1: name=f"{q} ({ch} {s:.1f}-{e:.1f} Mb)"
    else: name=q
    key=(name,ch,s,e)
    if key in seen: continue
    seen.add(key);n+=1
    if au=='Cheng':
        note=(f"Yellow rust QTL reported by Cheng et al. (2024) (Watkins landrace collection); trial/isolate {q}. "
              f"Interval on RefSeq v2.1 as listed by Wang et al. (2026, Theor Appl Genet 139:219, Supplemental Table 6), who converted the v1.0 positions of Cheng et al. by aligning flanking sequences.")
    else:
        note=(f"Yellow rust QTL {q} reported by Wu et al. (2025). Interval on RefSeq v2.1 as listed by Wang et al. (2026, Theor Appl Genet 139:219, Supplemental Table 6).")
    if co: note+=f" Co-locates with Wang et al. (2026) integrated QTL: {co}."
    if e-s>60: note+=f" Interval {e-s:.0f} Mb: a chromosome region, not a fine-mapped locus."
    recs.append({'id':f'WY6-{n:03d}','name':name,'cls':'QTL','disease':'Stripe rust','chr':ch,'start':round(s,3),'end':round(e,3),'peak':None,'ref':'RefSeq v2.1',
      'marker':'','pve':'','stat':'','source':src,'grade':'B','curation':'auto (supplementary table of a later paper)',
      'evidence':f"Wang et al. 2026 TAG 139:219, Supplemental Table 6: {q}, {ch} {s}-{e} Mb (v2.1), {ref}",'note':note})
print(len(recs),collections.Counter(r['source'] for r in recs))
# candidate genes for Wang MEQ (green rows of Supplemental Table 8)
wb2=openpyxl.load_workbook(D+'tag219/in.xlsx')
ws=wb2[' Supplemental Table 8'];cg=collections.defaultdict(dict)
for row in ws.iter_rows(min_row=4):
    f=row[0].fill
    if f and f.fill_type and row[0].value:
        g=row[0].value;de=row[9].value;q=row[10].value
        de=re.sub(r'\s*\[UniProtKB.*?\]','',str(de or 'NA'))
        cg[q][g]=de
print({k:len(v) for k,v in cg.items()},sum(len(v) for v in cg.values()))
json.dump({'recs':recs,'sources':sources,'cg':cg},open(D+'tag219/built.json','w'))
