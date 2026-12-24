import sys,pickle,collections,re
sys.path.insert(0,'.')
import lib,words,join,lines
tg=pickle.load(open('/home/claude/work/tg.pkl','rb'))
def run(sid,n=6,w=210,start=0,filt=None):
    L=[r for f,r in tg if r['source']==sid]
    if filt: L=[r for r in L if re.search(filt,r.get('name','')+' '+(r.get('note') or ''))]
    ix=lines.index(sid); LL=lines.lines_of(sid)
    step=max(1,len(L)//n)
    for r in L[start::step][:n]:
        ks=join.keys_of(r); h=lines.hits(sid,ks,ix)
        print('*',r['id'],'|',r.get('name'),'|',(lib.cand(r) or '')[:40],'|',(r.get('note') or '')[:110].replace('\n',' '))
        for k in h[:2]:
            print('    L%d [%s]'%(k,LL[k][1][:25]),re.sub(r'\s+',' ',LL[k][3])[:w])
if __name__=='__main__':
    a=sys.argv; run(a[1],int(a[2]) if len(a)>2 else 6,int(a[3]) if len(a)>3 else 210,0,a[4] if len(a)>4 else None)
