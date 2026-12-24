"""Masteriza para o jogo e, com LOOP=1, fecha a faixa em loop sem emenda.
Uso: [LOOP=1] [LUFS=-18] [GRAVE=-3] [CRUZA=4] [SUAVE=10] [BRILHO=3] venv/bin/python finalizar.py entrada.flac saida_base  -> saida_base.wav, .ogg e .mp3
Mantem a dinamica: EQ + ganho linear + limitador (mesma cadeia do master.sh aprovado)."""
import os, re, subprocess, sys
import numpy as np, soundfile as sf
ent, base = sys.argv[1:3]; E = os.environ.get
LOOP = E('LOOP') == '1'; ALVO = float(E('LUFS', '-18')); G = E('GRAVE', '-3'); CR = float(E('CRUZA', '4'))
def ff(*a): return subprocess.run(['ffmpeg', '-hide_banner', '-y', *a], capture_output=True, text=True, check=True).stderr
def lufs(f): return float(re.findall(r'I:\s+(-?[\d.]+) LUFS', ff('-i', f, '-af', 'ebur128', '-f', 'null', '-'))[-1])
eq = (f'highpass=f=28,lowshelf=f=140:g={G},equalizer=f=250:t=q:w=1.0:g=-1.5,equalizer=f=3200:t=q:w=1.2:g=1.0,highshelf=f=9000:g=2.0,highshelf=f=2500:g={E("BRILHO", "0")}')
t = base + '._eq.wav'; ff('-i', ent, '-af', eq, '-ar', '48000', '-ac', '2', '-c:a', 'pcm_f32le', t)
x, sr = sf.read(t, dtype='float32')
# tira o silencio das pontas
j = sr // 20; e = np.array([np.sqrt((x[i:i + j] ** 2).mean()) for i in range(0, len(x) - j, j)])
v = np.where(e > max(e.max() * 10 ** (-45 / 20), 1e-5))[0]; x = x[v[0] * j:(v[-1] + 1) * j].copy()
n = int(CR * sr)
if LOOP:  # o final se cruza com o comeco: o arquivo termina exatamente onde ele recomeca
    if len(x) < 4 * n: sys.exit('faixa curta demais para o loop')
    w = np.linspace(0, np.pi / 2, n)[:, None]
    x = np.vstack([x[-n:] * np.cos(w) + x[:n] * np.sin(w), x[n:-n]])
else:
    a, b = sr // 20, min(4 * sr, len(x) // 4); x[:a] *= np.linspace(0, 1, a)[:, None]; x[-b:] *= np.linspace(1, 0, b)[:, None] ** 2
S = float(E('SUAVE', '0'))
if S:  # suaviza saltos de volume: ganho lento que leva o nivel (janela ~1,5 s) a uma curva gradual (~SUAVE s), com dinamica 60%
    from scipy.ndimage import gaussian_filter1d as gf
    h = sr // 10; m = len(x) // h; pw = (x[:m * h] ** 2).mean(1).reshape(m, h).mean(1) + 1e-9; md = 'wrap' if LOOP else 'nearest'
    db = 10 * np.log10(gf(pw, 7, mode=md)); alvo = gf(db, S * 10, mode=md); alvo = np.median(alvo) + .6 * (alvo - np.median(alvo))
    gd = gf(np.clip(alvo - db, -9, 7), 5, mode=md)
    x = x * (10 ** (np.interp(np.arange(len(x)), (np.arange(m) + .5) * h, gd, period=len(x) if LOOP else None) / 20))[:, None].astype(np.float32)
sf.write(t, x, sr, subtype='FLOAT'); g = ALVO - lufs(t)
pico = 20 * np.log10(np.abs(x).max() + 1e-9) + g
af = f'volume={g}dB' + (',alimiter=limit=0.89:attack=5:release=80:level=false:latency=1' if pico > -1 else '')
ff('-i', t, '-af', af, '-ar', '48000', '-c:a', 'pcm_s24le', base + '.wav'); os.remove(t)
ff('-i', base + '.wav', '-c:a', 'libvorbis', '-q:a', '6', base + '.ogg'); ff('-i', base + '.wav', '-c:a', 'libmp3lame', '-b:a', '256k', base + '.mp3')
y, _ = sf.read(base + '.wav'); d = np.abs(np.diff(y, axis=0)).max(1)
print(f'{base}: {len(y)/sr:.1f}s {lufs(base+".wav"):.1f} LUFS pico {20*np.log10(np.abs(y).max()):.1f} dB' + (f' | salto na emenda {np.abs(y[0]-y[-1]).max():.4f} (99,9% interno {np.quantile(d,.999):.4f})' if LOOP else ''))
