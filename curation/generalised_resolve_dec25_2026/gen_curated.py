"""Reviewed extra wordings for the 25 Dec 2026 generalised-class round (second pass, caption wordings read in the papers). Each new class names ONE trait.
SYN: lower-case wording as a table caption words it -> atlas class; NEWC: new class -> section (also set by sections.section). lookup(w) -> class or None."""
import re
NEWC = {'Spike extension length': 'Spike', 'Vitamin B1 content': 'Quality', 'Vitamin B2 content': 'Quality'}
SYN = {
 'spike extension length': 'Spike extension length',                      # DX_WB_B30_1463: every locus table is for SEL
 'vitamin b1 content': 'Vitamin B1 content', 'vitamin b1': 'Vitamin B1 content',   # DX_WB_B17_0831 Table 2
 'vitamin b2 content': 'Vitamin B2 content', 'vitamin b2': 'Vitamin B2 content',   # DX_WB_B17_0831 Table 3
 'gy vector': 'Grain yield',                                              # DX_WB_B1_0041: GY = grain yield (abstract and keywords), tables 1 and 2 are for the GY vector
 'gmoc': 'Grain molybdenum (Mo)', 'grain mo concentration': 'Grain molybdenum (Mo)',   # SX_039: GMoC = grain Mo concentration
 'ppo activiy': 'Polyphenol oxidase activity',                            # DX_WB_B16_0773 caption (sic)
 'wheat dwarf virus resistance': 'Wheat dwarf virus', 'wdv resistance': 'Wheat dwarf virus',   # EX_10_1007_S00122_023_04349_3
}
def key(w): return re.sub(r'[^a-z0-9]+', ' ', (w or '').lower()).strip()
SYN = {key(k): v for k, v in SYN.items()}
def lookup(w):
    return SYN.get(key(w))
