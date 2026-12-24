"""Yang et al. (2024) New Phytol 242:2115 (emmer wheat drought GWAS/eGWAS, source EX_10_1111_NPH_19589).
The paper works on the wild emmer (Zavitan) assembly: 1,266 of its records name TRIDC (Zavitan) genes, and the owner's extraction
workbook already marked rows as 'Zavitan V1.0'. The coordinates read from the marker names (chr1A_183251498 ...) are therefore
Zavitan coordinates, not Chinese Spring RefSeq positions. This removes them from every record of the paper (owner's go-ahead, 24 Dec 2026).
The marker name keeps the coordinate; the old values are written to yang2024_zavitan_log.csv.
usage: python3 -I clear_zavitan_yang2024.py [--dry]"""
import json,csv,os,sys
HERE=os.path.dirname(os.path.abspath(__file__));W=os.path.join(HERE,'..','..','web')+'/'
DRY='--dry' in sys.argv;SRC='EX_10_1111_NPH_19589';FILE='seed_ex13.json'
raw=open(W+FILE,encoding='utf-8').read();d=json.loads(raw)
sep=None
for s in((',',':'),(', ',': ')):
    if json.dumps(d,ensure_ascii=False,separators=s)==raw:sep=s;break
assert sep,'round-trip'
WHY='position reported on another assembly (Zavitan); not placed'
SENT=("Position check, 24 Dec 2026: the stored position ({old} Mb) was read from the marker name and is on the Zavitan (wild emmer) assembly "
      "that the paper uses (its genes are TRIDC genes), not on Chinese Spring, so it is removed. The marker name still carries the coordinate. "
      "Awaiting a placement on RefSeq from the Zavitan genes.")
TAG='position removed: Zavitan coordinate (24 Dec 2026)'
log=[];n=0
for r in d['reports']:
    if r.get('source')!=SRC:continue
    c={k:r.get(k) for k in('start','end','peak') if r.get(k) is not None}
    if not c:continue
    old=', '.join(f'{k} {v}' for k,v in c.items())
    for k in('start','end','peak'):r[k]=None
    r['grade']='D';r['asm']={'_note':WHY}
    r['note']=(r.get('note') or '').rstrip()+' '+SENT.format(old=old)
    r['curation']=(r.get('curation') or '')+' | '+TAG
    log.append([r['id'],r.get('name'),r.get('chr'),r.get('ref'),old]);n+=1
print('records cleared',n)
assert '\u2014' not in SENT+TAG+WHY
if not DRY:
    open(W+FILE,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,separators=sep))
    with open(os.path.join(HERE,'yang2024_zavitan_log.csv'),'w',newline='',encoding='utf-8') as g:
        w=csv.writer(g);w.writerow(['id','name','chr','ref','old_position_Mb']);w.writerows(log)
