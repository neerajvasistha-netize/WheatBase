"""Step 5: convert JATS XML tables (Europe PMC full text) to the '--- TABLE <label> <caption>' text blocks that
curation/trait_specific_dec24_2026/join.py reads, one tab-separated row per table row (colspan/rowspan expanded).
Output: /home/claude/work/epmc_txt/<PMCID>.txt"""
import glob, json, os, re
from lxml import etree
OUT='/home/claude/work/epmc_txt/'; os.makedirs(OUT,exist_ok=True)
def txt(el):
    return re.sub(r'\s+',' ',''.join(el.itertext())).strip()
def grid(tbl):
    rows=[]; pend={}
    for ri,tr in enumerate(tbl.iter('tr')):
        row=[]; ci=0
        cells=[c for c in tr if c.tag in ('td','th')]
        def fill():
            nonlocal ci
            while (ri,ci) in pend:
                row.append(pend.pop((ri,ci))); ci+=1
        fill()
        for c in cells:
            t=txt(c); cs=int(c.get('colspan') or 1); rs=int(c.get('rowspan') or 1)
            for k in range(cs):
                row.append(t)
                for r2 in range(1,rs): pend[(ri+r2,ci)]=t
                ci+=1
            fill()
        rows.append(row)
    return rows
n_tab=0
for f in sorted(glob.glob('/home/claude/work/epmc/PMC*.xml')):
    pm=os.path.basename(f)[:-4]
    try: root=etree.parse(f).getroot()
    except Exception as e: print(pm,'parse error',e); continue
    out=[]
    for tw in root.iter('table-wrap'):
        label=txt(tw.find('label')) if tw.find('label') is not None else ''
        cap=tw.find('caption'); cap=txt(cap) if cap is not None else ''
        tbl=tw.find('.//table')
        if tbl is None: continue
        g=grid(tbl)
        if len(g)<2: continue
        out.append('--- TABLE %s %s'%(label,cap[:300])); n_tab+=1
        for r in g: out.append('\t'.join(r))
        foot=tw.find('.//table-wrap-foot')
        if foot is not None: out.append('FOOTNOTE: '+txt(foot)[:600])
        out.append('')
    # also keep title + abstract + methods headings for context
    title=txt(root.find('.//article-title')) if root.find('.//article-title') is not None else ''
    ab=root.find('.//abstract'); ab=txt(ab) if ab is not None else ''
    hdr=['### TITLE '+title,'### ABSTRACT '+ab,'']
    open(OUT+pm+'.txt','w',encoding='utf-8').write('\n'.join(hdr+out))
    print(pm,len([l for l in out if l.startswith('--- TABLE')]),'tables', '|',title[:70])
print('tables total',n_tab)
