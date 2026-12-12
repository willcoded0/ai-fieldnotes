// Run from the repository root: node scripts/test-assistant.mjs
// Dependency-free DOM simulation. No network calls or real credentials are used.
import fs from 'node:fs';
import vm from 'node:vm';
import assert from 'node:assert/strict';
class Element {
  constructor(id = '') { this.id=id; this.hidden=false; this.value=''; this.attrs={}; this.listeners={}; this.children=[]; this.disabled=false; this.textContent=''; }
  addEventListener(name, cb) { this.listeners[name]=cb; }
  fire(name, extra={}) { return this.listeners[name]({preventDefault(){},...extra}); }
  setAttribute(k,v) { this.attrs[k]=v; }
  focus() { document.activeElement=this; }
  append(...nodes) { this.children.push(...nodes); }
  replaceChildren() { this.children=[]; }
  contains(el) { return Object.values(elements).includes(el) && el !== elements['assistant-toggle']; }
}
const elements = Object.fromEntries(['assistant-toggle','assistant-panel','assistant-form','assistant-input','assistant-send','assistant-status','assistant-history','assistant-close'].map(id=>[id,new Element(id)]));
const samples=[new Element(),new Element()]; samples[0].textContent='What has William built?';
elements['assistant-panel'].hidden=true;
elements['assistant-panel'].querySelectorAll=()=>samples;
elements['assistant-form'].querySelector=()=>({value:'csrf-test-token'});
elements['assistant-form'].action='http://local/api/assistant/';
const document={getElementById:id=>elements[id],createElement:()=>new Element(),body:new Element(),activeElement:null};
let fetchImpl, timer;
vm.runInNewContext(fs.readFileSync(new URL('../static/assistant.js', import.meta.url),'utf8'),{document,AbortController,setTimeout:(fn,delay)=>{assert.ok(Number.isFinite(delay) && delay > 0);timer=fn;return 1},clearTimeout:()=>{},fetch:(...args)=>fetchImpl(...args)});
const input=elements['assistant-input'], form=elements['assistant-form'], panel=elements['assistant-panel'], status=elements['assistant-status'], history=elements['assistant-history'];
const submit=()=>form.fire('submit');
(async()=>{
  elements['assistant-toggle'].fire('click'); assert.equal(document.activeElement,input); assert.equal(panel.hidden,false);
  samples[0].fire('click'); assert.equal(input.value,'What has William built?');
  let resolveFetch, request;
  fetchImpl=(_url,options)=>{request=options; return new Promise(resolve=>resolveFetch=resolve)};
  const pending=submit(); assert.equal(input.disabled,true); assert.equal(elements['assistant-send'].disabled,true); assert.equal(samples[0].disabled,true);
  assert.equal(request.headers['X-CSRFToken'],'csrf-test-token');
  await submit(); assert.equal(history.children.length,0);
  resolveFetch({ok:true,json:async()=>({reply:'<img src=x onerror=alert(1)>'})}); await pending;
  assert.equal(history.children[1].children[1].textContent,'<img src=x onerror=alert(1)>'); assert.equal(history.children[1].children[1].children.length,0); assert.equal(input.value,''); assert.equal(input.disabled,false); assert.equal(document.activeElement,input);
  for(const mode of ['network','json','http','error','invalid','timeout']) {
    input.value='keep this '+mode;
    fetchImpl=async(_url,options)=>{
      if(mode==='network') throw new Error('offline');
      if(mode==='timeout') return new Promise((_resolve,reject)=>options.signal.addEventListener('abort',()=>reject(Object.assign(new Error(),{name:'AbortError'}))));
      return {ok:mode!=='http',json:async()=>{if(mode==='json') throw new SyntaxError(); return mode==='error'?{error:'unsafe provider detail'}:mode==='invalid'?{reply:4}:{reply:'ok'};}};
    };
    const attempt=submit(); if(mode==='timeout') timer(); await attempt;
    assert.equal(input.value,'keep this '+mode); assert.equal(input.disabled,false); assert.equal(elements['assistant-send'].disabled,false); assert.equal(document.activeElement,input); assert.match(status.textContent,/try again/); assert.equal(history.children.length,2);
  }
  for(let i=0;i<6;i++) {
    input.value='x'.repeat(1100);
    fetchImpl=async(_url,options)=>{const payload=JSON.parse(options.body); assert.ok(payload.messages.length<=8); assert.ok(payload.messages.every(m=>m.content.length<=1000));return {ok:true,json:async()=>({reply:'y'.repeat(1200)})};};
    await submit();
  }
  assert.equal(history.children.length,8); assert.equal(history.children[7].children[1].textContent.length,1000);
  panel.fire('keydown',{key:'Escape'}); assert.equal(panel.hidden,true); assert.equal(document.activeElement,elements['assistant-toggle']);
  elements['assistant-toggle'].fire('click'); elements['assistant-close'].fire('click'); assert.equal(panel.hidden,true);
  console.log('PASS: opening, samples, CSRF, duplicate guard, in-flight disabling, text-only XSS rendering, success focus, six error paths, retry preservation, 8-message/1000-character limits, Escape and close focus.');
})().catch(error=>{console.error(error);process.exitCode=1});
