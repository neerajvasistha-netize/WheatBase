# Axiom probe placement (23 Dec 2026)
Source: Sun et al. 2020, Plant Biotechnol J 18:1354 (Wheat 660K array, 617,971 probes with RefSeq v1.0 chromosome and position), file PBI-18-1354-s005.txt from the owner's Downloads/Map; the 35K/820K table (pbi13361-sup-0007-tables6.xlsx) added no further probes.
Rule: a record with only a chromosome and an `AX-` probe in marker/name is placed when the probe lies on the chromosome the source stated (several probes: span <= 30 Mb, else first probe). Lifted to v2.1 and the 13 cultivars (relift.py).
Result: 4,285 records placed; 109,275 records now have a v2.1 position (was 104,990). 4,981 stay unplaced (probe not in the 660K table or on another chromosome).
Script: place_axiom.py; table: axiom_positions_refseq_v1.tsv.gz.
Not usable: DArTseq MOESM7 (positions are cM-like/0 for most tags and already covered by the DArT tables used in Nov 2026); iselect_all.tdt.gz carries chromosome/cM only, no physical positions.
