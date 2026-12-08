import json
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.utils import get_column_letter
rows=json.load(open('left2.json'))
AO=['Free (PMC)','Free (open access)','Paywalled','Unknown']
ORDER=["Yield and yield components","Spike and grain morphology","Grain quality","Grain colour and pigments","Pre-harvest sprouting and dormancy","Phenology","Plant height","Tillering and plant architecture","Root system architecture","Vegetation indices and phenomics","Other agronomic traits (check)"]
rows.sort(key=lambda r:(AO.index(r['access'].split(':')[0]),ORDER.index(r['group']),-(r['year'] or 0),r['title']))
F="Arial"; H=Font(name=F,bold=True,color="FFFFFF"); N=Font(name=F,size=10); L=Font(name=F,size=10,color="0563C1",underline="single")
fill=PatternFill("solid",fgColor="1F4E78"); inp=PatternFill("solid",fgColor="FFF2CC"); thin=Side(style="thin",color="BFBFBF")
wb=Workbook(); ws=wb.active; ws.title="Not yet downloaded"
hdr=["No.","Trait group","Title","Authors","Year","Journal","Mapping type","DOI","PubMed","Free full text (PMC)","Access","Downloaded?","Uploaded to atlas?","Notes"]
ws.append(hdr)
for c in ws[1]: c.font=H; c.fill=fill; c.alignment=Alignment(wrap_text=True,vertical="center")
for i,r in enumerate(rows,1):
    ws.append([i,r['group'],r['title'],r['authors'],r['year'],r['journal'],r['mtype'],r['doi'] or "",r['pmid'] or "",r['pmcid'] or "",r['access'],"","",""])
    R=ws.max_row
    for c in ws[R]: c.font=N; c.alignment=Alignment(wrap_text=c.column in(3,4,6),vertical="top")
    if r['doi']: c=ws.cell(R,8); c.hyperlink="https://doi.org/"+r['doi']; c.font=L
    if r['pmid']: c=ws.cell(R,9); c.hyperlink=f"https://pubmed.ncbi.nlm.nih.gov/{r['pmid']}/"; c.font=L
    if r['pmcid']: c=ws.cell(R,10); c.hyperlink=f"https://pmc.ncbi.nlm.nih.gov/articles/{r['pmcid']}/"; c.font=L
    for col in (12,13,14): ws.cell(R,col).fill=inp
n=ws.max_row
dv=DataValidation(type="list",formula1='"Yes,No,Not available"',allow_blank=True); ws.add_data_validation(dv); dv.add(f"L2:M{n}")
for col,w in zip(range(1,15),[6,24,70,30,7,26,18,28,10,13,22,12,12,24]): ws.column_dimensions[get_column_letter(col)].width=w
ws.freeze_panes="C2"; ws.auto_filter.ref=f"A1:N{n}"
# summary
s=wb.create_sheet("Summary"); s.append(["Trait group","Not yet downloaded","Free full text in PMC","Downloaded","Uploaded to atlas"])
for c in s[1]: c.font=H; c.fill=fill
P="'Not yet downloaded'"
for g in ORDER:
    s.append([g,f'=COUNTIF({P}!$B$2:$B${n},A{s.max_row+1})',f'=COUNTIFS({P}!$B$2:$B${n},A{s.max_row+1},{P}!$J$2:$J${n},"PMC*")',
              f'=COUNTIFS({P}!$B$2:$B${n},A{s.max_row+1},{P}!$L$2:$L${n},"Yes")',f'=COUNTIFS({P}!$B$2:$B${n},A{s.max_row+1},{P}!$M$2:$M${n},"Yes")'])
t=s.max_row+1
s.append(["Total"]+[f"=SUM({get_column_letter(c)}2:{get_column_letter(c)}{t-1})" for c in range(2,6)])
for row in s.iter_rows(min_row=2):
    for c in row: c.font=Font(name=F,size=10,bold=(row[0].row==t))
s.column_dimensions['A'].width=36
for c in "BCDE": s.column_dimensions[c].width=18
# notes
h=wb.create_sheet("How to use")
notes=["Papers from the 8 December list that still have no PDF in Downloads/WheatBase_PDFs_other_traits (checked 8 December 2026, evening): 639 of 1,961. The 1,322 papers already downloaded are removed from this list.",
"Sorted by access: free in PubMed Central first, then other open-access papers, then paywalled papers (by publisher), then unknown. Within each, by trait group and newest first.",
"Free (PMC) and Free (open access): Zotero's 'Find Available PDF' should get these without a login.",
"Paywalled: Springer, Wiley and Elsevier papers download through RGU library access (on the campus network, or with the library proxy set in Zotero Settings > General > Proxies). Others may need inter-library loan or a request to the authors.",
"Paywalled papers download only on the RGU network or VPN: run download_remaining.py (Terminal) or download_remaining_paywalled.R from the same folder.",
"How to use: click the DOI to open a paper, then set 'Downloaded?' (and later 'Uploaded to atlas?') to Yes. Only the yellow columns are for you to fill in."]
for x in notes: h.append([x])
h.column_dimensions['A'].width=130
for r_ in h.iter_rows():
    for c in r_: c.font=Font(name=F,size=10,bold=(c.row==1)); c.alignment=Alignment(wrap_text=True,vertical="top")
wb.move_sheet("How to use",-2)
wb.save("/home/claude/work/plist/WheatBase_papers_not_yet_downloaded.xlsx"); print(n-1)
