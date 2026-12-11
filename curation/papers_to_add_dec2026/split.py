import json,re,os,zipfile,collections
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from xml.sax.saxutils import escape
pdfmetrics.registerFont(TTFont('DV','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('DVB','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'))
K=json.load(open('candidates.json'))
bib=open('WheatBase_papers_to_add_QTL_GWAS_gene_mapping.bib',encoding='utf-8').read().split('\n@article')
bibmap={}
for e in bib:
    m=re.search(r'doi = \{([^}]*)\}',e)
    if m: bibmap[m.group(1)]=('@article'+e if not e.startswith('@') else e).strip()
H=ParagraphStyle('h',fontName='DVB',fontSize=14,leading=18,spaceAfter=4)
S=ParagraphStyle('s',fontName='DV',fontSize=8.5,leading=11,textColor='#444444',spaceAfter=8)
C=ParagraphStyle('c',fontName='DVB',fontSize=11,leading=14,spaceBefore=8,spaceAfter=4,textColor='#2F5233')
P=ParagraphStyle('p',fontName='DV',fontSize=8.5,leading=11,leftIndent=14,firstLineIndent=-14,spaceAfter=4)
os.makedirs('by_trait',exist_ok=True)
G=collections.defaultdict(list)
for k in K: G[k['trait']].append(k)
files=[]
for t,L in sorted(G.items(),key=lambda x:-len(x[1])):
    slug=re.sub(r'[^A-Za-z0-9]+','_',t).strip('_')
    fn=f'by_trait/WheatBase_to_add_{slug}.pdf'
    doc=SimpleDocTemplate(fn,pagesize=A4,leftMargin=36,rightMargin=36,topMargin=36,bottomMargin=36,title=f'WheatBase papers to add: {t}')
    st=[Paragraph(escape(f'Wheat mapping papers not yet in WheatBase: {t}'),H),
        Paragraph(escape(f'{len(L)} papers (Crossref search, 11 Dec 2026). Category and trait group are assigned from title keywords; "check" marks papers that may not report wheat loci.'),S)]
    n=0
    for cat in ['QTL mapping','GWAS / QTN','Gene mapping']:
        LL=sorted([k for k in L if k['category']==cat],key=lambda k:(-(k['year'] or 0),k['title']))
        if not LL: continue
        st.append(Paragraph(escape(f'{cat} ({len(LL)})'),C))
        for k in LL:
            n+=1; au=k['authors'] or []; a=', '.join(au[:6])+(' et al.' if len(au)>6 else '')
            ttl=re.sub(r'\s+',' ',k['title'])
            st.append(Paragraph(f"{n}. {escape(a)} ({k['year']}). {escape(ttl)}. <i>{escape(k['journal'] or '')}</i>. "
                f"<link href=\"https://doi.org/{escape(k['doi'])}\" color=\"#0563C1\">https://doi.org/{escape(k['doi'])}</link>"+(f" <font color=\"#B00020\">[check]</font>" if k['flag'] else ''),P))
    doc.build(st)
    open(f'by_trait/WheatBase_to_add_{slug}.bib','w',encoding='utf-8').write('\n\n'.join(bibmap[k['doi']] for k in L if k['doi'] in bibmap)+'\n')
    files.append((t,len(L),fn))
with zipfile.ZipFile('WheatBase_papers_to_add_by_trait.zip','w',zipfile.ZIP_DEFLATED) as z:
    for f in sorted(os.listdir('by_trait')): z.write('by_trait/'+f,f)
for f in files: print(f)
