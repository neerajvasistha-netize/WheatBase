# Search box in the header, 25 Dec 2026

Owner's request (25 Dec 2026, 15:15 IST, with a screenshot of the Home search strip): the search "should be in the first box, just after WheatBase".

- `apply_header_search.py` (idempotent) removes the green "Search WheatBase" strip from the Home page and puts the same form (type menu, field, button; ids `mgsForm`, `mgsScope`, `mgsIn`)
  into the green header band directly after the WheatBase title, so the search is available on every page. The Home script's search code is unchanged.
- The "Try" examples (Tsn1, Fhb1, 6A:26.5-26.8, the spot blotch question) open in a small panel under the box when the empty box is clicked; clicking an example runs the search.
  Typing, Escape, clicking elsewhere or scrolling closes the panel; Arrow keys move between the examples.
- The tagline "A Trait Discovery Atlas for Wheat · release v1.0" is written in italic below the WheatBase title (owner's request, 15:24 IST), indented to start under the word WheatBase; it is no longer a pill.
- Below 700 px the box moves to its own row under the title and the colour and theme buttons.
- Test (Playwright for Python 1.63.0, Chromium 158.0.8127.88) at 1400, 820 and 390 px: no page errors, no horizontal overflow, records, papers and genome searches work from Home and from Genetic tools, Home and Tools-menu regression tests pass.
