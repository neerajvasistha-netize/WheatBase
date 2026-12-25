# GEAR / Dual-GEAR tail, 25 Dec 2026

Owner's instruction (25 Dec 2026, 15:12 IST): use `ACCACCAATGGAGTATCAGTATATC` as the tail.
The sequence is the reverse complement of the zebrafish gata1 sequence `GATATACTGATACTCCATTGGTGGT` that the owner supplied.

- Length 25 nt, GC 40.0 %. It replaces the computer-designed 40-nt placeholder tail, so the tailed product is now **25 bp** longer (was 40 bp).
- `apply_gear_tail.py` (idempotent; run from the repository root: `python3 -I curation/gear_tail_dec25_2026/apply_gear_tail.py web/index.html`) changes
  `GEAR_TAIL` to 25, `GEAR_TAIL_DEFAULT` to the new sequence, the pane texts (intro, label, placeholder, the two tail notes) and the default-tail note in the results.
- The tail notes now state that the tail is a non-plant (zebrafish-derived) sequence supplied by the curator and not tested on a gel in this tool. The earlier
  statements about the Primer3 design and the BLASTN screen of the old synthetic tail were removed because they do not describe this sequence.
- The new tail was not screened against wheat sequence in this session.
- Test (Playwright for Python 1.63.0, Chromium 158.0.8127.88): both tail boxes start with the new tail; GEAR and Dual-GEAR results show a 25 bp shift, the CSV
  files contain the tail in `tail_5prime` and `full_sequence_5to3`, no "40" left in the results text, no page errors.
