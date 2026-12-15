from playwright.sync_api import sync_playwright
from pathlib import Path
import csv, os
R=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=__import__('os').environ.get('CHROMIUM_PATH'),args=['--no-sandbox']); page=b.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1,accept_downloads=True); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((R/'index.html').read_text()); assert '1,73,310' in page.locator('#net').inner_text(); assert page.locator('#breaches').inner_text()=='4 / 12'; page.screenshot(path=str(R/'docs/dashboard-overview.png'),full_page=True); page.screenshot(path=str(Path(os.environ['DEMO_DIR'])/'campus-demo-1.png')) if os.environ.get('DEMO_DIR') else None
    page.select_option('#month','2024-02'); assert page.locator('#monthly tr').count()==1; assert page.locator('#breaches').inner_text()=='1 / 1'; page.select_option('#category','Shopping'); assert page.locator('#breaches').inner_text()=='1 / 1'; page.screenshot(path=str(R/'docs/dashboard-filtered.png'),full_page=True); page.screenshot(path=str(Path(os.environ['DEMO_DIR'])/'campus-demo-2.png')) if os.environ.get('DEMO_DIR') else None
    with page.expect_download() as d: page.click('#download')
    with open(d.value.path()) as f: exported=list(csv.DictReader(f)); assert exported and all(x['month']=='2024-02' and x['category']=='Shopping' for x in exported)
    page.click('#reset'); page.locator('#priority').scroll_into_view_if_needed(); page.screenshot(path=str(Path(os.environ['DEMO_DIR'])/'campus-demo-3.png')) if os.environ.get('DEMO_DIR') else None; assert '1,73,310' in page.locator('#net').inner_text(); page.click('#more'); assert page.locator('#transactions tr').count()==507; assert not errors,errors; b.close()
(R/'docs/browser-test-results.txt').write_text('PASS: initial totals, breach count, month/category filters, filter-independent budget status, CSV export, reset, all 507 transaction rows, no JS errors. Chromium headless.\n')
