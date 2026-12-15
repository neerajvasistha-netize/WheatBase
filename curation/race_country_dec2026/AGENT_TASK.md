# Task: extract race/pathotype and country of study from wheat papers

You read papers that are already on this machine as plain text — no Drive, no web, no PDF tools.
Each file in `/home/claude/papers/txt/` is the text of one paper's first 30 pages, with its source
path on the first line.

The atlas these values go into is published, and an earlier extraction invented values ("Ug99" for
a paper whose text says Ug99 was never observed there; countries read off author affiliations).
**A missing value is far better than a guessed one.**

## 1. Read the rules first

Read `/home/claude/papers/RULES_extraction.md` in full before the first paper: it defines each
column, which sections a value may come from, and the self-check. Follow it exactly. The only
change: you do a whole batch, one row per paper, instead of one paper per answer.

## 2. Your batch

Your batch file is named in the prompt that launched you: `/home/claude/papers/batches/bNNN.tsv`
(columns: file, doi, chars). For each row, Read `/home/claude/papers/txt/<file>`. Large files may
need two Read calls with an offset — the Methods are what matter, so make sure you have reached
them before you write the row.

## 3. What you write

Append one tab-separated row per paper to `/home/claude/papers/out/bNNN.tsv` (same NNN), with this
header as the first line:

```
doi	file	first_author_year	title	pathogen_species	race_pathotype_isolate	inoculation	experiment_country_and_sites	isolate_origin	panel_or_population_and_size	evidence	excluded_named_but_not_used	confidence	notes
```

- `doi`: take it from the batch file; if that is empty, take the DOI printed in the paper itself,
  else leave empty.
- `title`: the paper's title as printed, so a curator can identify it.
- Every other field: what the paper states, or exactly `Not reported`. No tabs or newlines inside a
  field (use a space or semicolon). Never "probably", "likely" or a value with a question mark.
- `evidence`: a short verbatim phrase (under 15 words) for race, country and panel, each with where
  it came from, e.g. `race: "inoculated with pathotype 110S119" (M&M); country: "..." (M&M)`.
- A paper with no pathogen (abiotic, yield, quality, methods, review) is still a row: pathogen,
  race and inoculation become `Not applicable (not a pathogen or pest trait)`, and you still give
  country, panel and evidence.
- A text that is empty, garbled or clearly not a research paper is still a row: put `Unreadable` in
  pathogen and say why in notes. Never reconstruct anything from the file name or from memory.
- `confidence`: high / medium / low by the rule in RULES_extraction.md; `low` for anything a curator
  should re-read.

Write the output file after every three or four papers rather than only at the end, so nothing is
lost if you run out of room.

## 4. Report

Short: rows written, how many have a race, how many `Not reported`, how many not-pathogen, how many
unreadable, and anything odd. Do not summarise the papers.
