const path = require("node:path");
const {createCanvas,Path2D,GlobalFonts,Image} = require('@napi-rs/canvas');
const {criarFilme} = require('./filme.js');
const fontes={
  FarolLivro: 'fraunces/Fraunces_400Regular',
  FarolItalico: 'fraunces/Fraunces_400Regular_Italic',
  FarolForte: 'fraunces/Fraunces_700Bold',
  FarolMono: 'dm-mono/DMMono_400Regular',
  FarolSans: 'dm-sans/DMSans_700Bold'
};
for(const [apelido,arquivo] of Object.entries(fontes)){
  if(!GlobalFonts.registerFromPath(path.join(__dirname,'..','fontes',arquivo+'.ttf'),apelido))throw Error('Fonte não disponível: '+arquivo)
}
module.exports = async function(largura=1080){
  const tela=createCanvas(largura,largura*16/9);
  const imagens={};
  const fs=require('fs'),dir=path.join(__dirname,'../assets');
  for(const f of fs.readdirSync(dir)){if(!/\.(png|jpg)$/.test(f))continue;const img=new Image();img.src=fs.readFileSync(path.join(dir,f));await img.decode();imagens[f.replace(/\.\w+$/,'')]=img}
  imagens.meta=JSON.parse(fs.readFileSync(path.join(dir,'pecas.json'),'utf8'));
  return {tela, ...criarFilme(createCanvas, Path2D, tela,imagens)};
};
