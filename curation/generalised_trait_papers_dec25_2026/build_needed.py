import json,re,pickle,collections,sys
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment
from openpyxl.utils import get_column_letter
OUT=sys.argv[1]
rec=pickle.load(open('gen_rec.pkl','rb')); info=pickle.load(open('info.pkl','rb'))
GEN=re.compile(r'agronomic / complex|yield-related trait|grain & flour quality|mineral / heavy metal|spike & grain morphology|specific trait not|not stated|not given|placeholder',re.I)
JUNK=re.compile(r'^(table|annex|figure|fig\.?|supplement)|qtlnetwork|subpanel|^constant_|p[ .]?value|^fdr$|family protein|myb protein|environments?:|appeared after|nonredundant|markers allocated|seri/babax|^\d',re.I)
def kind(w):
    w=(w or '').strip()
    if not w: return 'no trait wording stored'
    if GEN.search(w): return 'only a generic placeholder is stored'
    if JUNK.search(w): return 'stored text is a table or parsing artefact'
    if not re.search(r'[a-z]{4,}',w.replace('_',' ')): return 'abbreviation only'
    return 'usable wording'
for r in rec: r['kind']=kind(r['rt'])
print(collections.Counter(r['kind'] for r in rec))
P=collections.defaultdict(lambda:{'need':collections.Counter(),'ok':0,'cls':collections.Counter(),'reasons':collections.Counter(),'abbr':collections.Counter(),'ph':collections.Counter(),'srcs':set(),'okw':collections.Counter()})
def pkey(I): return ('doi:'+I['doi'].lower()) if I['doi'] else 'src:'+I['key']
for r in rec:
    I=info[r['src']]; p=P[pkey(I)]; p['I']=I; p['srcs'].add(r['src'])
    if r['kind']=='usable wording': p['ok']+=1; p['okw'][r['rt']]+=1
    else:
        p['need'][r['cls']]+=1; p['reasons'][r['kind']]+=1
        if r['kind']=='abbreviation only': p['abbr'][r['rt']]+=1
        if r['kind']=='only a generic placeholder is stored':
            m=re.search(r'trait as reported: (.+)',r['ev']); p['ph'][(m.group(1) if m else r['rt'])[:40].split(';')[0]]+=1
need={k:v for k,v in P.items() if sum(v['need'].values())>0 and v['I']['pub']!='Personal communication / unpublished'}
print('papers with any record in the 5 classes',len(P),'papers needed',len(need),'unresolved records',sum(sum(v['need'].values()) for v in need.values()))
order=['Springer Nature','Wiley','Elsevier','Frontiers','MDPI','APS (American Phytopathological Society)','PLOS','Oxford University Press','Canadian Science Publishing']
def po(p): return order.index(p) if p in order else (len(order) if p!='Publisher not identified' else len(order)+1)
rows=[]
for pk,v in need.items():
    I=v['I']; n=sum(v['need'].values())
    rows.append([I['pub'],I['imprint'] or '',I['short'] or '',I['citation'],I['year'],I['journal'] or '',I['doi'] or '',I['link'] or '',I['basis'],n,
      '; '.join('%s: %d'%(c,x) for c,x in v['need'].most_common()),'; '.join('%s: %d'%(c,x) for c,x in v['reasons'].most_common()),
      '; '.join('%s (%d)'%(w,x) for w,x in v['ph'].most_common(3)),'; '.join('%s (%d)'%(w,x) for w,x in v['abbr'].most_common(8)),v['ok'],'; '.join(sorted(v['srcs']))])
rows.sort(key=lambda r:(po(r[0]),r[0],-r[9],r[3]))
H=['Publisher','Imprint / platform','Short reference','Full citation (as stored in the atlas)','Year','Journal (Crossref)','DOI','Link','How the link was obtained','Records whose trait is still general','Classes and records','Why the trait is unknown','Placeholder stored in the atlas','Abbreviations stored (count)','Records of this paper with a usable wording (paper not needed for these)','Atlas source ID(s)']
W=[24,20,20,70,7,28,28,26,36,12,48,48,32,40,16,24]
wb=Workbook(); ws=wb.active; ws.title='Papers needed'
AR='Arial'; hf=Font(name=AR,bold=True,color='FFFFFF',size=10); hfill=PatternFill('solid',fgColor='2F5D50'); bf=Font(name=AR,size=10); lf=Font(name=AR,size=10,color='0563C1',underline='single')
ws.append(H)
for c in ws[1]: c.font=hf; c.fill=hfill; c.alignment=Alignment(vertical='center',wrap_text=True)
ws.row_dimensions[1].height=48
for r in rows: ws.append(r)
for row in ws.iter_rows(min_row=2):
    for c in row: c.font=bf
for i in range(2,ws.max_row+1):
    c=ws.cell(i,8); u=c.value
    if u and str(u).startswith('http'):
        c.hyperlink=u; c.value=u.replace('https://doi.org/','doi: ') if 'doi.org' in u else ('search: Google Scholar' if 'scholar.google' in u else u[:60]); c.font=lf
for i,w in enumerate(W,1): ws.column_dimensions[get_column_letter(i)].width=w
ws.freeze_panes='A2'; ws.auto_filter.ref=ws.dimensions
# summary
s=wb.create_sheet('Summary')
byc=collections.defaultdict(lambda:collections.Counter()); papc=collections.defaultdict(set); tot=collections.Counter()
for r in rec:
    tot[r['cls']]+=1
    I=info[r['src']]
    if r['kind']!='usable wording' and pkey(I) in need:
        byc[r['cls']][r['kind']]+=1; papc[r['cls']].add(pkey(I))
kinds=['no trait wording stored','only a generic placeholder is stored','abbreviation only','stored text is a table or parsing artefact']
s.append(['Trait class (drop-down)','Records in the class','Records whose trait is still general']+['  '+k for k in kinds]+['Papers needed']); 
for c in s[1]: c.font=hf; c.fill=hfill; c.alignment=Alignment(wrap_text=True,vertical='center')
for cls,n in tot.most_common():
    s.append([cls,n,sum(byc[cls].values())]+[byc[cls][k] for k in kinds]+[len(papc[cls])])
s.append(['All five classes',sum(tot.values()),sum(sum(v.values()) for v in byc.values())]+[sum(byc[c][k] for c in byc) for k in kinds]+[len(need)])
s.append([]); s.append(['Papers needed by publisher'])
pc=collections.Counter(r[0] for r in rows); rc=collections.Counter()
for r in rows: rc[r[0]]+=r[9]
s.append(['Publisher','Papers needed','Records they would settle'])
for c in s[s.max_row]: c.font=hf; c.fill=hfill
for p,n in sorted(pc.items(),key=lambda x:(po(x[0]),-x[1])): s.append([p,n,rc[p]])
for row in s.iter_rows():
    for c in row:
        if c.font!=hf and c.fill!=hfill: c.font=bf if not (c.row==s.max_row-len(pc)-1 or c.value=='Papers needed by publisher') else Font(name=AR,size=10,bold=True)
for row in s.iter_rows(min_row=2):
    for c in row: 
        if c.font.color is None or c.font.color.rgb!='FFFFFFFF': c.font=Font(name=AR,size=10,bold=(c.value in ('All five classes','Papers needed by publisher')))
s.column_dimensions['A'].width=44
for col in 'BCDEFGH': s.column_dimensions[col].width=20
s.row_dimensions[1].height=48
wb.save(OUT)
nl=collections.Counter(('DOI link' if 'doi.org' in (r[7] or '') else 'search link only' if 'scholar' in (r[7] or '') else 'other') for r in rows)
print('saved',OUT,len(rows),'papers',dict(nl),dict(pc))
print({c:(tot[c],sum(byc[c].values()),len(papc[c])) for c in tot})
