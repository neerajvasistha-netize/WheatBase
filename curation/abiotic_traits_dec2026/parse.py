import openpyxl,re,json,collections
A='/home/claude/work/abio/arc/';U='/mnt/user-data/uploads/'
WB={}
def rows(f,s):
    if f not in WB: WB[f]=openpyxl.load_workbook(f,read_only=True)
    wb=WB[f];c=[x for x in wb.sheetnames if x==s]+[x for x in wb.sheetnames if x.startswith(s)]+[x for x in wb.sheetnames if x.startswith('Earlier '+s)];nm=c[0]
    ws=wb[nm];it=ws.iter_rows(values_only=True)
    h=[str(x).strip() if x is not None else '' for x in next(it)];out=[]
    for r in it:
        if not any(c not in (None,'') for c in r): continue
        d={};[d.__setitem__(h[i] if h[i] not in d else h[i]+'#2',r[i]) for i in range(min(len(h),len(r)))]
        out.append(d)
    return out
def num(x):
    if x is None: return None
    if isinstance(x,(int,float)): return float(x)
    s=str(x).replace(',','').replace('−','-').strip()
    m=re.match(r'^-?\d+(\.\d+)?([eE][-+]?\d+)?$',s)
    return float(s) if m else None
def rng(x):
    """'3.11–4.95' -> max as string kept; return text"""
    return None if x is None else str(x).strip()
R=[]
def add(**k):
    for a in ['trait','ctx','name','cls','chr','bp','bp2','mb','mb2','cm','cm2','marker','lod','pve','p','cand','ref','doi','note','study','asm','src','sheet']:
        k.setdefault(a,None)
    R.append(k)
M=A+'Wheat_mapping_MASTER.xlsx'
# 1 upload Mapping records
for d in rows(U+'a94c46ec-Wheat_Abiotic_PDF_Mapping_Updated.xlsx','Mapping records'):
    add(sheet='Mapping records',trait=d.get('Trait code'),ctx=d.get('Stress'),name=d.get('QTL or QTN'),cls='QTN' if str(d.get('QTL or QTN') or '').startswith('Q.') and False else None,
        chr=d.get('Chromosome'),bp=num(d.get('Physical position bp')),cm=num(d.get('Genetic position cM')),
        marker=', '.join(str(x) for x in [d.get('Associated marker'),d.get('Left marker'),d.get('Right marker')] if x),
        lod=rng(d.get('LOD')),pve=rng(d.get('PVE or R2 %')),cand=d.get('Candidate gene'),ref=d.get('Reference'),doi=d.get('DOI URL'),
        note=' '.join(str(x) for x in [d.get('Allele') and 'allele '+str(d.get('Allele')),d.get('Source and notes'),d.get('PDF page') and 'PDF p. '+str(d.get('PDF page'))] if x))
# 2 Batch 3 mapping
for d in rows(A+'Wheat_mapping_57_sources_updated.xlsx','Batch 3 mapping'):
    add(sheet='Batch 3 mapping',trait=d.get('Trait'),ctx=d.get('Trait category'),name=d.get('Locus'),cls=d.get('Type'),chr=d.get('Chromosome'),
        bp=num(d.get('Physical position (bp)')),cm=num(d.get('Genetic position (cM)')),marker=d.get('Marker(s)'),lod=rng(d.get('LOD')),pve=rng(d.get('PVE (%)')),
        p=rng(d.get('P value')),cand=d.get('Candidate gene'),ref=d.get('Reference'),doi=d.get('DOI'),note=' '.join(str(x) for x in [d.get('Evidence / notes'),d.get('Table context')] if x))
# 3 PHS markers (Begum)
for d in rows(M,'Batch 4 PHS markers'):
    add(sheet='PHS markers',trait=d.get('Trait description'),name=d.get('QTL'),cls='MTA',chr=d.get('Chromosome'),mb=num(d.get('Position (Mb)')),marker=d.get('Associated marker'),p=d.get('-log P') and '-log10(p) '+str(d.get('-log P')),ref=d.get('Reference'))
for d in rows(M,'Batch 4 winter markers'):
    add(sheet='Winter markers',trait=d.get('Trait description'),name=d.get('Marker or gene'),cls='MTA',chr=d.get('Chromosome'),cm=num(d.get('Genetic position (cM)')),marker=d.get('Marker or gene'),pve=d.get('Genotypic variance (%)'),p=d.get('P value') and 'P = '+str(d.get('P value')),ref=d.get('Reference'),note='allele substitution effect '+str(d.get('Allele substitution effect')))
# 4 biotic
for d in rows(A+'Wheat_mapping_database_Amalova2026.xlsx','Biotic stress MTAs'):
    if not d.get('SNP'): continue
    add(sheet='Biotic MTAs',trait=d.get('Trait'),name=d.get('SNP'),cls='MTA',chr=d.get('Chromosome'),bp=num(d.get('Position')),marker=d.get('SNP'),pve=d.get('Phenotypic variance explained (%)'),p=d.get('P_value') and 'P = %.2e'%num(d.get('P_value')) if num(d.get('P_value')) else None,ref=d.get('Study reference'),note=f"{d.get('Location') or ''} {d.get('Year ') or ''}; favourable allele {d.get('Favorable allele')}; SNP effect {d.get('SNP Effect')}")
# 5 Cao
for d in rows(A+'Wheat_mapping_12_papers.xlsx','Cao QTLs'):
    add(sheet='Cao',trait=d.get('Trait description'),name=d.get('QTL'),cls='QTL',chr=d.get('Chromosome'),marker=d.get('Nearest marker'),lod=d.get('LOD'),pve=d.get('PVE %'),ref=d.get('Study reference'),note='additive effect '+str(d.get('Additive effect')))
# 6 Cold root
for d in rows(M,'Earlier Cold root QTLs'):
    pi=str(d.get('Physical Interval (Mb)') or '');m=re.findall(r'[\d.]+',pi)
    add(sheet='Cold root',trait=d.get('Trait description') or d.get('Trait'),ctx='Cold',name=d.get('QTL'),cls='QTL',chr=d.get('Chr.'),mb=num(m[0]) if m else None,mb2=num(m[-1]) if m else None,marker=d.get('Peak Marker'),lod=d.get('LOD'),pve=d.get('PVE (%)'),ref=d.get('Study reference'),note=f"environment {d.get('Env')}; genetic interval {d.get('Genetic Interval (cM)')} cM; additive {d.get('Add')}")
# 7 Colored wheat
for d in rows(M,'Earlier Colored wheat QTLs'):
    add(sheet='Colored',trait=d.get('Trait description'),name=d.get('QTL'),cls='MTA',chr=d.get('Chromosome'),mb=num(d.get('Start (Mb)')),mb2=num(d.get('End (Mb)')),asm='CS-IAAS',pve=f"{d.get('PVE min (%)')}-{d.get('PVE max (%)')}",ref=d.get('Study reference'),note=f"{d.get('Significant SNP count')} significant SNPs; genome {d.get('Genome')}"+(f"; prior: {d.get('Prior reference as reported')}" if d.get('Prior reference as reported') else ''))
# 8 Drought GWAS (Mourad)
for d in rows(M,'Earlier Drought GWAS'):
    add(sheet='Drought GWAS',trait=d.get('Trait description'),ctx='Drought' if 'drought' in str(d.get('Treatment')).lower() else None,name=d.get('SNP'),cls='MTA',chr=d.get('CHROM'),bp=num(d.get('POS')),marker=d.get('SNP'),p=num(d.get('P-value')) and 'P = %.2e'%num(d.get('P-value')),cand=d.get('Candidate gene'),ref=d.get('Study reference'),note=f"treatment {d.get('Treatment')}; model {d.get('GWAS model')}; effect {d.get('Effect')}")
# 9 Durum GWAS MTAs (Maccaferri)
for d in rows(M,'Earlier Durum GWAS MTAs'):
    add(sheet='Durum GWAS',trait=d.get('Trait description'),name=d.get('Most associated marker'),cls='MTA',chr=d.get('Chr'),cm=num(d.get('Position (cM)')),cm2=None,marker=d.get('Most associated marker'),pve=d.get('R2 (%)') and '%.1f'%num(d.get('R2 (%)')),p=num(d.get('P-value')) and 'P = %g'%num(d.get('P-value')),ref=d.get('Reference'),note=f"durum wheat; interval {d.get('Interval left (cM)')}-{d.get('Interval right (cM)')} cM (consensus map); {d.get('Significant SNP count')} significant SNPs")
for d in rows(M,'Earlier Durum linkage QTLs'):
    ci=str(d.get('CI left-peak-right (cM)') or '');m=re.findall(r'[\d.]+',ci)
    add(sheet='Durum linkage',trait=d.get('Trait description'),name=d.get('QTL'),cls='QTL',chr=d.get('Chr'),cm=num(m[1]) if len(m)>1 else None,marker=d.get('Marker'),lod=d.get('LOD'),pve=d.get('R2 (%)'),ref=d.get('Reference'),note=f"durum wheat; population {d.get('Population')}; CI {ci} cM; additive {d.get('Additive effect')}")
# 10 Frost (Yu)
for d in rows(M,'Earlier Frost QTLs'):
    m=re.findall(r'[\d.]+',str(d.get('Physical location(Mb)') or ''))
    idx=[k for k in ['Visual estimation','BLUE band','RED band','NDVI','GNDVI'] if d.get(k)]
    add(sheet='Frost',trait='Frost tolerance',ctx='Cold',name=d.get('QTL by GWAS'),cls='MTA',chr=d.get('Chr'),mb=num(m[0]) if m else None,mb2=num(m[-1]) if m else None,asm='RefSeq v2.1',pve=d.get('PVE (%)') and '%.2f'%num(d.get('PVE (%)')),ref=d.get('Reference'),note=f"traits: {', '.join(idx)}"+(f"; known QTL {d.get('Known QTL')}" if d.get('Known QTL') else '')+(f"; known gene {d.get('Known Gene')}" if d.get('Known Gene') else ''))
# 11 Amalova GWAS QTLs + QTNs
stable={d['QTL'] for d in rows(M,'Earlier Stable QTLs') if d.get('QTL')}
for d in rows(M,'Earlier GWAS QTLs'):
    add(sheet='Amalova QTL',trait=d.get('Trait description'),name=d.get('QTL'),cls='MTA',chr=d.get('Chr'),bp=num(d.get('Interval start')),bp2=num(d.get('Interval end')),marker=d.get('SNP'),p=num(d.get('P-value')) and 'P = %.2e'%num(d.get('P-value')),asm='RefSeq v2.1',ref=d.get('Reference'),note=f"peak SNP {d.get('SNP')} at {d.get('Position (bp)')} bp; FDR {d.get('FDR')}; effect {d.get('Effect')}; detected in {d.get('Env')} environment/model sets"+('; stable QTL (Table S7)' if d.get('QTL') in stable else ''))
for d in rows(M,'Earlier GWAS QTNs'):
    add(sheet='Amalova QTN',trait=d.get('Trait description'),name=f"{d.get('Trait')} {d.get('SNP')}",cls='QTN',chr=d.get('Chr'),bp=num(d.get('Position (bp)')),marker=d.get('SNP'),p=num(d.get('P-value')) and 'P = %.2e'%num(d.get('P-value')),asm='RefSeq v2.1',ref=d.get('Reference'),note=f"FDR {d.get('FDR')}; effect {d.get('Effect')}; detected in {d.get('Env')} environment/model sets")
# 12 Grain protein (Kale)
for d in rows(M,'Earlier Grain protein GWAS'):
    add(sheet='Kale GPC',trait=d.get('Trait description'),name=d.get('Marker'),cls='MTA',chr=d.get('chr'),bp=num(d.get('position')),marker=d.get('Marker'),p=d.get('P-value') and 'P = '+str(d.get('P-value')),ref=d.get('Study reference'),note=f"panel {d.get('Panel')}; mapping quality {d.get('Mapping quality')}; MAF {d.get('MAF')}")
# 13 Hussain S3
for d in rows(A+'Hussain2026_supplement_extracted.xlsx','Hussain S3 MTAs'):
    add(sheet='Hussain',trait=d.get('Trait description'),name=d.get('Associated marker'),cls='MTA',chr=d.get('Chromosome'),bp=num(d.get('Reported position (bp)')),marker=d.get('Associated marker'),p=d.get('P-value') and 'P = '+str(d.get('P-value')),cand=str(d.get('Gene ID') or '').strip(),ref=d.get('Reference'),doi=d.get('DOI'),note=f"MAF {d.get('MAF')}; FDR-adjusted P {d.get('FDR-adjusted P')}")
# 14 New mapping records
for d in rows(A+'Wheat_mapping_40_sources_updated.xlsx','New mapping records'):
    u=str(d.get('Unit') or '').lower();pos=num(d.get('Position'))
    add(sheet='New mapping',trait=d.get('Trait description'),study=d.get('Study'),name=d.get('Locus'),chr=d.get('Chromosome'),bp=pos if u=='bp' else None,mb=pos if u=='mb' else None,cm=pos if u=='cm' else None,marker=d.get('Marker or interval'),lod=d.get('LOD'),pve=d.get('PVE or reported R² %'),p=d.get('P-value') and 'P = '+str(d.get('P-value')),ref=d.get('Full reference'),doi=d.get('DOI URL'),note=' '.join(str(x) for x in [d.get('Other reported information'),d.get('Source table')] if x))
# 15 RGA tag markers
for d in rows(M,'Earlier RGA tag markers'):
    add(sheet='RGA',trait=d.get('Trait description'),name=d.get('Marker'),cls='MTA',chr=d.get('Chr'),cm=num(d.get('Position (cM)')),marker=d.get('Marker'),pve=d.get('R2 (%)'),ref=d.get('Reference'),note=f"durum wheat; allelic effect {d.get('Allelic effect')}")
# 16 Rainfed (Rustamova Gurbanova)
for d in rows(M,'Rainfed S3'):
    add(sheet='Rainfed',trait=d.get('Trait description'),ctx='Drought',name=d.get('Marker'),cls='MTA',chr=d.get('Chr'),bp=num(d.get('pos')),marker=d.get('Marker'),pve=d.get('Explained_Var') and '%.1f'%num(d.get('Explained_Var')),p=num(d.get('ProbF')) and 'P = %.2e'%num(d.get('ProbF')),ref=d.get('Reference'),note=f"rainfed trial; FDR P {d.get('FDR_P')}; {d.get('Evidence') or ''}")
# 17 Rustamova supplementary (Leon)
for d in rows(A+'Wheat_mapping_60_sources_Rustamova_supplement.xlsx','Rustamova supplementary MTAs'):
    add(sheet='Rustamova',trait=d.get('Trait description'),name=f"{d.get('Trait')} {d.get('Marker')}",cls='MTA',chr=d.get('Chr'),bp=num(d.get('pos')),marker=d.get('Marker'),pve=d.get('Explained_Var') and '%.1f'%num(d.get('Explained_Var')),p=num(d.get('ProbF')) and 'P = %.2e'%num(d.get('ProbF')),ref=d.get('Reference'),note=f"FDR P {d.get('FDR_P')}; peak marker {d.get('Peak marker name (matched by trait and code)')}")
# 18 Schierenbeck
for d in rows(M,'Earlier Schierenbeck S3 MTAs') if False else rows(M,'Schierenbeck S3 MTAs'):
    add(sheet='Schierenbeck',trait=d.get('Trait description'),name=f"{d.get('Trait/environment')} {d.get('Marker')}",cls='MTA',chr=d.get('Chromosome'),bp=num(d.get('Position (bp)')),marker=d.get('Marker'),pve=d.get('R² (%)'),lod=d.get('LOD (source label)'),cand=d.get('Candidate gene ID'),ref=d.get('Reference'),note=f"condition {d.get('Condition')}; {d.get('Year/BLUE')}; effect {d.get('Effect')}; {d.get('Reference genome')}")
# 19 Sugar (Gaur)
for d in rows(M,'Earlier Sugar QTN positions'):
    add(sheet='Gaur',trait=d.get('Trait description'),name=f"{d.get('QTLs') or ''} {d.get('MTA')}".strip(),cls='MTA',chr=d.get('Chromosome'),bp=num(d.get('IWGSC_v1 (bp)')),cm=num(d.get('Consesuous (cM)')),marker=d.get('MTA'),cand=d.get('IWGSC ID'),ref=d.get('Study reference'),note=f"dataset {d.get('Traits (Dataset)')}; consensus position {d.get('Consesuous (cM)')} cM")
# 20 Wang PHS QTLs (with KASP positions)
kasp={d['QTL']:num(d.get('Position encoded in ID (bp)')) for d in rows(A+'Wheat_mapping_60_sources_Rustamova_supplement.xlsx','Wang KASP markers')}
for d in rows(A+'Wheat_mapping_12_papers.xlsx','Wang QTLs'):
    add(sheet='Wang',trait=d.get('Trait description'),name=d.get('QTL'),cls='QTL',chr=d.get('Chromosome (as printed)'),mb=num(d.get('Left marker Mb')),mb2=num(d.get('Right marker Mb')),asm='RefSeq v2.1',lod=d.get('LOD'),pve=d.get('PVE %'),ref=d.get('Study reference'),note=f"environment {d.get('Environment')}; {d.get('Start cM')}-{d.get('End cM')} cM; additive {d.get('Additive effect')}"+(f"; KASP marker at {int(kasp[d['QTL']])} bp" if kasp.get(d.get('QTL')) else ''))
for d in rows(A+'Wheat_mapping_60_sources_Rustamova_supplement.xlsx','Wang literature QTLs'):
    if str(d.get('QTL') or '').startswith('MQTL'): continue
    add(sheet='Wang lit',trait=d.get('Trait description'),name=d.get('QTL'),cls='QTL',chr=d.get('Chromosome'),mb=num(d.get('Physical start (Mb)')),mb2=num(d.get('Physical end (Mb)')),asm='RefSeq v2.1',marker=d.get('Nearby marker'),ref=str(d.get('Original reference as cited') or '').split('] ',1)[-1],note=f"as compiled by {str(d.get('Secondary source'))[:60]}")
# 21 Waterlogging, Zeng
for d in rows(M,'Earlier Waterlogging MTAs'):
    add(sheet='Waterlogging',trait=d.get('Trait description'),name=d.get('Marker'),cls='MTA',chr=d.get('Chromosome'),mb=num(d.get('Physical position (Mb)')),marker=d.get('Marker'),pve=d.get('R² (reported)'),p=d.get('P-value') and 'P = '+str(d.get('P-value')),ref=d.get('Study reference'),note=f"additive {d.get('Additive effect')}; MAF {d.get('MAF')}")
zpos={}
for d in rows(M,'Zeng MTAs'):
    add(sheet='Zeng',trait=d.get('Trait description'),name=d.get('Marker'),cls='MTA',chr=d.get('Chromosome'),bp=num(d.get('Physical position (bp)')),marker=d.get('Marker'),pve=d.get('Individual R² (%)'),p=d.get('-log10(P)') and '-log10(p) '+str(d.get('-log10(P)')),ref=d.get('Study reference'),note=f"joint 4-marker PVE {d.get('Joint PVE %')}%")
json.dump(R,open('/home/claude/work/abio/raw.json','w'),default=str)
c=collections.Counter(r['sheet'] for r in R);print(c,len(R))
