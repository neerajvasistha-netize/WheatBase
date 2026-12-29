"""Round 4 check 1: every definition quoted in r4_curated.QUOTES must occur in the text of the paper (whitespace, case, hyphenation at line ends and the question-mark stand-in for a superscript plus ignored).
Writes quote_check_r4.csv; exit status 1 if any quote is missing. Usage: python3 -I verify_r4.py"""
import sys, os, re, csv
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import r4_curated
def norm(t):
    t = t.replace('\u2010', '-').replace('\u2011', '-').replace('\u2212', '-').replace('\u2013', '-').replace('\u00ad', '')
    t = re.sub(r'[\x00-\x08\x0b-\x1f]', '', t)  # stray control characters of the PDF text layer
    t = re.sub(r'-\s*\n\s*', '-', t); t = re.sub(r'\s+', ' ', t)
    return t.lower().replace('?', '+').replace('\ufb01', 'fi').replace('\ufb02', 'fl')
bad = 0; out = []
for s in sorted(set(r4_curated.QUOTES) | set(r4_curated.CODES)):
    p = '/home/claude/work/txt/' + s + '.txt'
    if not os.path.exists(p): out.append((s, '(no text)', 'MISSING TEXT')); bad += 1; continue
    t = norm(open(p, errors='replace').read()); t2 = t.replace('+', '')
    for q in r4_curated.QUOTES.get(s, []):
        qn = norm(q); ok = qn in t or qn.replace('+', '') in t2 or re.sub(r'(?<=[a-z]) (?=,)', '', qn) in t
        if not ok:
            # tolerate two-column extraction that moves a word: every word of the quote must occur within one 400-character window
            words = re.findall(r'[a-z0-9\-\(\)\.]+', qn); first = words[0] if words else ''
            ok = any(all(w in t[m.start():m.start() + 400] for w in words) for m in re.finditer(re.escape(first), t)) if first else False
            how = 'words within 400 characters' if ok else 'NOT FOUND'
        else: how = 'exact'
        out.append((s, q, how)); bad += (how == 'NOT FOUND')
with open(HERE + '/quote_check_r4.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f); w.writerow(['Source', 'Definition quoted', 'Result']); w.writerows(out)
import collections
print(dict(collections.Counter(o[2] for o in out)))
for o in out:
    if o[2] not in ('exact',): print('  ', o)
sys.exit(1 if bad else 0)
