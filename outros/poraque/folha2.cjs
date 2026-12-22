const {execFileSync}=require('child_process'),j=require('./projeto.json');const [out,larg,...q]=process.argv.slice(2);let n=0;const I=j.cenas.map(c=>{const a=n;n+=Math.round(c.duracao*60);return a});
execFileSync('node',['quadros.cjs',out,...q.map(s=>{const [i,t]=s.split(':').map(Number);return String(Math.round(I[i]+t*60))}),'--largura',larg],{stdio:'inherit'})
