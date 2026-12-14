"""Build the D1 import SQL for WheatBase from web/fast/ (the bundles the page loads).

The bundles are generated from web/seed_*.json, which stays the source of truth, so D1 is always a
derived copy and no session has to dump the page to refresh it.

  python3 -I build_d1.py --full                  schema + every row -> d1/full_###.sql
  python3 -I build_d1.py --diff hashes.json      only rows whose hash changed -> d1/diff_###.sql
                                                 (hashes.json: [{"id":..,"hash":..}] read from D1)
Each file stays under ~4 MB and every statement well under D1's 100 KB statement limit.
"""
import json,glob,os,sys,hashlib,argparse
HERE=os.path.dirname(os.path.abspath(__file__))
WEB=os.path.join(HERE,'..','web')
FAST=os.path.join(WEB,'fast')
OUT=os.path.join(HERE,'d1')
REFS=('RefSeq v2.1','RefSeq v1.0')

def load_bundles():
    man=json.load(open(os.path.join(FAST,'manifest.json')))
    tab=None;flags=None;anote=None;recs={}
    order=[]
    for f in man['core']:
        c=json.load(open(os.path.join(FAST,f)))
        if c.get('tab'): tab=c['tab'];flags=c['asmflag'];anote=c.get('asmnote',[])
        T=lambda t,i: tab[t][i] if i is not None and i>=0 else None
        def de(e):
            if not e: return None
            o={}
            ch=T('chr',e[0])
            if ch: o['chr']=ch
            if e[1]>=0: o['flag']=flags[e[1]]
            if e[2] is not None: o['start']=e[2]
            if e[3] is not None: o['end']=e[3]
            if e[4] is not None: o['peak']=e[4]
            if len(e)>5 and e[5]: o.update(e[5])
            return o
        for i in range(len(c['id'])):
            rid=c['id'][i]
            asm={}
            fl=c['fl'][i] or 0
            if fl&2:
                if fl&1 and c['an'][i]>=0: asm['_note']=anote[c['an'][i]]
                a1=de(c['v1'][i]);a2=de(c['v21'][i])
                if a1: asm['RefSeq v1.0']=a1
                if a2: asm['RefSeq v2.1']=a2
            recs[rid]={'id':rid,'name':c['name'][i] or None,'cls':T('cls',c['cls'][i]),'trait':T('disease',c['dis'][i]),
                'chr':T('chr',c['chr'][i]),'start_mb':c['start'][i],'end_mb':c['end'][i],'peak_mb':c['peak'][i],
                'ref':T('ref',c['ref'][i]),'source':T('source',c['src'][i]),'grade':T('grade',c['grade'][i]),
                'marker':c['marker'][i] or None,'pve':(c['pve'][i] or None),'stat':c['stat'][i] or None,
                'effect':c['effect'][i] or None,'donor':T('donor',c['don'][i]),'country':T('country',c['cty'][i]),
                'curation':T('curation',c['cur'][i]),'note':None,'evidence':None,'asm':asm}
            order.append(rid)
    for f,_,_ in man['det']:
        for k,v in json.load(open(os.path.join(FAST,f))).items():
            if k in recs:
                recs[k]['note']=v.get('note') or None
                recs[k]['evidence']=v.get('evidence') or None
    for a,shards in man['asmc'].items():
        for f,_,_ in shards:
            for k,e in json.load(open(os.path.join(FAST,f))).items():
                if k not in recs: continue
                o={};ch=tab['chr'][e[0]] if e[0]>=0 else None
                if ch: o['chr']=ch
                if e[1]>=0: o['flag']=flags[e[1]]
                if e[2] is not None: o['start']=e[2]
                if e[3] is not None: o['end']=e[3]
                if e[4] is not None: o['peak']=e[4]
                if len(e)>5 and e[5]: o.update(e[5])
                recs[k]['asm'][a]=o
    srcs=json.load(open(os.path.join(FAST,'sources.json')))
    papers=json.load(open(os.path.join(FAST,'papers.json')))
    return recs,order,srcs,papers,man

def q(v):
    if v is None: return 'NULL'
    if isinstance(v,bool): return '1' if v else '0'
    if isinstance(v,(int,float)): return repr(v)
    return "'"+str(v).replace("'","''")+"'"

RCOLS=['id','name','cls','trait','chr','start_mb','end_mb','peak_mb','ref','source','grade','marker','pve','stat',
       'effect','donor','country','curation','note','evidence','v21_chr','v21_start','v21_end','v21_peak','v21_flag',
       'v1_chr','v1_start','v1_end','v1_peak','v1_flag','asm','hash']

def row(r):
    a=r['asm'] or {}
    v21=a.get('RefSeq v2.1') or {};v1=a.get('RefSeq v1.0') or {}
    base=[r['id'],r['name'],r['cls'],r['trait'],r['chr'],r['start_mb'],r['end_mb'],r['peak_mb'],r['ref'],r['source'],
          r['grade'],r['marker'],r['pve'],r['stat'],r['effect'],r['donor'],r['country'],r['curation'],r['note'],r['evidence'],
          v21.get('chr'),v21.get('start'),v21.get('end'),v21.get('peak'),v21.get('flag'),
          v1.get('chr'),v1.get('start'),v1.get('end'),v1.get('peak'),v1.get('flag'),
          json.dumps(a,ensure_ascii=False,separators=(',',':')) if a else None]
    h=hashlib.sha1(json.dumps(base,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()[:16]
    return base+[h],h

def fts_row(r):
    return [r['id'],r['name'] or '',r['marker'] or '',r['trait'] or '',r['note'] or '',r['evidence'] or '',r['source'] or '']

class Writer:
    def __init__(self,prefix,limit=4_000_000):
        self.prefix=prefix;self.limit=limit;self.n=0;self.buf=[];self.size=0;self.files=[]
        os.makedirs(OUT,exist_ok=True)
    def add(self,sql):
        self.buf.append(sql);self.size+=len(sql)+1
        if self.size>self.limit: self.flush()
    def flush(self):
        if not self.buf: return
        self.n+=1;fn=f'{self.prefix}_{self.n:03d}.sql'
        open(os.path.join(OUT,fn),'w').write('\n'.join(self.buf)+'\n')
        self.files.append(fn);self.buf=[];self.size=0

def insert_batches(w,table,cols,rows,per=80):
    for i in range(0,len(rows),per):
        chunk=rows[i:i+per]
        vals=','.join('('+','.join(q(v) for v in r)+')' for r in chunk)
        w.add(f'INSERT OR REPLACE INTO {table} ({",".join(cols)}) VALUES {vals};')

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--full',action='store_true');ap.add_argument('--diff')
    a=ap.parse_args()
    recs,order,srcs,papers,man=load_bundles()
    print(f'{len(recs)} records, {len(srcs)} sources, {len(papers)} papers from web/fast/',flush=True)
    for f in glob.glob(os.path.join(OUT,'*.sql')): os.remove(f)
    rows={};hashes={}
    for rid in order:
        r,h=row(recs[rid]);rows[rid]=r;hashes[rid]=h
    if a.full:
        w=Writer('full')
        w.add(open(os.path.join(HERE,'schema.sql')).read())
        w.add("ALTER TABLE reports ADD COLUMN hash TEXT;")
        insert_batches(w,'reports',RCOLS,[rows[i] for i in order],per=40)
        insert_batches(w,'sources',['key','citation','url','short','country','donor','race'],
            [[k,v.get('citation'),v.get('url'),v.get('short'),v.get('country'),v.get('donor'),v.get('race')] for k,v in srcs.items()])
        insert_batches(w,'papers',['id','trait','type','authors','title','journal','link','status','in_atlas','notes'],
            [[p.get('id'),p.get('disease'),p.get('type'),p.get('authors'),p.get('title'),p.get('journal'),p.get('link'),
              p.get('status'),1 if p.get('in_atlas') else 0,p.get('notes')] for p in papers.values()])
        insert_batches(w,'reports_fts',['id','name','marker','trait','note','evidence','src'],
            [fts_row(recs[i]) for i in order],per=40)
        w.add("INSERT OR REPLACE INTO meta (k,v) VALUES ('built',datetime('now')),('records','%d');"%len(recs))
        w.flush()
        print('full import:',len(w.files),'files,',round(sum(os.path.getsize(os.path.join(OUT,f)) for f in w.files)/2**20,1),'MB')
        print('rows written by this import:',len(recs)*2+len(srcs)+len(papers)+2)
    else:
        old={}
        if a.diff and os.path.exists(a.diff):
            d=json.load(open(a.diff))
            it=d['results'] if isinstance(d,dict) and 'results' in d else d
            for e in it: old[e['id']]=e.get('hash')
        changed=[i for i in order if old.get(i)!=hashes[i]]
        gone=[i for i in old if i not in hashes]
        w=Writer('diff')
        if gone:
            for i in range(0,len(gone),100):
                ids=','.join(q(x) for x in gone[i:i+100])
                w.add(f'DELETE FROM reports WHERE id IN ({ids});');w.add(f'DELETE FROM reports_fts WHERE id IN ({ids});')
        insert_batches(w,'reports',RCOLS,[rows[i] for i in changed],per=40)
        if changed:
            for i in range(0,len(changed),100):
                ids=','.join(q(x) for x in changed[i:i+100])
                w.add(f'DELETE FROM reports_fts WHERE id IN ({ids});')
            insert_batches(w,'reports_fts',['id','name','marker','trait','note','evidence','src'],
                [fts_row(recs[i]) for i in changed],per=40)
        insert_batches(w,'sources',['key','citation','url','short','country','donor','race'],
            [[k,v.get('citation'),v.get('url'),v.get('short'),v.get('country'),v.get('donor'),v.get('race')] for k,v in srcs.items()])
        insert_batches(w,'papers',['id','trait','type','authors','title','journal','link','status','in_atlas','notes'],
            [[p.get('id'),p.get('disease'),p.get('type'),p.get('authors'),p.get('title'),p.get('journal'),p.get('link'),
              p.get('status'),1 if p.get('in_atlas') else 0,p.get('notes')] for p in papers.values()])
        w.add("INSERT OR REPLACE INTO meta (k,v) VALUES ('built',datetime('now')),('records','%d');"%len(recs))
        w.flush()
        print(f'changed {len(changed)}, removed {len(gone)} -> {len(w.files)} file(s),',
              round(sum(os.path.getsize(os.path.join(OUT,f)) for f in w.files)/2**20,2),'MB')

if __name__=='__main__': main()
