import fs from 'fs';import nspell from 'nspell';
const d=l=>({aff:fs.readFileSync(`node_modules/dictionary-${l}/index.aff`),dic:fs.readFileSync(`node_modules/dictionary-${l}/index.dic`)});
const F=nspell(d('fr')),E=nspell(d('en'));const T=JSON.parse(fs.readFileSync('textes.json'));
const bad=new Map();
for(const[s,t]of T)for(let w of t.replace(/[’]/g,"'").match(/[\p{L}][\p{L}'\-]*/gu)||[]){w=w.replace(/^(?:[cdjlmnst]|qu|lorsqu|puisqu|jusqu|quelqu|presqu)'/i,'').replace(/['\-]+$/,'');if(w.length<3||w.includes('◊'))continue;if(F.correct(w)||F.correct(w.toLowerCase())||w.split('-').every(x=>x.length<2||F.correct(x)||F.correct(x.toLowerCase())))continue;if(!bad.has(w))bad.set(w,[]);bad.get(w).push([s,t])}
const L=[...bad].map(([w,c])=>[w,c.length,E.correct(w)||E.correct(w.toLowerCase()),c[0][0],c[0][1]]);
fs.writeFileSync('inconnus.json',JSON.stringify(L));console.log(L.length);
const cap=L.filter(x=>/^[A-ZÀ-Ÿ]/.test(x[0])),low=L.filter(x=>!/^[A-ZÀ-Ÿ]/.test(x[0]));
console.log('MINUSCULES');for(const x of low){const i=x[4].replace(/’/g,"'").indexOf(x[0]);console.log(x[0],x[1],x[2]?'(en)':'',x[3].slice(0,30),'|',x[4].slice(Math.max(0,i-30),i+40).replace(/\n/g,' '))}
console.log('MAJUSCULES',cap.map(x=>x[0]).join(' '));
