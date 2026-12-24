import sys,pickle,collections,re
sys.path.insert(0,'.')
import engine,abbr,alias,lib
tg=pickle.load(open('/home/claude/work/tg.pkl','rb'))
for sid in sys.argv[1:]:
    L=[r for f,r in tg if r['source']==sid]
    un=[r for r in L if not engine.resolve(r)[0]]
    nc=collections.Counter()
    for r in un:
        m=engine.GENERIC_NAME.match(r.get('name') or '')
        nc[m.group(1) if m else '-']+=1
    c=engine.ctx(sid)
    print('==',sid,len(L),'unres',len(un),'| name codes',dict(nc.most_common(12)))
    print('   lex:',', '.join(f'{k}={v[0][:20]}' for k,v in list(c['lex'].items())[:30]))
    # harvested but unmapped
    raw=abbr.harvest(sid)
    print('   unmapped:',', '.join(f'{k}={v[0][0][:22]}' for k,v in raw.items() if k not in c['lex'] and len(k)<=6)[:380])
