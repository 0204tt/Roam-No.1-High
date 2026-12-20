const fs=require('fs');process.chdir(__dirname);
let a={};for (let k of ['01','03','04','05','06','07','08','09','11','14','18','24','26','28'])a['a'+k]='data:image/jpeg;base64,'+fs.readFileSync('../preview/small_'+k+'.jpg').toString('base64');
fs.writeFileSync('../Walk/album.js','Object.assign(IMGS,'+JSON.stringify(a)+');')
