import json,sys,re,collections
sys.path.insert(0,'.');sys.path.insert(0,'../../p26')
from nm import n2,split_markers; from look2 import pos; import interp as I
import place_records as PR
S='/tmp/claude-0/-home-claude/00583e43-a309-532b-9f1b-7957bcf4ea95/scratchpad/'
A={r['id']:r for r in json.load(open(S+'cmap/all_now.json'))['reports']}
U={r['Atlas ID']:r for r in json.load(open(S+'lod/unpos.json'))}
AG=json.load(open(S+'s2/agents.json')); P2=json.load(open(S+'s2/pos_s2.json'))
TOK=re.compile(r"[A-Za-z][A-Za-z0-9_\-\.]*\d[A-Za-z0-9_\-\.]*|\d{6,8}")
def toks(s):
    s=re.sub(r'\([^)]*cM[^)]*\)','',str(s))
    out=[]
    for t in TOK.findall(s):
        t=t.strip('.-_')
        if re.fullmatch(r'\d{1,2}[ABD]?[SL]?',t) or re.fullmatch(r'(19|20)\d\d',t) or len(t)<3: continue
        if re.fullmatch(r'[1-7][ABD][SL]?\.?\d*',t): continue
        out.append(t)
    return out
def place(m,ch):
    p=pos(m,ch)
    if p and p[2]=='RefSeq v1.0': return (p[1],p[1],p[3])
    k=(n2(m),ch)
    if k in PR.EP: x=PR.EP[k];return (x,x,'in-silico PCR')
    q=I.interp(m,ch)
    if q and q[0]!='conflict': return (q[0],q[1],'interpolated on the '+q[2])
    return None
res=[];why=collections.Counter()
for rid,u in U.items():
    a=A.get(rid);
    if not a: why['not in atlas']+=1;continue
    ch=a.get('chr')
    if ch not in PR.CEN: why['chromosome not placeable']+=1;continue
    cand=[];phys=[];src=[]
    g=AG.get(rid)
    if g and g.get('paper_matches') and g.get('pos_status') in ('markers_given','physical_given'):
        for f in ('peak_marker','left_marker','right_marker'):
            if g.get(f): cand+= [(t,'paper '+f.split('_')[0]) for t in toks(g[f])]
        for x in g.get('linked_markers') or []: cand+=[(t,'paper linked') for t in toks(x)][:1]
        ph=g.get('physical') or {}
        if ph.get('start') is not None: phys.append(('agent',ph,g.get('pos_where')))
        src.append('paper read ('+str(g.get('pos_where'))[:80]+')')
    for h in P2.get(rid,[])[:3]:
        for c in h['markers']: cand+=[(t,'Sheet2') for t in toks(c)]
        for c in h['phys']: phys.append(('sheet2',c,h['hdr'][:60]))
        src.append('Sheet2')
    if not cand and not phys: why['no data']+=1;continue
    seen=set();P=[]
    for m,s in cand:
        if n2(m) in seen: continue
        seen.add(n2(m));q=place(m,ch)
        if q: P.append((m,q[0],q[1],q[2],s))
    rec=dict(id=rid,name=a.get('name'),chr=ch,arm=PR.arm_of(a),P=P,phys=phys,src=src)
    if P:
        lo=min(p[1] for p in P);hi=max(p[2] for p in P)
        if hi-lo>30:
            pk=[p for p in P if 'peak' in p[4]] or P[:1]
            lo,hi=min(p[1] for p in pk),max(p[2] for p in pk)
            if hi-lo>30: rec['status']='markers disagree';res.append(rec);why['markers disagree']+=1;continue
        c=PR.CEN[ch];arm=rec['arm'];rec['lo'],rec['hi']=lo,hi
        if arm and ((arm=='S' and lo>c+15) or (arm=='L' and hi<c-15)): rec['status']='rejected (arm)'
        else: rec['status']='placed'
    else: rec['status']='physical only' if phys else 'markers not placeable'
    why[rec['status']]+=1;res.append(rec)
print(why);json.dump(res,open(S+'s2/pos_props.json','w'),indent=1)
