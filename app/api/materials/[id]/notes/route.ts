import { env } from 'cloudflare:workers';
import { textbookMaterials } from '../../../../textbook-materials';
export const dynamic = 'force-dynamic';
const json = (data: unknown, status = 200) => Response.json(data, {status, headers:{'Cache-Control':'private, no-store'}});
type Context = {params:Promise<{id:string}>};

export async function GET(request:Request, context:Context) {
 const owner=request.headers.get('oai-authenticated-user-id');
 if(!owner)return json({error:'Sign in to open notes.'},401);
 const {id}=await context.params;
 if(!textbookMaterials.some(m=>m.id===id))return json({error:'Passage not found.'},404);
 if(!env.DB)return json({error:'Notes unavailable.'},503);
 try {
  const row=await env.DB.prepare('SELECT notes_json,revision,updated_at FROM reading_notes WHERE owner=? AND material_id=?').bind(owner,id).first<{notes_json:string;revision:number;updated_at:string}>();
  return json(row?{notes:JSON.parse(row.notes_json),revision:row.revision,updatedAt:row.updated_at}:{notes:{},revision:0,updatedAt:null});
 } catch {return json({error:'Could not load notes. Try again.'},503);}
}

export async function PUT(request:Request, context:Context) {
 const owner=request.headers.get('oai-authenticated-user-id');
 if(!owner)return json({error:'Sign in to save notes.'},401);
 const origin=request.headers.get('origin');
 if(origin&&origin!==new URL(request.url).origin)return json({error:'Request not allowed.'},403);
 const {id}=await context.params;
 const material=textbookMaterials.find(m=>m.id===id);
 if(!material)return json({error:'Passage not found.'},404);
 if(!env.DB)return json({error:'Notes unavailable.'},503);
 let data;
 try {
  const body=await request.text();
  if(body.length>80000)return json({error:'Note too long.'},413);
  data=JSON.parse(body);
 } catch {return json({error:'Invalid note format.'},400);}
 if(!data||!Number.isSafeInteger(data.revision)||data.revision<0||!data.notes||typeof data.notes!=='object'||Array.isArray(data.notes))return json({error:'Invalid note format.'},400);
 const validKeys=new Set([
  ...(material.textbook?.paragraphs.map((_,i)=>`p${i+1}`)||[]),
  ...(material.book?.pages.map((_,i)=>`page${i+1}`)||[]),
 ]);
 if(Object.entries(data.notes).some(([key,value])=>!validKeys.has(key)||typeof value!=='string'||value.length>5000))return json({error:'Notes are limited to 5,000 characters per paragraph.'},400);
 const updatedAt=new Date().toISOString(),notesJson=JSON.stringify(data.notes);
 try {
  const result=data.revision===0
   ?await env.DB.prepare('INSERT INTO reading_notes (owner,material_id,notes_json,revision,updated_at) VALUES (?,?,?,1,?) ON CONFLICT(owner,material_id) DO NOTHING').bind(owner,id,notesJson,updatedAt).run()
   :await env.DB.prepare('UPDATE reading_notes SET notes_json=?,revision=revision+1,updated_at=? WHERE owner=? AND material_id=? AND revision=?').bind(notesJson,updatedAt,owner,id,data.revision).run();
  if(result.meta.changes!==1)return json({error:'Notes changed in another window. Copy your draft before reloading.'},409);
  return json({revision:data.revision+1,updatedAt});
 } catch {return json({error:'Could not save. Your draft is still here. Try again.'},503);}
}
