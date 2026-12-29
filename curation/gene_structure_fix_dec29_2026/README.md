# Gene structure figures: one model, the Ensembl Plants canonical transcript (29 Dec 2026)

## What was reported
"Analysis and gene structure prediction merge together but do not remove any function. The figure of the structure prediction is different
from what you did and do from Ensembl Plants for the same gene. This is a real bug. We have seen differences in the number of components
for several genes." Then: "Gene structure prediction pictures open when I click a candidate gene v1.1 but not v2.1."

## Causes found
1. **Genome browser gene models** (`web/gb/genes_<chr>.json`, the gene track): `curation/genome_browser/build_gb.py` had filled them from the
   transcript whose name ends in `.1`. Ensembl Plants (and the gene viewer, which reads Gramene) show the transcript tagged
   `Ensembl_canonical`, and for 8,647 of 104,634 genes (8.3 %) that is `.2`, `.3` ... `.7`. Exons, UTRs and CDS then differ.
   For 5,543 genes the number of exons, exons with 5' UTR, CDS or 3' UTR changes.
2. **Ab initio prediction** (the old "Gene structure prediction" button): it predicts coding exons only (no UTRs) and its own exon chain, so for
   the same gene it could never agree with Ensembl Plants. It is now shown next to the annotated gene and compared with it.
3. **Gene viewer canonical pick**: the transcript was matched through the translation ID (`...1.cds1`), which never equals the canonical
   transcript ID, so the pick silently fell back to the first transcript. It now matches the transcript ID first.
4. **v2.1 gene IDs** (TraesCS..03G.......): the link pattern only matched v1.1 IDs (02G) and the model loader only handled v1.1.
   Ensembl Plants has no v2.1 IDs (a REST lookup of a 03G ID returns "not found"); the v2.1 annotation is a projection of the v1.1 gene
   models. A v2.1 ID is now turned into its v1.1 gene (v2.1 map, `idmap/v11_v21.gz.txt`) and the structure of that gene is shown, with a note.

## What was changed
* `web/gb/genes_<chr>.json` (21 files): exons and CDS replaced by the Ensembl_canonical transcript (start, length and strand unchanged and
  checked); a seventh field holds the canonical transcript number (TraesCS3B02G086000.**2** -> 2). 7 genes that are not in the GFF3 or have
  no canonical tag were left untouched (6 fields). Script: `audit_gb_models.py` (input: Ensembl Plants release 63 GFF3
  `Triticum_aestivum.IWGSC.63.gff3.gz`, 23,317,622 bytes).
* `web/index.html`:
  - Sequence tools: one button, **Analyse and predict gene structure**, runs length / GC / Tm, the gene structure, the reverse complement and
    the six-frame translation (nothing was removed: exon and intron tables, predicted protein, CDS, GFF3, protein domains and similar genes,
    all three figure styles with their component switches).
  - When the sequence name (header line) holds a gene ID (v1.1 or v2.1), the annotated gene is found in the pasted sequence (either strand,
    any offset; introns must read GT/GC..AG for at least half of them, or 80 % for short genes, and the exon-joined CDS must translate
    without a stop) and drawn first with the same figure as the gene viewer. The ab initio prediction is a second view of the same figure
    area and is compared with the annotation (two tracks on one axis, a table of components, exact exon matches, coding bases shared).
  - `gvModel` / `gvResolve`: v2.1 IDs, canonical transcript matched by transcript ID; `GV_RX` links v2.1 IDs everywhere in the page.
  - "Predict gene structure in toolkit" in the gene viewer calls the same merged runner.

## Checks (29 Dec 2026)
| Check | Result |
|---|---|
| Stored genome-browser models vs Ensembl REST canonical transcript, 861 sample genes (`compare_stored_vs_ensembl.py`) | before: 55 differed in component counts (+35 in exon lengths); **after: 0** |
| Gramene model used by the gene viewer vs Ensembl REST, 866 sample genes (176 with several transcripts) | counts equal for all coding genes; the transcript picked equals the Ensembl canonical one |
| Page test (`test_page_vs_ensembl.py`): 36 genes (14 forward and 14 reverse strand with canonical not `.1`, 8 others) pasted into Sequence tools | exons, introns, exons with 5' UTR / CDS / 3' UTR and the transcript name equal Ensembl, the gene viewer and the stored model in 36 of 36 |
| v2.1 IDs (3 genes, clicked in a table and opened with `gvOpen`) | figure opens, note names the v1.1 gene; "Predict gene structure in toolkit" from a v2.1 gene works |
| Reverse-strand pastes (reverse complement of the gene), header with no ID, other gene's ID, v2.1 ID in header, < 300 bp | handled (annotated figure found with strand reversed; clear note when no match) |
| Page without internet (as on the Claude page, external hosts blocked) | annotated figure and comparison work from the stored models; only protein domains / similar genes need the online service |
| Genome browser gene track, records, errors | 160,176 records load; gene track draws; no page errors |

## Known remaining difference (not changed)
`web/gb/cds_<chr>.txt` (the CDS store used by in-atlas BLAST) was not rebuilt. For 3,859 genes (3.69 %) its CDS length differs from the CDS
implied by the canonical exon model (`check_cds_consistency.py`: 96.31 % agree, was 88.69 %). The stored CDS is mostly the canonical CDS
already (1,159 of 1,241 non-.1 genes checked on three chromosomes had the canonical length, 9 had the .1 length). A rebuild of `cds_*.txt` from
the same GFF3 is the next step if BLAST hits should follow the canonical transcript exactly.

## Tools and versions
Python 3.13.18; Node 22.23.5; Playwright 1.63.0 with Chromium 158.0.8127.88 (headless); Ensembl Plants release 63 GFF3 (IWGSC RefSeq v1.1
annotation); Ensembl REST (Ensembl Genomes release 63, `species=triticum_aestivum`); Gramene API v67; NCBI efetch (RefSeq v1.0 chromosome
sequences LS992080-LS992100) for the test sequences.

## Files
`audit_gb_models.py`, `check_cds_consistency.py`, `compare_stored_vs_ensembl.py`, `fetch_sample_models.py`, `test_page_vs_ensembl.py`,
`sample_gene_ids.json`, `sample_models_866.json.gz` (Ensembl REST and Gramene models of the sample genes).
