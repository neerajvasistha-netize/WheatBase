import sys,pickle,collections,re
sys.path.insert(0,'.')
import lib,words,join,lines,abbr,alias
tg=pickle.load(open('/home/claude/work/tg.pkl','rb'))
def namecode(nm):
    m=re.match(r'^[qQ]\.?\s?([A-Za-z]{1,8}?)(?:[|/][A-Za-z]+)?(?:[.\-_ ]|\d)',nm or '')
    return m.group(1) if m else None
def lexicon(sid):
    lex=abbr.harvest(sid); out={}
    for ab,v in lex.items():
        full=v[0][0]
        c=alias.lookup(full) or alias.lookup(re.sub(r'^(and|the|of)\s+','',full))
        out[ab]=(full,c)
    return out
def probe(sid,extra=()):
    lex=lexicon(sid)
    L=[r for f,r in tg if r['source']==sid]
    codes=set(lex)|set(extra)
    ix=lines.index(sid)
    nc=collections.Counter(); lc=collections.Counter(); multi=collections.Counter()
    for r in L:
        c=namecode(r.get('name'))
        if c: nc[c]+=1
        h=lines.code_hits(sid,r,codes,use=('name',),ix=ix) or lines.code_hits(sid,r,codes,use=('name','marker','note'),ix=ix)
        multi[len(h)]+=1
        for k in h: lc[k]+=1
    print('==',sid,len(L),'records; codes per record:',dict(sorted(multi.items())))
    print('name codes:',dict(nc.most_common(14)))
    for k,n in lc.most_common(25):
        f,c=lex.get(k,('?',None)); print(f'  {k:8} {n:4} {f[:44]:44} -> {c or alias.A.get(k.lower()) and "g:"+alias.A.get(k.lower())}')
    un=[ (k,v[0]) for k,v in lex.items() if k not in lc and v[1]]
    print('  lexicon (mapped, unused):',', '.join(f'{k}={v[1][:18]}' for k,v in list(lex.items()) if v[1] and k not in lc)[:600])
if __name__=='__main__':
    for s in sys.argv[1:]: probe(s)
