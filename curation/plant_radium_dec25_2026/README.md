# Home plant: radium glow on hover (25 Dec 2026)

Owner request: hovering a plant part should glow like radium, not just fill with colour.
`apply_radium.py` (idempotent, marker `id="plRad"`): the hover/selected state no longer paints a fill and outline; an SVG filter (`plRad`, `plRadSel`) blurs the region's alpha three times (wide green halo, lime middle, pale hot core) and draws only that light. The glow breathes slowly (opacity 0.8 to 1, switched off by prefers-reduced-motion), the photo dims a little while a part is hot, and a selected part keeps a steady green glow. Whole plant and grain use a ring only, so the photo is not tinted.
Checked with Playwright (Chromium 158.0.8127.88): spike, stem, roots, grain and whole plant glow; labels' chips glow lime; no page errors.
