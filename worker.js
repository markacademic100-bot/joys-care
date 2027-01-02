// API for Faithful Hands. Secrets (set in Cloudflare): TURSO_URL, TURSO_TOKEN, ADMIN_USER, ADMIN_PASSWORD
const enc=new TextEncoder(),hex=b=>[...new Uint8Array(b)].map(x=>x.toString(16).padStart(2,'0')).join('');
const rand=n=>hex(crypto.getRandomValues(new Uint8Array(n)));
const sha=async s=>hex(await crypto.subtle.digest('SHA-256',enc.encode(s)));
const kdf=async(pw,salt)=>hex(await crypto.subtle.deriveBits({name:'PBKDF2',hash:'SHA-256',salt:enc.encode(salt),iterations:100000},await crypto.subtle.importKey('raw',enc.encode(pw),'PBKDF2',false,['deriveBits']),256));
async function sql(env,q,args=[]){const r=await fetch(env.TURSO_URL.replace('libsql://','https://')+'/v2/pipeline',{method:'POST',headers:{Authorization:'Bearer '+env.TURSO_TOKEN,'Content-Type':'application/json'},body:JSON.stringify({requests:[{type:'execute',stmt:{sql:q,args:args.map(v=>({type:'text',value:String(v)}))}},{type:'close'}]})});
 const x=(await r.json()).results[0];if(x.type!=='ok')throw new Error(x.error?.message);const o=x.response.result;
 return{rows:o.rows.map(row=>Object.fromEntries(row.map((c,i)=>[o.cols[i].name,c.value]))),changed:o.affected_row_count}}
let ready;
const setup=env=>ready??=(async()=>{for(const q of ['CREATE TABLE IF NOT EXISTS users(id TEXT PRIMARY KEY,email TEXT UNIQUE,name TEXT,phone TEXT,salt TEXT,hash TEXT,created TEXT)','CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY,uid TEXT,role TEXT,expires INTEGER)','CREATE TABLE IF NOT EXISTS store(id INTEGER PRIMARY KEY,json TEXT,version INTEGER)','CREATE TABLE IF NOT EXISTS hits(k TEXT,at INTEGER)',"INSERT OR IGNORE INTO store VALUES(1,'{}',0)"])await sql(env,q)})().catch(e=>{ready=null;throw e});
const ORIGINS=['https://localhost','capacitor://localhost'];
export default{async fetch(req,env){const url=new URL(req.url);if(!url.pathname.startsWith('/api/'))return env.ASSETS.fetch(req);
 const origin=req.headers.get('Origin'),head={'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'};
 if(origin&&ORIGINS.includes(origin))Object.assign(head,{'Access-Control-Allow-Origin':origin,'Access-Control-Allow-Headers':'Authorization,Content-Type','Access-Control-Allow-Methods':'GET,POST,PUT,DELETE'});
 const out=(b,s=200)=>Response.json(b,{status:s,headers:head});
 if(req.method==='OPTIONS')return new Response(null,{headers:head});
 if(origin&&origin!==url.origin&&!ORIGINS.includes(origin))return out({error:'Not allowed.'},403);
 try{if(!env.TURSO_URL||!env.ADMIN_PASSWORD)return out({error:'Server not set up.'},503);await setup(env);
  const path=url.pathname.slice(5),method=req.method,now=Date.now();
  if(path==='health')return out({ok:true});
  let body={};if(method==='POST'||method==='PUT'){const t=await req.text();if(t.length>900000)return out({error:'Too large.'},413);body=JSON.parse(t||'{}')}
  const str=(v,max=200)=>String(v??'').trim().slice(0,max);
  const limit=async(k,max)=>{await sql(env,'DELETE FROM hits WHERE at<CAST(? AS INTEGER)',[now-9e5]);const n=(await sql(env,'SELECT COUNT(*) n FROM hits WHERE k=?',[k])).rows[0].n;if(+n>=max)return true;await sql(env,'INSERT INTO hits VALUES(?,?)',[k,now]);return false};
  const session=async(uid,role)=>{const t=rand(32);await sql(env,'INSERT INTO sessions VALUES(?,?,?,?)',[await sha(t),uid,role,now+(role==='admin'?288e5:12096e5)]);return out({token:t,role})};
  const ip=req.headers.get('CF-Connecting-IP')||'local';
  if(path==='signup'&&method==='POST'){if(await limit('s'+ip,5))return out({error:'Too many tries. Wait 15 minutes.'},429);
   const email=str(body.email).toLowerCase(),name=str(body.name,80),pw=String(body.password??'');
   if(!name||!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)||pw.length<8||pw.length>100)return out({error:'Enter your name, a valid email and a password of 8 or more characters.'},400);
   if((await sql(env,'SELECT id FROM users WHERE email=?',[email])).rows.length)return out({error:'Could not create the account. Try signing in.'},400);
   const id=rand(8),salt=rand(16);await sql(env,'INSERT INTO users VALUES(?,?,?,?,?,?,?)',[id,email,name,str(body.phone,30),salt,await kdf(pw,salt),new Date().toISOString().slice(0,10)]);return session(id,'client')}
  if(path==='login'&&method==='POST'){const user=str(body.user).toLowerCase(),pw=String(body.password??'').slice(0,100);
   if(await limit('l'+ip,10)||await limit('u'+user,10))return out({error:'Too many tries. Wait 15 minutes.'},429);
   if(user===String(env.ADMIN_USER||'admin').toLowerCase())return await sha(pw)===await sha(env.ADMIN_PASSWORD)?session('admin','admin'):out({error:'Wrong details.'},401);
   const u=(await sql(env,'SELECT * FROM users WHERE email=?',[user])).rows[0],h=await kdf(pw,u?u.salt:'none');
   return u&&h===u.hash?session(u.id,'client'):out({error:'Wrong details.'},401)}
  const token=(req.headers.get('Authorization')||'').replace('Bearer ','');
  const s=token&&(await sql(env,'SELECT * FROM sessions WHERE token=? AND expires>CAST(? AS INTEGER)',[await sha(token),now])).rows[0];
  if(!s)return out({error:'Please sign in.'},401);
  if(path==='logout'){await sql(env,'DELETE FROM sessions WHERE token=?',[await sha(token)]);return out({ok:true})}
  const store=async()=>(await sql(env,'SELECT * FROM store WHERE id=1')).rows[0];
  if(path==='me'&&s.role==='client'){
   if(method==='DELETE'){await sql(env,'DELETE FROM sessions WHERE uid=?',[s.uid]);await sql(env,'DELETE FROM users WHERE id=?',[s.uid]);return out({ok:true})}
   const u=(await sql(env,'SELECT name,email,phone FROM users WHERE id=?',[s.uid])).rows[0],db=JSON.parse((await store()).json);
   // records are shown only after the admin links this account to a client
   const names=[...(db.children||[]),...(db.adults||[])].filter(c=>c.Account===s.uid).map(c=>c.Name),mine=(k,f)=>(db[k]||[]).filter(r=>names.includes(r.Client)).map(r=>Object.fromEntries(f.map(x=>[x,r[x]])));
   return out({user:u,linked:names,subs:mine('subs',['Client','Plan','Start','End','Status','Price']),invoices:mine('invoices',['Client','Date','Amount','Status']),currency:db.set?.Currency||'CAD'})}
  if(s.role!=='admin')return out({error:'Not allowed.'},403);
  if(path==='data'&&method==='GET'){const r=await store();return out({data:JSON.parse(r.json),version:+r.version})}
  if(path==='data'&&method==='PUT'){if(!Array.isArray(body.data?.children))return out({error:'Bad data.'},400);
   const r=await sql(env,'UPDATE store SET json=?,version=version+1 WHERE id=1 AND version=CAST(? AS INTEGER)',[JSON.stringify(body.data),+body.version]);return r.changed?out({version:+body.version+1}):out({error:'Changed on another device.'},409)}
  if(path==='accounts'&&method==='GET')return out((await sql(env,'SELECT id,name,email,phone,created FROM users ORDER BY created DESC')).rows);
  if(path.startsWith('accounts/')&&method==='DELETE'){const id=path.slice(9);await sql(env,'DELETE FROM sessions WHERE uid=?',[id]);await sql(env,'DELETE FROM users WHERE id=?',[id]);return out({ok:true})}
  return out({error:'Not found.'},404)
 }catch(e){return out({error:'Something went wrong.'},500)}}};
