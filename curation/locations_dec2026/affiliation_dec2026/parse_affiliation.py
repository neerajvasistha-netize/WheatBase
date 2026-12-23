"""Place of a first-author affiliation, read from the printed affiliation text.

place(raw, oa_inst, oa_country_code) -> dict(city, region, country, iso2, inst, how)
The city is taken only from the printed affiliation string: a comma/semicolon separated part that, after removing postal codes,
digits and 'P.O. Box' noise, is exactly the name (or an alternate name) of a city of that country in GeoNames (cities of 15,000+
people). OpenAlex's own institution city is used only when that city is also written in the printed string, because OpenAlex gives
the head-office city for multi-site organisations (CIMMYT, CAAS, AAFC, CSIRO, USDA-ARS). With no city found, the place is the
institution and its country."""
import re, unicodedata
import geonamescache
_g = geonamescache.GeonamesCache()
CITIES = _g.get_cities(); COUNTRIES = _g.get_countries()
def asc(s): return re.sub(r'\s+', ' ', unicodedata.normalize('NFKD', (s or '').replace('’', "'").replace('‘', "'")).encode('ascii', 'ignore').decode().lower()).strip()
_idx = {}   # (iso2, ascii name) -> (population, geoname record)
_all = {}   # (iso2, ascii name) -> every geoname record of that name
for c in CITIES.values():
    for nm in [c['name']] + c.get('alternatenames', []):
        a = asc(nm)
        if len(a) < 3 or not re.fullmatch(r"[a-z' .-]+", a): continue
        for a_ in {a, a.replace('.', '')}:
            k = (c['countrycode'], a_)
            _all.setdefault(k, []).append(c)
            if k not in _idx or c['population'] > _idx[k][0]: _idx[k] = (c['population'], c)
_cjk = {}   # (iso2) -> list of (cjk name, ascii city name)
for c in CITIES.values():
    for nm in c.get('alternatenames', []):
        if re.fullmatch(r'[\u4e00-\u9fff]{2,4}', nm or ''):
            _cjk.setdefault(c['countrycode'], {})
            if nm not in _cjk[c['countrycode']] or c['population'] > _cjk[c['countrycode']][nm][0]: _cjk[c['countrycode']][nm] = (c['population'], c)
_name2iso = {asc(v['name']): k for k, v in COUNTRIES.items()}
_name2iso.update({'usa': 'US', 'u.s.a': 'US', 'united states of america': 'US', 'uk': 'GB', 'united kingdom': 'GB', 'england': 'GB', 'scotland': 'GB', 'wales': 'GB', 'northern ireland': 'GB',
  "people's republic of china": 'CN', 'p.r. china': 'CN', 'pr china': 'CN', 'china': 'CN', 'peoples republic of china': 'CN', 'russia': 'RU', 'russian federation': 'RU', 'iran': 'IR', 'islamic republic of iran': 'IR',
  'south korea': 'KR', 'republic of korea': 'KR', 'korea': 'KR', 'czech republic': 'CZ', 'czechia': 'CZ', 'turkey': 'TR', 'turkiye': 'TR', 'syria': 'SY', 'taiwan': 'TW', 'vietnam': 'VN', 'viet nam': 'VN',
  'the netherlands': 'NL', 'netherlands': 'NL', 'uae': 'AE', 'tanzania': 'TZ', 'bolivia': 'BO', 'venezuela': 'VE', 'laos': 'LA', 'moldova': 'MD', 'macedonia': 'MK', 'ivory coast': 'CI', "cote d'ivoire": 'CI',
  'hong kong': 'HK', 'p. r. china': 'CN', 'pr. china': 'CN', 'brasil': 'BR', 'deutschland': 'DE', 'espana': 'ES', 'schweiz': 'CH', 'suisse': 'CH', 'osterreich': 'AT', 'italia': 'IT'})
_name2iso_nd = {re.sub(r'[.\s]', '', k): v for k, v in _name2iso.items()}
import json as _json, os as _os
_here = _os.path.dirname(_os.path.abspath(__file__))
REGIONS = set()
try:
    for _v in _json.load(open(_os.path.join(_here, 'openalex_inst.json'))).values():
        if _v.get('region'): REGIONS.add(re.sub(r'\s+(f\.d\.|province|prefecture|state|region|department|governorate)$', '', asc(_v['region'])))
except Exception: pass
REGIONS_MANUAL = set(asc(x) for x in '''Anhui,Fujian,Gansu,Guangdong,Guangxi,Guizhou,Hainan,Hebei,Heilongjiang,Henan,Hubei,Hunan,Jiangsu,Jiangxi,Jilin,Liaoning,Qinghai,Shaanxi,Shandong,Shanxi,Sichuan,Yunnan,Zhejiang,Xinjiang,Ningxia,Inner Mongolia,Tibet,
Hokkaido,Aomori,Iwate,Miyagi,Akita,Yamagata,Fukushima,Ibaraki,Tochigi,Gunma,Saitama,Chiba,Kanagawa,Niigata,Toyama,Ishikawa,Fukui,Yamanashi,Nagano,Gifu,Shizuoka,Aichi,Mie,Shiga,Kyoto,Osaka,Hyogo,Nara,Wakayama,Tottori,Shimane,Okayama,Hiroshima,Yamaguchi,Tokushima,Kagawa,Ehime,Kochi,Fukuoka,Saga,Nagasaki,Kumamoto,Oita,Miyazaki,Kagoshima,Okinawa,
Andhra Pradesh,Assam,Bihar,Chhattisgarh,Gujarat,Haryana,Himachal Pradesh,Jharkhand,Karnataka,Kerala,Madhya Pradesh,Maharashtra,Odisha,Punjab,Rajasthan,Tamil Nadu,Telangana,Uttar Pradesh,Uttarakhand,West Bengal,Arunachal Pradesh,
Buenos Aires,Cordoba,Santa Fe,Entre Rios,La Pampa,Tucuman,Salta,Sao Paulo,Parana,Rio Grande do Sul,Minas Gerais,Goias,Nuevo Leon,Jalisco,Sonora,Guanajuato,Puebla,Veracruz,Baja California,
Tehran,Isfahan,Fars,Khuzestan,Alborz,Khorasan Razavi,East Azerbaijan,West Azerbaijan,Kermanshah,Golestan,Mazandaran,Gilan,Kurdistan,Hamadan,Lorestan,Markazi,Qazvin,Zanjan,
New South Wales,Victoria,Queensland,South Australia,Western Australia,Tasmania,Ontario,Quebec,Alberta,Saskatchewan,Manitoba,British Columbia,
Bavaria,Baden-Wurttemberg,Saxony,Saxony-Anhalt,Thuringia,Lower Saxony,North Rhine-Westphalia,Hesse,Brandenburg,Schleswig-Holstein,Mecklenburg-Vorpommern,
Punjab,Sindh,Khyber Pakhtunkhwa,Balochistan,Anatolia,Central Anatolia,Hertfordshire,Norfolk,Cambridgeshire,Oxfordshire,Gloucestershire,Lancashire,Yorkshire,Kent,Surrey,Essex'''.split(','))
REGIONS |= REGIONS_MANUAL
_iso_us = {'AL','AK','AZ','AR','CA','CO','CT','DE','FL','GA','HI','ID','IL','IN','IA','KS','KY','LA','ME','MD','MA','MI','MN','MS','MO','MT','NE','NV','NH','NJ','NM','NY','NC','ND','OH','OK','OR','PA','RI','SC','SD','TN','TX','UT','VT','VA','WA','WV','WI','WY','DC'}
_ADMIN = {  # admin areas worth showing after the city (printed in the string right after the city)
}
def country_name(iso2):
    n = COUNTRIES.get(iso2, {}).get('name', iso2)
    return {'United States': 'United States', 'United Kingdom': 'United Kingdom', 'Iran': 'Iran', 'South Korea': 'South Korea', 'Russia': 'Russia', 'Czechia': 'Czech Republic', 'Syria': 'Syria', 'Taiwan': 'Taiwan'}.get(n, n)
def _parts(raw):
    t = re.sub(r"(?i)\bp\.?\s?r\.?\s?china\b|people['’‘`]?s\s+republic\s+of\s+china", 'China', raw or ''); t = re.sub(r'<[^>]+>', ' ', t); t = re.sub(r'\S+@\S+', ' ', t); t = re.sub(r'(?i)e-?mail[^,;]*', ' ', t)
    return [p.strip() for p in re.split(r'[,;\n\r/|·•]+|\s-\s|\s–\s', t) if p.strip()]
def _clean(p):
    p = re.sub(r'(?i)\bc[eé]dex\b.*', '', p)
    p = re.sub(r'(?i)\b(p\.?\s?o\.?\s*box|postal|post code|postcode|zip|apdo|private bag)\b.*', '', p)
    p = re.sub(r'\b[A-Z]{1,3}[- ]?\d{3,6}\b', ' ', p)      # CH-8046, DE-85354
    p = re.sub(r'\b\d[\d\- ]*\b', ' ', p)                   # postal codes and street numbers
    p = re.sub(r'\b[A-Z]{1,2}\d[A-Z\d]? ?\d[A-Z]{2}\b', ' ', p)  # UK postcodes
    p = re.sub(r'\b[A-Z]\d[A-Z] ?\d[A-Z]\d\b', ' ', p)  # Canadian postcodes
    return re.sub(r'\s+', ' ', p).strip(' .-')
def country_of(raw, hint=None):
    ps = _parts(raw)
    for p in reversed(ps[-4:]):
        a = asc(_clean(p)); a = re.sub(r'\b(the)\b', '', a).strip()
        if a in _name2iso: return _name2iso[a]
        if re.fullmatch(r'(usa|u s a)', a): return 'US'
    low = asc(raw)
    for nm, iso in sorted(_name2iso.items(), key=lambda x: -len(x[0])):
        if len(nm) > 4 and re.search(r'\b' + re.escape(nm) + r'\b', low): return iso
    if re.search(r',\s*(' + '|'.join(_iso_us) + r')\s*,?\s*\d{5}', raw or ''): return 'US'
    return hint
US_STATES = {'AL':'Alabama','AK':'Alaska','AZ':'Arizona','AR':'Arkansas','CA':'California','CO':'Colorado','CT':'Connecticut','DE':'Delaware','FL':'Florida','GA':'Georgia','HI':'Hawaii','ID':'Idaho','IL':'Illinois','IN':'Indiana','IA':'Iowa','KS':'Kansas','KY':'Kentucky','LA':'Louisiana','ME':'Maine','MD':'Maryland','MA':'Massachusetts','MI':'Michigan','MN':'Minnesota','MS':'Mississippi','MO':'Missouri','MT':'Montana','NE':'Nebraska','NV':'Nevada','NH':'New Hampshire','NJ':'New Jersey','NM':'New Mexico','NY':'New York','NC':'North Carolina','ND':'North Dakota','OH':'Ohio','OK':'Oklahoma','OR':'Oregon','PA':'Pennsylvania','RI':'Rhode Island','SC':'South Carolina','SD':'South Dakota','TN':'Tennessee','TX':'Texas','UT':'Utah','VT':'Vermont','VA':'Virginia','WA':'Washington','WV':'West Virginia','WI':'Wisconsin','WY':'Wyoming','DC':'District of Columbia'}
CA_PROV = {'AB':'Alberta','BC':'British Columbia','MB':'Manitoba','NB':'New Brunswick','NL':'Newfoundland and Labrador','NS':'Nova Scotia','ON':'Ontario','PE':'Prince Edward Island','QC':'Quebec','SK':'Saskatchewan'}
AU_ST = {'NSW':'New South Wales','N.S.W.':'New South Wales','VIC':'Victoria','QLD':'Queensland','SA':'South Australia','WA':'Western Australia','TAS':'Tasmania','ACT':'Australian Capital Territory','NT':'Northern Territory'}
_ABBR = {'US': US_STATES, 'CA': CA_PROV, 'AU': AU_ST}
_state_names = {asc(v) for v in US_STATES.values()}
_state_tokens = {t for v in _state_names for t in v.split()}
_INST_WORDS = r'(?i)univers|institut|college|academy|centre|center|laborator|department|school|faculty|research|station|agricultur|council|ministry|foundation|company|co\.|ltd|inc\b|corporation|organization|organisation|service|division|unit\b'
def _is_country(a): return a in _name2iso or re.sub(r'[.\s]', '', a) in _name2iso_nd
def _cands(parts, iso2):
    out = []
    for i, p in enumerate(parts):
        a = asc(p)
        if not a or len(a) < 4 or a in _STOPCITY or _is_country(a): continue
        if iso2 == 'US' and (a in _state_names or p.upper() in US_STATES): continue
        a2 = re.sub(r'^(city of|city|district|town of)\s+', '', a)
        for cand in (a, a2):
            k = (iso2, cand)
            if k in _idx: out.append((i, _idx[k][1], p)); break
    return out
CJK_CITY = {'北京':'Beijing','上海':'Shanghai','天津':'Tianjin','重庆':'Chongqing','南京':'Nanjing','杭州':'Hangzhou','合肥':'Hefei','济南':'Jinan','泰安':'Tai’an','青岛':'Qingdao','扬州':'Yangzhou','武汉':'Wuhan','成都':'Chengdu','郑州':'Zhengzhou','石家庄':'Shijiazhuang','保定':'Baoding','哈尔滨':'Harbin','长春':'Changchun','沈阳':'Shenyang','西安':'Xi’an','杨凌':'Yangling','兰州':'Lanzhou','乌鲁木齐':'Urumqi','太原':'Taiyuan','昆明':'Kunming','福州':'Fuzhou','南昌':'Nanchang','长沙':'Changsha','广州':'Guangzhou','南宁':'Nanning','贵阳':'Guiyang','呼和浩特':'Hohhot','银川':'Yinchuan','西宁':'Xining','洛阳':'Luoyang','新乡':'Xinxiang','徐州':'Xuzhou','苏州':'Suzhou','雅安':'Ya’an','绵阳':'Mianyang','温江':'Chengdu','晋中':'Jinzhong','临汾':'Linfen','石河子':'Shihezi','大庆':'Daqing','平凉':'Pingliang','宿州':'Suzhou'}
_STOPCITY = {'chuo','minami','kita','higashi','nishi','naka','and','the','state','plant','wheat','crop','field','north','south','east','west','center','centre','park','city','college','campus','research','science','sciences','central','union','lake','hill','university','institute'}
def _strip_country(p):
    a = asc(p)
    for nm in sorted(_name2iso, key=lambda x: -len(x)):
        if len(nm) > 3 and a.endswith(' ' + nm): return p[:len(p) - len(nm)].strip(' ,.')
    return p
def first_aff(raw):
    """OpenAlex sometimes joins several affiliations of the first author with ';': keep the first, which ends at its country (or US state + ZIP)"""
    raw = re.sub(r'(?is)^\s*(?:\w+(?:,\s*|\s+and\s+|\s+))*?authors?\s*:\s*', '', raw or '') if re.match(r'(?is)^\s*(first|second|third|corresponding)\b[^:]{0,120}authors?\s*:', raw or '') else (raw or '')
    segs = [x for x in re.split(r';', raw)]
    if len(segs) < 2: return raw
    acc = ''
    for x in segs:
        acc = (acc + '; ' + x) if acc else x
        ps = _parts(x)
        tail = asc(_clean(ps[-1])) if ps else ''
        if tail and _is_country(re.sub(r'\b(the)\b', '', tail).strip()): return acc
        if re.search(r'\b(USA|U\.S\.A\.?)\s*$', x.strip()) or re.search(r'\b[A-Z]{2}\s+\d{5}(-\d{4})?\s*$', x.strip()): return acc
    return raw or ''
def _us_state(raw):
    for m in re.finditer(r'(?:,|\s)\s*([A-Z]{2})\.?(?=[\s,]*(\d{5}|USA|U\.S|United|$))', raw or ''):
        if m.group(1) in US_STATES: return m.group(1)
    low = asc(raw)
    for ab, nm in US_STATES.items():
        if len(nm) >= 5 and re.search(r'\b' + asc(nm) + r'\b(?! state univ| univ)', low) and 'university of ' + asc(nm) not in low: return ab
    return None
def _pick(iso2, name, st):
    recs = _all.get((iso2, name)) or []
    if not recs: return None
    if iso2 == 'US' and st:
        m = [c for c in recs if c.get('admin1code') == st]
        if m: return max(m, key=lambda c: c['population'])
    return max(recs, key=lambda c: c['population'])
def _tidy_region(r):
    r = re.sub(r'(?i)\s+F\.?D\.?$', '', r or '').strip(' .,')
    if not r or re.search(r'(?i)republic|\bof$|\d', r) or len(r) < 4: return None
    return r
def _region_after(parts, i, iso2, cityname):
    for q in parts[i + 1:i + 3]:
        q = q.strip(); qa = asc(q)
        if not q or _is_country(qa) or re.search(_INST_WORDS, q): continue
        ab = _ABBR.get(iso2, {}); k = q.upper().replace('.', '')
        if k in ab: return ab[k]
        if len(q) >= 5 and '.' not in q and len(q.split()) <= 3 and qa != asc(cityname): return _tidy_region(re.sub(r'(?i)\s+(province|state|prefecture|region|district)$', '', q))
        break
    return None
def city_of(raw, iso2, oa_inst=None):
    """the city printed in the affiliation: a part (or a run of words) that is exactly a known city of that country. Returns (geoname, region)"""
    raw = first_aff(raw)
    parts = [_strip_country(_clean(p)) for p in _parts(raw)]
    st = _us_state(raw) if iso2 == 'US' else None
    if iso2 == 'US' and not st and oa_inst and oa_inst.get('country_code') == 'US':
        st = next((ab for ab, nm in US_STATES.items() if asc(nm) == asc(oa_inst.get('region'))), None)
    oa_city = asc((oa_inst or {}).get('city')); oa_reg = asc((oa_inst or {}).get('region'))
    cs = []
    for i, p in enumerate(parts):
        a = asc(p)
        if not a or len(a) < 4 or a in _STOPCITY or _is_country(a): continue
        if iso2 == 'US' and (a in _state_names or p.upper() in US_STATES): continue
        a2 = re.sub(r'^(city of|city|district|town of)\s+', '', a)
        for cand in (a, a2):
            if (iso2, cand) in _idx: cs.append((i, cand, p)); break
    # a region written after the city ('Tsukuba, Ibaraki', 'Changchun, Jilin') is not the city
    keep = []
    for n, (i, a, p) in enumerate(cs):
        if (a in REGIONS or a == oa_reg) and a != oa_city and (n > 0 or any(a == asc(x) for x in parts[i + 1:i + 2])) and len(cs) > 1: continue
        if n > 0 and a in REGIONS and a != oa_city: continue
        keep.append((i, a, p))
    if keep:
        hit = next((k for k in keep if k[1] == oa_city), None) or keep[-1]
        i, a, p = hit
        g = _pick(iso2, a, st)
        return g, _region_after(parts, i, iso2, g['name']) or (US_STATES[g['admin1code']] if iso2 == 'US' and g.get('admin1code') in US_STATES and st else None)
    # one run of words with no commas ('195 Dafoe Rd. Winnipeg MB Canada', 'USDA-ARS Raleigh North Carolina USA')
    full = ' '.join(p for p in parts if p)
    toks = re.findall(r"[^\W\d_]+(?:[-'][^\W\d_]+)*", full)
    cj = [j for j, t in enumerate(toks) if asc(t) in _name2iso]
    ce = max(cj or [len(toks)])
    lo = (lambda n: max(0, ce - 4 - n)) if cj else (lambda n: 0)
    best = None
    for n in (3, 2, 1):
        for j in range(lo(n), ce - n + 1):
            a = asc(' '.join(toks[j:j + n]))
            if len(a) >= 5 and (iso2, a) in _idx and not re.search(_INST_WORDS, a) and a not in _STOPCITY and not (iso2 == 'US' and (a in _state_names or all(t in _state_tokens for t in a.split()))) and not (j > 0 and asc(toks[j - 1]) in ('of', 'de', 'del', 'du', 'la')): best = a
    if best:
        g = _pick(iso2, best, st)
        return g, (US_STATES[st] if iso2 == 'US' and st else None)
    if iso2 == 'CN' and re.search(r'[\u4e00-\u9fff]', raw or ''):
        hits = [(raw.rfind(nm), en) for nm, en in CJK_CITY.items() if nm in raw]
        if hits:
            hits.sort(); en = hits[-1][1]; g = _pick('CN', asc(en), None)
            return (g or {'name': en}), None
    return None, None
_STREET = r'(?i)\b(road|rd|street|st|avenue|ave|drive|lane|strasse|straße|str|via|rue|calle|box|building|bldg|campus|park|hall|floor|suite|route|apdo|postal|domaine|unit|block|no|po)\b'
def place_before_country(raw, iso2):
    ps = [_strip_country(_clean(p)) for p in _parts(first_aff(raw))]
    ps = [p for p in ps if p and not _is_country(asc(p))]
    ab = _ABBR.get(iso2, {})
    while ps and (ps[-1].upper().replace('.', '') in ab or len(ps[-1]) <= 3 or asc(ps[-1]) in REGIONS_MANUAL or (iso2 == 'US' and asc(ps[-1]) in _state_names)): ps.pop()
    if not ps: return None
    q = ps[-1]
    if re.search(_INST_WORDS, q) or re.search(_STREET, q) or ' of ' in q.lower() or len(q.split()) > 2 or len(q) < 4 or not re.fullmatch(r"[^\W\d_]+(?:[ '.-][^\W\d_]+)*", q): return None
    if iso2 == 'US' and asc(q) in _state_names: return None
    if asc(q) in REGIONS_MANUAL or asc(q) in _STOPCITY: return None
    return q
def place(raw, oa_inst=None, oa_cc=None):
    """oa_inst: dict(name, city, region, country, country_code) of the first-author institution, or None"""
    hint = (oa_cc or (oa_inst or {}).get('country_code') or None)
    raw = first_aff(raw)
    iso = country_of(raw, hint)
    if not iso: return None
    out = {'iso2': iso, 'country': country_name(iso), 'city': None, 'region': None, 'how': 'country only'}
    c, reg = city_of(raw, iso, oa_inst)
    if c:
        out['city'] = c['name']; out['region'] = reg; out['how'] = 'city printed in the affiliation'
    elif oa_inst and oa_inst.get('city') and asc(oa_inst['city']) in asc(raw) and oa_inst.get('country_code') == iso:
        out['city'] = oa_inst['city']; out['region'] = _tidy_region(oa_inst.get('region')); out['how'] = 'OpenAlex city, also printed in the affiliation'
    if not out['city'] and iso == 'MX' and re.search(r'(?i)\bmexico,?\s*(d\.?\s?f\.?|city)\b|\bciudad de m[eé]xico\b', raw): out['city'] = 'Mexico City'; out['how'] = 'place name printed before the country'
    if not out['city']:
        q = place_before_country(raw, iso)
        if q: out['city'] = q; out['how'] = 'place name printed before the country'
    if not out['city'] and oa_inst and oa_inst.get('type') == 'education' and oa_inst.get('city') and oa_inst.get('country_code') == iso and asc(oa_inst.get('name')) and asc(oa_inst['name']).replace('the ', '') in re.sub(r'\buniv\b\.?', 'university', asc(raw)).replace('the ', ''):
        out['city'] = oa_inst['city']; out['region'] = _tidy_region(oa_inst.get('region')); out['how'] = 'university city (OpenAlex)'
    if out['city'] and not out['region'] and oa_inst and oa_inst.get('city') and asc(oa_inst['city']) == asc(out['city']) and oa_inst.get('region'): out['region'] = _tidy_region(oa_inst['region'])
    if out['region'] and asc(out['region']) in (asc(out['country']), asc(out['city'] or ''), 'taiwan'): out['region'] = None
    return out

_RANK = {'city printed in the affiliation': 0, 'OpenAlex city, also printed in the affiliation': 1, 'university city (OpenAlex)': 2, 'place name printed before the country': 3, 'country only': 4}
def _merged(r):
    """one string that holds several authors' affiliations"""
    if re.match(r'(?is)^\s*(first|second|third|corresponding|these|equal)\b', r) and re.search(r'(?i)authors?', r[:150]): return True
    if len(r) > 300 or r.count(';') >= 2: return True
    n = 0
    low = asc(r)
    for nm in ('china', 'usa', 'united states', 'germany', 'australia', 'canada', 'india', 'japan', 'france', 'mexico', 'united kingdom'):
        n += len(re.findall(r'\b' + nm + r'\b', low))
    return n >= 2
def best_place(raws, oa_inst=None, oa_cc=None):
    """Place of the first author's affiliation. The first listed affiliation is used; a later listed one only when it adds a city and lies in the same country.
    Strings that merge several authors' affiliations are used only when nothing else is available."""
    rs = [r for r in (raws or []) if r and len(r.strip()) > 12 and not re.match(r'(?i)^\s*(these|both|all)\s+authors', r)]
    if not rs: return None, None
    single = [r for r in rs if not _merged(r)] or rs
    first = None; best = None
    for r in single[:4]:
        pl = place(r, oa_inst, oa_cc)
        if not pl: continue
        if first is None: first = (pl, r)
        if pl['iso2'] != first[0]['iso2']: continue
        if best is None or _RANK[pl['how']] < _RANK[best[0]['how']]: best = (pl, r)
    return best if best else (None, None)
