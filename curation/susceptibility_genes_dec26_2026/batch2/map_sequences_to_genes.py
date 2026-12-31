"""Map GenBank sequences cited by the susceptibility-gene papers to IWGSC RefSeq v1.1 high-confidence genes (31 Dec 2026).

The reference is the coding sequences of the atlas itself (web/gb/cds_<chr>.txt, 2 bits per base, one gene per entry; the
gene id is TraesCS<chr>02G<n:06d>). For each query the 12-mers of both strands are looked up on every chromosome with numpy,
genes are ranked by the number of query 12-mers they share, and the five best are re-scored by difflib.SequenceMatcher
(matched bases / query length = approximate identity). Run:  python3 -I map_sequences_to_genes.py [fasta]  (writes seqmap_hits.json)
Tool versions: Python 3.13.18, numpy as installed in the container (see README).
"""
import base64, difflib, json, os, sys
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
FA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), 'genbank_sequences_31dec2026.fasta')
K = 12
CHRS = [f'{i}{g}' for i in range(1, 8) for g in 'ABD']
LUT = np.full(256, 255, dtype=np.uint8)
for i, c in enumerate('ACGT'): LUT[ord(c)] = i
COMP = str.maketrans('ACGTN', 'TGCAN')
def rc(s): return s.translate(COMP)[::-1]
def load_chr(c):
    t = open(f'{ROOT}/web/gb/cds_{c}.txt').read(); k = t.index('\n')
    H = json.loads(t[:k]); b = np.frombuffer(base64.b64decode(t[k + 1:].strip()), dtype=np.uint8)
    L = int(H['o'][-1] + H['l'][-1]); p = np.arange(L)
    bases = ((b[p >> 2] >> ((p & 3) * 2)) & 3).astype(np.uint8)
    return H, bases
def kmers(arr, k=K):
    n = len(arr) - k + 1
    v = np.zeros(n, dtype=np.int64)
    for j in range(k): v = (v << 2) | arr[j:j + n].astype(np.int64)
    return v
def read_fasta(f):
    out, name = {}, None
    for line in open(f):
        line = line.strip()
        if line.startswith('>'): name = line[1:].split()[0]; out[name] = [line[1:], '']
        elif name: out[name][1] += line.upper()
    return {k: (v[0], v[1]) for k, v in out.items()}
def enc(s): return LUT[np.frombuffer(s.encode(), dtype=np.uint8)]
def gseq(H, bases, i):
    o, L = H['o'][i], H['l'][i]; s = ''.join('ACGT'[x] for x in bases[o:o + L])
    return s

def per_chr(q, chrs, DB=None, KM=None, top=3):
    """Best genes on the named chromosomes only (both strands): list of dicts with matched bases and identity to the gene."""
    DB = DB or {c: load_chr(c) for c in chrs}; out = {}
    sets = {}
    for strand, s in (('+', q), ('-', rc(q))):
        a = enc(s); a = a[a < 4]; sets[strand] = np.unique(kmers(a))
    for c in chrs:
        H, bases = DB[c]; offs = np.array(H['o']); L = np.array(H['l']); kc = kmers(bases); cand = {}
        for strand, ks in sets.items():
            hit = np.nonzero(np.isin(kc, ks))[0]
            if not len(hit): continue
            gi = np.searchsorted(offs, hit, side='right') - 1
            ok = hit + K <= offs[gi] + L[gi]; gi, keys = gi[ok], kc[hit][ok]
            pairs = np.unique(np.stack([gi, keys], axis=1), axis=0)
            ug, cnt = np.unique(pairs[:, 0], return_counts=True)
            for g, n in zip(ug, cnt):
                if n >= 8 and n > cand.get((int(g), strand), 0): cand[(int(g), strand)] = int(n)
        best = sorted(cand.items(), key=lambda kv: -kv[1])[:top]; rows = []
        for (g, strand), n in best:
            gs = gseq(H, bases, g); qq = q if strand == '+' else rc(q)
            m = sum(b.size for b in difflib.SequenceMatcher(None, qq, gs, autojunk=False).get_matching_blocks() if b.size >= 8)
            rows.append({'gene': f"TraesCS{c}02G{H['n'][g]:06d}", 'chr': c, 'matched': m, 'glen': len(gs), 'ident_g': round(m / len(gs), 3), 'ident_q': round(m / len(q), 3)})
        out[c] = sorted(rows, key=lambda r: -r['matched'])
    return out
def main():
    Q = read_fasta(FA)
    DB = {c: load_chr(c) for c in CHRS}
    KM = {c: kmers(DB[c][1]) for c in CHRS}
    res = {}
    for acc, (desc, q) in Q.items():
        if len(q) < 60: continue
        sets = {}
        for strand, s in (('+', q), ('-', rc(q))):
            a = enc(s); a = a[a < 4]
            sets[strand] = np.unique(kmers(a))
        cand = []
        for c in CHRS:
            H, bases = DB[c]; offs = np.array(H['o'])
            for strand, ks in sets.items():
                hit = np.nonzero(np.isin(KM[c], ks))[0]
                if not len(hit): continue
                gi = np.searchsorted(offs, hit, side='right') - 1
                ok = hit + K <= offs[gi] + np.array(H['l'])[gi]
                gi = gi[ok]; hitpos = hit[ok]
                if not len(gi): continue
                # distinct query kmers per gene
                keys = KM[c][hitpos]
                pairs = np.unique(np.stack([gi, keys], axis=1), axis=0)
                ug, cnt = np.unique(pairs[:, 0], return_counts=True)
                for g, n in zip(ug, cnt):
                    if n >= 8: cand.append((int(n), c, int(g), strand))
        cand.sort(reverse=True)
        top = []
        for n, c, g, strand in cand[:6]:
            H, bases = DB[c]; gs = gseq(H, bases, g); qq = q if strand == '+' else rc(q)
            sm = difflib.SequenceMatcher(None, qq, gs, autojunk=False)
            m = sum(b.size for b in sm.get_matching_blocks() if b.size >= 8)
            gid = f"TraesCS{c}02G{H['n'][g]:06d}"
            top.append({'gene': gid, 'chr': c, 'strand': strand, 'kmers': n, 'qlen': len(q), 'glen': len(gs), 'matched': m, 'ident_q': round(m / len(q), 3), 'ident_g': round(m / len(gs), 3)})
        res[acc] = {'desc': desc, 'len': len(q), 'top': sorted(top, key=lambda x: -x['matched'])}
        print(acc, len(q), desc[:70])
        for t in res[acc]['top'][:4]: print('    ', t['gene'], t['strand'], 'k', t['kmers'], 'matched', t['matched'], 'id/query', t['ident_q'], 'id/gene', t['ident_g'], 'glen', t['glen'])
    json.dump(res, open(os.path.join(os.path.dirname(__file__), 'seqmap_hits.json'), 'w'), indent=1)
if __name__ == '__main__':
    main()
