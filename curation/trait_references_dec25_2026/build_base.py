import json,collections,re,pickle
F='/home/claude/wheatnhr-atlas/web/fast/'
tab=json.load(open(F+'core01.json'))['tab']
src=json.load(open(F+'sources.json'))
DIS=json.load(open('/tmp/DIS.json'))
sec={d[0]:d[2] for d in DIS}
cls_n=[]
pairs=collections.defaultdict(lambda:{'n':0,'words':collections.Counter(),'nowording':0,'types':collections.Counter()})
trait_tot=collections.Counter(); trait_words=collections.defaultdict(collections.Counter); trait_nowd=collections.Counter()
for i in range(1,10):
    c=json.load(open(F+'core%02d.json'%i))
    for d,s,r,cl in zip(c['dis'],c['src'],c['rt'],c['cls']):
        t=tab['disease'][d]; k=tab['source'][s]
        p=pairs[(t,k)]; p['n']+=1; p['types'][tab['cls'][cl]]+=1
        trait_tot[t]+=1
        if r>=0:
            w=tab['trait'][r]; p['words'][w]+=1; trait_words[t][w]+=1
        else:
            p['nowording']+=1; trait_nowd[t]+=1
pickle.dump({'pairs':dict(pairs),'trait_tot':trait_tot,'trait_words':dict(trait_words),'trait_nowd':trait_nowd},open('base.pkl','wb'))
print('pairs',len(pairs),'traits with records',len(trait_tot))
# stats: distinct wordings
rows=[]
for t,n in trait_tot.items():
    w=trait_words.get(t,{})
    rows.append((t,sec.get(t,'?'),n,len(w),trait_nowd[t]))
rows.sort(key=lambda r:-r[3])
print('top by distinct wordings (trait, section, records, distinct wordings, no wording):')
for r in rows[:40]: print(r)
