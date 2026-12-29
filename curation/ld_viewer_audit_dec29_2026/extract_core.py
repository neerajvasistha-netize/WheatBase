# Writes ldcore.js (the page's LD statistics, block rule and file readers, no DOM) from web/index.html,
# so that the tests run on the code that the page runs.   python3 extract_core.py [path/to/index.html]
import sys
src=sys.argv[1] if len(sys.argv)>1 else '../../web/index.html'
s=open(src,encoding='utf-8').read()
a=s.index('function ldErfc(x)'); b=s.index('/* ---- LD and haplotype viewer: page part ---- */')
open('ldcore.js','w').write(s[a:b]+"\nmodule.exports={ldPair,ldCompute,ldBlocks,ldHaps,ldMulti,ldIndexFile,ldDecode,ldThin,ldNuc,ldRng,ldChrName};\n")
print('ldcore.js written')
