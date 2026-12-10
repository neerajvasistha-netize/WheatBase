"""Lift records placed by place_by_marker.py from RefSeq v1.0 to v2.1."""
import json,glob,re,os,sys
H=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(H,'..','..'); W=os.path.join(ROOT,'web')+'/'
def lift_v21():
    sys.path.insert(0,os.path.join(ROOT,'curation','pangenome_anchors_dec2026')); cwd=os.getcwd(); os.chdir(os.path.join(ROOT,'curation','pangenome_anchors_dec2026')); import relift as R; os.chdir(cwd)
    n=0
    for f in sorted(glob.glob(W+'seed_*.json')):
        try: d=json.load(open(f))
        except Exception: continue
        if not isinstance(d,dict) or not isinstance(d.get('reports'),list): continue
        ch_=0
        for r in d['reports']:
            if not isinstance(r,dict) or 'Placed in silico (Dec 2026)' not in str(r.get('note','')) or r.get('ref')!='RefSeq v1.0' or 'RefSeq v2.1' in (r.get('asm') or {}): continue
            iv=r.get('start') is not None; s=r['start'] if iv else r['peak']; e=r['end'] if iv else s
            res=R.L.lift(r['chr'],min(s,e),max(s,e),R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
            if 'start' in res: o.update({'start':res['start'],'end':res['end']} if iv else {'peak':res['start']})
            r['asm']['RefSeq v2.1']=o; ch_+=1
        if ch_:
            raw=open(f).read(); compact=raw.count('\n')<5 and ', ' not in raw[:2000]
            json.dump(d,open(f,'w'),ensure_ascii=False,**({'separators':(',',':')} if compact else {})); n+=ch_
    print('lifted to v2.1',n)

lift_v21()
