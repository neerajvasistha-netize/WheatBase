# Contribute > Add a record: searchable, alphabetical trait box (25 Dec 2026)

Owner request: the trait field of Add a record should be alphabetical, should list or search traits as the name is typed, and should allow a new trait to be written.

`apply_combobox.py` (idempotent, marker `/*trait-combobox*/`) replaces the plain trait drop-down by a combobox (`traitBox`, `bindOther` in `web/index.html`):
- all traits A to Z (accent- and case-insensitive; letter headings when nothing is typed); the original `<select id="cf_disease">` / `ef_disease` stays in the page (hidden) as the value source, so validation, the diff on the Edit route and the CSV route are unchanged;
- typing filters the list (every word must match; traits whose words start with the typed text come first, then other matches, each A to Z); arrow keys, Enter and Escape work;
- a last item, "Add “text” as a new trait", and a link under the box switch to the new-trait fields (name, group, similar trait, definition);
- leaving the box with text that matches a trait exactly (any case) selects it; unmatched text empties the choice and shows a warning; on the Edit route the original trait comes back;
- uses `addEventListener`, because the Edit route overwrites `oninput`/`onchange` of every `ef_*` field.

`../search_trait_alias_dec25_2026/apply_trait_search.py` adds synonym and word-stem matching to the same box.

Tested 25 Dec 2026 (Python 3.13.18, Playwright for Python 1.63.0, Chromium 158.0.8127.88, `node --check` on all script blocks): New record (list sorted A to Z, 687 traits; filter, keyboard, new trait, blur, Escape), Edit record (change of trait shown in the diff; a single match is pre-highlighted so Enter selects it), CSV bulk route (unchanged behaviour). Rebuild order: apply_combobox.py, then apply_trait_search.py.
