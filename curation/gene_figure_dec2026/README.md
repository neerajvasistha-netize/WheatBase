# Gene structure figure: textbook style (28 Dec 2026)

`gvTextbook()` in `web/index.html` draws the gene structure figure of Find Genes and of the Sequence tools gene
structure prediction as a textbook diagram: 5' DNA 3' strand, regulatory region (upstream box, CAAT box, TATA box),
transcription initiation, exons, introns, termination region (3' UTR), coding region bracket, label arrows.

- It is the default style (`GV.diag.style = "tb"`); the Ensembl style (`"ens"`) and the to-scale figure with all
  components (`"full"`) are the other two Style buttons.
- Every component of the earlier figure is kept and switchable with the same Show boxes (`GV_PARTS`): upstream, CAAT,
  TATA, TSS, 5' UTR, start codon, CDS exons, exon numbers, introns, splice donor/acceptor, stop codon, 3' UTR,
  poly(A) signal, poly(A) tail, downstream, labels, scale, legend.
- Widths are schematic (not to scale); bp lengths are printed under every box; the to-scale drawing is under All components.
- Label arrows are placed in rows by trying several orders and keeping the layout with no overlaps and the fewest rows.
- `gvtb_standalone.js` is the function as developed; `render_test.py` renders synthetic test cases (6 and 14 exons,
  predicted gene without UTR, single exon, non-coding transcript, hidden parts) with Playwright for a visual check.
