const {chromium}=require("playwright"),{spawn}=require("node:child_process"),fs=require("node:fs"),assert=require("node:assert/strict");
(async()=>{const server=spawn("python",["-m","http.server","8766","--directory","site"],{stdio:"ignore"});let browser;try{
 browser=await chromium.launch({headless:true,args:["--use-angle=swiftshader","--enable-unsafe-swiftshader","--no-sandbox"]});
 const page=await browser.newPage({viewport:{width:1200,height:1400},deviceScaleFactor:1.5});
 for(let i=0;i<40;i++){try{await page.goto("http://127.0.0.1:8766/showcase.html");break;}catch(e){if(i===39)throw e;await new Promise(r=>setTimeout(r,200));}}
 await page.waitForFunction(()=>document.body.dataset.ready||document.body.dataset.error,null,{timeout:120000});
 assert.equal(await page.locator("body").getAttribute("data-error"),null);
 fs.mkdirSync("site/media",{recursive:true});
 await page.locator("#hero").screenshot({path:"site/media/hero.png",animations:"disabled"});
 await page.locator("#gallery").screenshot({path:"site/media/gallery.png",animations:"disabled"});
 for(const el of await page.locator(".specimen").all()){const id=await el.getAttribute("id");await el.screenshot({path:"site/media/"+id+".png",animations:"disabled"});}
 assert.equal(await page.locator(".specimen").count(),6);
 for(const n of ["hero.png","gallery.png",...["oak","cherry","spruce","willow","jungle","maple"].map(s=>"sample-"+s+".png")])assert.ok(fs.statSync("site/media/"+n).size>10000,n);
 console.log("Actual WebGL showcase rendered: hero, gallery and six specimen images");
 }finally{if(browser)await browser.close();server.kill();}})().catch(e=>{console.error(e);process.exitCode=1;});
