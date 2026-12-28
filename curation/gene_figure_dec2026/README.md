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
- Size (28 Dec 2026, owner request: keep the width, make it 40% lower): the figure keeps its 760-unit wide viewBox and is now about
  40% lower (for example 148 instead of 260 units for a gene with promoter motifs, UTRs and 6 exons; 125 instead of 216 for a
  predicted gene without flanks). Done by a thinner strand box (22), 11-unit label rows, brackets and bp lengths packed closer, and a
  two-row legend (item widths are measured with a canvas, shorter legend wording). The Ensembl style and the to-scale figure keep their own size.
- Label arrows are placed by a small search (rows 1 to 14, three horizontal offsets per label): a label may not cover another
  label or the arrow of a label in a higher row, arrows closer than 5.8 px are moved apart (at most 4 px), and the layout with
  the fewest rows is kept.
- `gvtb_standalone.js` is the function as developed; `render_test.py` renders synthetic test cases (6 and 14 exons,
  predicted gene without UTR, single exon, non-coding transcript, hidden parts) with Playwright for a visual check.
