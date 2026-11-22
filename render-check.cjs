const {chromium} = require('C:/Users/li0219/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright');
const fs = require('node:fs/promises');
const path = require('node:path');

(async()=>{
  const out=path.join(__dirname,'screenshots');
  await fs.mkdir(out,{recursive:true});
  const browser=await chromium.launch({channel:'msedge',headless:true});
  const page=await browser.newPage({viewport:{width:1440,height:1000},deviceScaleFactor:1});
  const errors=[];
  page.on('pageerror',e=>errors.push(String(e)));
  const base='https://liyouchen0219.github.io/agents-wiki-slides/';
  let response;
  for(let i=0;i<10;i++){
    response=await page.goto(base+'slides.html');
    if(response.ok())break;
    await page.waitForTimeout(5000);
  }
  if(!response.ok())throw Error('Deployment not ready');
  await page.screenshot({path:path.join(out,'01_教學簡報封面.png'),fullPage:true});
  const sizes=[];
  for(let i=1;i<=11;i++){
    const visible=page.locator('.slide:visible');
    if(await visible.count()!==1)throw Error('Slide visibility');
    const label=await page.locator('#position').textContent();
    if(label!==`${i} / 11`)throw Error('Position mismatch '+label);
    await page.screenshot({path:path.join(out,`slide-${String(i).padStart(2,'0')}.png`),fullPage:true});
    sizes.push(await visible.evaluate(e=>({page:e.id,width:e.scrollWidth,client:e.clientWidth,height:e.scrollHeight})));
    if(i===3)await page.screenshot({path:path.join(out,'02_Agent循環.png'),fullPage:true});
    if(i===9)await page.screenshot({path:path.join(out,'03_Wiki與簡報對應.png'),fullPage:true});
    if(i===10){
      await page.getByText('工具由哪個部分執行？',{exact:true}).click();
      await page.getByText('來源不足時，檢查要移到哪裡？',{exact:true}).click();
      await page.screenshot({path:path.join(out,'04_互動小測驗.png'),fullPage:true});
    }
    if(i<11)await page.getByRole('button',{name:'下一頁',exact:true}).click();
  }
  await page.locator('body').click({position:{x:5,y:5}});
  await page.keyboard.press('ArrowLeft');
  if(await page.locator('#position').textContent()!=='10 / 11')throw Error('Keyboard navigation');
  await page.goto(base+'wiki.html');
  await page.screenshot({path:path.join(out,'05_Wiki概念與六篇來源.png'),fullPage:true});
  for(const term of ['工具','停止','Reflection']){
    await page.locator('#q').fill(term);
    await page.getByRole('button',{name:'查詢',exact:true}).click();
    if(await page.locator('#results a').count()<1)throw Error('Query failed '+term);
  }
  await page.getByRole('link',{name:'工具使用與執行邊界',exact:true}).first().click();
  await page.screenshot({path:path.join(out,'06_概念來源與投影片回鏈.png'),fullPage:true});
  await page.goto(base+'workflow.html');
  await page.screenshot({path:path.join(out,'07_流程實測與反思.png'),fullPage:true});
  await page.setViewportSize({width:390,height:844});
  await page.goto(base+'slides.html#s3');
  const mobile=await page.evaluate(()=>({width:innerWidth,body:document.documentElement.scrollWidth}));
  if(mobile.body>mobile.width)throw Error('Mobile horizontal overflow');
  await page.screenshot({path:path.join(out,'08_手機閱讀.png'),fullPage:true});
  if(errors.length)throw Error(errors.join('\n'));
  const record={date:'2026-11-22',slides_checked:11,keyboard:'PASS',queries:['工具','停止','Reflection'],mobile,console_errors:errors,sizes};
  await fs.writeFile(path.join(__dirname,'browser-checks.json'),JSON.stringify(record,null,2));
  console.log(JSON.stringify(record));
  await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
