"""Local responsive UI QA for the account workspace at 360/390 CSS px."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    for width in (360,390):
        page=browser.new_page(viewport={'width':width,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True)
        page.goto(ROOT.joinpath('account-demo.html').as_uri(),wait_until='domcontentloaded')
        page.wait_for_timeout(300)
        metrics=page.evaluate('''() => ({viewport:innerWidth,body:document.body.scrollWidth,document:document.documentElement.scrollWidth,main:document.querySelector('main').getBoundingClientRect().width,buttons:[...document.querySelectorAll('button')].filter(b=>b.offsetParent!==null).map(b=>Math.round(b.getBoundingClientRect().height)),inputs:[...document.querySelectorAll('input,select')].filter(x=>x.offsetParent!==null).map(x=>Math.round(x.getBoundingClientRect().height)),h1:document.querySelector('h1').getBoundingClientRect().width})''')
        assert metrics['body']==width and metrics['document']==width, f'overflow at {width}: {metrics}'
        assert min(metrics['buttons'])>=44 and min(metrics['inputs'])>=44, f'touch target too small at {width}'
        page.screenshot(path=str(ROOT/f'review-screenshots/account-local-{width}.png'),full_page=True)
        page.locator('#theme').click()
        assert page.locator('body').evaluate("e=>e.classList.contains('dark-mode')")
        page.locator('#theme').click()
        print(f'PASS account page {width}px: no horizontal overflow; controls >=44px; dark mode toggle; screenshot saved')
        page.close()
    browser.close()
