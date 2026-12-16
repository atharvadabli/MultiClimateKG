import {chromium} from 'playwright'
import fs from 'node:fs'
let b=await chromium.launch({channel:'msedge',headless:true}),p=await b.newPage({deviceScaleFactor:2,viewport:{width:900,height:800}})
let src=fs.readFileSync('climatekg/runtime/india_koppen/graphs/IN_CWA_HUMID_SUBTROPICAL/data/P000008/final/final_paper.json','utf8').split(/\r?\n/)
let c=src.findIndex(x=>x.includes('"id": "P000008_CL008"'))
for(let [i,n] of [[c,13],[src.findIndex(x=>x.includes('"id": "state::evapotranspiration::increase"')),5],[src.findIndex((x,j)=>j>c&&x.includes('"evidence_block_ids"')),4]]){
let lines=src.slice(i,i+n);console.log(lines.join('\n'))
await p.setContent('<style>body{margin:0}pre{width:610px;margin:0;padding:20px;font:22px/30px Consolas;background:#f2f3f4;color:#191f24}b{color:#355264;font-weight:bold}</style><pre>'+lines.map(l=>l.slice(6).replace(/("[a-z_]+"):/g,'<b>$1</b>:')).join('\n')+'</pre>')
await p.locator('pre').screenshot({path:'.kg_intro/cwa'+n+'.png'})
}await b.close()
