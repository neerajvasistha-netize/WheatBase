"""Give every record that is positioned on RefSeq v1.0 an explicit RefSeq v2.1 entry.

The page draws, filters and analyses on RefSeq v2.1 (`anchored(r, st.asm)`), and reads a record's position
for an assembly from `asm[<assembly>]`. A record reported on v1.0 with no `asm['RefSeq v2.1']` therefore
counts as unplaced everywhere on the main frame - which is what happened to the records placed in December
2026 by in-silico PCR, because relift.py fills the 13 cultivars and not v2.1.

This adds, for each such record: `asm['RefSeq v1.0']` as reported, and `asm['RefSeq v2.1']` lifted with the
same gene anchors relift.py uses (flag from the liftover: ok, inverted, wide_gap, few_anchors, ...).
"""
import json,glob,os,re,importlib.util,collections
HERE=os.path.dirname(os.path.abspath(__file__))
spec=importlib.util.spec_from_file_location('relift',os.path.join(HERE,'..','pangenome_anchors_dec2026','relift.py'))
R=importlib.util.module_from_spec(spec);spec.loader.exec_module(R)
W=os.path.join(HERE,'..','..','web')+'/'
stat=collections.Counter()
for f in sorted(glob.glob(W+'seed*.json')):
    try: d=json.load(open(f))
    except: continue
    if not isinstance(d,dict) or not isinstance(d.get('reports'),list): continue
    n=0
    for r in d['reports']:
        if not str(r.get('ref','')).startswith('RefSeq v1'): continue
        if r.get('start') is None and r.get('peak') is None: continue
        a=r.setdefault('asm',{})
        if a.get('RefSeq v2.1'): continue
        ch=r.get('chr')
        if not re.match(r'^[1-7][ABD]$',str(ch)): stat['chromosome not liftable']+=1; continue
        iv=r.get('start') is not None
        s=r['start'] if iv else r['peak']; e=r.get('end') if iv and r.get('end') is not None else s
        s,e=min(s,e),max(s,e)
        if not a.get('RefSeq v1.0'):
            a['RefSeq v1.0']=({'chr':ch,'flag':'as_reported','start':s,'end':e} if iv
                              else {'chr':ch,'flag':'as_reported','peak':s})
        res=R.L.lift(ch,s,e,R.anc,R.v21)
        o={'chr':res.get('chr'),'flag':'converted from RefSeq v1.0' if res['flag']=='ok' else res['flag']}
        if 'start' in res: o.update({'start':res['start'],'end':res['end']} if iv else {'peak':res['start']})
        a['RefSeq v2.1']=o
        stat['v2.1 '+res['flag']]+=1; n+=1
    if n:
        raw=open(f).read(); compact=raw.count('\n')<5 and ', ' not in raw[:2000]
        json.dump(d,open(f,'w'),ensure_ascii=False,**({'separators':(',',':')} if compact else {}))
        print(os.path.basename(f),n,flush=True)
print(stat.most_common())
