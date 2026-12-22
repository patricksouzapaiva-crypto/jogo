const {createCanvas,Path2D,GlobalFonts,Image}=require('@napi-rs/canvas'),fs=require('fs'),p=require('path');
const de=p.join(__dirname,'src/desenho');fs.writeFileSync(p.join(__dirname,'src/filme.js'),fs.readdirSync(de).sort().map(f=>fs.readFileSync(p.join(de,f),'utf8')).join('\n'));
const {criarFilme}=require('./src/filme.js');
for(const [a,f] of Object.entries({FarolLivro:'fraunces/Fraunces_400Regular',FarolItalico:'fraunces/Fraunces_400Regular_Italic',FarolForte:'fraunces/Fraunces_700Bold',FarolMono:'dm-mono/DMMono_400Regular',FarolSans:'dm-sans/DMSans_700Bold'}))GlobalFonts.registerFromPath(p.join(__dirname,'fontes',f+'.ttf'),a);
(async()=>{const [cena,t,larg,out,rio]=process.argv.slice(2),W=+larg,tela=createCanvas(W,W*16/9),im={};
for(const [k,f] of [['pele','pele'],['nada','nada'],['corte','corte'],['rio',rio]]){const i=new Image(),a='/dev/shm/por/'+f+'.png';if(!fs.existsSync(a))continue;i.src=fs.readFileSync(a);await i.decode();im[k]=i}
const F=criarFilme(createCanvas,Path2D,tela,im),t0=Date.now();F.desenhar({tipo:cena},0,{},{t:+t});console.log(cena,Date.now()-t0,'ms');fs.writeFileSync(out,tela.toBuffer('image/png'))})();
