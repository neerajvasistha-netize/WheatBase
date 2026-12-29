const m=require('./ldcore.js');
let fails=0;const ok=(c,msg)=>{if(!c){fails++;console.log("FAIL",msg);}else console.log("ok  ",msg);};
const NS=24;const rnd=m.ldRng(3);
const bits=()=>Array.from({length:NS},()=>rnd()<0.4?1:0);
const mkVcf=rows=>{let t="##fileformat=VCFv4.2\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\t"+Array.from({length:NS},(_,i)=>"L"+i).join("\t")+"\n";for(const r of rows)t+=r+"\n";return t;};
const vrow=(pos,id,ref,alt,fmt,cells)=>`1A\t${pos}\t${id}\t${ref}\t${alt}\t.\t.\t.\t${fmt}\t${cells.join("\t")}`;
const gt=b=>b.map(x=>String(x));
const b1=bits();
let v=mkVcf([
 vrow(100,"snp1","A","G","GT",b1.map(x=>x+"/"+x)),
 vrow(200,"indel","A","AT","GT",bits().map(x=>x+"/"+x)),
 vrow(300,"noalt","A",".","GT",bits().map(x=>x+"/"+x)),
 vrow(400,"multi","A","G,T","GT",bits().map(x=>x+"/"+x)),
 vrow(500,"nogt","A","G","DP",bits().map(x=>"12")),
 vrow(600,"dpfirst","C","T","DP:GT",bits().map(x=>"9:"+x+"|"+x)),
 vrow(700,"haploid","C","T","GT",bits().map(x=>String(x))),
 vrow(800,"polyhet","C","T","GT",bits().map((x,i)=>i===0?"0/0/0/1":x+"/"+x+"/"+x+"/"+x)),
 vrow(900,"sym","C","<DEL>","GT",bits().map(x=>x+"/"+x)),
]);
let D=m.ldIndexFile(v,'t.vcf');let W=m.ldDecode(D,"1A",0,1e6,0.05,0.5);
const names=W.mk.map(x=>x.name);
console.log(names,W.sk);
ok(!names.includes("indel"),"VCF single-ALT indel A>AT skipped");
ok(!names.includes("noalt"),"VCF ALT '.' skipped (counted monomorphic)");
ok(!names.includes("multi")&&!names.includes("sym"),"VCF multi-allelic and symbolic ALT skipped");
ok(W.sk.nogt===1,"VCF site without GT counted ("+W.sk.nogt+")");
ok(names.includes("snp1")&&names.includes("dpfirst")&&names.includes("haploid")&&names.includes("polyhet"),"VCF SNPs, DP:GT, haploid and polyploid kept");
ok(W.sk.multi===3&&W.sk.mono===1,"counts multi=3 mono=1 ("+W.sk.multi+","+W.sk.mono+")");
const ph=W.mk.find(x=>x.name==="polyhet");ok(ph.g[0]===-1&&W.sk.hetCalls===1,"polyploid 0/0/0/1 is heterozygous -> missing");
const sn=W.mk.find(x=>x.name==="snp1");ok(Array.from(sn.g).every((x,i)=>x===b1[i]),"VCF snp genotypes decoded exactly");

// tables
const hdr="marker\tchr\tpos\t"+Array.from({length:NS},(_,i)=>"L"+i).join("\t")+"\n";
const A=bits();
const nuc=(b,a0,a1,f)=>b.map(x=>f(x?a1:a0));
let T=hdr
 +`"q1"\t1A\t100\t`+nuc(A,"A","G",x=>x+x).join("\t")+"\n"
 +`s2\t1A\t200\t`+nuc(bits(),"C","T",x=>x+"/"+x).join("\t")+"\n"
 +`s3\t1A\t300\t`+nuc(bits(),"C","T",x=>x+"|"+x).join("\t")+"\n"
 +`s4\t1A\t400\t`+["R",...nuc(bits().slice(1),"A","G",x=>x)].join("\t")+"\n"     // first cell IUPAC het
 +`s5\t1A\t500\t`+["NN",...nuc(bits().slice(1),"A","G",x=>x+x)].join("\t")+"\n"  // first cell NN
 +`s6\t1A\t600\t`+bits().map((x,i)=>i<3?"0.9":i<6?"1.5":i<8?"1.0000001":String(2*x)).join("\t")+"\n"
 +`s7\t1A\t700\t`+nuc(bits(),"A","G",x=>x).map((x,i)=>i===1?"AG":i===2?"A/G":i===3?"W":x).join("\t")+"\n";
D=m.ldIndexFile(T,'t.tsv');W=m.ldDecode(D,"1A",0,1e6,0.05,0.5);
console.log(W.mk.map(x=>x.name),W.sk);
const nm=W.mk.map(x=>x.name);
ok(nm.includes("q1")&&!nm.some(x=>x.includes('"')),"quoted marker name stripped");
ok(nm.includes("s2")&&nm.includes("s3"),"A/A and A|A style genotypes read");
ok(nm.includes("s4"),"row whose first cell is an IUPAC code is kept");
ok(nm.includes("s5"),"row whose first cell is NN is kept");
ok(nm.includes("s6"),"fractional dosage row kept");
ok(W.sk.frac===6,"fractional values counted: "+W.sk.frac);
ok(W.sk.hetCalls>=4,"het calls counted: "+W.sk.hetCalls);
const s6=W.mk.find(x=>x.name==="s6");ok(s6&&Array.from(s6.g).slice(0,6).every(x=>x===-1),"0.9 and 1.5 are missing, not 0/1");
ok(s6&&s6.g[6]===-1&&s6.g[7]===-1,"1.0000001 is read as 1 (heterozygous in 0/1/2 coding) and set to missing");
const s7=W.mk.find(x=>x.name==="s7");ok(s7&&s7.g[1]===-1&&s7.g[2]===-1&&s7.g[3]===-1,"AG, A/G and W het set to missing");
// Int32 count
const n=40000,mk=[{pos:1,g:new Int8Array(n)},{pos:2,g:new Int8Array(n)}];for(let i=0;i<n;i++){mk[0].g[i]=i%2;mk[1].g[i]=(i%2)^(i%7===0?1:0);}
const R=m.ldCompute(mk,n,0);ok(R.NN[1]===40000,"NN holds 40,000 lines ("+R.NN[1]+")");
console.log(fails?fails+" FAILED":"all passed");process.exit(fails?1:0);
