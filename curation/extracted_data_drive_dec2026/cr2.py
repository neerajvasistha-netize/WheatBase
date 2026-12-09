import glob as _glob, os, pathlib
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
_helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-lit-review/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
_helper = pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found")
LITREV_DIR = str(_helper.parent)
exec(_helper.read_text())
import json,re
A=json.load(open('all.json'));S=A['S'];L=A['L'];C=A['C']
def doi(t):
    m=re.search(r'10\.\d{4,9}/[^\s"<>]+',t or ''); return m.group(0).rstrip('.,;)').lower() if m else None
okl={c['Locus_ID'] for c in C if (c.get('Indep_Verification_Status','').startswith('Verified') and c.get('Indep_Point')) or c.get('v21_Point') or c.get('v21_Start')}
old=json.load(open('crossref.json'))
need=sorted({doi(S[x['Study_ID']].get('DOI_Link')) for x in L if x['Study_ID'] in S} - {None} - set(old))
print(len(need),flush=True)
out=dict(old)
for i in range(0,len(need),50):
    r=verify_dois(need[i:i+50],full=True); out.update(r); print(i,flush=True)
json.dump(out,open('crossref.json','w'))
print(sum(1 for v in out.values() if v.get('ok')), len(out))
