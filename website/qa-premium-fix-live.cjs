const puppeteer=require('C:/Users/Mayank/AppData/Local/npm-cache/_npx/4b4c857f6efdfb61/node_modules/@wonderwhy-er/desktop-commander/node_modules/puppeteer');
(async()=>{
 const b=await puppeteer.launch({headless:true});
 for(const w of [360,390]){
  const p=await b.newPage();await p.setViewport({width:w,height:844});
  await p.goto('https://website-q09wqs2ax-namemayanksingh-2334.vercel.app',{waitUntil:'networkidle2'});
  const data=await p.evaluate(()=>({
   doc:document.documentElement.scrollWidth,body:document.body.scrollWidth,
   chart:document.querySelector('.kundli-svg').getBoundingClientRect().width,
   chartLabel:document.querySelector('.kundli-svg').getAttribute('aria-label'),
   blur:getComputedStyle(document.querySelector('header')).backdropFilter,
   checkbox:getComputedStyle(document.querySelector('.consent input')).width,
   disabled:document.querySelector('#submitBtn')?.disabled,
   demoLink:!!document.querySelector('a[href="account-demo.html"]')
  }));
  console.log('LIVE_QA',w,JSON.stringify(data));
  await p.click('#themeBtn');await p.reload({waitUntil:'networkidle2'});
  console.log('THEME_PERSIST',w,await p.evaluate(()=>({dark:document.body.classList.contains('dark-mode'),stored:localStorage.getItem('lkl-theme')})));
  const resp=await p.goto('https://website-q09wqs2ax-namemayanksingh-2334.vercel.app/account-demo.html',{waitUntil:'domcontentloaded'});
  console.log('DEMO_ROUTE',w,resp.status());
  await p.screenshot({path:'C:/Users/Mayank/Desktop/AstroLalKitab/website/review-screenshots/premium-fix-'+w+'.png'});
  await p.close();
 }
 await b.close();
})();