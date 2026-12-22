"""Optional local Chromium smoke test; requires playwright and Chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1440,'height':900})
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto((root/'preview/ProfitIQ.html').as_uri())
    assert page.locator('#nav button').count()==8
    n=0
    for year in ['All','2024','2025','2026']:
        page.locator('#year').select_option(year)
        for branch in map(str,range(9)):
            page.locator('#branch').select_option(branch)
            for k in range(8):
                page.locator('#nav button').nth(k).click()
                assert page.locator('.tile').count()==4
                assert page.locator('#page h1').inner_text()
                assert 'NaN' not in page.locator('#page').inner_text()
                n+=1
    page.locator('#nav button').nth(6).click()
    before=page.locator('.tile b').nth(1).inner_text()
    page.locator('input[type=range]').fill('20')
    after=page.locator('.tile b').nth(1).inner_text()
    assert before!=after
    assert not errors,errors
    page.locator('#branch').select_option('0')
    page.locator('#nav button').nth(0).click()
    page.screenshot(path=str(root/'docs/preview-executive.png'))
    print(f'PASS: {n} page/filter combinations, eight navigation tabs, scenario slider, no JS errors.')
    browser.close()
