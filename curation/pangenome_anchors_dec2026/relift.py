import json,glob,csv,os,re,sys,collections
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','liftover_tools'));import liftover_atlas as L
import gzip
HERE=os.path.dirname(os.path.abspath(__file__))
# Chromosome lengths (24 Dec 2026 position check): a lifted position past the end of the chromosome is never kept.
_LEN=json.load(open(os.path.join(HERE,'..','position_range_fix_dec24_2026','chr_lengths.json')))
def _end_mb(asm,ch):
    if asm=='RefSeq v1.0': x=_LEN['refseq_v1.0'].get(ch); return x/1e6+0.0005 if x else None
    if asm=='RefSeq v2.1': x=_LEN['refseq_v2.1_extent'].get(ch); return x/1e6+0.005 if x else None
    x=_LEN['cultivars_Mb'].get(asm,{}).get(ch); return x+0.05 if x else None
def beyond(asm,ch,*vals):
    "True if any coordinate (Mb) lies past the end of chromosome ch in assembly asm"
    e=_end_mb(asm,ch)
    return e is not None and any(v is not None and v>e for v in vals)
c=json.load(gzip.open(os.path.join(HERE,'..','liftover_tools','_ref_cache.json.gz'),'rt'))
ref={g:tuple(v) for g,v in c['ref'].items()}
v21={g:tuple(v) for g,v in c['v21'].items()}
rev=collections.defaultdict(list);[rev[ch].append((g,(ch,p))) for g,(ch,p) in v21.items()]
anc=collections.defaultdict(list);[anc[ch].append((g,(ch,p))) for g,(ch,p) in ref.items()]
NAMES={"alchemy":"Alchemy","arinalrfor":"ArinaLrFor","jagger":"Jagger","julius":"Julius","kariega":"Kariega","lancer":"Lancer","landmark":"Landmark","mace":"Mace","mattis":"SY Mattis","norin61":"Norin 61","paragon":"Paragon","renan":"Renan","stanley":"Stanley"}
T={}
for f in sorted(glob.glob(os.path.join(HERE,'anchors_*.tsv.gz'))):
    k=re.sub(r'anchors_Triticum_aestivum_','',os.path.basename(f)).split('.')[0]
    T[NAMES[k]]={r['v11_gene']:(r['chr'],float(r['mid_Mb'])) for r in csv.DictReader(gzip.open(f,'rt'),delimiter='\t')}
REDO={'unmapped','few_anchors','wide_gap',None}
GOOD={'ok':3,'inverted':2,'other_chromosome':1,'wide_gap':1,'few_anchors':0,'unmapped':-1,None:-2}
def v1(r):
    a=r.get('asm') or {}
    if str(r.get('ref','')).startswith('RefSeq v1'):
        if r.get('start') is not None: return r['chr'],r['start'],r['end'] if r.get('end') is not None else r['start'],r.get('end') is not None
        if r.get('peak') is not None: return r['chr'],r['peak'],r['peak'],False
    x=a.get('RefSeq v1.0')
    if isinstance(x,dict) and (x.get('start') is not None or x.get('peak') is not None):
        s=x.get('start',x.get('peak'));e=x.get('end',s);return x.get('chr') or r['chr'],s,e,x.get('start') is not None and x.get('end') is not None and x['end']!=x['start']
    if str(r.get('ref',''))=='RefSeq v2.1' or isinstance(a.get('RefSeq v2.1'),dict):
        if str(r.get('ref',''))=='RefSeq v2.1' and (r.get('start') is not None or r.get('peak') is not None):
            s=r['start'] if r.get('start') is not None else r['peak']; e=r['end'] if r.get('end') is not None else s; ch=r['chr']
        else:
            y=a.get('RefSeq v2.1') or {}
            if str(r.get('ref','')).startswith('RefSeq v1') or y.get('flag') not in ('as_reported','v2.0_as_reported'): return None
            s=y.get('start',y.get('peak')); e=y.get('end',s); ch=y.get('chr') or r['chr']
        if s is None or not re.match(r'^[1-7][ABD]$',str(ch)): return None
        iv=e!=s; back=L.lift(ch,min(s,e),max(s,e),rev,ref)
        if 'start' not in back: return None
        c1=back.get('chr',ch)
        if beyond('RefSeq v1.0',c1,back['start'],back['end']): return None
        a['RefSeq v1.0']={'chr':c1,'flag':'converted from RefSeq v2.1',**({'start':back['start'],'end':back['end']} if iv else {'peak':back['start']})}
        return c1,back['start'],back['end'],iv
    return None
stat=collections.Counter()
def fix(r):
    a=r.get('asm')
    if not a or '_note' in a and len(a)==1: return False
    need=[n for n in NAMES.values() if (a.get(n) or {}).get('flag') in REDO or n not in a]
    if not need: return False
    p=v1(r)
    if not p: stat['no v1 coords']+=1; return False
    ch,s,e,iv=p; ch=ch if re.match(r'^[1-7][ABD]$',str(ch)) else r['chr']
    if not re.match(r'^[1-7][ABD]$',str(ch)): stat['bad chr']+=1; return False
    s,e=min(s,e),max(s,e); ch_=False
    for n in need:
        res=L.lift(ch,s,e,anc,T[n]); o={'chr':res.get('chr'),'flag':res['flag']}
        if 'start' in res: o.update({'start':res['start'],'end':res['end']} if iv else {'peak':res['start']})
        if beyond(n,o.get('chr'),o.get('start'),o.get('end'),o.get('peak')): o={'chr':None,'flag':'unmapped'}; stat['past chromosome end']+=1
        old=a.get(n) or {}
        if GOOD[o['flag']]>GOOD.get(old.get('flag'),-2) or n not in a:
            a[n]=o; ch_=True; stat['improved '+o['flag']]+=1
        else: stat['kept']+=1
    return ch_
if __name__=='__main__':
    W=os.path.join(HERE,'..','..','web')+'/'
    for f in sorted(glob.glob(W+'seed*.json')):
        try: d=json.load(open(f))
        except: continue
        if not isinstance(d,dict) or not isinstance(d.get('reports'),list): continue
        n=sum(fix(r) for r in d['reports'])
        if n:
            raw=open(f).read(); compact=raw.count('\n')<5 and ', ' not in raw[:2000]
            json.dump(d,open(f,'w'),ensure_ascii=False,**({'separators':(',',':')} if compact else {}))
            print(os.path.basename(f),n,flush=True)
    print(stat)
