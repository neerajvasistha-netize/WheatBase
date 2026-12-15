# Race and country, re-read from the papers (December 2026)

The race and country values in the atlas came from a summary spreadsheet. The 10-paper pilot audit
showed that some of them were invented (Ug99 for a paper whose text says Ug99 was never observed
there; countries read off author affiliations). This pass replaces that spreadsheet as the source
for every paper we could actually read.

## What was read

- The papers in the owner's local collection (`Downloads/WheatBase`, `Codex_Remaining_Papers_Collection`,
  `Remaining_Papers_Not_Extracted`) were converted with `pdftotext -layout` (first 30 pages).
- 758 texts, 522 distinct papers after removing duplicates and text-less scans.
- 339 papers were read in full by sub-agents under `AGENT_TASK.md` and the rules in
  `../prompts_dec2026/race_country_extraction_prompt.md`; the remaining 183 were screened out as
  having no pathogen or pest in them.
- Results: `extraction_all_papers.csv` (339 rows) and `extraction_disease_papers.csv` (127 rows).

## Rules the readers followed

- A value may come only from Methods, Results, a table or a figure legend. Never from the
  introduction, the discussion, the affiliations or the references.
- Every value carries a verbatim quote (under 15 words) and the section it came from.
- A race named only to say it was absent, or used only to make a probe or classify a parent, goes
  in the `excluded_named_but_not_used` column, not in the race column.
- Where the paper does not state a value, the cell says `Not reported`. Nothing is guessed.
- A script then checked every quote against the paper's own text: 902 of 929 checks matched
  verbatim; the rest are listed for a curator.

## What was changed in the atlas

`changes.tsv` has one row per change: field, action, source key, DOI, old value, new value,
confidence and the evidence.

- **30 race values set** from the paper's own Methods, on sources that had none or had a placeholder.
- **380 placeholder race values cleared**: the literal string "Not specified in extracted text" was
  stored as if it were a race. It is not a race, so it is gone.
- **32 country values set** from the paper's Methods.
- **50 countries left untouched and flagged**: the paper names no country in Methods, so the stored
  value could not be confirmed. These are listed in `changes.tsv` with the action
  "left as is (paper names none)" and should be re-checked before publication.
- Races stand at 956 sources, down from 1,307, because the placeholders are gone.

## What this pass does NOT cover

Of the 339 papers read, only 127 are cited by the atlas; the other 212 stored race values come from
papers that are not in the local collection. **They remain unverified.** To clear them, the papers
behind those DOIs have to be read: see the list produced by `unverified_races.tsv`.
