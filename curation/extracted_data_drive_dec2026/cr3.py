import glob as _glob, os, pathlib
_plugins = os.environ.get("CS_PLUGINS") or (os.environ["CS_WORKDIR"].rpartition("/claude-science-work/")[0] if os.environ.get("CS_WORKDIR") else os.environ.get("HOME", "")) + "/.claude/plugins/synced/*"
_helper_files = [f for g in ("", "~g*") for f in _glob.glob(_plugins + "/claude-science" + g + "/skills/sci-core-lit-review/kernel.py") if os.path.isfile(f) and os.access(f, os.R_OK) and (_plugins == os.environ.get("CS_PLUGINS") or os.name == "posix" and all(not s.st_mode & (0o22 if s.st_gid else 2) and s.st_uid in (0, os.getuid()) for s in map(os.stat, [f, *list(pathlib.Path(f).parents)[:8]])))]
_helper = pathlib.Path(max(_helper_files, key=os.path.getctime) if len({f.rpartition("/claude-science")[0] for f in _helper_files}) == 1 else "/helpers-not-found")
LITREV_DIR = str(_helper.parent)
exec(_helper.read_text())
import json,time
CR=json.load(open('crossref.json'))
need=[d for d,v in CR.items() if not v.get('title')]
print(len(need),flush=True)
for i in range(0,len(need),25):
    for t in range(3):
        try:
            r=verify_dois(need[i:i+25],full=True); break
        except Exception as e: print('wait',e,flush=True); time.sleep(30)
    CR.update({k:v for k,v in r.items() if v.get('title')})
    json.dump(CR,open('crossref.json','w')); time.sleep(3)
print(sum(1 for v in CR.values() if v.get('title')),len(CR))
