import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {DatabaseSync} from 'node:sqlite';
import vm from 'node:vm';
import test from 'node:test';
import ts from 'typescript';

const source=readFileSync(new URL('../app/api/worksheet-view/route.ts',import.meta.url),'utf8');
const compiled=ts.transpile(source,{module:ts.ModuleKind.CommonJS,target:ts.ScriptTarget.ES2022});
const db=new DatabaseSync(':memory:');
db.exec(readFileSync(new URL('../drizzle/0002_daffy_veda.sql',import.meta.url),'utf8'));
const env={DB:{prepare(sql){return {bind(...args){const statement=db.prepare(sql);return {async first(){return statement.get(...args)??null;},async run(){return statement.run(...args);}};}};}}};
const exports={};
vm.runInNewContext(compiled,{exports,require:name=>{assert.equal(name,'cloudflare:workers');return {env};},Response,Request,URL,Date});
const path='/materials/true-false/hold-out-on-handouts/set-2.html#answers';
async function request(method,body,owner='teacher-a',origin='https://school.test'){
 const headers={'Content-Type':'application/json',Origin:origin};
 if(owner)headers['oai-authenticated-user-id']=owner;
 const response=await exports[method](new Request('https://school.test/api/worksheet-view',{method,headers,...(body?{body:JSON.stringify(body)}:{})}));
 return {status:response.status,data:await response.json()};
}
test('persists per-user worksheet selection and ignores older requests after returning to the list',async()=>{
 const updatedAt=Date.now();
 assert.equal((await request('PUT',{path,updatedAt})).status,200);
 assert.equal((await request('GET')).data.view.path,path);
 assert.equal((await request('GET',null,'teacher-b')).data.view,null);
 assert.equal((await request('PUT',{path:null,updatedAt:updatedAt+1})).status,200);
 assert.equal((await request('PUT',{path,updatedAt:updatedAt-1})).status,200);
 assert.equal((await request('GET')).data.view.path,null);
});
test('requires user identity and rejects cross-origin writes and arbitrary redirects',async()=>{
 const updatedAt=Date.now();
 assert.equal((await request('GET',null,null)).status,401);
 assert.equal((await request('PUT',{path,updatedAt},null)).status,401);
 assert.equal((await request('PUT',{path,updatedAt},'teacher-a','https://unrelated.test')).status,403);
 for(const invalid of ['//unrelated.test','/api/materials','/signin-with-chatgpt','https://unrelated.test',path+'?next=bad']){
  assert.equal((await request('PUT',{path:invalid,updatedAt})).status,400);
 }
 assert.equal((await request('PUT',{path,updatedAt:Date.now()+120000})).status,400);
});
