"""Step 6: turn the downloaded Europe PMC supplementary zips into '--- SHEET' / '--- TABLE' text and append, with the JATS tables of step 5,
to /home/claude/work/txt/<SOURCE>.txt (the original text of each source is kept once as <SOURCE>.txt.pre_online and always re-used as the base)."""
import glob, json, os, re, shutil, subprocess, sys, zipfile, io, csv
import openpyxl
HERE=os.path.dirname(os.path.abspath(__file__)); TXT='/home/claude/work/txt/'; EP='/home/claude/work/epmc/'; ET='/home/claude/work/epmc_txt/'; SUP='/home/claude/work/epmc_suppl/'
os.makedirs(SUP,exist_ok=True)
src=json.load(open(HERE+'/gq_sources.json')); ep=json.load(open(HERE+'/epmc_cache.json'))
def cell(v): return '' if v is None else re.sub(r'\s+',' ',str(v)).strip()
def xlsx_text(p):
    out=[]
    try: wb=openpyxl.load_workbook(p,read_only=True,data_only=True)
    except Exception as e: return ['(xlsx not readable: %s)'%e]
    for ws in wb.worksheets:
        out.append('--- SHEET '+ws.title)
        for i,row in enumerate(ws.iter_rows(values_only=True)):
            if i>6000: out.append('(truncated)'); break
            out.append('\t'.join(cell(c) for c in row).rstrip('\t'))
    return out
def xls_text(p):
    import xlrd
    out=[]
    try: wb=xlrd.open_workbook(p)
    except Exception as e: return ['(xls not readable: %s)'%e]
    for sh in wb.sheets():
        out.append('--- SHEET '+sh.name)
        for i in range(min(sh.nrows,6000)): out.append('\t'.join(cell(c) for c in sh.row_values(i)).rstrip('\t'))
    return out
def docx_text(p):
    import docx
    out=[]
    try: d=docx.Document(p)
    except Exception as e: return ['(docx not readable: %s)'%e]
    for ti,t in enumerate(d.tables):
        out.append('--- TABLE tbl[%d]'%ti)
        for r in t.rows:
            cells=[]; prev=None
            for c in r.cells:
                if c._tc is prev: continue
                prev=c._tc; cells.append(cell(c.text))
            out.append('\t'.join(cells))
    out.append('### DOCX TEXT')
    out+= [cell(p_.text) for p_ in d.paragraphs if cell(p_.text)]
    return out
def csv_text(p,delim=None):
    raw=open(p,'rb').read().decode('utf-8','replace'); 
    delim=delim or ('\t' if raw.count('\t')>raw.count(',') else ',')
    out=['--- SHEET '+os.path.basename(p)]
    for i,row in enumerate(csv.reader(io.StringIO(raw),delimiter=delim)):
        if i>6000: break
        out.append('\t'.join(cell(c) for c in row))
    return out
def pdf_text(p):
    try: t=subprocess.run(['pdftotext','-layout',p,'-'],capture_output=True,text=True,timeout=120).stdout
    except Exception as e: return ['(pdf not readable)']
    return ['### PDF '+os.path.basename(p)]+t.splitlines()[:4000]
def zip_text(pm):
    z=EP+pm+'.suppl.zip'
    if not os.path.exists(z): return []
    d=SUP+pm+'/'; os.makedirs(d,exist_ok=True)
    out=[]
    try: zf=zipfile.ZipFile(z)
    except Exception: return []
    for n in zf.namelist():
        if n.endswith('/') or '..' in n: continue
        base=os.path.basename(n); p=d+re.sub(r'[^A-Za-z0-9._-]','_',base)
        if not os.path.exists(p): open(p,'wb').write(zf.read(n))
        ext=base.lower().rsplit('.',1)[-1]
        out.append('--- zip member '+base)
        if ext=='xlsx' or ext=='xlsm': out+=xlsx_text(p)
        elif ext=='xls': out+=xls_text(p)
        elif ext=='docx': out+=docx_text(p)
        elif ext in ('csv','tsv','txt'): out+=csv_text(p)
        elif ext=='pdf': out+=pdf_text(p)
        else: out.append('(%s file not converted)'%ext)
    return out
done=0; tot=0
by_pm={}
for s in src:
    d=s['doi']; pm=(ep.get(d) or {}).get('pmcid') if d else None
    if pm and os.path.exists(ET+pm+'.txt'): by_pm.setdefault(pm,[]).append(s['source'])
for pm,sids in sorted(by_pm.items()):
    add=open(ET+pm+'.txt',encoding='utf-8').read().splitlines()+zip_text(pm)
    for sid in sids:
        p=TXT+sid+'.txt'; pre=p+'.pre_online'
        if os.path.exists(p) and not os.path.exists(pre): shutil.copy(p,pre)
        base=open(pre,errors='replace').read() if os.path.exists(pre) else ''
        open(p,'w',encoding='utf-8').write(base+'\n### ONLINE '+pm+' (Europe PMC full text and supplementary files)\n'+'\n'.join(add)+'\n')
        done+=1
    print(pm,sids,len(add),'lines')
print('sources written',done)
