import { env } from 'cloudflare:workers';

export const dynamic = 'force-dynamic';
const json = (data: unknown, status = 200) => Response.json(data, {status, headers:{'Cache-Control':'private, no-store'}});
const worksheet = /^\/materials\/true-false\/hold-out-on-handouts\/set-[12]\.html(?:#answers)?$/;

export async function GET(request: Request) {
 const owner = request.headers.get('oai-authenticated-user-id');
 if (!owner) return json({error:'Authentication required'}, 401);
 if (!env.DB) return json({error:'Storage unavailable'}, 503);
 try {
  const view = await env.DB.prepare('SELECT path, updated_at AS updatedAt FROM worksheet_views WHERE owner=?').bind(owner).first<{path:string|null;updatedAt:number}>();
  return json({view});
 } catch { return json({error:'Storage unavailable'}, 503); }
}

export async function PUT(request: Request) {
 const owner = request.headers.get('oai-authenticated-user-id');
 if (!owner) return json({error:'Authentication required'}, 401);
 const origin = request.headers.get('origin');
 if (origin && origin !== new URL(request.url).origin) return json({error:'Invalid origin'}, 403);
 let data;
 try {
  const body = await request.text();
  if (body.length > 512) return json({error:'Invalid view'}, 413);
  data = JSON.parse(body);
 } catch { return json({error:'Invalid view'}, 400); }
 if (!data || (data.path !== null && (typeof data.path !== 'string' || !worksheet.test(data.path))) ||
     !Number.isSafeInteger(data.updatedAt) || data.updatedAt < 0 || data.updatedAt > Date.now() + 60000) {
  return json({error:'Invalid view'}, 400);
 }
 if (!env.DB) return json({error:'Storage unavailable'}, 503);
 try {
  await env.DB.prepare('INSERT INTO worksheet_views (owner,path,updated_at) VALUES (?,?,?) ON CONFLICT(owner) DO UPDATE SET path=excluded.path,updated_at=excluded.updated_at WHERE excluded.updated_at>=worksheet_views.updated_at').bind(owner,data.path,data.updatedAt).run();
  return json({saved:true});
 } catch { return json({error:'Storage unavailable'}, 503); }
}
