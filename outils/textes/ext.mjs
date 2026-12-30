import fs from 'fs';import * as acorn from 'acorn';import * as walk from 'acorn-walk';
const R='/home/claude/affut/',out=[];
const clean=s=>s.replace(/<(style|script)[\s\S]*?<\/\1>/g,' ').replace(/<[^>]*>/g,'\n').replace(/&nbsp;/g,'\u00a0').replace(/&amp;/g,'&').replace(/&#39;/g,"'").replace(/&lt;/g,'<');
const isText=s=>/[a-zà-ÿ]{2,}/i.test(s)&&(/\s/.test(s.trim())||/^[A-ZÀ-Ÿ]/.test(s.trim()));
// attributs lus par les gens
const attrs=s=>[...s.matchAll(/(?:aria-label|placeholder|title|alt)="([^"]*)"/g)].map(m=>m[1]);
const add=(src,s)=>{for(const x of [...clean(s).split('\n'),...attrs(s)]){const t=x.trim();if(t&&isText(t))out.push([src,t])}};
const js=JSON;function rec(src,v,p){if(typeof v==='string'){if(!/^https?:|^[\w.\-\/#=]+$/.test(v))add(src+':'+p,v)}else if(Array.isArray(v))v.forEach((x,i)=>rec(src,x,p+'['+i+']'));else if(v&&typeof v==='object')for(const k in v)if(!['url','sci','w','f','file','_exemple'].includes(k)||typeof v[k]!=='string')rec(src,v[k],p+'.'+k)}
for(const f of ['especes.json','agenda.json','guide.json','jardin.json','jour.json','lexique.json','exclus.json'])if(fs.existsSync(R+f))rec(f,js.parse(fs.readFileSync(R+f,'utf8')),'');
const h=fs.readFileSync(R+'index.html','utf8');
let body=h.replace(/<style[\s\S]*?<\/style>/g,'').replace(/<script(?![^>]*src)[^>]*>([\s\S]*?)<\/script>/g,(m,code)=>{const ast=acorn.parse(code,{ecmaVersion:'latest',locations:true});
  walk.full(ast,n=>{if(n.type==='Literal'&&typeof n.value==='string')add('js:'+n.loc.start.line,n.value);if(n.type==='TemplateLiteral'){let s='';n.quasis.forEach((q,i)=>{s+=q.value.cooked;if(i<n.expressions.length)s+='◊'});add('js:'+n.loc.start.line,s)}});return ''});
add('html',body);add('html-attr',attrs(body).join('\n'));
for(const f of ['presentation.html'])add(f,fs.readFileSync(R+f,'utf8').replace(/<style[\s\S]*?<\/style>/g,''));
const m=new Map();for(const[s,t]of out)if(!m.has(t))m.set(t,s);
fs.writeFileSync('textes.json',JSON.stringify([...m].map(([t,s])=>[s,t]),null,0));console.log(m.size,'textes');
