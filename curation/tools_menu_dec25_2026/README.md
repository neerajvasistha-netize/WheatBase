# Tools menu and header (25 Dec 2026)
`tools_menu_dec25_2026/apply_tools_menu.py` (idempotent): a "Tools" drop-down after Home in the menu bar. It lists all Genetic and Genomic tools in two columns (built from `TG.G`, so new tools appear by themselves).
The Genetic tools and Genomic tools tabs are hidden in the page (kept because the router and the colour palette read them); the Tools button is highlighted when a tool page is open.
`header_trim_dec25_2026/apply_header_trim.py` (idempotent): removes the lab name from the header (the footer has it) and the Downloads/Contribute buttons from the Home search strip (the menu bar has them); the search box fills its strip.
Order of patches on a clean base: apply_home.py, apply_tools.py, apply_newtrait.py, apply_meta_indep.py, apply_pcr_csv.py, apply_tools_menu.py, apply_header_trim.py.
Lesson recorded: a MutationObserver that watches `aria-current` must not set `aria-current` itself (it re-triggers and freezes the page).
