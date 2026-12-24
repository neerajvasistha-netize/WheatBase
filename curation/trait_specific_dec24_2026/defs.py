import sys,re
sid=sys.argv[1]; codes=sys.argv[2:]
t=re.sub(r'\s+',' ',open(f'/home/claude/work/txt/{sid}.txt',errors='replace').read())
for c in codes:
    pats=[r'(.{0,70})\(\s*'+re.escape(c)+r'\s*[,;)]',r'(.{0,40})\b'+re.escape(c)+r'\s*[:=]\s*(.{0,50})',r'(.{0,10})\b'+re.escape(c)+r'\b\s*[,;]?\s*(?:is |was |means )?(?:for |the )?([a-z][a-z \-]{8,50})']
    out=[]
    for p in pats:
        for m in re.finditer(p,t,flags=re.I if p is pats[2] else 0):
            out.append(m.group(0)[-110:]); 
            if len(out)>=2: break
        if len(out)>=2: break
    print(c,'=>',' || '.join(out)[:240] if out else '??')
