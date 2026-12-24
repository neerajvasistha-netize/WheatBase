"""Positions beyond the end of a chromosome (24 Dec 2026). Re-runnable; `--dry` checks without writing.

Why: the owner reported marker positions beyond the end of the chromosome. Three causes were found.
  1. The chromosome-length table in index.html was wrong for RefSeq v2.1 (4D 514.9 Mb, 2A 787.2 Mb ... were the end of the last
     annotated gene, not the chromosome) and truncated for RefSeq v1.0 6B. It is replaced by exact lengths (chr_lengths.json).
  2. Records whose own position lies beyond the end of the chromosome of their assembly label.
  3. Lift-over results (RefSeq v1.0/v2.1 conversion and the 13 cultivar assemblies) that fall beyond the end of the target chromosome.

Rules (each change is logged in position_range_fix_log.csv and written into the record's note when the record's own position changes):
  P1  label RefSeq v1.0, position beyond the v1.0 end but within RefSeq v2.1  -> label corrected to RefSeq v2.1, values unchanged,
      asm rebuilt (the same rule the 24 Dec audit used for the Rustamova 2026b records).
      Exception: the note says the position is on another (Zavitan) assembly -> position removed (it cannot be placed on Chinese Spring).
  P2  position beyond the chromosome end of its own label and not explained by P1:
        an interval whose end is up to 2 Mb beyond (start and peak inside) -> end set to the chromosome end;
        otherwise the impossible coordinate(s) are removed (start and end together; peak alone); a record left with no position
        becomes a grade D record awaiting placement.  No value is invented.
  A   any asm entry (RefSeq v1.0/v2.1 conversion or cultivar lift-over) beyond the end of its chromosome -> unmapped.
Run from the repo root:  python3 -I curation/position_range_fix_dec24_2026/fix_positions.py [--dry]
"""
import json,os,sys,re,csv,collections
HERE=os.path.dirname(os.path.abspath(__file__));W=os.path.join(HERE,'..','..','web')+'/'
sys.path.insert(0,os.path.join(HERE,'..','pangenome_anchors_dec2026'))
import relift as R
DRY='--dry' in sys.argv
TAG="Position check, 24 Dec 2026: "
LEN=json.load(open(os.path.join(HERE,'chr_lengths.json')))
V10={c:v/1e6 for c,v in LEN['refseq_v1.0'].items()}
V21={c:v/1e6 for c,v in LEN['refseq_v2.1_extent'].items()}
CUL=LEN['cultivars_Mb']
CHRS=set(V10)
TOL={'RefSeq v1.0':0.0005,'RefSeq v2.1':0.005}      # Mb; cultivar table is rounded to 0.1 Mb, so 0.05
def length(a,c):
    if a=='RefSeq v1.0':return V10.get(c)
    if a=='RefSeq v2.1':return V21.get(c)
    return (CUL.get(a) or {}).get(c)
def tol(a):return TOL.get(a,0.05)
raw_html=open(W+'index.html',encoding='utf-8').read()
i=raw_html.find('["seed_cgsw.json"');j=raw_html.find(']',i)
ORDER=['seed_base.json']+json.loads(raw_html[i:j+1])
log=[];stat=collections.Counter()
NUM=lambda v:isinstance(v,(int,float)) and not isinstance(v,bool)
def coords(r):return {k:r[k] for k in('start','end','peak') if NUM(r.get(k))}
def fmt(d):return ', '.join(f"{k} {v:g}" for k,v in d.items())
def add_note(r,text,cur=None):
    r['note']=((r.get('note') or '')+' '+TAG+text).strip()
    if cur:r['curation']=((r.get('curation') or '')+' | '+cur).strip(' |')

def rebuild_asm(r):
    ch=r['chr'];c=coords(r);iv=r.get('start') is not None and r.get('end') is not None
    s=r['start'] if iv else r['peak'];e=r['end'] if iv else s;s,e=min(s,e),max(s,e);ref=r['ref'];a={}
    def put(res,flag):
        o={'chr':res.get('chr',ch),'flag':flag if res.get('flag')=='ok' else res['flag']}
        if 'start' in res:o.update({'start':res['start'],'end':res['end']} if iv else {'peak':res['start']})
        return o
    own=({'start':s,'end':e} if iv else {'peak':s})
    if ref=='RefSeq v1.0':
        a['RefSeq v1.0']={'chr':ch,'flag':'as_reported',**own}
        a['RefSeq v2.1']=put(R.L.lift(ch,s,e,R.anc,R.v21),'converted from RefSeq v1.0')
    elif ref=='RefSeq v2.1':
        a['RefSeq v2.1']={'chr':ch,'flag':'as_reported',**own}
        a['RefSeq v1.0']=put(R.L.lift(ch,s,e,R.rev,R.ref),'converted from RefSeq v2.1')
    r['asm']=a
    R.fix(r)

def positionless(r,why):
    for k in('start','end','peak'):r[k]=None
    r['grade']='D';r['asm']={'_note':why}

def primary(r,file):
    """P1 / P2 for one record; returns True if the record changed."""
    ref=r.get('ref');ch=r.get('chr')
    if ref not in('RefSeq v1.0','RefSeq v2.1') or ch not in CHRS:return False
    c=coords(r)
    if not c:return False
    L=length(ref,ch)
    if max(c.values())<=L+tol(ref):return False
    old=fmt(c)
    if ref=='RefSeq v1.0' and max(c.values())<=V21[ch]+TOL['RefSeq v2.1']:
        if 'Zavitan' in (r.get('note') or ''):
            positionless(r,'position reported on another assembly (Zavitan); not placed')
            add_note(r,f"the stored position ({old} Mb) was read from the marker name and is on the Zavitan assembly (the note above says so); it lies beyond the end of {ch} in Chinese Spring and cannot be placed on RefSeq, so it is removed. The marker name still carries the coordinate.","position removed: Zavitan coordinate beyond chromosome end (24 Dec 2026)")
            stat['P1 Zavitan position removed']+=1;log.append([r['id'],file,'P1 position removed (Zavitan assembly)','start/end/peak',old,'(none)',f"{ch} RefSeq v1.0 length {V10[ch]:.3f} Mb"]);return True
        r['ref']='RefSeq v2.1'
        rebuild_asm(r)
        add_note(r,f"the stored position ({old} Mb) lies beyond the end of {ch} in RefSeq v1.0 ({V10[ch]:.1f} Mb) and within RefSeq v2.1 ({V21[ch]:.1f} Mb), so it is taken as a RefSeq v2.1 position: the assembly label is corrected from RefSeq v1.0 to RefSeq v2.1 and the values are unchanged. Where the paper states RefSeq v1.0 explicitly, check the paper.","assembly corrected to RefSeq v2.1 (position beyond the v1.0 chromosome end, 24 Dec 2026)")
        stat['P1 relabel v1.0 to v2.1']+=1;log.append([r['id'],file,'P1 relabel v1.0 to v2.1','ref','RefSeq v1.0','RefSeq v2.1',f"position {old} Mb; {ch} length v1.0 {V10[ch]:.3f} Mb, v2.1 {V21[ch]:.3f} Mb"]);return True
    # P2
    iv=NUM(r.get('start')) and NUM(r.get('end'))
    bad={k:v for k,v in c.items() if v>L+tol(ref)}
    new=dict(c);what=''
    if iv and set(bad)=={'end'} and bad['end']-L<=2.0:
        r['end']=round(L,3);new['end']=r['end'];what=f"the interval end ({bad['end']:g} Mb) is set to the end of the chromosome ({L:.3f} Mb)"
        stat['P2 interval end set to chromosome end']+=1;act='P2 end set to chromosome end'
    else:
        gone=[]
        if any(k in bad for k in('start','end')):
            for k in('start','end'):
                if k in new:gone.append(f"{k} {new.pop(k):g}");r[k]=None
        if 'peak' in bad:gone.append(f"peak {new.pop('peak'):g}");r['peak']=None
        what="the impossible coordinate(s) ("+', '.join(gone)+" Mb) are removed"
        stat['P2 impossible coordinate removed']+=1;act='P2 coordinate removed'
    note_a=f"the stored position ({old} Mb) lies beyond the end of {ch} in {ref} ({L:.3f} Mb) and is not within RefSeq v2.1 either, so it is a source or extraction error: {what}."
    if not new:
        positionless(r,'no valid physical position (source value beyond the chromosome end)')
        add_note(r,note_a+" The record is kept without a position; the source table needs re-reading to place it.","position removed: beyond chromosome end (24 Dec 2026)")
    else:
        rebuild_asm(r)
        add_note(r,note_a+(" The remaining coordinate(s) are kept." if act.endswith('removed') else ''),"position corrected: beyond chromosome end (24 Dec 2026)")
    log.append([r['id'],file,act,'start/end/peak',old,fmt(new) or '(none)',f"{ch} {ref} length {L:.3f} Mb"])
    return True

def asm_clean(r,file):
    a=r.get('asm')
    if not isinstance(a,dict):return False
    ch0=r.get('chr');ch_=False
    for n,x in list(a.items()):
        if not isinstance(x,dict) or x.get('flag')=='unmapped':continue
        c=x.get('chr') or ch0
        L=length(n,c)
        if L is None:continue
        v=coords(x)
        if v and max(v.values())>L+tol(n):
            a[n]={'chr':None,'flag':'unmapped'};ch_=True
            stat['A asm entry beyond chromosome end -> unmapped']+=1
            log.append([r['id'],file,'A asm unmapped',n,f"{x.get('flag')}: {fmt(v)}",'unmapped',f"{c} length {L:.3f} Mb"])
    return ch_

def process(r,file):
    a=primary(r,file);b=asm_clean(r,file)
    return a or b

done=collections.Counter();changed_ids=set()
for f in ORDER:
    p=W+f
    if not os.path.exists(p):continue
    rawf=open(p,encoding='utf-8').read()
    d=json.loads(rawf)
    sep=next((q for q in((',',':'),(', ',': ')) if json.dumps(d,ensure_ascii=False,separators=q)==rawf),None)
    rt=sep is not None;sep=sep or (',',':')
    n=0
    for r in d['reports']:
        if process(r,f):n+=1;changed_ids.add(r['id'])
    if n:
        print(f,n)
        assert rt,('round-trip',f)
        if not DRY:open(p,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,separators=sep))
print('records changed:',len(changed_ids))
for k,v in sorted(stat.items()):print(' ',v,k)

# ---- the page's chromosome-length table -------------------------------------------------------------------------------------
html=raw_html
def tbl(d):return '{'+','.join(f'"{c}":{d[c]:.3f}' for c in sorted(d))+'}'
chr_new='const CHR='+tbl(V10)+';'
html2=re.sub(r'const CHR=\{[^}]*\};',chr_new,html,count=1)
m=re.search(r'const ALEN=\{"RefSeq v1\.0":CHR,"RefSeq v2\.1":\{[^}]*\}',html2)
assert m
html2=html2[:m.start()]+'const ALEN={"RefSeq v1.0":CHR,"RefSeq v2.1":'+tbl(V21)+html2[m.end():]
html2=html2.replace('/* chromosome extents per assembly (Mb); non-IWGSC values are the end of the last annotated gene */','/* chromosome lengths per assembly (Mb): RefSeq v1.0 and v2.1 exact (v2.1: or the end of the last annotated gene or marker where that is longer, 5A and 5B); cultivars rounded to 0.1 Mb (Ensembl Plants); see curation/position_range_fix_dec24_2026/chr_lengths.json */')
print('index.html length table changed:',html2!=html)
if not DRY:
    if html2!=html:open(W+'index.html','w',encoding='utf-8').write(html2)
    with open(os.path.join(HERE,'position_range_fix_log.csv'),'w',newline='',encoding='utf-8') as g:
        w=csv.writer(g);w.writerow(['id','seed_file','action','field','old','new','detail']);w.writerows(log)
else:
    os.makedirs('/tmp/fix',exist_ok=True)
    with open('/tmp/fix/dry_log.csv','w',newline='',encoding='utf-8') as g:
        w=csv.writer(g);w.writerow(['id','seed_file','action','field','old','new','detail']);w.writerows(log)
