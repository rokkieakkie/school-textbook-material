import { env } from 'cloudflare:workers';
export const dynamic='force-dynamic';
const json=(data:unknown,status=200)=>Response.json(data,{status,headers:{'Cache-Control':'no-store'}});
async function material(request:Request,id:string){const owner=request.headers.get('oai-authenticated-user-id');if(!owner)return null;return env.DB?.prepare('SELECT * FROM materials WHERE id=? AND owner=?').bind(id,owner).first();}
export async function GET(request:Request,context:{params:Promise<{id:string}>}){
 if(!request.headers.get('oai-authenticated-user-id'))return json({error:'Sign in to continue.'},401);
 const {id}=await context.params;const row=await material(request,id);if(!row||!env.BUCKET)return json({error:'Material not found.'},404);
 const obj=await env.BUCKET.get(String(row.file_key),{range:request.headers});if(!obj)return json({error:'File not found.'},404);
 const download=new URL(request.url).searchParams.has('download');
 const headers=new Headers({'Content-Type':'application/pdf','Cache-Control':'private, no-store','Accept-Ranges':'bytes','X-Content-Type-Options':'nosniff','Content-Disposition':`${download?'attachment':'inline'}; filename*=UTF-8''${encodeURIComponent(String(row.filename))}`});
 const range=obj.range as {offset?:number,length?:number}|undefined;
 if(request.headers.has('range')&&range&&range.offset!==undefined&&range.length!==undefined){headers.set('Content-Range',`bytes ${range.offset}-${range.offset+range.length-1}/${obj.size}`);headers.set('Content-Length',String(range.length));return new Response(obj.body,{status:206,headers});}
 headers.set('Content-Length',String(obj.size));return new Response(obj.body,{headers});
}
export async function PATCH(request:Request,context:{params:Promise<{id:string}>}){
 if(!request.headers.get('oai-authenticated-user-id'))return json({error:'Sign in to continue.'},401);
 if(request.headers.get('origin')&&request.headers.get('origin')!==new URL(request.url).origin)return json({error:'Request not allowed.'},403);
 const {id}=await context.params;const row=await material(request,id);if(!row||!env.DB)return json({error:'Material not found.'},404);
 let data;try{data=await request.json() as {title:string,grade:number,unit:string,lesson:string};}catch{return json({error:'Invalid request.'},400);}
 const title=String(data.title||'').trim(),grade=Number(data.grade),unit=String(data.unit||'').trim(),lesson=String(data.lesson||'').trim();
 if(!title||title.length>160||![1,2].includes(grade)||unit.length>30||lesson.length>30)return json({error:'Check your entries.'},400);
 await env.DB.prepare('UPDATE materials SET title=?,grade=?,unit=?,lesson=? WHERE id=? AND owner=?').bind(title,grade,unit,lesson,id,row.owner).run();return json({ok:true});
}
export async function DELETE(request:Request,context:{params:Promise<{id:string}>}){
 if(!request.headers.get('oai-authenticated-user-id'))return json({error:'Sign in to continue.'},401);
 if(request.headers.get('origin')&&request.headers.get('origin')!==new URL(request.url).origin)return json({error:'Request not allowed.'},403);
 const {id}=await context.params;const row=await material(request,id);if(!row||!env.DB||!env.BUCKET)return json({error:'Material not found.'},404);
 await env.BUCKET.delete(String(row.file_key));await env.DB.prepare('DELETE FROM materials WHERE id=? AND owner=?').bind(id,row.owner).run();return json({ok:true});
}
