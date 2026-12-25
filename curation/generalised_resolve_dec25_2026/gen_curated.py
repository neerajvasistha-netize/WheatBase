"""Reviewed extra wordings for the 25 Dec 2026 generalised-class round. Each new class names ONE trait. lookup(w) -> class or None."""
import re
NEWC = {}
SYN = {}
def key(w): return re.sub(r'[^a-z0-9]+', ' ', (w or '').lower()).strip()
def lookup(w):
    return SYN.get(key(w))
