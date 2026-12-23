# Position-encoded marker names (23 Dec 2026)
Marker names that carry the physical position (Chr1A_23348272, S3A_64027637, 1A_752500000, chr1A:39537153-39636615) were never read as positions. `place_encoded.py` places
records whose token chromosome equals the record chromosome, in the reference the record already states (RefSeq v1.0: 6,116 records, v2.1: 703); several tokens form an
interval when the span is <= 100 Mb (31 skipped). Result: 6,819 records placed, lifted to the other RefSeq and the 13 cultivars.
