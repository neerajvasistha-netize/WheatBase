"""Audit 23 Dec 2026: positions that are not coordinates.

316 records (SX_048, SX_003, EX_10_1007_S11032_015_0264_Y, DX_WB_B19_0904, ... ) hold a number below 0.001 Mb (1 kb) in peak, start
or end. These are p-values or other table columns that landed in the position columns, not marker positions: a marker 33 bp from
the end of 1A does not exist, and they drew at 0 Mb of the chromosome and fed the Meta-QTL / Meta-GWAS analyses.

Rule (values are never invented):
  * peak/start/end all unusable -> the record keeps its chromosome, loses position and its derived assembly positions, becomes grade D
    ("no usable physical position ... awaiting in silico placement", the wording already used for such records).
  * a usable peak but unusable start/end -> start/end are removed, the peak stays, cultivar positions are lifted again from the peak.
The old values are written to position_not_coordinate_removed.csv.
Run from the repo root:  python3 -I curation/audit_dec2026/fix_nonposition_values.py [--dry]
"""
import json,glob,os,sys,csv,re,collections
HERE=os.path.dirname(os.path.abspath(__file__));W=os.path.join(HERE,'..','..','web')+'/'
sys.path.insert(0,os.path.join(HERE,'..','pangenome_anchors_dec2026'))
DRY='--dry' in sys.argv
LIM=0.001
def tiny(v):
    if v is None or v=='':return False
    try:x=float(v)
    except Exception:return False
    return 0<x<LIM
def num(v):
    try:return float(v)
    except Exception:return None
import relift
log=[];stat=collections.Counter()
TAG="Audit, 23 Dec 2026: "
for f in sorted(glob.glob(W+'seed_*.json')):
    raw=open(f,encoding='utf-8').read();d=json.loads(raw);ch=0
    for r in d['reports']:
        bad={k:r[k] for k in ('peak','start','end') if tiny(r.get(k))}
        a=r.get('asm') or {}
        if not bad:continue
        good_peak=num(r.get('peak')) is not None and not tiny(r.get('peak'))
        for k,v in bad.items():log.append([r['id'],r.get('source'),r.get('cls'),r.get('chr'),r.get('name'),r.get('marker'),r.get('ref'),k,v])
        if good_peak:
            for k in ('start','end'):
                if k in r and tiny(r[k]):r[k]=None
            for n in list(a):
                if n in('RefSeq v1.0','RefSeq v2.1'):
                    e=a[n]
                    if isinstance(e,dict):
                        for k in ('start','end'):
                            if tiny(e.get(k)):e.pop(k,None)
                        if e.get('peak') is None and e.get('start') is None:a.pop(n)
                elif n!='_note':a.pop(n)
            if a:
                r['asm']=a
                try:relift.fix(r)
                except Exception as ex:stat['relift error']+=1
            r['note']=(r.get('note','')+" "+TAG+"the start and end given in the source table ("+", ".join(f"{k}={v}" for k,v in bad.items() if k!='peak')+") are not coordinates and were removed; the peak position is unchanged.").strip()
            stat['peak kept']+=1
        else:
            for k in ('peak','start','end'):
                if k in r:r[k]=None
            r.pop('asm',None);r['grade']='D'
            r['note']=(r.get('note','')+" "+TAG+"no usable physical position: the position value given in the source table ("+", ".join(f"{k}={v}" for k,v in bad.items())+") is not a coordinate; awaiting in silico placement.").strip()
            stat['position removed']+=1
        r['curation']=(r.get('curation','')+" | position not a coordinate, corrected Dec 2026 (audit)").strip(" |")
        ch+=1
    if ch:
        print(os.path.basename(f),ch)
        if not DRY:
            compact=raw.count('\n')<5
            open(f,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,**({'separators':(', ',': ')} if ', ' in raw[:3000] else {'separators':(',',':')})))
print(stat)
if not DRY:
    with open(os.path.join(HERE,'position_not_coordinate_removed.csv'),'w',newline='',encoding='utf-8') as g:
        w=csv.writer(g);w.writerow(['id','source','cls','chr','name','marker','ref','field','old_value']);w.writerows(log)
print(len(log),'values logged')
