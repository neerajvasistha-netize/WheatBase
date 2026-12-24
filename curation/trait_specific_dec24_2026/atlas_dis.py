import re
WEB = '/home/claude/wheatnhr-atlas/web/'
def load():
    h = open(WEB + 'index.html', errors='replace').read()
    m = re.search(r'const DIS=\[(.*?)\];\s*\n', h, re.S)
    return re.findall(r'\["((?:[^"\\]|\\.)*)","(#[0-9a-fA-F]{3,8})","([^"]*)"\]', m.group(1))
DIS = load()
SEC = {n: s for n, c, s in DIS}
