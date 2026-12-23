"""Country of a first-author address (workbook column 'First-author address only'), used only for locx.aff and the 'Not stated (affiliation: ...)' label."""
import re
NAMES=[('United States',r'\b(usa|u\.s\.a\.?|united states( of america)?)\b'),('United Kingdom',r'\b(uk|u\.k\.|united kingdom|england|scotland|wales|gb)\b'),
 ('China',r"\b(china|people['’]s republic of china|p\. ?r\. ?china)\b"),('Australia',r'\baustralia\b'),('Canada',r'\bcanada\b'),('Germany',r'\bgermany\b'),('Mexico',r'\bmexico\b'),('Japan',r'\bjapan\b'),
 ('France',r'\bfrance\b'),('Switzerland',r'\b(switzerland|ch)\b'),('South Africa',r'\bsouth africa\b'),('Iran',r'\biran\b'),('Denmark',r'\bdenmark\b'),('Austria',r'\baustria\b'),('Poland',r'\bpoland\b'),
 ('Norway',r'\bnorway\b'),('Hungary',r'\bhungary\b'),('Sweden',r'\bsweden\b'),('Bangladesh',r'\bbangladesh\b'),('Argentina',r'\bargentina\b'),('Israel',r'\bisrael\b'),('Italy',r'\bitaly\b'),
 ('India',r'\bindia\b'),('Finland',r'\bfinland\b'),('Ethiopia',r'\bethiopia\b'),('Benin',r'\bbenin\b'),('Estonia',r'\bestonia\b'),('Egypt',r'\begypt\b'),('Netherlands',r'\bnetherlands\b'),
 ('Sri Lanka',r'\bsri lanka\b'),('Russia',r'\b(russia|russian federation)\b'),('Spain',r'\bspain\b'),('Turkey',r'\b(turkey|türkiye)\b'),('Brazil',r'\bbrazil\b'),('Pakistan',r'\bpakistan\b'),('Kazakhstan',r'\bkazakhstan\b'),
 ('Czech Republic',r'\bczech\b'),('Belgium',r'\bbelgium\b'),('Ireland',r'\bireland\b'),('New Zealand',r'\bnew zealand\b'),('Kenya',r'\bkenya\b'),('Morocco',r'\bmorocco\b'),('Syria',r'\bsyria\b'),('Lebanon',r'\blebanon\b')]
US_ST='AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC'.split()
def aff_country(addr):
    t=str(addr or ''); low=t.lower()
    hit=sorted((re.search(p,low).start(),n) for n,p in NAMES if re.search(p,low))
    if hit: return hit[0][1]   # several countries: the first listed address is the first author's
    if re.search(r'\b('+'|'.join(US_ST)+r')\b\s*,?\s*\d{5}',t): return 'United States'
    if re.search(r'\bNSW\s*\d{4}\b',t): return 'Australia'
    return None
MANUAL={'V_Wang2017':'United States','CJ_ci2015050312':'United States','CJ_ci2015070415':'United States','Virdi2016G3':'United States','CJ_yto12170392r':'United States','CGS_10552':'United States',
 'CGS_11162':'China','CGS_11175':'United States','OS_Sadeghabad2017':'Iran','CGS_10843':'Germany','PM_23201001824x':'Germany','EX_10_1146_ANNUREV_ARPLANT_56_032604_144301':'United States','WB25_F05':'United States'}
