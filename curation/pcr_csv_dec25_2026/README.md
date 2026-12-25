# PCR primer design: CSV download (25 Dec 2026)
`apply_pcr_csv.py` (idempotent) adds a "Save primers (CSV)" button to all five modes (Standard, AS-PCR compatible, KASP compatible, GEAR, Dual-GEAR).
Files: WheatBase_PCR_primers.csv, WheatBase_allele_specific_primers.csv, WheatBase_KASP_compatible_primers.csv, WheatBase_GEAR_primers.csv, WheatBase_Dual-GEAR_primers.csv.
Columns: design, orientation, primer, sequence with tails, length, GC, Tm, product size, Tm method. Tested in headless Chromium (Playwright 1.63.0): each mode gives a CSV with the right header.
