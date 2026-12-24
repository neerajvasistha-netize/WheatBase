RULES = {
 'EX_10_3389_FPLS_2019_00464': {'default': ('Grain protein content', 'Grain protein content')},
 'EX_10_3389_FGENE_2022_1021180': {'default': ('Grain protein content', 'Grain protein content (consensus regions)')},
 'EX_10_3390_IJMS27020827': {'default': ('Wet gluten content', 'Wet gluten content')},
 'EX_10_1186_S12864_026_12693_Z': {'default': ('Plant height', 'Plant height')},
 'EX_10_1371_JOURNAL_PONE_0155494': {'default': ('Anther extrusion', 'Anther extrusion')},
}

RULES.update({
 'DX_WB_B1_0014': {'default': ('Thousand grain weight', 'Thousand-kernel weight')},
 'EX_10_1371_JOURNAL_PONE_0111337': {'default': ('Flour yield', 'Flour yield')},
 'EX_10_1002_TPG2_20500': {'default': ('Dough water absorption', 'Water absorption capacity')},
 'DX_WB_B26_1231': {'default': ('Water-soluble carbohydrates', 'Stem water-soluble carbohydrate content')},
 'DX_WB_B39_1899': {'default': ('Thousand grain weight', 'Grain weight (candidate gene association, TGW)')},
 'DX_WB_B31_1496': {'note': [(r'associated with ([^()]+?) \(', 'GROUP1')]},
 'DX_WB_B36_1739': {'codes': {'Fwd': ('Flour whiteness', 'Flour whiteness degree')}},
 'DX_WB_B17_0797': {'codes': {'MPT': ('Mixograph midline peak time', 'Mixing peak time'), 'MPV': ('Mixograph midline peak value', 'Mixing peak value'),
     'MPW': ('Mixograph midline peak width', 'Mixing peak width'), 'MWP': ('Mixograph midline peak width', 'Mixing peak width'), 'MPI': ('Mixograph midline peak integral', 'Mixing peak integral')}},
 'DX_WB_B28_1339': {'codes': {'Ldg': ('Lodging resistance', 'Lodging'), 'Mdt': ('Mixograph development time', 'Mixing development time'), 'Pkh': ('Mixograph peak height', 'Peak height of mean curve'),
     'Etp': ('Mixograph energy to peak', 'Energy to peak'), 'Fms': ('Mixograph first-minute slope', 'First minute slope'), 'Sap': ('Mixograph slope after peak', 'Slope after peak'),
     'Teg': ('Mixograph total energy', 'Total energy'), 'Bwe': ('Mixograph bandwidth energy', 'Bandwidth energy'), 'Pbw': ('Mixograph peak band width', 'Peak bandwidth'), 'Sv': ('Sedimentation value', 'Sedimentation volume')}},
 'DX_WB_B13_0617': {'codes': {'KRD': ('Grain roundness', 'Kernel roundness'), 'FFD': ('Grain form-density factor', 'Form-density factor'), 'LWR': ('Grain length-width ratio', 'Kernel length-width ratio'),
     'KW': ('Grain width', 'Kernel width'), 'KL': ('Grain length', 'Kernel length'), 'KD': ('Kernel diameter', 'Kernel diameter'), 'KP': ('Grain perimeter', 'Kernel perimeter'), 'KA': ('Grain area', 'Kernel area'), 'TKW': ('Thousand grain weight', 'Thousand-kernel weight')}},
 'DX_WB_B25_1206': {'codes': {'ABS': ('Dough water absorption', 'Water absorption'), 'MC': ('Moisture content', 'Moisture content'), 'GWW': ('Grain water weight per plant', 'Grain water weight per plant'),
     'GSW': ('Grain starch weight per plant', 'Grain starch weight per plant'), 'GPW': ('Grain protein weight per plant', 'Grain protein weight per plant')}},
 'SX_LIU2024GH': {'codes': {'Gh': ('Grain hardness', 'Grain hardness'), 'Abs': ('Dough water absorption', 'Water absorption'), 'Mc': ('Moisture content', 'Moisture content'), 'Gsc': ('Starch content', 'Grain starch content'),
     'Te': ('Dough tensile elongation', 'Tensile elongation'), 'Ta': ('Dough tensile area', 'Tensile area'), 'Mtr': ('Dough maximum tensile resistance', 'Maximum tensile resistance'),
     'Ddt': ('Dough development time', 'Dough development time'), 'Dst': ('Dough stability time', 'Dough stability time')}},
})

RULES['EX_10_3390_PLANTS13182545'] = {'join_loose': True}
RULES['SX_029'] = {'split': True, 'maxsplit': 9, 'ignore_wording': True}

RULES['EX_10_3389_FPLS_2023_1189887'] = {'codes': {
    'GAsC': ('Amylose content', 'Grain amylose content (GAsC)'), 'GApC': ('Amylopectin content', 'Grain amylopectin content (GApC)'),
    'GMP': ('Glutenin macropolymer content', 'Glutenin macropolymer content (GMP)'), 'GPC': ('Grain protein content', 'Grain protein content (GPC)')}, 'numrow': True}
RULES['EX_10_1016_S1002_0160_21_60044_9'] = {'codes': {
    'RCD': ('Root cadmium concentration', 'Root Cd concentration (RCD)'), 'SCD': ('Shoot cadmium concentration', 'Shoot Cd concentration (SCD)'),
    'TF': ('Cadmium translocation factor', 'Cd translocation factor (TF)'), 'SDW': ('Shoot dry weight', 'Shoot dry weight (SDW)'),
    'RDW': ('Root dry weight', 'Root dry weight (RDW)'), 'RL': ('Root length', 'Root length (RL)'), 'SL': ('Shoot length', 'Shoot length (SL)')}}
RULES['EX_10_1007_S00344_025_11917_Y'] = {'codes': {
    'E': ('Transpiration rate', 'Transpiration rate (E)'), 'A': ('Photosynthetic rate', 'Net photosynthetic rate (A)'),
    'gs': ('Stomatal conductance', 'Stomatal conductance (gs)'), 'WUE': ('Instantaneous water use efficiency', 'Instantaneous water use efficiency (WUE)'),
    'TOL': ('Low phosphorus tolerance index', 'Tolerance index (TOL)'), 'MPI': ('Mean productivity index', 'Mean productivity index (MPI)'),
    'Yield': ('Grain yield', 'Grain yield'), 'Harvest_index': ('Harvest index', 'Harvest index')},
    'wordcode': r'^(?:BLINK|FarmCPU|MLM|GLM|CMLM|MLMM|SUPER)\.(.+?)_Y\d(?:_[LO]P)?$', 'split': True, 'maxsplit': 6}

RULES['DX_WB_B28_1365'] = {'codes': {
    'SKHRD': ('Grain hardness', 'Kernel hardness (SKHRD)'), 'SKSIZE': ('Kernel size', 'Kernel size (SKSIZE)'), 'SKWT': ('Single grain weight', 'Kernel weight (SKWT)'),
    'TWT': ('Test weight', 'Test weight (TWT)'), 'WPROT': ('Grain protein content', 'Grain protein (WPROT)'), 'BKFYELD': ('Break flour yield', 'Break flour yield (BKFYELD)'),
    'FYELD': ('Flour yield', 'Total flour yield (FYELD)'), 'MSCOR': ('Milling score', 'Milling score (MSCOR)'), 'FASH': ('Flour ash content', 'Flour ash (FASH)'),
    'FPROT': ('Flour protein content', 'Flour protein (FPROT)'), 'FSDS': ('Sedimentation value', 'Flour SDS sedimentation (FSDS)'),
    'FSRC': ('Sodium carbonate solvent retention capacity', 'Carbonate solvent retention capacity (FSRC)'), 'FSRL': ('Lactic acid solvent retention capacity', 'Lactic acid solvent retention capacity (FSRL)'),
    'FSRS': ('Sucrose solvent retention capacity', 'Sucrose solvent retention capacity (FSRS)'), 'FSRW': ('Water solvent retention capacity', 'Water solvent retention capacity (FSRW)'),
    'FSV': ('Flour swelling volume', 'Flour swelling volume (FSV)'), 'MPTIME': ('Mixograph peak time', 'Mixograph peak time (MPTIME)'),
    'MPH': ('Mixograph peak height', 'Mixograph height (MPH)'), 'MPW': ('Mixograph peak width', 'Mixograph width (MPW)'),
    'MPW2': ('Mixograph width at 2 minutes', 'Mixograph width 2 mins (MPW2)'), 'CODI': ('Cookie diameter', 'Cookie diameter (CODI)')}}

RULES['EX_10_1371_JOURNAL_PONE_0166577'] = {'lead': True}

try:
    from rules_gq import RULES_GQ
    RULES.update(RULES_GQ)
except ImportError:
    pass
