"""Trait wording (as a record or table gives it) -> (atlas class, trait label). One class = one individual trait; synonyms share a class."""
import re
def clean(w):
    w = re.sub(r'[\u4e00-\u9fff]+', ' ', w or '')          # Chinese labels
    w = re.sub(r'^\s*\d+(\.\d+)+\s+', '', w)                 # section numbers (3.5.8 ...)
    w = w.replace('\xa0', ' ')
    w = re.sub(r'\s*\((?:[A-Za-z0-9*+/,%\s\-\.]{1,24})\)\s*$', '', w)   # trailing (GPC, %) / (PMT)
    w = re.sub(r'\s+', ' ', w).strip(' .,;:')
    return w
# (regex fullmatch on cleaned wording, case-insensitive) -> class
W = [
 (r'(total )?nitrogen( content)?', 'Grain total nitrogen content'),
 (r'crude fat( content)?', 'Grain crude fat content'),
 (r'free amino acids?( content)?', 'Free amino acid content'),
 (r'anthocyanins?( content)?', 'Grain anthocyanin content'),
 (r'baking value', 'Baking value'),
 (r'seed longevity', 'Seed longevity'),
 (r'grain colou?r', 'Grain colour'),
 (r'(field|pre-?harvest) sprouting', 'Pre-harvest sprouting'),
 (r'peak maximum time', 'GlutoPeak peak maximum time (PMT)'),
 (r'energy to 15 s before maximum torque', 'GlutoPeak energy to 15 s before maximum torque (EnAM)'),
 (r'energy to maximum torque', 'GlutoPeak energy to maximum torque (EnMT)'),
 (r'energy after maximum torque', 'GlutoPeak energy after maximum torque (EnPM)'),
 (r'maximum torque', 'GlutoPeak maximum torque (BEM/MT)'),
 (r'torque 15 s after (BEM|maximum torque)', 'GlutoPeak torque 15 s after maximum (PM)'),
 (r'sodium dodecyl sulfate sedimentation|sds sedimentation.*|sedimentation (value|volume)', 'Sedimentation value'),
 (r'(ppo activity|polyphenol oxidase activity|grain polyphenol oxidase( \(ppo\))? activity|grain polyphenol oxidase activity)', 'Polyphenol oxidase activity'),
 (r'dough rheological properties', None),
 (r'grain (copper|cu)( concentration| content)?', 'Grain copper (Cu)'),
 (r'grain (zinc|zn)( concentration| content)?', 'Grain zinc (Zn)'),
 (r'grain (iron|fe)( concentration| content)?', 'Grain iron (Fe)'),
 (r'grain (manganese|mn)( concentration| content)?', 'Grain manganese (Mn)'),
 (r'grain (magnesium|mg)( concentration| content)?', 'Grain magnesium (Mg)'),
 (r'grain (selenium|se)( concentration| content)?', 'Grain selenium (Se)'),
 (r'grain (potassium|k)( concentration| content)?', 'Grain potassium (K)'),
 (r'grain (phosphorus|p)( concentration| content)?', 'Grain phosphorus (P)'),
 (r'grain (calcium|ca)( concentration| content)?', 'Grain calcium (Ca)'),
 (r'(grain )?protein( content| concentration)?|grain protein contents?|gpc|protein content in the 2as region', 'Grain protein content'),
 (r'flour protein( content)?', 'Flour protein content'),
 (r'dough development time', 'Dough development time'),
 (r'(dough )?stability time|dough stability', 'Dough stability time'),
 (r'(dough )?water absorption', 'Dough water absorption'),
 (r'extension area', 'Extensograph surface area'),
 (r'maximum resistance', 'Maximum resistance to extension'),
 (r'yellow endosperm colou?r', 'Yellow pigment content'),
 (r'yellow pigment content', 'Yellow pigment content'),
 (r'grain yield', 'Grain yield'),
 (r'(gluten deformation index in flour|gluten deformation index)( \(gdi.*)?', 'Gluten deformation index'),
 (r'extraction rate( \(%\))?', 'Flour yield'),
 (r'(lactic acid|lactic) src', 'Lactic acid solvent retention capacity'),
 (r'water src', 'Water solvent retention capacity'),
 (r'sucrose src', 'Sucrose solvent retention capacity'),
 (r'sodium carbonate src', 'Sodium carbonate solvent retention capacity'),
 (r'ash content', 'Ash content'),
 (r'fructan', 'Grain fructan content'),
 (r'b-glucan', 'Grain beta-glucan content'),
 (r'flour colou?r( \(whiteness\))?|flour whiteness', 'Flour whiteness'),
 (r'gliadin content', 'Grain gliadin content'),
 (r'grain vitreousness', 'Grain vitreousness'),
 (r'carotenoids?', 'Grain carotenoid content'),
 (r'semolina colou?r', 'Semolina colour'),
 (r'grain weight( \(gw, mg\))?', 'Single grain weight'),
 (r'grain surface area', 'Grain area'),
 (r'cooking loss', 'Pasta cooking loss'),
 (r'cooked firmness', 'Pasta cooked firmness'),
 (r'pasta colou?r( \(pc, cie b\))?', 'Pasta colour'),
 (r'mixogram time to peak|mixing time', 'Mixograph peak time'),
 (r'mixogram peak height', 'Mixograph peak height'),
 (r'mixogram peak width', 'Mixograph peak width'),
 (r'mixogram end height', 'Mixograph end height'),
 (r'8 min tail width', 'Mixograph width at eight minutes'),
 (r'8 min tail height', 'Mixograph value at eight minutes'),
 (r'peak area', 'Mixograph midline peak integral'),
 (r'spike index', 'Spike index'),
 (r'tolerance index', None),
]
WC = [(re.compile(p + r'$', re.I), c) for p, c in W]
def map_word(w):
    """-> (class or None, matched?)"""
    c = clean(w)
    for rx, cls in WC:
        if rx.match(c): return cls, True
    return None, False
