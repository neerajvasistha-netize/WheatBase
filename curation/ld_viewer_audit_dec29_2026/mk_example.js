const fs=require('fs');const src=fs.readFileSync('/home/claude/wheatnhr-atlas/web/index.html','utf8');
const a=src.indexOf('function ldExampleText'),b=src.indexOf('function ldOrd');
const chrLine=src.split('\n').find(l=>l.startsWith('const CHR={'));
const m=require('./ldcore.js');
const code=chrLine+'\nconst CHRS=Object.keys(CHR);\nconst LDV={};\nfunction lociIndex(){return {by:{}};}\nconst ldRng=require("./ldcore.js").ldRng;\n'+src.slice(a,b)+'\nmodule.exports={ldExampleText,LDV};';
fs.writeFileSync('exwrap.js',code);
const w=require('./exwrap.js');const t=w.ldExampleText();fs.writeFileSync('example.tsv',t);
console.log(t.length,'bytes',t.split('\n').length-1,'markers; example chr',w.LDV.exChr,w.LDV.exWin);
