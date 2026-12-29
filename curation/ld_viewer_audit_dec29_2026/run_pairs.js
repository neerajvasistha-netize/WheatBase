const m=require('./ldcore.js');
const inp=JSON.parse(require('fs').readFileSync(process.argv[2],'utf8'));
const out=inp.map(([a,b])=>{const q=m.ldPair(Int8Array.from(a),Int8Array.from(b),a.length);return q;});
console.log(JSON.stringify(out));
