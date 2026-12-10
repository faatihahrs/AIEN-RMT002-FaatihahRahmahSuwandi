const guarded=$json.guarded;
const rows=Array.isArray($json.stock_rows)?$json.stock_rows:[];
const question=String(guarded.question).toLowerCase();
const purchasing=/\b(beli|membeli|pesan|memesan|checkout|purchase|buy)\b|\b(?:place|make)\s+(?:an?\s+)?order\b/i.test(question);
const escape=s=>s.replace(/[.*+?^${}()|[\]\\]/g,'\\$&');
const selected=[];const seen=new Set();
for(const row of rows){
 const words=row.name.toLowerCase().split(/\s+/);
 const aliases=[row.sku.toLowerCase(),row.name.toLowerCase(),words.slice(0,2).join(' '),words[0]]
  .filter(a=>a.length>=3);
 const hits=aliases.filter(a=>new RegExp('(?:^|\\s)'+escape(a)+'(?=\\s|[,.!?]|$)','i').test(question));
 if(!hits.length||seen.has(row.sku))continue;
 const alias=hits.sort((a,b)=>b.length-a.length)[0];
 const after=new RegExp(escape(alias)+'\\s*(?:sebanyak\\s*|sejumlah\\s*|qty\\s*|x\\s*)?(?<![\\d.,-])(\\d+)(?![\\d.,])','i').exec(question);
 const before=new RegExp('(?<![\\d.,-])(\\d+)(?![\\d.,])\\s*(?:unit\\s*|buah\\s*|pcs\\s*)?'+escape(alias),'i').exec(question);
 const qty=Number((after||before)?.[1]);
 selected.push({...row,requested:Number.isSafeInteger(qty)&&qty>0?qty:null});seen.add(row.sku);
}
const ambiguous=selected.some(a=>selected.some(b=>a.sku!==b.sku&&a.name.split(' ')[0]===b.name.split(' ')[0]));
let lines=[];
if(ambiguous){lines=['Ada beberapa produk yang cocok. Sebutkan merek atau ukuran yang kamu maksud agar CS dapat membantu dengan tepat.'];}
else for(const p of selected){
 if(!p.confirmed)lines.push('• '+p.name+': stok belum terkonfirmasi. Jumlah terakhir tercatat '+p.saved_qty+' unit, tetapi belum bisa dipastikan tersedia sekarang.');
 else if(p.requested===null)lines.push('• '+p.name+': stok terkonfirmasi '+p.available_qty+' unit. Jumlah yang ingin dibeli belum jelas.');
 else if(p.available_qty<p.requested)lines.push('• '+p.name+': kamu meminta '+p.requested+' unit, tetapi stok terkonfirmasi hanya '+p.available_qty+' unit (kurang '+(p.requested-p.available_qty)+').');
 else lines.push('• '+p.name+': permintaan '+p.requested+' unit masih cukup menurut stok terkonfirmasi '+p.available_qty+' unit.');
}
if(!lines.length)lines=['Saya belum dapat mencocokkan produk yang dimaksud dengan katalog toko ini. Sebutkan nama produk atau SKU agar CS dapat membantu.'];
const evidence=ambiguous?[]:selected.map(p=>p.sku+' '+p.name+': saved_qty='+p.saved_qty+', confirmed='+p.confirmed+', available_qty='+p.available_qty+', confirmed_at='+p.confirmed_at);
return [{json:{...guarded,escalate:true,reason:purchasing?'Permintaan pembelian: perlu bantuan CS':'Data stok belum pasti: perlu bantuan CS',safe_purchase_reply:'Saya bantu cek stoknya dulu, ya.\n\n'+lines.join('\n')+'\n\nStok bisa berubah; pemeriksaan ini belum membuat pesanan atau mencadangkan barang.',answer:{jawaban:lines.join('\n'),data_dipakai:evidence,confidence:evidence.length?0.95:0,perlu_eskalasi:true}}}];
