const p=require('C:/Users/Mayank/AppData/Local/npm-cache/_npx/4b4c857f6efdfb61/node_modules/@wonderwhy-er/desktop-commander/node_modules/puppeteer');
(async()=>{
 const b=await p.launch({headless:true});
 try {
  for(const width of [360,390,1280]){
   const page=await b.newPage();
   await page.setViewport({width,height:900});
   const errors=[]; page.on('pageerror',e=>errors.push(e.message));
   await page.goto('file:///C:/Users/Mayank/Desktop/AstroLalKitab/website/index.html',{waitUntil:'domcontentloaded'});
   await new Promise(r=>setTimeout(r,1200));
   const dims=await page.evaluate(()=>({vw:innerWidth,sw:document.documentElement.scrollWidth,bw:document.body.scrollWidth,hero:document.querySelector('h1')?.innerText,price:document.querySelector('#priceAmount')?.innerText}));
   console.log('VIEWPORT',width,JSON.stringify(dims),'errors',JSON.stringify(errors));
   if(width===390){
    for(const id of ['tabFull','tabMini','nextSample','menuBtn','themeBtn']){
     await page.evaluate(id=>document.getElementById(id)?.click(),id);
     await new Promise(r=>setTimeout(r,150));
     console.log('ACTION',id,'passed');
    }
    const state=await page.evaluate(()=>({price:document.querySelector('#priceAmount')?.textContent,sample:document.querySelector('#sampleStatus')?.textContent,menu:document.querySelector('#menuBtn')?.getAttribute('aria-expanded'),dark:document.body.classList.contains('dark-mode')}));
    console.log('INTERACTION_STATE',JSON.stringify(state));
   }
   await page.close();
  }
 } finally { await b.close(); }
})().catch(e=>{console.error(e);process.exit(1)});
