# Contribute form: adding a new trait (25 Dec 2026)
Problem reported by the owner: the Contribute form had no visible way to add a trait that is not in the list.
`apply_newtrait.py` (idempotent) adds, in the New, Edit and CSV routes: a trait search box, a "My trait is not in this list: add a new trait" button,
the name of the new trait (one trait only, no "and", "&", "or", "/", ",", ";", "+"), its group (from the trait tree, or "Not sure"), the closest existing trait and a definition.
The mail text, the curator card and the approval note carry the new-trait information. In the CSV a `disease` value that is not in the list is read as a new trait and needs `trait_group`.
Tested with Playwright for Python 1.63.0 / Chromium 158.0.8127.88: New route, Edit route (box opens, both messages shown), CSV route (missing group and two-trait name are refused, valid rows pass).
