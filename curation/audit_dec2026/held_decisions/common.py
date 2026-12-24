DEC={}   # id -> dict of field updates + 'why'
KEEP={}  # id -> reason it is left unchanged
NEWCLS={} # new DIS class -> (colour, section)
def D(i,**k): 
    assert i not in DEC and i not in KEEP,i
    DEC[i]=k
def K(i,why):
    assert i not in DEC and i not in KEEP,i
    KEEP[i]=why
