"""One-off: rewrite the wording of the curation note on records already placed by place_new.py (same positions).  python3 -I fix_notes.py"""
import json,glob,re,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)));import note as NT_
W='/home/claude/wheatnhr-atlas/web/'
P=json.load(open('/home/claude/work/m30/proposals.json'))
def toks(s):
    out=[]
    for x in re.split(r'[;,/]| and |–|—| - |\s+',s or ''):
        x=x.strip()
        if len(x)<4 or not re.search(r'[A-Za-z]',x) and len(x)<6 or not re.search(r'\d',x): continue
        if re.match(r'^(?:chr|S)?[1-7][ABD]_\d{4,}$',x,flags=re.I): continue
        out.append(x)
    return out
n=0
for fn in sorted(glob.glob(W+'seed_*.json')):
    raw=open(fn,encoding='utf-8').read();d=json.loads(raw);chg=False;compact=json.dumps(d,ensure_ascii=False,separators=(',',':'))==raw.rstrip('\n')
    for r in d['reports']:
        v=P.get(r['id'])
        if not v or NT_.TAG not in (r.get('curation') or ''): continue
        cur=r['curation'];i=cur.rfind('placed on RefSeq v1.0 from ')
        if i<0: continue
        new=cur[:i]+NT_.build([tuple(p) for p in v[3]],toks(r.get('marker')))
        r['curation']=new;chg=True;n+=1
    if chg: open(fn,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,separators=(',',':')) if compact else json.dumps(d,ensure_ascii=False))
print('notes rewritten',n)
