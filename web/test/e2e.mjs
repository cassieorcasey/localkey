import {chromium} from "playwright";
import assert from "node:assert/strict";
const browser=await chromium.launch();
try {
  const page=await browser.newPage({viewport:{width:360,height:760},locale:"en-US"});
  const origin="http://127.0.0.1:8000";
  let requests=0,foreign=false,logs=0,errors=0;
  page.on("request",req=>{requests++; if(new URL(req.url()).origin!==origin) foreign=true;});
  page.on("pageerror",()=>errors++);
  await page.addInitScript(()=>{
    const random=Crypto.prototype.getRandomValues;
    globalThis.calls=0;
    Crypto.prototype.getRandomValues=function(bytes){globalThis.calls++;return random.call(this,bytes)};
    Object.defineProperty(navigator,"clipboard",{value:{writeText:()=>Promise.reject(Error())}});
  });
  const t=Date.now();
  await page.goto(origin);
  await page.waitForSelector("#generate:enabled");
  console.log("Startup ms",Date.now()-t);
  assert.ok(await page.evaluate(()=>isSecureContext && document.body.scrollWidth<=innerWidth));
  const count=requests;
  page.on("console",()=>logs++);
  const quota = await page.evaluate(async () => {
    const bridge = await import("/bridge.js");
    const opts = {mode:"random",length:24,class_limits:[{name:"digits",min_count:4,max_count:4}]};
    const before = globalThis.calls;
    const preview = bridge.plan(opts);
    const afterPlan = globalThis.calls;
    const result = bridge.generate(opts);
    return {ok:preview.ok && !('value' in preview) && preview.strategy === 'exact-unrank',
      noPreviewRng:before === afterPlan, generated:result.ok && Array.from(result.value).filter(c=>c>='0' && c<='9').length===4,
      rng:globalThis.calls > afterPlan};
  });
  assert.ok(quota.ok && quota.noPreviewRng && quota.generated && quota.rng);
  const timings=await page.evaluate(async()=>{
    const bridge=await import('/bridge.js');
    const scenarios={default:{mode:'random'}, extreme:{mode:'random',length:256},
      quota:{mode:'random',target_bits:128,class_limits:[{name:'digits',min_count:4,max_count:4},{name:'symbols',max_count:3}]}};
    return Object.entries(scenarios).map(([name,opts])=>{
      const samples=[];
      for(let i=0;i<30;i++){
        const start=performance.now();
        if(!bridge.plan(opts).ok || !bridge.generate(opts).ok) throw Error('benchmark');
        samples.push(performance.now()-start);
      }
      samples.sort((a,b)=>a-b);
      return {name,median:(samples[14]+samples[15])/2,p95:samples[28]};
    });
  });
  console.log('Browser plan+generate benchmark ms',JSON.stringify(timings));
  await page.selectOption("#mode","phrase");
  await page.fill("#amount","100");
  assert.ok(await page.evaluate(()=>!document.querySelector("#secret").textContent));
  const calls=await page.evaluate(()=>globalThis.calls);
  await page.press("#generate","Enter");
  assert.ok(await page.evaluate(()=>document.querySelector("#secret").textContent.split("-").length===8));
  assert.ok(await page.evaluate(()=>globalThis.calls)>calls);
  await page.click("#copy");
  await page.waitForFunction(()=>document.querySelector("#status").textContent.includes("failed"));
  await page.selectOption("#lang","id");
  await page.fill("#amount","999");
  assert.ok(await page.evaluate(()=>document.documentElement.lang==="id" &&
    !document.querySelector("#secret").textContent && document.querySelector("#copy").disabled &&
    document.querySelector("#generate").disabled && !localStorage.length && !sessionStorage.length));
  assert.ok(!foreign && requests===count && logs===0 && errors===0);
} finally {await browser.close();}
