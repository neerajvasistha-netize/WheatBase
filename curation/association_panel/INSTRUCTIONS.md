# Checking "Association panel" studies for the WheatTraitMap atlas

You get one batch file `/home/claude/work/ap/in/aNN.json` (a list of papers). Each paper has `source` (atlas key), `citation`,
`txt` (full text of the PDF from pdftotext, or null), `n_records`, `classes`, and `records` (atlas loci from this paper
currently labelled with resistance source "Association panel": id, name, cls, disease, chr, marker).

Work paper by paper with `grep -n` on the txt file and Read of small line ranges (offset/limit). Never read whole files. No web access unless told.

## 1. Check the file is the cited paper
Compare title, first author and year near the top of the txt with `citation`. If different: `"paper_matches": false`, one-line reason, nothing else.

## 2. Study type
Decide how THIS paper mapped the listed loci:
- `association`: GWAS / association mapping / QTN mapping in a panel of unrelated or diverse lines (NAM/MAGIC analysed by GWAS too: say so in comment).
- `biparental`: linkage (QTL) mapping in a RIL, DH, F2, BC, NIL or other biparental population.
- `mixed`: both; then classify each record (records[].type).
- `other`: review, meta-analysis, catalogue, BSA/BSR-seq, gene cloning, etc.

## 3. Association studies: the panel
- `panel_n`: number of genotypes used for the association analysis (if several panels, the one these loci come from; if loci come from several panels, give e.g. "2 panels: 300 and 245" in panel_desc and panel_n as the total).
- `panel_unit`: the paper's word (accessions, lines, cultivars, landraces, genotypes, varieties).
- `panel_desc`: SHORT description as the paper names it, at most ~8 words, e.g. "CIMMYT spring wheat lines", "WAMI panel", "Chinese wheat landraces", "Ae. tauschii accessions". Copy names exactly.
- `best_lines`: ONLY if the paper explicitly names the resistant lines carrying favourable alleles (or the most resistant accessions), up to 4 names exactly as printed; else "".

## 4. Biparental studies (and biparental records of mixed papers)
Per record: the parent contributing the resistance (favourable, effect-reducing) allele AT THAT QTL (allele source column, or sign of additive effect: say how you read it). If not stated per QTL but the paper says all resistance came from the resistant parent, use that parent and say so. Give `population` (e.g. "Sumai 3 × Stoa RIL, 145 lines").

## Output
Write `/home/claude/work/ap/out/aNN.json` (same NN), a JSON list, one object per paper:
```
{"source":"...","paper_matches":true,"type":"association|biparental|mixed|other",
 "panel_n":205,"panel_unit":"accessions","panel_desc":"CIMMYT spring wheat lines","best_lines":"",
 "population":"","where":"Methods p3 / Abstract",
 "records":[{"id":"...","type":"association|biparental","donor":"","donor_where":"","comment":""}],
 "comment":"short note for the curator"}
```
For pure association papers `records` may be empty. For biparental/mixed/other papers list every record id given, with its donor (empty if not stated). Copy values exactly; never guess. Do not use em dashes.
Rewrite the output file after every ~5 papers. If an output file already exists, keep its papers and continue with the rest. When finished, reply with a one-line summary.
