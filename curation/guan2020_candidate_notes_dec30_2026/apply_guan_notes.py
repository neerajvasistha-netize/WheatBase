"""Add what Guan et al. 2020 (TAG 133:2639-2653, doi 10.1007/s00122-020-03622-z) say about the nine candidate genes of the
4B QTL cluster (Table S8) to the notes of SX-G0006 .. SX-G0014 in web/seed_sx18.json.
Only text taken from the Discussion (pp. 2649-2650 of the journal) is added. Existing sentences, classes and positions are not changed.
Run:  python3 -I apply_guan_notes.py [--apply]   (dry run by default). Safe to run twice."""
import json, sys, os
SEED = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'web', 'seed_sx18.json')
MARK = 'candidate status read from the Discussion of the source paper (30 Dec 2026)'
NOT_LIKELY = {'TraesCS4B02G152700', 'TraesCS4B02G221000', 'TraesCS4B02G231000', 'TraesCS4B02G236200'}
OPEN = {'TraesCS4B02G044600', 'TraesCS4B02G181700', 'TraesCS4B02G272300', 'TraesCS4B02G287900', 'TraesCS4B02G292300'}
COMMON = (' What the paper says of these nine genes (Discussion, pp. 2649-2650): rice chromosome 3 carries 19 cloned genes for grain-shape traits, '
          'nine of them have wheat orthologues in the 4B QTL interval (28.69-586.46 Mb), listed in Table S8 as possible candidate genes; '
          'no consistent differential expression among the nine orthologues was found between the two NIL pairs.')
TXT_NOT = (' For this gene the paper found no sequence difference between the parents ND3338 and JD6 in their whole-genome resequencing data '
           '(data not shown) and concludes that it is not likely the candidate gene.')
TXT_OPEN = ' The paper leaves this gene open: more detailed studies are needed to validate whether it is a true candidate gene.'
EV_NOT = '; the paper concludes it is not likely the candidate gene (no sequence difference between the parents ND3338 and JD6)'
EV_OPEN = '; the paper leaves it open (further validation needed)'

def main(apply):
    d = json.load(open(SEED, encoding='utf-8'))
    n = 0
    for r in d['reports']:
        if r.get('source') != 'SX_GUAN2020' or not str(r.get('id', '')).startswith('SX-G'):
            continue
        g = r['name']
        if g not in NOT_LIKELY | OPEN:
            continue
        if MARK in (r.get('curation') or ''):
            print('already done', r['id'], g); continue
        add_n, add_e = (TXT_NOT, EV_NOT) if g in NOT_LIKELY else (TXT_OPEN, EV_OPEN)
        r['note'] = r['note'] + COMMON + add_n
        r['evidence'] = r['evidence'] + add_e
        r['curation'] = (r.get('curation') or '') + ' | ' + MARK
        n += 1
        print('update', r['id'], g, 'not likely' if g in NOT_LIKELY else 'open')
    print('records changed:', n)
    if apply and n:
        json.dump(d, open(SEED, 'w', encoding='utf-8'), ensure_ascii=False, separators=(', ', ': '))
        print('written', SEED)

if __name__ == '__main__':
    main('--apply' in sys.argv)
