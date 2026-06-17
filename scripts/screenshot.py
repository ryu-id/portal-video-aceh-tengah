"""Screenshot Portal Video Aceh Tengah"""
from playwright.sync_api import sync_playwright
import os, time

BASE = 'http://localhost:5002'
OUT = r'D:\DATA C\Vermilion\mount-path\JHermUSB-portable\data\output'

pages = [
    ('portal-home.png', '/'),
    ('portal-diskominfo.png', '/opd/DISKOMINFO'),
    ('portal-satpolpp.png', '/opd/SATPOLPP'),
    ('portal-lingeing.png', '/opd/KEC-LINGE'),
    ('portal-search.png', '/search?q=video'),
    ('portal-admin-login.png', '/admin/login'),
]

with sync_playwright() as p:
    browser = p.chromium.launch()
    context = browser.new_context(viewport={'width': 1280, 'height': 800})
    
    for name, url in pages:
        page = context.new_page()
        try:
            page.goto(BASE + url, wait_until='networkidle')
            time.sleep(1)
            page.evaluate('window.scrollTo(0, document.body.scrollHeight)')
            time.sleep(0.3)
            page.evaluate('window.scrollTo(0, 0)')
            time.sleep(0.3)
            page.screenshot(path=os.path.join(OUT, name), full_page=True)
            print(f'OK {name}')
        except Exception as e:
            print(f'FAIL {name}: {e}')
        finally:
            page.close()
    
    browser.close()
print('DONE')
