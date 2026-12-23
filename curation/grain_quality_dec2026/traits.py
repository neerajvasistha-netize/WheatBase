"""Trait name (as in WheatBase_Traits_References.xlsx, sheet Loci) -> atlas trait class, section.
A class names ONE individual trait. Different wordings of the same measured quantity share a class (the record keeps the exact
wording in its `trait` field); a quantity with no class gets a new class named after it, in its section (owner rule, Dec 2026)."""
import re
SYN = {
 'Grain protein content': ['Grain protein content', 'Grain protein concentration', 'Protein content'],
 'Falling number': ['Falling number', 'Hagberg falling number'],
 'Sedimentation value': ['SDS sedimentation volume', 'Sedimentation volume', 'Sedimentation value', 'Zeleny sedimentation value', 'Zeleny sedimentation volume', 'Flour sedimentation'],
 'Grain hardness': ['Grain hardness', 'Kernel hardness', 'Single-kernel hardness (SKCS)', 'Grain hardness index', 'Kernel hardness index', 'Single-kernel hardness index (SKCS)', 'Near-infrared hardness index', 'Particle size index'],
 'Test weight': ['Test weight', 'Hectolitre weight'],
 'Flour yield': ['Flour yield', 'Flour yield (type 550)', 'Milling yield'],
 'Dough stability time': ['Dough stability time', 'Dough stability', 'Farinograph stability'],
 'Dough development time': ['Dough development time', 'Dough mixing development time', 'Farinograph dough development time'],
 'Dough water absorption': ['Water absorption', 'Farinograph water absorption', 'Farinograph absorption', 'Bake water absorption', 'Flour water absorption'],
 'Wet gluten content': ['Wet gluten content', 'Wet gluten concentration'],
 'Starch content': ['Grain starch content', 'Grain starch concentration', 'Total starch content'],
 'Flour colour': ['Flour colour', 'Flour color', 'Flour colour index'],
 'Grain colour': ['Grain colour'],
 'Yellow pigment content': ['Yellow pigment content'],
 'Grain copper (Cu)': ['Grain copper content', 'Grain copper concentration'],
 'Grain iron (Fe)': ['Grain iron concentration', 'Grain iron content'],
 'Grain zinc (Zn)': ['Grain zinc concentration', 'Grain zinc content'],
 'Grain manganese (Mn)': ['Grain manganese content', 'Grain manganese concentration'],
 'Grain cadmium (Cd)': ['Grain cadmium content'],
 'Grain selenium (Se)': ['Grain selenium content', 'Grain selenium concentration'],
 'Grain magnesium (Mg)': ['Grain magnesium concentration'],
 'Grain calcium (Ca)': ['Grain calcium concentration', 'Grain calcium content'],
 'Grain phosphorus (P)': ['Grain phosphorus concentration'],
 'Grain potassium (K)': ['Grain potassium concentration'],
 'Grain sulphur (S)': ['Grain sulphur concentration'],
 'Thousand grain weight': ['Thousand-kernel weight', 'Thousand-grain weight'],
 'Single grain weight': ['Kernel weight', 'Single kernel weight'],
 'Grain length': ['Grain length'], 'Grain width': ['Grain width'], 'Grain roundness': ['Grain roundness'],
 'Plant height': ['Plant height'], 'Grain yield': ['Grain yield'],
 'Days to heading': ['Heading date', 'Days to heading'], 'Days to flowering': ['Days to flowering', 'Flowering time'], 'Days to maturity': ['Days to maturity'],
 'Tiller number': ['Tiller number', 'Total tiller number', 'Tillers per plant'], 'Spike length': ['Spike length'],
 'Spikelet number per spike': ['Spikelets per spike'], 'Grain number per spike': ['Seeds per spike', 'Grains per spike'],
 'Lodging resistance': ['Lodging resistance'], 'Pre-harvest sprouting': ['Pre-harvest sprouting resistance', 'Sprouting index'],
 'Plant growth habit': ['Juvenile growth habit', 'Early growth habit'], 'Stem solidness': ['Mature stem solidness'],
}
SYN.update({  # synonyms of quantities that have no class yet: the class is created under the first name
 'Bread loaf volume': ['Bread loaf volume', 'Loaf volume', 'Bread volume'],
 'Dough breakdown time': ['Dough breakdown time', 'Dough time to breakdown', 'Farinograph time to breakdown'],
 'Mixing tolerance index': ['Mixing tolerance index', 'Dough mixing tolerance', 'Farinograph mixing tolerance index'],
 'Peak viscosity': ['Peak viscosity', 'RVA peak viscosity'],
 'Breakdown viscosity': ['Breakdown viscosity', 'RVA breakdown viscosity'],
 'Final viscosity': ['Final viscosity', 'Final paste viscosity', 'RVA final viscosity'],
 'Setback viscosity': ['Setback viscosity', 'RVA setback viscosity'],
 'Pasting peak time': ['Pasting peak time', 'RVA peak time'],
 'Flour protein content': ['Flour protein content'],
})
SYNMAP = {a: c for c, v in SYN.items() for a in v}
SPLIT = {  # one atom that names two traits -> two atoms (the paper's own wording kept in the note)
 'Kernel and flour protein content': ['Grain protein content', 'Flour protein content'],
 'Grain zinc and iron content': ['Grain zinc content', 'Grain iron content'],
}
# sections of new classes (first match wins)
def section(cls):
    c = cls
    if re.search(r'^Grain lead|^Grain selenium', c): return 'Micronutrient'
    if re.search(r'(utili[sz]ation|use) efficiency', c): return 'Use efficiency'
    if re.search(r'\b(Shoot|Root|Total) (selenium|iron|copper|manganese|zinc)|Root to shoot (copper|iron|zinc|manganese)', c): return 'Micronutrient'
    if re.search(r'\b(Shoot|Root|Total) (magnesium|potassium|phosphorus|calcium|sulphur)|Root to shoot (phosphorus|potassium|magnesium)|^Grain (potassium|zinc) amount', c): return 'Macronutrient' if 'potassium' in c or 'magnesium' in c or 'phosphorus' in c else 'Micronutrient'
    if re.search(r'lutein|lycopene|anthocyanin|^Grain lightness|^Yellow index|^Grain colour', c): return 'Pigmentation'
    if re.search(r'dry weight|Root to shoot dry|Productive tiller|Mature stem', c): return 'Agronomic'
    if re.search(r'^Germination index', c): return 'Phenology'
    if re.search(r'^Spike|^Spikelet', c): return 'Spike'
    if re.search(r'^(Grain|Kernel) (diameter|thickness|area)|^Grain (length|width)', c): return 'Grain'
    return 'Quality'
def klass(atom, dis):
    """-> (class, is_new). dis = set of existing class names"""
    c = SYNMAP.get(atom, atom)
    return c, c not in dis
