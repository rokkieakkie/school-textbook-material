import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import vm from 'node:vm';
import test from 'node:test';
const code = readFileSync(new URL('../public/materials/true-false/resume-view.js', import.meta.url), 'utf8');
const key = 'school-textbook:handouts-true-false-view:v2';
const set1 = '/materials/true-false/hold-out-on-handouts/set-1.html';
const set2 = '/materials/true-false/hold-out-on-handouts/set-2.html';
const storage = (values = new Map()) => ({values, getItem:key=>values.get(key)??null, setItem:(key,value)=>values.set(key,value)});
const denied = {getItem(){throw Error('denied');},setItem(){throw Error('denied');}};
function open(path, {session=storage(), local=storage(), server={view:null}, navigation='navigate', fetcher}={}) {
  const events = {document:{},window:{}};
  const location = new URL(path,'https://school.test');
  let redirect;
  location.replace = value => {redirect=value;};
  const listen = scope => (name,fn) => (events[scope][name]??=[]).push(fn);
  const document = {addEventListener:listen('document')};
  const window = {sessionStorage:session,localStorage:local,addEventListener:listen('window')};
  const fetch = fetcher || (async (_, options) => {
    if(options.method==='PUT')server.view=JSON.parse(options.body);
    return {ok:true,json:async()=>({view:server.view})};
  });
  vm.runInNewContext(code,{window,document,location,fetch,URL,URLSearchParams,Date,queueMicrotask,performance:{getEntriesByType:()=>[{type:navigation}]}});
  return {location,server,session,local,get redirect(){return redirect;},async flush(){await new Promise(setImmediate);},fire(scope,name,event={}){for(const fn of events[scope][name]||[])fn(event);}};
}
test('restores the answer tab when the embedded browsing session is replaced',async()=>{
  const local=storage();
  const first=open(set2+'#answers',{local});
  await first.flush();
  const fresh=open('/',{local,server:first.server});
  assert.equal(fresh.redirect,set2+'#answers');
});
test('restores from the signed-in account when browser storage is empty or denied',async()=>{
  const first=open(set1+'#answers',{session:denied,local:denied});
  await first.flush();
  const fresh=open('/?embedded=1',{session:denied,local:denied,server:first.server});
  await fresh.flush();
  assert.equal(fresh.redirect,set1+'#answers');
});
test('records both tab choices even though replaceState emits no hashchange',async()=>{
  const page=open(set2);
  page.location.hash='#answers';
  page.fire('document','click');
  await page.flush();
  assert.equal(page.server.view.path,set2+'#answers');
  page.location.hash='';
  page.fire('document','keydown');
  await page.flush();
  assert.equal(page.server.view.path,set2);
});
test('explicit return to the lesson list remains on the list after reload',async()=>{
  const page=open(set1);
  page.fire('document','click',{target:{closest:()=>({href:'https://school.test/?grade=1&unit=3&lesson=2#unit-3',target:''})}});
  page.fire('window','pagehide');
  await page.flush();
  assert.equal(page.server.view.path,null);
  const list=open('/?grade=1&unit=3&lesson=2#unit-3',{local:page.local,server:page.server});
  const reset=open('/',{local:list.local,server:list.server});
  await reset.flush();
  assert.equal(reset.redirect,undefined);
});
test('browser Back stays on the list and print preview resumes the normal worksheet',async()=>{
  const print=open(set1.replace('.html','-print-answers.html'));
  await print.flush();
  assert.equal(print.server.view.path,set1+'#answers');
  const back=open('/',{local:print.local,server:print.server,navigation:'back_forward'});
  assert.equal(back.redirect,undefined);
  assert.equal(back.server.view.path,null);
});
test('delayed account lookup cannot interrupt a new user selection',async()=>{
  let resolve;
  const page=open('/',{fetcher:(_,options)=>options.method==='PUT'?Promise.resolve({ok:true}):new Promise(done=>{resolve=done;})});
  page.fire('document','pointerdown');
  resolve({ok:true,json:async()=>({view:{path:set2,updatedAt:1}})});
  await page.flush();
  assert.equal(page.redirect,undefined);
});
test('only supported worksheet paths can be restored',async()=>{
  for(const path of ['https://evil.test/','//evil.test/','/signin-with-chatgpt','/api/materials',set1+'?redirect=evil']){
    const local=storage(new Map([[key,JSON.stringify({path,updatedAt:1})]]));
    const page=open('/',{local,server:{view:{path,updatedAt:1}}});
    await page.flush();
    assert.equal(page.redirect,undefined);
  }
});
