const fs=require("fs");
const X=new Function(fs.readFileSync(__dirname+"/core.js","utf8")+fs.readFileSync(__dirname+"/parse.js","utf8")+";return {ldIndexFile,ldDecode,ldCountWindow,ldCompute,ldThin,ldRng};")();
const G=JSON.parse(fs.readFileSync(__dirname+"/fixture.json"));const nm=G.length,ns=G[0].length;
const names=[...Array(ns)].map((_,k)=>"L"+(k+1));
// VCF
let vcf="##fileformat=VCFv4.2\n##source=test\n#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\t"+names.join("\t")+"\n";
G.forEach((row,m)=>{vcf+=`chr5B\t${1000000+m*10000}\tS${m}\tA\tG\t.\t.\t.\tGT:DP\t`+row.map(v=>v<0?"./.:0":(v?"1/1:5":"0/0:5")).join("\t")+"\n";});
vcf+="chr5B\t2000000\tMULTI\tA\tG,T\t.\t.\t.\tGT\t"+names.map(()=>"0/1").join("\t")+"\n";
// HapMap
let hmp="rs#\talleles\tchrom\tpos\tstrand\tassembly#\tcenter\tprotLSID\tassayLSID\tpanelLSID\tQCcode\t"+names.join("\t")+"\n";
G.forEach((row,m)=>{hmp+=`S${m}\tA/G\t5B\t${1000000+m*10000}\t+\tNA\tNA\tNA\tNA\tNA\tNA\t`+row.map(v=>v<0?"NN":(v?"GG":"AA")).join("\t")+"\n";});
// numeric table (0/2) comma
let tab="marker,chr,pos,"+names.join(",")+"\n";
G.forEach((row,m)=>{tab+=`S${m},5B,${1000000+m*10000},`+row.map(v=>v<0?"NA":(v?2:0)).join(",")+"\n";});
// numeric table haploid 0/1
let tab01="marker\tchr\tpos\t"+names.join("\t")+"\n";
G.forEach((row,m)=>{tab01+=`S${m}\tchr5B\t${1000000+m*10000}\t`+row.map(v=>v<0?"-1":v).join("\t")+"\n";});
// nucleotide table
let nt="snp\tchrom\tposition\t"+names.join("\t")+"\n";
G.forEach((row,m)=>{nt+=`S${m}\t5B\t${1000000+m*10000}\t`+row.map(v=>v<0?"N":(v?"T":"C")).join("\t")+"\n";});
const res={};
for(const [k,t] of [["vcf",vcf],["hapmap",hmp],["table0/2 csv",tab],["table0/1",tab01],["nucleotide",nt]]){
  const D=X.ldIndexFile(t,k);const w=X.ldDecode(D,"5B",0,1e9,0.0,1);
  // compare decoded matrix with fixture (nonmissing)
  let bad=0,tot=0;w.mk.forEach((m,i)=>{for(let q=0;q<ns;q++){const exp=G[i][q];let got=m.g[q];if(k==="nucleotide"&&false){} tot++;if(exp!==got)bad++;}});
  // allele coding may flip for nucleotide (major allele first): count agreement either way
  let badFlip=0;w.mk.forEach((m,i)=>{for(let q=0;q<ns;q++){const exp=G[i][q];const got=m.g[q];if(exp<0){if(got>=0)badFlip++;}else if(got!==exp&&got!==1-exp)badFlip++;}});
  console.log(k.padEnd(14),"fmt",D.fmt,"samples",D.ns,"markers indexed",D.lines.length,"decoded",w.mk.length,"mismatch",bad,"(flip-tolerant",badFlip+")",JSON.stringify(w.sk),"count",X.ldCountWindow(D,"5B",1000000,1100000));
}
