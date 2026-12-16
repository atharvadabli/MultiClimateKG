import {chromium} from 'playwright'
import fs from 'node:fs'
let b=await chromium.launch({channel:'msedge',headless:true}),p=await b.newPage({deviceScaleFactor:2,viewport:{width:900,height:800}})
let src=fs.readFileSync('climatekg/runtime/india_koppen/graphs/IN_BSH_SEMI_ARID/data/P000001/final/final_paper.json','utf8').split(/\r?\n/)
for(let [key,n] of [['"claims": [',15],['"states": [',7],['"evidence_block_ids": [',4]]){
let i=src.findIndex((l,j)=>l.trim()==key&&(n!=4||j>src.findIndex(x=>x.trim()=='"claims": [')))
let lines=src.slice(i,i+n); console.log(lines.join('\n').slice(0,620))
await p.setContent('<style>body{margin:0}pre{width:660px;margin:0;padding:20px;font:20px/26px Consolas;background:#102e3c;color:#fff}b{color:#84ebca;font-weight:400}</style><pre>'+lines.map(l=>l.slice(n==4?6:2).replace(/("[a-z_]+"):/g,'<b>$1</b>:')).join('\n')+'</pre>')
await p.locator('pre').screenshot({path:'.kg_intro/'+n+'.png'})
}await b.close()
