import glob as _glob, os, pathlib
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
_helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-lit-review/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
_helper = pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found")
LITREV_DIR = str(_helper.parent)
exec(_helper.read_text())
import json,re,difflib
D=json.load(open('dx.json'));A=json.load(open('all.json'));S=A['S']
CR=json.load(open('crossref.json'));fix={}
def norm(s): return re.sub(r'[^a-z0-9 ]','',(s or '').lower())
for k,p in D['papers'].items():
    if 'Crossref' in p['notes']: continue
    sid=k[6:]; ref=S[sid].get('Reference') or ''
    t=re.sub(r'^.*?\(\d{0,4}\)\.?\s*','',ref); t=re.sub(r'^[A-Z][a-z]+ et al\. - \d{4} - ','',t)[:200]
    try: r=crossref_lookup(t)
    except Exception as e: print('err',e); continue
    if r:
        sim=difflib.SequenceMatcher(None,norm(r['title'])[:120],norm(t)[:120]).ratio()
        print(round(sim,2),'|',t[:60],'=>',r['title'][:60],r['doi'])
        if sim>0.85: fix[sid]=r['doi']
json.dump(fix,open('titlefix.json','w'))
v=verify_dois(list(fix.values()),full=True)
CR.update({k:x for k,x in v.items() if x.get('title')}); json.dump(CR,open('crossref.json','w'))
print(len(fix))
