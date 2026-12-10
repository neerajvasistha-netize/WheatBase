"""Resolve multi-copy markers with the flanking markers (owner, 10 Dec 2026)."""
import json,subprocess,re,os,sys
P=os.path.abspath('../curation/pangenome_anchors_dec2026'); sys.path.insert(0,P); cwd=os.getcwd(); os.chdir(P); import relift as R; os.chdir(cwd)
def old(seed,i):
    d=json.loads(subprocess.run(['git','show',f'HEAD~1:web/{seed}'],capture_output=True,text=True).stdout)
    return [r for r in d['reports'] if r['id']==i][0]
FIX={  # id: (seeds, new start/end or None, reason)
 'K0238':(['seed_cgsw.json'],(273.0543,312.8556),"Resolved with the flanking marker: the source places tsn2 on 3BL between Xgwm285 (273.05 Mb) and Xwmc366.2 (the second Xwmc366 locus); of the two Xwmc366 copies (230.03 and 312.86 Mb) the distal one at 312.86 Mb fits the 3BL position, so the interval is 273.05-312.86 Mb (RefSeq v1.0)."),
 'PM-0001':(['seed_ad82.json'],None,"Resolved with the flanking marker: Xgwm77 lies at 214.82 Mb, so the Xwmc366 copy at 230.03 Mb (not 312.86 Mb) is used."),
 'K0370':(['seed_cgsw.json','seed_ad97.json'],None,"Resolved with the flanking marker: Xgwm371 lies at 446.0-447.2 Mb on 5BL, so the Xgwm67 copy at 315.53 Mb (nearer than 304.45 Mb) is used."),
 'K0409':(['seed_ad71.json'],None,"Resolved with the chromosome arm stated by the source (Xgwm666-3AL): the 3AL copy at 723.89 Mb is used, not the 180.03 Mb copy."),
 'S101-001':(['seed_live.json','seed_ad64.json'],(66.6117,304.4469),"Resolved with the flanking marker: the region runs from Xwmc386 (163.08 Mb) towards Xgwm67 on 5BS, so the Xgwm67 copy nearer to Xwmc386 (304.45 Mb, not 315.53 Mb) closes the interval."),
}
out={}
for i,(seeds,se,why) in FIX.items():
    for s in seeds:
        raw=open(s).read(); c='\n' not in raw.strip(); d=json.loads(raw)
        for r in d['reports']:
            if r['id']!=i: continue
            r['note']=re.sub(r' Caution: marker .*?another copy\.','',r['note'])
            r['grade']=old(s,i)['grade']
            if se:
                s0,e0=se; r['start'],r['end']=s0,e0
                if r.get('peak') is not None and not (s0<=r['peak']<=e0): r['peak']=None
                a=r.setdefault('asm',{}); a['RefSeq v1.0']={'chr':r['chr'],'flag':'as_reported','start':s0,'end':e0}
                res=R.L.lift(r['chr'],s0,e0,R.anc,R.v21); o={'chr':res.get('chr'),'flag':res['flag']}
                if 'start' in res: o['start'],o['end']=res['start'],res['end']
                a['RefSeq v2.1']=o
            r['note']+=' '+why
            out[i]=r
        json.dump(d,open(s,'w'),ensure_ascii=False,**({'separators':(',',':')} if c else {}))
json.dump(out,open('/tmp/resolved.json','w')); print({k:(v['grade'],v.get('start'),v.get('end'),v.get('peak')) for k,v in out.items()})
