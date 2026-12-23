"""Audit lists, 23 Dec 2026. Reads every web/seed_*.json (source of truth) and writes review lists next to this script.
Nothing here changes the data; the lists are for the owner to review.  python3 -I curation/audit_dec2026/audit_report.py"""
import json,glob,os,re,csv,collections
HERE=os.path.dirname(os.path.abspath(__file__));W=os.path.join(HERE,'..','..','web')+'/'
CHR={"1A":594.1,"1B":689.9,"1D":495.5,"2A":780.8,"2B":801.3,"2D":651.9,"3A":750.8,"3B":830.8,"3D":615.6,"4A":744.6,"4B":673.6,"4D":509.9,"5A":709.8,"5B":713.1,"5D":566.1,"6A":618.1,"6B":720.9,"6D":473.6,"7A":736.7,"7B":750.6,"7D":638.7}
recs=[]
for f in sorted(glob.glob(W+'seed_*.json')):
    d=json.load(open(f,encoding='utf-8'))
    for r in d['reports']:recs.append((os.path.basename(f),r))
def num(v):
    try:return float(v)
    except Exception:return None
def w(name,head,rows):
    with open(os.path.join(HERE,name),'w',newline='',encoding='utf-8') as g:
        c=csv.writer(g);c.writerow(head);c.writerows(rows)
    print(name,len(rows))
# 1 stray English words as marker/name in MTA/QTL records without position (text-mined)
rows=[]
for f,r in recs:
    if r.get('cls') not in('MTA','QTL'):continue
    if any(r.get(k) not in(None,'') for k in('peak','start','end')):continue
    nm=str(r.get('name') or '')
    if re.fullmatch(r'[A-Za-z][a-z.\-]{1,12}',nm) and not re.search(r'\d',nm) and nm not in('rs',):
        rows.append([r['id'],f,r.get('source'),r.get('chr'),nm,r.get('marker'),r.get('disease'),r.get('trait','')])
w('stray_word_names_review.csv',['id','seed_file','source','chr','name','marker','trait_class','trait_as_reported'],rows)
# 2 position beyond the chromosome end (reported as published, not changed)
rows=[]
for f,r in recs:
    ch=r.get('chr')
    if ch not in CHR:continue
    for k in('peak','start','end'):
        x=num(r.get(k))
        if x is not None and x>CHR[ch]+1:
            rows.append([r['id'],f,r.get('source'),ch,r.get('name'),r.get('ref'),k,x,CHR[ch]]);break
w('position_beyond_chromosome_end.csv',['id','seed_file','source','chr','name','ref','field','value_Mb','chr_length_v2.1_Mb'],rows)
# 3 negative PVE and start > end
rows=[]
for f,r in recs:
    m=re.match(r'^\s*(-\d*\.?\d+)',str(r.get('pve') or ''))
    if m:rows.append([r['id'],f,r.get('source'),r.get('name'),r.get('pve'),''])
w('negative_pve.csv',['id','seed_file','source','name','pve','note'],rows)
rows=[]
for f,r in recs:
    s,e=num(r.get('start')),num(r.get('end'))
    if s is not None and e is not None and s>e:rows.append([r['id'],f,r.get('source'),r.get('chr'),r.get('name'),s,e])
w('start_after_end.csv',['id','seed_file','source','chr','name','start','end'],rows)
# 4 sources whose PVE is stored as a fraction (page shows it as a percentage with a note)
mx=collections.defaultdict(float);ct=collections.Counter();lt=collections.Counter()
for f,r in recs:
    m=re.search(r'[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?',str(r.get('pve') or ''))
    if not m or re.match(r'^[A-Za-z]',str(r.get('pve'))):continue
    x=float(m.group(0))
    if x<0:continue
    s=r.get('source');mx[s]=max(mx[s],x);ct[s]+=1;lt[s]+=x<1
rows=sorted([[s,ct[s],mx[s]] for s in mx if ct[s]>=3 and mx[s]<=1 and lt[s]>=3],key=lambda x:-x[1])
w('pve_fraction_sources.csv',['source','records_with_pve','max_value'],rows)
