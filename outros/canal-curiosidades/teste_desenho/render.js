// Renderiza cena.html quadro a quadro (12 fps, estilo desenho à mão) e grava em MP4 sem gravar a tela.
// Uso: node render.js palavras.json saida_muda.mp4 duracao [pagina.html] [fps]
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs'), path = require('path');
(async () => {
  const [pal, saida, dur, pagina = 'cena.html', fpsA = '12'] = process.argv.slice(2);
  const fps = parseInt(fpsA);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.addInitScript(`window.PALAVRAS = ${fs.readFileSync(pal, 'utf8')};`);
  await p.goto('file://' + path.resolve(__dirname, pagina));
  await p.evaluate(() => document.fonts.ready);
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-',
    '-vf', fps === 24 ? 'null' : 'fps=30', '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', saida], { stdio: ['pipe', 'inherit', 'inherit'] });
  const n = Math.ceil(parseFloat(dur) * fps);
  for (let k = 0; k < n; k++) {
    await p.evaluate(t => window.render(t), k / fps);
    const img = await p.screenshot({ type: 'png' });
    if (!ff.stdin.write(img)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end(); await new Promise(r => ff.on('close', r)); await b.close();
  console.log('ok', n, 'quadros');
})();
