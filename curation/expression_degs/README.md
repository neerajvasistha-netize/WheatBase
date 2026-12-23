# Expression module (in-silico DEG analysis): curation record

Built 2026-11-19. Data file: `web/expr_degs.json`, used by Genomic tools > In-silico expression (DEGs).

## How the data were assembled
1. **Search.** PubMed Central, open-access papers, one query per disease: wheat AND (RNA-seq OR transcriptome OR differentially expressed OR gene expression) AND the pathogen or disease names. 574 unique papers (`papers_screened.tsv`).
2. **Screen.** Full text checked automatically for a wheat host transcriptome study that reports DEGs and has supplementary files.
3. **Extract.** Supplementary spreadsheets and text tables from the PMC open-access dataset were read. A table was used when it had IWGSC RefSeq gene IDs (v1.0/v1.1 `02G`/`01G`, or v2.1 `03G` converted to v1.1) and a fold-change column; the significance column next to it was used when present. Low-confidence (`LC`) genes were excluded.
4. **Filter.** |log2 fold change| >= 1, and p (or adjusted p, as reported) < 0.05 where the table gives one. Lists that give only up/down direction are kept as direction-only. Tables that repeat a larger table of the same paper were dropped.
5. **Excluded.** Meta-analyses; biocontrol, chemical or mycotoxin-treatment studies; GO/KEGG, epigenetic (CUT&Tag, ChIP, methylation), non-coding RNA and abiotic-stress tables.
6. **Disease** of each study assigned from its title and abstract.

## Extension to all atlas traits (December 2026)
The module was extended from the 15 biotic diseases to every kind of trait the atlas holds. Scripts: `traits_dec2026/` (`search_traits.py`, `screen_traits.py`, `extract.py`, `build_traits.py`, `curation_traits.py`).
1. **Search.** PubMed Central open-access, wheat AND RNA-seq/transcriptome/DEG AND one query per trait (53 queries; the trait label equals the atlas trait-class name so that DEGs link to loci of the same trait). 1384 new candidate papers beyond the 574 disease papers (`papers_screened.tsv`, 'diseases_searched' column holds the traits matched).
2. **Screen and extract.** As for the diseases (host DEG study with supplementary tables holding IWGSC gene IDs and fold changes).
3. **Filter.** As for the diseases. The abiotic-stress exclusion no longer applies. Excluded: meta-analyses, nanoparticle/biochar/biostimulant/chitosan/priming/elicitor/fungicide/mycotoxin treatment studies, pangenome and genome-wide family-identification papers, and GO/KEGG, epigenetic and non-coding tables.
4. **Trait.** Each study takes the atlas trait class whose keywords occur most in its title (weight 100) and abstract; a contrast gets its own trait when its label names one other trait that the study also covers (e.g. salt in a drought and salt paper).
5. **Memory guard.** Supplementary spreadsheets over 50 MB (zip/gz/docx over 40 MB) were skipped by `extract.py` because reading them exhausted memory; the papers concerned (for example PMC12529051, PMC10139362, PMC11942552) keep only their smaller files. They can be added by hand.
6. **Result.** 173 studies, 553 contrasts, 94,615 genes (expr_degs.json built 2026-12-23).

## Files
- `papers_screened.tsv`: every paper found, and the decision for each.
- `contrasts_included.tsv`: every contrast in the atlas, with its study, trait, DEG count and significance column.

Papers whose DEGs are only in figures or PDF tables are not yet included; they can be added by entering their tables by hand.
