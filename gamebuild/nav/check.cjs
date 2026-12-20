const {chromium}=require("playwright-core"),path=require("path"),{pathToFileURL}=require("url");
(async()=>{
const browser=await chromium.launch({executablePath:process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,args:['--enable-unsafe-swiftshader','--disable-background-networking']});
try{
const page=await browser.newPage({viewport:{width:980,height:550}});
page.on('pageerror',e=>console.error(e.message));page.on('console',e=>{if(['error','warning'].includes(e.type()))console.log(e.text().slice(0,200))});
await page.goto(pathToFileURL(path.join(__dirname,'check.html')).href);
await page.waitForFunction('s&&Sprint.active',{},{timeout:40000});
async function capture(n){await page.screenshot({path:path.join(__dirname,'race'+n+'.jpg'),quality:85});}
await capture(0);
await page.evaluate(()=>{frame(3,0);frame(.635,6);draw(6)});
await page.keyboard.press('Space');console.log('BOOST',await page.evaluate(()=>{frame(.04,6);return Sprint.boost}));
await capture(1);
await page.evaluate(()=>{frame(8,86);draw(86)});
await capture(2);
console.log('FINAL',await page.evaluate(()=>{frame(1.405,100.05);frame(2,100.05);const a={res,finished,tag:document.querySelectorAll('#pd-sprint').length};startup();Sprint.exit();return [a,{res,finished,tag:document.querySelectorAll('#pd-sprint').length}]}))
}finally{await browser.close()}
})()
