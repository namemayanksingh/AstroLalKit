import json, urllib.request, http.cookiejar, time, sys
sys.stdout.reconfigure(encoding='utf-8')
from playwright.sync_api import sync_playwright
base='https://rate-contributor-jeffrey-ellen.trycloudflare.com';jar=http.cookiejar.CookieJar();opener=urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
def post(path,data):
 req=urllib.request.Request(base+path,data=json.dumps(data).encode(),headers={'Content-Type':'application/json'})
 with opener.open(req,timeout=15) as r:return json.loads(r.read())
phone='9876543210';q=post('/api/auth/otp/request',{'phone':phone});code=q.get('test_code')
if not code: raise RuntimeError('No simulated test OTP returned')
post('/api/auth/otp/verify',{'challenge':q['challenge'],'code':code})
cookies=[{'name':c.name,'value':c.value,'domain':'127.0.0.1','path':'/','httpOnly':True,'secure':c.secure,'sameSite':'Lax'} for c in jar]
print('TEST_LOGIN_OK; simulated OTP only; no SMS sent.')
with sync_playwright() as p:
 browser=p.chromium.launch(headless=False,executable_path=r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',args=['--no-first-run'])
 context=browser.new_context();context.add_cookies(cookies)
 page=context.new_page();page.goto('file:///C:/Users/Mayank/Desktop/AstroLalKitab/website/razorpay-test-checkout.html')
 page.locator('#report').fill('rzp-provider-proof-report');page.locator('#tier').select_option('mini');page.locator('#pay').click()
 page.wait_for_timeout(8000)
 print('Checkout launched; text:',page.locator('body').inner_text()[:2500])
 page.screenshot(path=r'C:\Users\Mayank\Desktop\AstroLalKitab\backend\checkout-browser-step.png',full_page=True)
 print('Screenshot saved; leaving checkout browser up for test UPI.')
 time.sleep(180)
 browser.close()
