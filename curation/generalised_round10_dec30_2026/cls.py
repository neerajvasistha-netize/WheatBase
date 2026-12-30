"""Search the atlas trait classes (atlas_dis.DIS) by keyword. Usage: python3 -I cls.py word [word ...]"""
import sys, os
ENG='/home/claude/wheatnhr-atlas/curation/trait_specific_dec24_2026'; sys.path.insert(0,ENG); os.chdir(ENG)
import atlas_dis as D
for w in sys.argv[1:]:
    print('##',w)
    for n,c,s in D.DIS:
        if w.lower() in n.lower(): print('   ',n,'|',c,'|',s)
