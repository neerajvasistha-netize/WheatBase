# Turning Gemini table extractions into WheatBase records

Input: `/home/claude/work/gem/in/gNN.txt`. It is a text export of a Gemini chat in which tables of loci were extracted from
wheat papers. It is split into chunks (`===== CHUNK k =====`); each chunk starts with "PDF" and the PDF file name, then the
tables Gemini extracted, usually with the article reference (authors, year, title, journal, DOI) near the end.
Tables are laid out as aligned text columns; rows may wrap. Read the file with Read in parts (offset/limit). No web access.

## What to output
For every row of every table that describes a **mapped locus** (QTL, QTN, MTA/GWAS SNP, mapped gene with chromosome), write one
record. Skip: meta-QTL / MQTL / consensus or "hotspot" tables compiled from other studies, reviews' summary tables, phenotype
statistics, ANOVA, heritability, correlation, primer tables, expression tables, haplotype frequency tables, marker-map listings
without trait association. If a chunk is only a question/answer without a loci table, output nothing for it.

Write `/home/claude/work/gem/out/gNN.json`: a JSON list of objects:
```
{"chunk":12, "ref":"Zhang Q, Liu F, ... (2026) Genome-Wide Linkage Mapping for Mixograph Properties in Common Wheat. Plants 15:1016",
 "doi":"10.3390/plants15071016", "first_author":"Zhang", "year":2026,
 "trait":"Mixing time", "group":"Grain quality",
 "name":"QMt.ahau-1A", "cls":"QTL|MTA|QTN|gene", "chr":"1A",
 "start_mb":513.62, "end_mb":514.56, "peak_mb":null, "assembly":"RefSeq v1.0|RefSeq v2.1|other:<name>|unknown",
 "cm":null, "markers":"AX-110911310, AX-108914408", "lod":"4.59", "pve":"15.34", "p":"",
 "candidate_gene":"", "note":"additive 0.23; environments E2/E3; Table 3"}
```
Rules:
- Positions: convert bp to Mb (divide by 1e6). Use start/end for intervals, peak for a single position. Give `assembly` only if the
  chunk says which reference (IWGSC v1.0/v1.1 = "RefSeq v1.0"; v2.0/v2.1 = "RefSeq v2.1"; other assemblies "other:<name>"),
  else "unknown". Genetic positions (cM) go in `cm` (peak or "a-b").
- `chr`: one chromosome like 1A..7D (drop arm letters); skip rows whose chromosome is unknown or multiple.
- `cls`: QTL for linkage mapping (RIL, DH, F2, BC...), MTA for GWAS SNP associations, QTN for multi-locus GWAS QTNs, gene for a
  mapped/cloned gene.
- `trait`: the exact trait as the table names it (expand abbreviations using the chunk's legend).
- `group`: ONE of: Drought stress, Heat stress, Salinity stress, Cold and frost stress, Aluminium toxicity, Waterlogging stress,
  Cadmium accumulation, Nutrient use efficiency, Pre-harvest sprouting and dormancy, Grain quality, Water-soluble carbohydrates,
  Phenology, Plant height, Vegetation indices, Yield and yield components, Spike and grain morphology, Root system architecture,
  Tillering and plant architecture, Grain colour and pigments, Disease resistance, Insect resistance. If the study tested a stress,
  use the stress group even for yield traits measured under it (e.g. grain weight under heat = Heat stress). For disease
  resistance give the disease name in `trait`.
- `ref`, `doi`: from the chunk's article reference; if none is given, use what the chunk says (file name) and leave doi "".
- Copy values exactly as printed; never invent positions, markers or numbers; leave fields empty when not given.
- Do not use em dashes.
Rewrite the output file after every few chunks. When finished, reply with one line: chunks done, records written, chunks skipped.
