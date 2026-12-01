import { env } from 'cloudflare:workers';
export const dynamic='force-dynamic';
const json=(data:unknown,status=200)=>Response.json(data,{status,headers:{'Cache-Control':'no-store'}});
export async function GET(request:Request){
 const owner=request.headers.get('oai-authenticated-user-id');
 if(!owner)return json({error:'Sign in to continue.'},401);
 if(!env.DB)return json({error:'Library unavailable. Try again.'},503);
 const {results}=await env.DB.prepare('SELECT id,title,grade,unit,lesson,filename,size,created_at FROM materials WHERE owner=? ORDER BY created_at DESC').bind(owner).all();
 return json({materials:results});
}
export async function POST(request:Request){
 const owner=request.headers.get('oai-authenticated-user-id');
 if(!owner)return json({error:'Sign in to continue.'},401);
 const origin=request.headers.get('origin');
 if(origin&&origin!==new URL(request.url).origin)return json({error:'Request not allowed.'},403);
 if(!env.DB||!env.BUCKET)return json({error:'Library unavailable.'},503);
 const u=new URL(request.url),title=(u.searchParams.get('title')||'').trim(),grade=Number(u.searchParams.get('grade'));
 const unit=(u.searchParams.get('unit')||'').trim(),lesson=(u.searchParams.get('lesson')||'').trim();
 const filename=(u.searchParams.get('filename')||'material.pdf').replace(/[\r\n/\\]/g,'_');
 const size=Number(request.headers.get('content-length'));
 if(!title||title.length>160||![1,2].includes(grade)||unit.length>30||lesson.length>30||filename.length>250)return json({error:'Check the title and school year.'},400);
 if(!Number.isSafeInteger(size)||size<5||size>80*1024*1024)return json({error:'Choose a PDF under 80 MB.'},413);
 if(request.headers.get('content-type')!=='application/pdf'||!request.body)return json({error:'Upload a PDF.'},415);
 const [forCheck,forStore]=request.body.tee();const reader=forCheck.getReader();const first=await reader.read();void reader.cancel();
 if(!first.value||new TextDecoder().decode(first.value.slice(0,5))!=='%PDF-'){void forStore.cancel();return json({error:'Choose a valid PDF.'},415);}
 const id=crypto.randomUUID(),key=`materials/${owner}/${id}.pdf`,created_at=new Date().toISOString();
 try{
  await env.BUCKET.put(key,forStore,{httpMetadata:{contentType:'application/pdf'}});
  await env.DB.prepare('INSERT INTO materials (id,owner,title,grade,unit,lesson,filename,size,file_key,created_at) VALUES (?,?,?,?,?,?,?,?,?,?)').bind(id,owner,title,grade,unit,lesson,filename,size,key,created_at).run();
  return json({material:{id,title,grade,unit,lesson,filename,size,created_at}},201);
 }catch(error){await env.BUCKET.delete(key).catch(()=>{});console.error('Material upload failed',error);return json({error:'Could not save. Try again.'},500);}
}
