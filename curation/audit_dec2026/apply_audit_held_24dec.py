"""Audit 24 Dec 2026, second pass: the 246 'Hold name' records (single-word names of text-mined records) that the owner's
workbooks kept. Each was read against its publication (papers on the owner's Mac and Drive).

  Corrected (held_decisions/common.DEC): the true locus name (marker, interval or QTL name), trait, trait class, PVE, LOD/statistic,
                                         effect and, where the paper gives a physical position on a named assembly, the position.
  Left unchanged (common.KEEP)         : not a locus (sentence fragment, table of clones or means, synteny table), already
                                         correct as entered, or the paper could not be found; the reason is in audit_24dec_held_unchanged.csv.
  New trait classes (common.NEWCLS)    : added to the DIS array of web/index.html, each one individual trait, in its own section.

Run from the repo root:  python3 -I curation/audit_dec2026/apply_audit_held_24dec.py [--dry]
After it: rebuild the fast bundles (curation/fastload_dec2026/README.md) and verify.
"""
import json,os,sys,re,csv,collections,glob,importlib
HERE=os.path.dirname(os.path.abspath(__file__));W=os.path.join(HERE,'..','..','web')+'/'
sys.path.insert(0,os.path.join(HERE,'..','pangenome_anchors_dec2026'));sys.path.insert(0,os.path.join(HERE,'held_decisions'))
import relift as R
import common
for f in sorted(glob.glob(os.path.join(HERE,'held_decisions','p*.py'))):importlib.import_module(os.path.basename(f)[:-3])
DEC,KEEP,NEWCLS=common.DEC,common.KEEP,common.NEWCLS
DRY='--dry' in sys.argv
TAG="Audit, 24 Dec 2026: "
CUR="name, trait and values corrected from the paper's table, 24 Dec 2026 (audit of single-word names)"
raw_html=open(W+'index.html',encoding='utf-8').read()
i=raw_html.find('["seed_cgsw.json"');j=raw_html.find(']',i)
ORDER=['seed_base.json']+json.loads(raw_html[i:j+1])
log=[];stat=collections.Counter()

# ---- DIS: add the new classes (each in the last position of its own section) ------------------------------------------------------
m=re.search(r'const DIS=(\[\[.*?\]\]);',raw_html,re.S);dis=json.loads(m.group(1))
assert json.dumps(dis,ensure_ascii=False,separators=(',',':'))==m.group(1),'DIS round trip'
names={d[0] for d in dis}
for cl in DEC.values():
    c=cl.get('cls')
    if c:assert c in names or c in NEWCLS,('class missing',c)
for n,(col,sec) in NEWCLS.items():
    if n in names:continue
    assert any(d[2]==sec for d in dis),('section',sec)
    k=max(x for x,d in enumerate(dis) if d[2]==sec);dis.insert(k+1,[n,col,sec]);names.add(n);stat['DIS added']+=1
if not DRY and stat['DIS added']:
    raw_html=raw_html[:m.start(1)]+json.dumps(dis,ensure_ascii=False,separators=(',',':'))+raw_html[m.end(1):]
    open(W+'index.html','w',encoding='utf-8').write(raw_html)
print('DIS classes now',len(dis),'(added',stat['DIS added'],')')

def add_note(r,text):
    r['note']=((r.get('note') or '')+' '+TAG+text).strip()
    r['curation']=((r.get('curation') or '')+' | '+CUR).strip(' |')
def coords(r):
    iv=r.get('start') is not None
    s=r['start'] if iv else r['peak'];e=(r.get('end') if r.get('end') is not None else s) if iv else s
    return iv,min(s,e),max(s,e)
def rebuild_asm(r):
    ch=r['chr'];iv,s,e=coords(r);ref=r['ref'];a={}
    def put(res,flag):
        o={'chr':res.get('chr',ch),'flag':flag if res.get('flag')=='ok' else res['flag']}
        if 'start' in res:o.update({'start':res['start'],'end':res['end']} if iv else {'peak':res['start']})
        return o
    own=({'chr':ch,'start':s,'end':e} if iv else {'chr':ch,'peak':s})
    assert ref=='RefSeq v1.0',ref
    a['RefSeq v1.0']={'chr':ch,'flag':'as_reported',**{k:v for k,v in own.items() if k!='chr'}}
    a['RefSeq v2.1']=put(R.L.lift(ch,s,e,R.anc,R.v21),'converted from RefSeq v1.0')
    r['asm']=a
    R.fix(r)
def fmt(v,like):
    if v=='' or v is None:return ''
    if isinstance(v,str):return v
    if isinstance(like,(int,float)) and not isinstance(like,bool):return float(v)
    s=repr(float(v));return s[:-2] if s.endswith('.0') else s
FIELD=[('name','name'),('marker','marker'),('cls','disease'),('trait','trait'),('pve','pve'),('stat','stat'),('effect','effect')]
def edit(rid,d):
    def fn(r):
        if 'name' not in r:return False          # a record that only carries assembly positions
        for k,f in FIELD:
            if k in d:
                old=r.get(f);new=d[k]
                if k in('pve','effect','stat'):new=fmt(new,old)
                if old!=new:log.append([rid,k if k!='cls' else 'trait class',old,new])
                r[f]=new
        pos=False
        for k in('ref','grade','peak','start','end'):
            if k in d:
                if r.get(k)!=d[k]:log.append([rid,k,r.get(k),d[k]])
                r[k]=d[k];pos=True
        if pos and 'ref' in d:rebuild_asm(r);stat['position added']+=1
        add_note(r,d['why']);stat['corrected']+=1
        return True
    return fn
EDITS={rid:edit(rid,d) for rid,d in DEC.items()}

done=collections.Counter();files=collections.Counter()
for f in ORDER:
    p=W+f
    if not os.path.exists(p):continue
    raw=open(p,encoding='utf-8').read()
    if not any(('"'+i+'"') in raw for i in EDITS):continue
    d=json.loads(raw);ch=0
    sep=(', ',': ') if ', ' in raw[:3000] else (',',':')
    assert json.dumps(d,ensure_ascii=False,separators=sep)==raw,('round-trip',f)
    for r in d['reports']:
        if r['id'] in EDITS and EDITS[r['id']](r):
            done[r['id']]+=1;ch+=1
    if ch:
        files[f]=ch
        if not DRY:open(p,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,separators=sep))
missing=[i for i in EDITS if not done[i]]
print('files changed:',dict(files));print('records edited:',len(done),'| not found:',missing);print(dict(stat))
if not DRY:
    with open(os.path.join(HERE,'audit_24dec_held_applied.csv'),'w',newline='',encoding='utf-8') as g:
        w=csv.writer(g);w.writerow(['id','field','old','new']);w.writerows(log)
    with open(os.path.join(HERE,'audit_24dec_held_unchanged.csv'),'w',newline='',encoding='utf-8') as g:
        w=csv.writer(g);w.writerow(['id','recommended_for_removal','reason']);w.writerows([i,'yes' if 'Recommended for removal' in why else 'no',why] for i,why in sorted(KEEP.items()))
