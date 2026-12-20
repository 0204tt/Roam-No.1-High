const es=require('esbuild'),fs=require('fs');process.chdir(__dirname)
es.buildSync({stdin:{contents:'export * from "three";export {Reflector} from "three/addons/objects/Reflector.js";',resolveDir:__dirname},bundle:true,minify:true,format:'iife',globalName:'THREE',outfile:'../Walk/engine.js'});
let a={};for (let n of ['sky','grass','road','concrete','plan']) a[n]='data:image/jpeg;base64,'+fs.readFileSync(n+'.jpg').toString('base64');
fs.writeFileSync('../Walk/maps.js','window.IMGS='+JSON.stringify(a)+';');
