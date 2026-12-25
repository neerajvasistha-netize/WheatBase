"""Full citations for papers whose atlas citation is only a cut-off title or a file name (25 Dec 2026).
The DOI of each was found by title + year search in the Crossref REST API (api.crossref.org) and the record read before use.
Usage: python3 -I fetch_citations.py  -> citation_fixes.json  (source id -> citation, DOI, link, publisher, journal, year)"""
import urllib.request, urllib.parse, json, time, re, html, os
HERE = os.path.dirname(os.path.abspath(__file__))
# atlas source id -> DOI found in Crossref (title and year agree with the atlas entry)
MAP = {
 'EX_0299_MARKER_TRAIT_ASSOCIATION_ANALYSIS_FOR_HEADI': '10.5937/ratpov1101113t',
 'EX_TRKULJA_ET_AL_2011_10_5937_RATPOV1101113T': '10.5937/ratpov1101113t',
 'EX_0476_USE_OF_RECOMBINANT_SUBSTITUTION_LINES_FOR_G': '10.1023/a:1017530002612',
 'EX_0539_MOLECULAR_MAPPING_OF_THE_SUPPRESSOR_GENE_IG': '10.1266/ggs.85.43',
 'EX_0546_GENETIC_MAPPING_OF_A_MUTANT_GENE_PRODUCING': '10.1007/bf03195606',
 'EX_0548_GENETIC_MAPPING_OF_THE_GENE_AFFECTING_POLYP': '10.1007/bf03194624',
 'EX_0567_SATURATION_MAPPING_OF_A_GENE_RICH_RECOMBINA': '10.1093/genetics/154.2.823',
 'EX_0661_WHOLE_GENOME_QTL_ANALYSIS_OF_STAGONOSPORA_N': '10.1094/phyto-02-11-0040',
 'EX_0812_IDENTIFICATION_OF_QTLS_FOR_BYDV_TOLERANCE_I': '10.1023/a:1020883414410',
 'EX_AYALA_ET_AL_2002_10_1023_A_1020883414410': '10.1023/a:1020883414410',
 'EX_0969_DETECTION_OF_LOCI_CONTROLLING_SEED_DORMANCY': '10.1007/s001220000494',
 'EX_0975_QTL_ANALYSIS_OF_BREAD_MAKING_QUALITY_IN_WHE': '10.1007/s001220051420',
 'EX_10_1016_S1016_8478_2_TXT': '10.1016/s1016-8478(23)10722-9',
 'EX_10_1016_J_JIA_2026_0': '10.1016/j.jia.2026.01.032',
 'EX_10_1007_S11104_006_0030_3': '10.1007/s11104-006-0030-3',
 'EX_10_1146_ANNUREV_ARPLANT_56_032604_144301': '10.1146/annurev.arplant.56.032604.144301',
}
def get(u):
    for i in range(5):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'WheatBase-curation/1.0'}), timeout=30))['message']
        except Exception as e:
            if '429' in str(e): time.sleep(8); continue
            raise
def pubname(raw, doi):
    l = (raw or '').lower()
    for k, v in (('springer', 'Springer Nature'), ('elsevier', 'Elsevier'), ('wiley', 'Wiley'), ('phytopathological', 'APS (American Phytopathological Society)'), ('scientific societies', 'APS (American Phytopathological Society)'), ('oxford university press', 'Oxford University Press'), ('annual reviews', 'Annual Reviews'), ('canadian science', 'Canadian Science Publishing')):
        if k in l: return v
    if doi.startswith('10.1016/s1016-8478'): return 'Elsevier'      # Molecules and Cells, hosted by Elsevier
    return raw or 'Publisher not identified'
IMPR = {'10.1007': 'Springer (link.springer.com)', '10.1016': 'ScienceDirect (sciencedirect.com)'}
out = {}; cache = {}
for src, doi in MAP.items():
    if doi not in cache:
        cache[doi] = get('https://api.crossref.org/works/' + urllib.parse.quote(doi)); time.sleep(1.2)
    m = cache[doi]
    au = m.get('author', []); fam = [a.get('family', '') for a in au]
    names = ', '.join((a.get('given', '') + ' ' + a.get('family', '')).strip() for a in au[:6]) + (' et al.' if len(au) > 6 else '')
    yr = (m.get('issued', {}).get('date-parts') or [[None]])[0][0]
    ti = html.unescape(re.sub('<[^>]+>', '', (m.get('title') or [''])[0])); jn = html.unescape((m.get('container-title') or [''])[0])
    vol = m.get('volume'); pg = m.get('page')
    cit = f"{names} ({yr}) {ti}. {jn}" + (f" {vol}" if vol else '') + (f":{pg}" if pg else '') + f" https://doi.org/{m['DOI']}"
    short = (fam[0] if fam else '?') + (' et al.' if len(fam) > 2 else (' and ' + fam[1] if len(fam) == 2 else '')) + f" ({yr})"
    out[src] = {'citation': cit, 'short': short, 'doi': m['DOI'], 'link': 'https://doi.org/' + m['DOI'], 'basis': 'DOI found by title and year in Crossref (25 Dec 2026)', 'pub': pubname(m.get('publisher'), m['DOI']), 'imprint': IMPR.get(m['DOI'].split('/')[0]), 'journal': jn, 'year': yr}
    print(src[:40], '|', short, '|', ti[:70], '|', out[src]['pub'])
json.dump(out, open(HERE + '/citation_fixes.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
