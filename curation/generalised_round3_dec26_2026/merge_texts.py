"""26 Dec 2026: append the text of the papers and supplementary files that the owner added to the Mac folder WheatBase_generalised_traits
(extracted on the Mac by extract_mac.py) to the extracted text of each atlas source, /home/claude/work/txt/<SOURCE>.txt. The earlier text of a source is kept once as <SOURCE>.txt.pre_r3 and always re-used as the base.
Usage: python3 -I merge_texts.py <dir with the extracted <doi folder>.txt files>"""
import glob, json, os, re, shutil, sys, collections
NEW = sys.argv[1]; TXT = '/home/claude/work/txt/'; WEB = '/home/claude/wheatnhr-atlas/web/'
src = {}
for f in glob.glob(WEB + 'seed_*.json'):
    for k, v in (json.load(open(f)).get('sources') or {}).items(): src.setdefault(k, {}).update(v)
def doi_of(v):
    for t in (v.get('url') or '', v.get('citation') or ''):
        m = re.search(r'10\.\d{4,9}/[^\s"<>]+', t)
        if m: return m.group(0).rstrip('.,;)').lower()
d2s = collections.defaultdict(list)
for k, v in src.items():
    d = doi_of(v)
    if d: d2s[d].append(k)
        # sources whose id carries the DOI (EX_10_1007_S00122_015_2492_2)
        # (the id form is lossy, so it is used only when the url and citation hold no DOI)
for k, v in src.items():
    if not doi_of(v):
        m = re.match(r'^EX_(10_\d{4,9})_(.+)$', k)
        if m: d2s[(m.group(1).replace('_', '.') + '/' + m.group(2).lower().replace('_', '-'))].append(k)
san = lambda d: re.sub(r'[^A-Za-z0-9._()-]', '_', d).lower()
byfolder = collections.defaultdict(list)
for d, ss in d2s.items(): byfolder[san(d)] += ss
done = []; missing = []
for p in sorted(glob.glob(NEW + '/10.*.txt')):
    folder = os.path.basename(p)[:-4]
    doi = folder
    sids = byfolder.get(folder.lower(), [])
    if not sids:
        missing.append(folder); continue
    add = open(p, encoding='utf-8', errors='replace').read()
    for sid in sids:
        t = TXT + sid + '.txt'; pre = t + '.pre_r3'
        if os.path.exists(t) and not os.path.exists(pre): shutil.copy(t, pre)
        if os.path.exists(pre): base = open(pre, errors='replace').read()
        else:
            v = src[sid]; base = f"# SOURCE {sid} | records ? | doi {doi}\n# {v.get('citation') or v.get('short') or sid}\n"
        open(t, 'w', encoding='utf-8').write(base.rstrip('\n') + f'\n\n### NEW DOWNLOAD {folder} (folder WheatBase_generalised_traits, 26 Dec 2026)\n' + add)
        done.append((sid, doi, len(add)))
json.dump({'done': done, 'missing': missing}, open('merge_log.json', 'w'))
print('sources written:', len(done), '| folders with no atlas source:', len(missing))
print(missing[:40])
