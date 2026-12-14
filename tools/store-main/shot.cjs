const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();
for (const k of ['42','40','30']){const p=await b.newPage({viewport:{width:798,height:604},deviceScaleFactor:1});await p.goto(`file:///tmp/main/main-${k}.html`,{waitUntil:'networkidle'});await p.waitForTimeout(600);await p.screenshot({path:`main-${k}-798.png`});}
await b.close()})();
