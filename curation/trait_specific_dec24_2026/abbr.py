"""Harvest abbreviation -> full name pairs from a paper's extracted text, and read trait codes in the lines that mention a record."""
import re, collections, sys
sys.path.insert(0, '.')
import join, lines
P1 = re.compile(r"([A-Za-z][A-Za-z0-9 ,\-/'’()%]{3,90}?)\s*\(\s*([A-Za-z][A-Za-z0-9*+\-]{1,9})\s*(?:[,;:][^)]{0,14})?\)")
P2 = re.compile(r"\b([A-Z][A-Za-z0-9]{1,9})\s*(?:[,\-–:=]|\s{2,})\s*([A-Za-z][a-z][A-Za-z \-/']{3,60}?)(?=[;,.)]|\s{3,}|$)")
def subseq_ok(abbr, words_):
    a = re.sub(r'[^a-z]', '', abbr.lower()); ini = ''.join(w[0].lower() for w in words_ if w)
    i = 0
    for ch in a:
        j = ini.find(ch, i)
        if j < 0: return False
        i = j + 1
    return True
def harvest(sid, maxn=400):
    txt = ''
    for b in join.parse(sid):
        if b['kind'] == 'pdf':
            txt += '\n'.join(r[0] for r in b['rows']) + '\n'
    txt = re.sub(r'[ \t]+', ' ', txt)
    out = collections.defaultdict(collections.Counter)
    for m in P1.finditer(txt):
        full, ab = m.group(1), m.group(2)
        ws = re.split(r'[\s]+', full.strip())
        ws = [w for w in ws if w]
        for k in range(1, min(9, len(ws)) + 1):
            suf = ws[-k:]
            if subseq_ok(ab, [re.sub(r'^[(\-]|[),]$', '', w) for w in suf]) and (len(re.sub('[^A-Za-z]', '', ab)) <= k + 2 or k >= 2):
                out[ab][' '.join(suf).strip(' ,;:-')] += 1; break
    for m in P2.finditer(txt):
        ab, full = m.group(1), m.group(2).strip()
        if subseq_ok(ab, full.split()) and len(ab) >= 2:
            out[ab][full] += 1
    return {k: v.most_common(2) for k, v in out.items() if k.upper() == k or any(c.isupper() for c in k)}
if __name__ == '__main__':
    h = harvest(sys.argv[1])
    for k, v in sorted(h.items()): print(k, '=', ' | '.join(f'{a} ({n})' for a, n in v))
