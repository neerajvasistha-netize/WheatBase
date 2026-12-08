import json,gzip,collections,os
d=json.load(open('seqpack/ens.json'))
by=collections.defaultdict(list)
for k,sq in d.items():
    c,r=k.split(':');s,e=map(int,r.split('-'));by[c].append((s,e,sq.upper()))
os.makedirs('/home/claude/wheatnhr-atlas/web/seq',exist_ok=True)
idx={};tot=0
for c in sorted(by):
    off=0;parts=[];L=[]
    for s,e,sq in sorted(by[c]):
        L.append([s,e,off]);parts.append(sq);off+=len(sq)
    idx[c]=L
    with gzip.GzipFile(f'/home/claude/wheatnhr-atlas/web/seq/{c}.txt.gz','wb',compresslevel=9,mtime=0) as fh: fh.write(''.join(parts).encode())
    tot+=os.path.getsize(f'/home/claude/wheatnhr-atlas/web/seq/{c}.txt.gz')
json.dump(idx,open('/home/claude/wheatnhr-atlas/web/seq/index.json','w'),separators=(',',':'))
print(len(d),'regions',round(tot/1e6,1),'MB gz', round(os.path.getsize('/home/claude/wheatnhr-atlas/web/seq/index.json')/1e3),'KB index')
