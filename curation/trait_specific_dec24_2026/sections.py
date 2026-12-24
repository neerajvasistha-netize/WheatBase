"""Section of each NEW class (existing classes keep theirs)."""
import re, sys, os
_H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _H + '/../grain_quality_dec2026')
import traits as T
EXPLICIT = {
 'Glaucousness': 'Agronomic', 'Plant growth habit': 'Agronomic', 'Plants per square metre': 'Agronomic', 'Sterile spikelet number per spike': 'Spike',
 'Glume colour': 'Pigmentation', 'Awn colour': 'Pigmentation', 'Glume hairiness': 'Spike',
 'Root cadmium concentration': 'Micronutrient', 'Shoot cadmium concentration': 'Micronutrient', 'Cadmium translocation factor': 'Abiotic', 'Cadmium content': 'Micronutrient',
 'Transpiration rate': 'Physiology', 'Stomatal conductance': 'Physiology', 'Instantaneous water use efficiency': 'Use efficiency', 'Relative water content': 'Physiology',
 'Stomatal density': 'Physiology', 'Carbon isotope discrimination': 'Physiology', 'Normalized difference vegetation index': 'Physiology',
 'Low phosphorus tolerance index': 'Abiotic', 'Mean productivity index': 'Abiotic', 'Yield stability index': 'Abiotic', 'Stress tolerance index': 'Abiotic',
 'Emergence rate': 'Phenology', 'Germination rate': 'Phenology', 'Seed vigour': 'Phenology', 'Seed longevity': 'Phenology',
 'Kernel size': 'Grain', 'Grain compactness': 'Grain', 'Grain perimeter': 'Grain', 'Grain area': 'Grain', 'Grain form-density factor': 'Grain', 'Grain width-length ratio': 'Grain',
 'Spike harvest index': 'Spike', 'Water-unextractable pentosan content': 'Quality', 'Stem water-soluble carbohydrate content': 'Agronomic',
 'Grain water weight per plant': 'Yield', 'Grain starch weight per plant': 'Yield', 'Grain protein weight per plant': 'Yield',
 'Mixograph width at 2 minutes': 'Quality', 'Shoot dry weight': 'Agronomic', 'Root dry weight': 'Agronomic', 'Shoot length': 'Agronomic',
 'Grain total nitrogen content': 'Macronutrient', 'Grain free asparagine content': 'Quality',
}
def section(c):
    return EXPLICIT.get(c) or T.section(c)
