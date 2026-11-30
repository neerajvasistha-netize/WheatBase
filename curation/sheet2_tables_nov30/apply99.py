import json,subprocess,os,re
S='/tmp/claude-0/-home-claude/00583e43-a309-532b-9f1b-7957bcf4ea95/scratchpad/'
W='/home/claude/wheatnhr-atlas/web/'
d=json.load(open('build99.json'))
import copy
AL={r['id']:r for r in json.load(open(S+'cmap/all_now.json'))['reports']}
ids={r['id'] for r in d['upd']}
v=next((r for r in d['upd'] if r['id']=='V0095'),None) or copy.deepcopy(AL['V0095'])
v['marker']='Snn4';v['note']=re.sub(r'\s{2,}',' ',(v.get('note') or '')+' Marker corrected to Snn4 from the owner QTL table (Abeysekara et al. 2009, Sheet2); Xcfa2263 belongs to QSnb.fcu-2A.')
if 'V0095' not in ids: d['upd'].append(v)
recs=d['upd']+d['new']
for r in recs: r.pop('_newsource',None)
need=[{'rec':r} for r in recs if r.get('asm')=={} and (r.get('start') is not None or r.get('peak') is not None)]
json.dump(need,open(S+'pan/need103.json','w'))
src=open(S+'pan/conv101.py').read().replace('need101','need103').replace('converted101','converted103')
open(S+'pan/conv103.py','w').write(src)
print(subprocess.run(['python3','conv103.py'],cwd=S+'pan',capture_output=True,text=True).stdout[-300:])
conv={r['id']:r for r in json.load(open(S+'pan/converted103.json'))}
out=[]
for r in recs:
    r=conv.get(r['id'],r);a=r.get('asm') or {}
    for k in list(a):
        v=a[k]
        if isinstance(v,dict):
            if v.get('flag')=='other_chromosome': a.pop(k);continue
            if v.get('flag')=='inverted': v['flag']='reoriented_checked'
    if str(r.get('ref','')).startswith('RefSeq v2'):
        a['RefSeq v2.1']={k:v for k,v in {'chr':r['chr'],'start':r.get('start'),'end':r.get('end'),'peak':r.get('peak'),'flag':'as_reported'}.items() if v is not None}
    r['asm']=a;out.append(r)
NEW=json.load(open('attr4.json'))['NEW']
json.dump({'reports':out,'sources':NEW},open(W+'seed_ad98.json','w'),ensure_ascii=False,separators=(',',':'))
print('seed_ad98',len(out),os.path.getsize(W+'seed_ad98.json'))
