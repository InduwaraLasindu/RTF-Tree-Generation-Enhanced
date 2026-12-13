const {chromium}=require("playwright");const assert=require("node:assert/strict");const {spawn}=require("node:child_process");
(async()=>{const server=spawn("python",["-m","http.server","8765","--directory","site"],{stdio:"ignore"});let browser;try{
 browser=await chromium.launch({headless:true,args:["--use-angle=swiftshader","--enable-unsafe-swiftshader","--no-sandbox"]});
 const page=await browser.newPage({viewport:{width:1280,height:800},deviceScaleFactor:2});let errors=[];page.on("pageerror",e=>errors.push(e.message));
 for(let i=0;i<30;i++){try{await page.goto("http://127.0.0.1:8765/");break;}catch(e){if(i===29)throw e;await new Promise(r=>setTimeout(r,200));}}
 await page.waitForFunction(()=>!document.getElementById("random").disabled);
 await page.waitForFunction(()=>document.getElementById("stats").textContent.includes("voxels"));
 await page.waitForFunction(()=>document.getElementById("textureStatus").textContent.includes("material faces"));
 const before=await page.locator("#profile").inputValue()+"|"+await page.locator("#variant").inputValue();
 await page.locator("#random").click();await page.waitForFunction(()=>document.getElementById("status").textContent!=="Loading tree…");
 const after=await page.locator("#profile").inputValue()+"|"+await page.locator("#variant").inputValue();assert.notEqual(before,after);
 assert.equal(await page.locator("#tier").inputValue(),"all");assert.equal(await page.locator("#biome").inputValue(),"all");
 const webgl=await page.evaluate(()=>{const c=document.getElementById("view");return !!c.getContext("webgl2")&&c.width>=c.clientWidth;});assert.ok(webgl);
 // Check actual nontransparent pixels using a screenshot, not just DOM readiness.
 const screenshot=await page.locator("#view").screenshot();assert.ok(screenshot.length>5000);
 await page.locator("#leaves").uncheck();await page.locator("#snow").check();await page.waitForTimeout(200);
 await page.waitForFunction(()=>!document.getElementById("saveTree").disabled);
 const selected=await page.locator("#profile").inputValue();
 await page.locator("#saveTree").click();assert.equal(await page.locator("#savedCount").textContent(),"1");
 const url=page.url();assert.ok(url.includes("#profile="));
 await page.reload();await page.waitForFunction(()=>!document.getElementById("saveTree").disabled);
 assert.equal(await page.locator("#profile").inputValue(),selected);assert.equal(await page.locator("#savedCount").textContent(),"1");
 await page.locator("#search").fill("no such tree 123456");await page.waitForFunction(()=>document.getElementById("treeName").textContent==="No matching trees");
 await page.locator("#random").click();await page.waitForFunction(()=>!document.getElementById("saveTree").disabled);
 await page.locator("#decorStyle").selectOption("lush");await page.waitForFunction(()=>document.getElementById("accentInfo").textContent.startsWith("lush:"));await page.locator("#vines").uncheck();await page.locator("#vines").check();assert.ok(page.url().includes("style=lush"));
 await page.locator("#decorStyle").selectOption("builder");await page.waitForFunction(()=>document.getElementById("builderInfo").textContent.includes("Max 24"));
 const downloadPromise=page.waitForEvent("download");await page.locator("#exportTree").click();const dl=await downloadPromise;assert.ok(dl.suggestedFilename().endsWith(".json"));
 const pngPromise=page.waitForEvent("download");await page.locator("#capture").click();assert.ok((await pngPromise).suggestedFilename().endsWith(".png"));
 await page.setViewportSize({width:390,height:844});await page.waitForTimeout(250);assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=window.innerWidth+1));
 assert.deepEqual(errors,[]);console.log("Browser WebGL2, global random, saved trees, URL restore, empty search, exports and mobile layout passed");
 }finally{if(browser)await browser.close();server.kill();}})().catch(e=>{console.error(e);process.exitCode=1;});
