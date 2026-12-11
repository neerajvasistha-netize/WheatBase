import json,re,collections,unicodedata
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter
K=json.load(open('candidates.json'))
K.sort(key=lambda k:(k['category'],k['trait'],-(k['year'] or 0),k['title']))
wb=Workbook(); ws=wb.active; ws.title='Papers to add'
F=Font(name='Arial',size=10); B=Font(name='Arial',size=10,bold=True,color='FFFFFF'); L=Font(name='Arial',size=10,color='0563C1',underline='single')
hdr=['No.','Category','Trait group','Year','First author','Authors','Title','Journal','Cited by (Crossref)','DOI','Link','Check note','Status (fill in)']
ws.append(hdr)
for c in ws[1]: c.font=B; c.fill=PatternFill('solid',fgColor='2F5233'); c.alignment=Alignment(wrap_text=True,vertical='center')
for i,k in enumerate(K,1):
    au=k['authors'] or []; fa=au[0] if au else ''
    ws.append([i,k['category'],k['trait'],k['year'],fa,'; '.join(au[:12])+(' et al.' if len(au)>12 else ''),re.sub(r'\s+',' ',k['title']),k['journal'] or '',k['cited_by'],k['doi'],'https://doi.org/'+k['doi'],k['flag'],''])
    r=ws.max_row
    for c in ws[r]: c.font=F; c.alignment=Alignment(wrap_text=c.column in (6,7,12),vertical='top')
    c=ws.cell(r,11); c.hyperlink='https://doi.org/'+k['doi']; c.font=L
for j,w in enumerate([6,14,22,7,20,40,70,30,10,32,36,30,16],1): ws.column_dimensions[get_column_letter(j)].width=w
ws.freeze_panes='A2'; ws.auto_filter.ref=f"A1:M{ws.max_row}"
s=wb.create_sheet('Summary'); s.append(['Category','Trait group','Papers'])
for c in s[1]: c.font=B; c.fill=PatternFill('solid',fgColor='2F5233')
for (a,b),n in sorted(collections.Counter((k['category'],k['trait']) for k in K).items()): s.append([a,b,n])
s.append([]); s.append(['Total','',len(K)])
for row in s.iter_rows(min_row=2):
    for c in row: c.font=F
s.column_dimensions['A'].width=16; s.column_dimensions['B'].width=48; s.column_dimensions['C'].width=10
n=wb.create_sheet('How this list was made')
for line in ["Source: Crossref (api.crossref.org), searched 11 Dec 2026 with 45 queries (wheat QTL mapping, GWAS, QTN, association mapping, fine mapping, map-based cloning, BSA/BSR-seq/QTL-seq, and trait-specific QTL queries for rusts, powdery mildew, FHB, spot blotch, tan spot, Septoria, yield, grain weight, height, heading, drought, heat, salinity, quality, Zn/Fe, roots, spikes, pre-harvest sprouting, NUE, protein, aphid, Hessian fly), each for 2000-2015, 2016-2020 and 2021-2026, up to 1,000 records per search; 73,828 records retrieved.",
 "Kept: journal articles from 2000 onward whose title names wheat (bread, durum, spelt, Ae. tauschii) and a mapping approach (QTL, QTN, GWAS, association mapping, marker-trait association, fine mapping, map-based or positional cloning, molecular/genetic mapping, BSA, BSR-seq, QTL-seq, linkage, loci/genomic regions associated with a trait).",
 "Removed: reviews, meta-QTL and meta-analyses, genomic selection/prediction without QTL or GWAS, errata, chapters; papers already in WheatBase (DOI of a source with records, the papers list in seed_ab01, or the curation screening lists in the repository) and papers whose title matches an atlas source.",
 "Category and trait group are assigned from the title by keywords and may need correction. 'Check note' marks titles that may not report wheat loci (pathogen population, expression, diversity or map-only studies).",
 "Not covered: papers without a Crossref DOI (many Indian and Chinese national journals), papers whose title does not name wheat or the mapping method, and databases other than Crossref (Web of Science, Scopus, CNKI, Google Scholar). Retraction status was not checked for this list.",
 "Fill the 'Status (fill in)' column as papers are screened (e.g. to add, added, not relevant, no supplementary data)."]:
    n.append([line])
n.column_dimensions['A'].width=150
for row in n.iter_rows():
    for c in row: c.font=F; c.alignment=Alignment(wrap_text=True,vertical='top')
wb.save('WheatBase_papers_to_add_QTL_GWAS_gene_mapping.xlsx')
# BibTeX
def asc(s): return unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode()
def esc(s): return re.sub(r'([&%$#_])',r'\\\1',re.sub(r'\s+',' ',s)).replace('{','\\{').replace('}','\\}')
seen=collections.Counter(); out=[]
for k in K:
    au=k['authors'] or ['Anon']; sur=asc(au[0].split()[-1] if au[0] else 'Anon'); sur=re.sub(r'[^A-Za-z]','',sur) or 'Anon'
    key=f"{sur}{k['year']}"; seen[key]+=1; key+=('' if seen[key]==1 else chr(96+seen[key]))
    out.append("@article{"+key+",\n  author = {"+esc(' and '.join(au))+"},\n  title = {"+esc(k['title'])+"},\n  journal = {"+esc(k['journal'] or '')+"},\n  year = {"+str(k['year'])+"},\n  doi = {"+k['doi']+"},\n  url = {https://doi.org/"+k['doi']+"},\n  note = {"+esc(k['category']+'; '+k['trait']+('; '+k['flag'] if k['flag'] else ''))+"}\n}\n")
open('WheatBase_papers_to_add_QTL_GWAS_gene_mapping.bib','w',encoding='utf-8').write('\n'.join(out))
print(len(K),ws.max_row)
