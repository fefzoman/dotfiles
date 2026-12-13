#!/usr/bin/env node
// Local, authored HTML only. No arbitrary JavaScript from case files.
import {spawn} from 'node:child_process';
import {readFile,mkdtemp,rm,stat} from 'node:fs/promises';
import {tmpdir} from 'node:os';
import {join,resolve} from 'node:path';
import {pathToFileURL,fileURLToPath} from 'node:url';
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const fail=m=>{throw new Error(m)};
if(process.argv.includes('--help')||!process.argv[2]) {console.log('Usage: node scripts/verify.mjs PAGE.html [--cases cases.json]\nNode 22+ with WebSocket; CHROME_BIN may specify installed Chromium/Chrome. Tests local authored files only.');process.exit(process.argv[2]?0:1);}
const page=resolve(process.argv[2]);
const ix=process.argv.indexOf('--cases');
const cases=ix<0?[]:JSON.parse(await readFile(process.argv[ix+1],'utf8'));
if(!Array.isArray(cases)||cases.length>100)fail('Cases must be an array (maximum 100)');
const allowed=new Set(['fill','click','text','visible','value','attribute']);
for(const c of cases){if(typeof c.name!=='string'||!Array.isArray(c.steps)||!c.steps.length||c.steps.length>100)fail('Invalid case');for(const s of c.steps){if(!allowed.has(s.op)||typeof s.selector!=='string')fail('Invalid case step');if(['fill','text','value'].includes(s.op)&&typeof s.value!=='string')fail('Step value must be text');if(s.op==='visible'&&typeof s.value!=='boolean')fail('Visibility value must be boolean');if(s.op==='attribute'&&(typeof s.name!=='string'||!(typeof s.value==='string'||s.value===null)))fail('Invalid attribute step');}}
if(typeof WebSocket!=='function')fail('Node with built-in WebSocket required');
await stat(page);
const dir=await mkdtemp(join(tmpdir(),'html-compose-verify-'));
const bin=process.env.CHROME_BIN||(process.platform==='darwin'?'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome':'chromium');
const chrome=spawn(bin,['--headless','--disable-gpu','--no-first-run','--no-default-browser-check','--remote-debugging-port=0','--remote-debugging-address=127.0.0.1',`--user-data-dir=${dir}`,'about:blank'],{stdio:['ignore','ignore','pipe']});
let log='',startupError,ws,command,session,checks=0;const failures=[];
chrome.on('error',e=>startupError=e);chrome.stderr.on('data',b=>{log=(log+b).slice(-16000)});
const check=(name,ok)=>{checks++;if(!ok)failures.push(name)};
try {
  let endpoint;
  for(let i=0;i<100;i++){if(startupError)fail(startupError.message);if(chrome.exitCode!==null)fail('Chrome exited before connection: '+log.slice(-800));endpoint=log.match(/DevTools listening on (ws:\/\/\S+)/)?.[1];if(endpoint)break;await sleep(100);}
  if(!endpoint)fail('Browser connection unavailable');
  ws=new WebSocket(endpoint);await new Promise((res,rej)=>{const t=setTimeout(()=>rej(new Error('WebSocket timeout')),5000);ws.onopen=()=>{clearTimeout(t);res()};ws.onerror=()=>{clearTimeout(t);rej(new Error('WebSocket failed'))}});
  let id=0;const pending=new Map(),loaded=new Set();
  ws.onmessage=e=>{
    const m=JSON.parse(e.data),p=pending.get(m.id);
    if(m.sessionId===session&&m.method==='Page.lifecycleEvent'&&m.params.name==='load')loaded.add(m.params.loaderId);
    if(!p)return;pending.delete(m.id);clearTimeout(p.timer);m.error?p.reject(new Error(m.error.message)):p.resolve(m.result);
  };
  command=(method,params={},sessionId)=>new Promise((resolve,reject)=>{const n=++id;const timer=setTimeout(()=>{pending.delete(n);reject(new Error(method+' timed out'))},12000);pending.set(n,{resolve,reject,timer});ws.send(JSON.stringify({id:n,method,params,...(sessionId?{sessionId}:{})}));});
  const {targetId}=await command('Target.createTarget',{url:'about:blank'});session=(await command('Target.attachToTarget',{targetId,flatten:true})).sessionId;
  const send=(m,p={})=>command(m,p,session);
  const ev=async(expression)=>{const r=await send('Runtime.evaluate',{expression,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)fail(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result.value};
  await send('Page.enable');
  await send('Page.setLifecycleEventsEnabled',{enabled:true});
  await send('Page.addScriptToEvaluateOnNewDocument',{source:'window.__verifyErrors=[];addEventListener("error",e=>window.__verifyErrors.push(e.message));addEventListener("unhandledrejection",e=>window.__verifyErrors.push(String(e.reason)));'});
  const url=pathToFileURL(page);url.searchParams.set('theme','light');
  let loadNumber=0;
  async function load() {
    loaded.clear();
    url.searchParams.set('verify_run',String(++loadNumber));
    const r=await send('Page.navigate',{url:url.href});
    if(r.errorText||!r.loaderId)fail('Navigation failed: '+(r.errorText||'missing loader ID'));
    // Wait in Node; page timers can stop when JavaScript is disabled.
    const deadline=performance.now()+5000;
    while(!loaded.has(r.loaderId)&&performance.now()<deadline)await sleep(50);
    if(!loaded.has(r.loaderId))fail('Page load timeout');
  }
  const visible=`e=>!!e&&e.getClientRects().length>0&&getComputedStyle(e).visibility!=='hidden'`;
  for(const width of [1440,390]){
    await send('Emulation.setDeviceMetricsOverride',{width,height:width===390?844:1000,deviceScaleFactor:1,mobile:false});await load();
    const base=await ev(`(()=>{const v=${visible};const ids=[...document.querySelectorAll('[id]')].map(e=>e.id);return {width:innerWidth,overflow:document.documentElement.scrollWidth>innerWidth+1,duplicates:ids.length!==new Set(ids).size,links:[...document.querySelectorAll('a[href],script[src],link[href],img[src]')].map(e=>new URL(e.getAttribute('href')||e.getAttribute('src'),document.baseURI).href),images:[...document.images].every(e=>e.complete&&e.naturalWidth>0&&e.hasAttribute('alt')),errors:window.__verifyErrors,labels:[...document.querySelectorAll('main input:not([type=hidden]),main select,main textarea')].filter(v).every(e=>e.labels?.length||e.getAttribute('aria-label')||e.getAttribute('aria-labelledby')),svg:[...document.querySelectorAll('main svg.obj-svg')].filter(v).every(s=>{const b=s.viewBox.baseVal;return [...s.querySelectorAll('text')].every(t=>{const r=t.getBBox();return r.x>=b.x-1&&r.y>=b.y-1&&r.x+r.width<=b.x+b.width+1&&r.y+r.height<=b.y+b.height+1})})}})()`);
    check(`${width}: requested viewport`,base.width===width);check(`${width}: no page overflow`,!base.overflow);check(`${width}: unique IDs`,!base.duplicates);check(`${width}: images`,base.images);check(`${width}: labels`,base.labels);check(`${width}: SVG labels inside viewBox`,base.svg);check(`${width}: initial JS errors`,base.errors.length===0);
    for(const ref of new Set(base.links)){const u=new URL(ref);if(u.protocol!=='file:')continue;const path=fileURLToPath(u);let ok=false;try{ok=(await stat(path)).isFile();if(ok&&u.hash&&path===page)ok=await ev(`!!document.getElementById(${JSON.stringify(decodeURIComponent(u.hash.slice(1)))})`)}catch{}check(`${width}: local reference ${u.hash||u.pathname}`,ok);}
    const shell=await ev(`(()=>{const t=document.querySelector('#theme-toggle'),m=document.querySelector('#menu-toggle');let theme=true,menu=true;if(t){t.click();theme=document.documentElement.dataset.theme==='dark'&&t.getAttribute('aria-pressed')==='true'&&document.documentElement.scrollWidth<=innerWidth+1;t.click();theme=theme&&document.documentElement.dataset.theme==='light'}if(m){m.click();menu=m.getAttribute('aria-expanded')==='false';m.click();menu=menu&&m.getAttribute('aria-expanded')==='true'}return {theme,menu}})()`);check(`${width}: theme`,shell.theme);check(`${width}: navigation`,shell.menu);
    // Native tab navigation smoke, not a full accessibility audit.
    await send('Input.dispatchKeyEvent',{type:'keyDown',key:'Tab',code:'Tab',windowsVirtualKeyCode:9});await send('Input.dispatchKeyEvent',{type:'keyUp',key:'Tab',code:'Tab',windowsVirtualKeyCode:9});check(`${width}: keyboard focus`,await ev('document.activeElement!==document.body&&document.activeElement!==document.documentElement'));
    const stepper=await ev(`(()=>{const roots=[...document.querySelectorAll('[data-object=stepper][data-step-ready]')];return roots.every(r=>{const next=r.querySelector('[data-action=next]'),reset=r.querySelector('[data-action=reset]'),steps=[...r.querySelectorAll(':scope > .obj-step')];next.click();const ok=!steps[1].hidden&&steps[0].hidden;reset.click();return ok&&!steps[0].hidden&&steps[1].hidden})})()`);check(`${width}: steppers`,stepper);
    for(const c of cases){await load();for(const s of c.steps){const result=await ev(`(async()=>{const s=${JSON.stringify(s)},e=document.querySelector(s.selector),v=${visible};if(s.op==='visible')return v(e)===s.value;if(!e)return false;switch(s.op){case 'fill':if(!v(e)||!('value'in e))return false;e.value=s.value;e.dispatchEvent(new Event('input',{bubbles:true}));e.dispatchEvent(new Event('change',{bubbles:true}));break;case 'click':if(!v(e)||e.disabled)return false;e.click();break;case 'text':return v(e)&&e.textContent.trim().includes(s.value);case 'value':return e.value===s.value;case 'attribute':return e.getAttribute(s.name)===s.value}await new Promise(r=>setTimeout(r,50));return true})()`);check(`${width}: ${c.name}: ${s.op} ${s.selector}`,result);}check(`${width}: ${c.name}: JS errors`,await ev('window.__verifyErrors.length===0'));}
    check(`${width}: final JS errors`,await ev('window.__verifyErrors.length===0'));
  }
  await send('Emulation.setEmulatedMedia',{media:'print'});check('Print main visible',await ev(`(${visible})(document.querySelector('main'))`));await send('Emulation.setEmulatedMedia',{media:'screen'});
  await send('Emulation.setScriptExecutionDisabled',{value:true});await load();check('No-JS content and calculator fallback',await ev(`(()=>{const v=${visible};return v(document.querySelector('main'))&&[...document.querySelectorAll('[data-component=calculator]')].every(r=>v(r.querySelector('[data-calc-results]'))&&!v(r.querySelector('[data-calc-form]')))})()`));
  console.log(`${checks} browser checks; ${failures.length} failures; ${cases.length} custom cases at both widths.`);for(const f of failures.slice(0,20))console.log('FAIL: '+f);if(failures.length)process.exitCode=1;
} catch(e){console.error('Browser verification incomplete: '+e.message);process.exitCode=2;} finally {if(ws?.readyState===WebSocket.OPEN){await command('Browser.close').catch(()=>{});ws.close();}if(chrome.exitCode===null)chrome.kill();await sleep(200);await rm(dir,{recursive:true,force:true}).catch(()=>{});}
