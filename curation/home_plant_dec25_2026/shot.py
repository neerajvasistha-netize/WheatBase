import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':900,'height':600},device_scale_factor=1.5)
    pg.goto('file:///home/claude/wheatnhr-atlas/curation/home_plant_dec25_2026/preview.html'); pg.wait_for_timeout(500)
    pg.screenshot(path='/home/claude/work/plant_preview.png'); b.close()
