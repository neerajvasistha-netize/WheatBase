"""Reference list for the papers of the owner's susceptibility gene list that still need a download or a decision (26 Dec 2026).
Writes remaining_papers.csv (sorted by publisher) and remaining_papers.bib (Zotero/BibTeX) from crossref_meta_batch2.json and web/seed_mg05.json.
python3 -I curation/susceptibility_genes_dec26_2026/batch2/make_reference_list.py"""
import json,os,re,csv,collections,unicodedata
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.abspath(os.path.join(HERE,'..','..','..'))
META=json.load(open(HERE+'/crossref_meta_batch2.json')); REC=json.load(open(ROOT+'/web/seed_mg05.json'))
TXT='/home/claude/work/sutexts/'  # full texts read in this session (open PMC copies); a paper without one was read from its abstract only
DL='/mnt/user-data/uploads/Downloads/WheatBase/Susceptibility_Genes_Papers/_text/'  # texts extracted from the PDFs and supplements the owner downloaded (26 Dec 2026, evening)
def clean(s): return str(s).replace('\u2010','-').replace('\u2011','-').replace('&amp;','&').replace('\u2009',' ')
PUB={'10.1111':'Wiley','10.1007':'Springer Nature','10.1038':'Springer Nature','10.1016':'Elsevier','10.1093':'Oxford University Press','10.1104':'American Society of Plant Biologists (OUP)','10.1094':'American Phytopathological Society',
     '10.3390':'MDPI (open access)','10.3389':'Frontiers (open access)','10.1186':'BMC (open access)','10.1126':'AAAS (Science)','10.1021':'American Chemical Society','10.15252':'EMBO Press'}
by_doi=collections.defaultdict(list)
for r in REC['reports']:
    d=REC['sources'][r['source']]['url'].replace('https://doi.org/','')
    by_doi[d].append(r)
def has_text(d):
    f=TXT+d.replace('/','_')+'.txt'
    if os.path.exists(f) and os.path.getsize(f)>5000: return True
    k=d.replace('/','_')+'.txt'
    return os.path.isdir(DL) and any(n.endswith('_'+k) and os.path.getsize(DL+n)>5000 for n in os.listdir(DL))
rows=[]
def add(d,gene,trait,status,need,priority):
    if has_text(d) and priority.startswith('1'): priority='3 (read in full, decision unchanged)'  # a not-added gene whose paper was downloaded and read
    m=META[d]; au=m['authors'][0][0]+' et al.' if len(m['authors'])>1 else m['authors'][0][0]
    rows.append({'publisher':PUB.get(d.split('/')[0],'other'),'priority':priority,'gene':gene,'trait':trait,'first_author_year':f"{au} ({m['year']})",'title':clean(m['title']),'journal':clean(m['journal']),
                 'doi':d,'link':'https://doi.org/'+d,'status_in_atlas':status,'full_text_read_here':'yes' if has_text(d) else 'no (abstract only)','what_the_download_would_settle':need})
# 1. papers behind records in the atlas that still lack a chromosome or a gene model position
for d,L in by_doi.items():
    nm=sorted({re.sub(r'\s*\(.*$','',r['name']) for r in L}); tr=sorted({r['disease'] for r in L})
    nochr=[r for r in L if not r['chr']]; chronly=[r for r in L if r['chr'] and not r['marker']]; placed=[r for r in L if r['marker']]
    if not nochr and not chronly: continue
    parts=[]
    if nochr: parts.append(f"chromosome and TraesCS gene ID of {len(nochr)} record(s) that have no chromosome (main text, supplementary tables or primer tables)")
    if chronly: parts.append(f"TraesCS gene model ID of {len(chronly)} record(s) that have a chromosome only (gene model or primer sequence table)")
    pr='1 (not read in full)' if not has_text(d) else '2 (read, but the open text lacks IDs: supplementary data)'
    add(d,'; '.join(nm),'; '.join(tr),f"added: {len(L)} record(s), {len(placed)} placed at a gene model, {len(chronly)} chromosome only, {len(nochr)} no chromosome",' and '.join(parts),pr)
# 2. papers for genes of the list that were not added as records
extra=[('10.1094/MPMI-06-10-0131','TaDAD2','Stripe rust','not added: knockdown enhanced susceptibility to an avirulent race (opposite direction)','Confirm direction of the VIGS result, and whether any loss-of-function line raises resistance','3 (decision)'),
 ('10.1038/s41477-026-02324-6','TaMP','Stripe rust (and rusts)','not added: the abstract shows no loss-of-function test that raises resistance','Whether a knockout, knockdown or mutant line of TaMP is resistant, its chromosome and gene ID','1 (not read in full)'),
 ('10.1021/acs.jafc.6c05000','TaEMB3003','Cereal cyst nematode','not added: the abstract shows no silencing or mutant result that raises resistance','Whether silencing or editing of TaEMB3003 reduces nematode infection, its chromosome and gene ID','1 (not read in full)'),
 ('10.1111/pbi.70601','TaNAC21/22 (leaf rust)','Leaf rust','not added: miR171a-TaSCL6-1 module acting downstream of TaNAC21/22, no direct loss-of-function test of the gene','Whether TaNAC21/22 itself was silenced or edited in leaf rust tests','2 (read, no direct test)'),
 ('10.1016/j.chom.2024.04.002','TaHRC','Fusarium head blight','reference only (phase-separated protein hub, no new loss-of-function record)','Chromosome (3BS) statement and gene ID context for the TaHRC records','3 (context)')]
for d,g,tr,stt,need,pr in extra: add(d,g,tr,stt,need,pr)
rows.sort(key=lambda r:(r['publisher'],r['priority'],r['gene']))
fn=['publisher','priority','gene','trait','first_author_year','title','journal','doi','link','status_in_atlas','full_text_read_here','what_the_download_would_settle']
with open(HERE+'/remaining_papers.csv','w',newline='',encoding='utf-8') as f:
    w=csv.DictWriter(f,fieldnames=fn); w.writeheader(); w.writerows(rows)
def tex(s): return re.sub(r'([&%#_])',r'\\\1',clean(s))
def fam(s): return re.sub(r'[^A-Za-z]','',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode())
seen=set(); out=[]
for r in rows:
    d=r['doi']
    if d in seen: continue
    seen.add(d); m=META[d]; key=fam(m['authors'][0][0])+str(m['year'])+'_'+re.sub(r'[^A-Za-z0-9]','',d.split('/')[-1])[:10]
    au=' and '.join(f"{clean(a)}, {clean(g)}" if g else clean(a) for a,g in m['authors'])
    out.append("@article{%s,\n  author = {%s},\n  title = {{%s}},\n  journal = {%s},\n  year = {%s},\n%s%s%s  doi = {%s},\n  url = {https://doi.org/%s}\n}\n"%(
        key,au,tex(m['title']),tex(m['journal']),m['year'],
        f"  volume = {{{m['volume']}}},\n" if m.get('volume') else '',f"  number = {{{m['issue']}}},\n" if m.get('issue') else '',f"  pages = {{{m['page']}}},\n" if m.get('page') else '',d,d))
open(HERE+'/remaining_papers.bib','w',encoding='utf-8').write('\n'.join(out))
c=collections.Counter(r['publisher'] for r in rows)
print(len(rows),'rows',len(out),'bib entries',dict(c)); print(collections.Counter(r['priority'][:1] for r in rows))
