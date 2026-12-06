"""Amostra de som do ep. 1 (Abrigo 7) — aplica as regras de SOM.md. Tudo sintetizado em código + 2 arquivos de voz
(vozes_demo.py). Saída: $SNA_TMP/som_demo.wav e som_demo.ass (rótulos + legendas PT)."""
import os, numpy as np, soundfile as sf
from pathlib import Path
from scipy import signal as S

D = Path(os.environ.get("SNA_TMP", "/tmp/sna_som")); SR = 48000; DUR = 68.0
rng = np.random.default_rng(7); N = int(DUR * SR); t_all = np.arange(N) / SR
pistas = {k: np.zeros(N) for k in ("midia", "ambiente", "voz", "evento")}

def bp(x, lo, hi, o=4): return S.sosfilt(S.butter(o, [lo, hi], "band", fs=SR, output="sos"), x)
def lp(x, f, o=4): return S.sosfilt(S.butter(o, f, "low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return S.sosfilt(S.butter(o, f, "high", fs=SR, output="sos"), x)
def db(v): return 10 ** (v / 20)
def put(k, x, t0, g=1.0):
    i = int(t0 * SR); x = x[: max(0, N - i)]; pistas[k][i:i + len(x)] += x * g
def fade(x, a=0.01, b=0.01):
    x = x.copy(); na, nb = int(a * SR), int(b * SR)
    if na: x[:na] *= np.linspace(0, 1, na)
    if nb: x[-nb:] *= np.linspace(1, 0, nb)
    return x
def env(n, pts):  # pts = [(t, valor)], interpolação linear
    tt = np.arange(n) / SR; a = np.array(pts); return np.interp(tt, a[:, 0], a[:, 1])
def reverb(x, dur=1.6, mix=0.35, cor=3000):
    n = int(dur * SR); ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * 6.9 / dur); ir = lp(ir, cor)
    w = S.fftconvolve(x, ir)[: len(x) + n]; w /= np.abs(w).max() + 1e-9
    y = np.zeros(len(w)); y[: len(x)] = x; return (1 - mix) * y + mix * w * np.abs(x).max()
def voz(nome, a, b):
    x, sr = sf.read(D / f"{nome}.wav"); x = x if x.ndim == 1 else x.mean(1)
    x = S.resample_poly(x, SR, sr)[int(a * SR): int(b * SR)]; return fade(x / (np.abs(x).max() + 1e-9), .02, .05)
def wow(x, d1=0.0018, d2=0.00035, f1=0.55, f2=6.5):  # variação de velocidade (só música e ruído, nunca voz)
    tt = np.arange(len(x)) / SR
    dd = d1 * np.sin(2 * np.pi * f1 * tt) + d2 * np.sin(2 * np.pi * f2 * tt + 1) + 0.0003 * lp(rng.standard_normal(len(x)), 12) * 30
    return np.interp(tt + dd, tt, x)
def dropouts(x, n, prof=0.15):
    for _ in range(n):
        i = rng.integers(0, len(x) - SR // 4); L = int(rng.uniform(.05, .2) * SR)
        e = np.ones(L); r = int(.008 * SR); e[:r] = np.linspace(1, prof, r); e[-r:] = np.linspace(prof, 1, r); e[r:-r] = prof
        x[i:i + L] *= e
    return x

# ── 1. MÍDIA: chiado de fita o tempo todo (nunca silêncio) ───────────────────────────────────────────────
chiado = lp(hp(rng.standard_normal(N), 300), 9000) * db(-44)
put("midia", chiado, 0)

# ── 2. SALA DO ARQUIVO (0–24 s e 64–68 s): lâmpada fluorescente + ventoinha do projetor ─────────────────
def sala(dur):
    n = int(dur * SR); tt = np.arange(n) / SR
    zum = sum(np.sin(2 * np.pi * 120 * k * tt) / k ** 1.3 for k in range(1, 9)) * (1 + 0.05 * lp(rng.standard_normal(n), 3) * 20)
    vent = bp(rng.standard_normal(n), 180, 900) * 0.6 + 0.3 * np.sin(2 * np.pi * 47 * tt)
    return fade(zum * db(-36) + vent * db(-34), .3, .4)
def clac():
    n = int(.25 * SR); tt = np.arange(n) / SR
    a = bp(rng.standard_normal(n), 900, 4000) * np.exp(-tt * 60) + np.sin(2 * np.pi * 85 * tt) * np.exp(-tt * 25) * .7
    b = np.roll(a * .6, int(.09 * SR)); return (a + b) * db(-23)
put("ambiente", sala(24.5), 0); put("ambiente", sala(4.2), 63.8)
for tc in (0.8, 23.8, 64.2): put("evento", clac(), tc)

# ── 3. JINGLE DO SNA (1971): marcha alegre de biblioteca, gasta (wow, abafado, falhas) ─────────────────
bpm = 112; bt = 60 / bpm
mel = "C5 E5 G5 E5|F5 A5 G5 -|E5 G5 C6 G5|A5 G5 E5 -|D5 F5 A5 F5|G5 F5 D5 -|E5 D5 C5 G4|C5 - - -"
acordes = ["C3 E3 G3", "F3 A3 C4", "C3 E3 G3", "F3 A3 C4", "D3 F3 A3", "G2 B2 D3", "C3 E3 G3", "C3 E3 G3"]
def hz(n):
    nomes = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
    return 440 * 2 ** ((nomes[n[0]] + 12 * (int(n[-1]) + 1) - 69) / 12)
jn = int(8 * 4 * bt * SR + SR); jing = np.zeros(jn)
def vibra(f, dur):
    n = int(dur * SR); tt = np.arange(n) / SR
    s = (np.sin(2 * np.pi * f * tt) + .25 * np.sin(2 * np.pi * 4 * f * tt) * np.exp(-tt * 9)) * np.exp(-tt * 2.2)
    return s * (1 + .25 * np.sin(2 * np.pi * 5.5 * tt)) * np.minimum(1, tt / .004)
def orgao(fs, dur):
    n = int(dur * SR); tt = np.arange(n) / SR
    s = sum(sum(np.sin(2 * np.pi * f * h * tt) / h for h in (1, 2, 3)) for f in fs)
    return fade(s / len(fs), .06, .12)
k = 0
for bi, barra in enumerate(mel.split("|")):
    t0 = bi * 4 * bt; fs = [hz(n) for n in acordes[bi].split()]
    i = int(t0 * SR); o = orgao(fs, 4 * bt) * .22; jing[i:i + len(o)] += o
    for q in range(4):  # baixo
        bb = vibra(fs[0] / 2, bt * .9) * (.5 if q % 2 == 0 else .3); ii = int((t0 + q * bt) * SR); jing[ii:ii + len(bb)] += bb
    notas = barra.split(); q = 0
    while q < 4:
        n = notas[q]; L = 1
        while q + L < 4 and notas[q + L] == "-": L += 1
        if n != "-":
            v = vibra(hz(n), L * bt + .6) * .5; ii = int((t0 + q * bt) * SR); jing[ii:ii + len(v)] += v[: jn - ii]
        q += L
jing = np.tanh(jing * 1.4); jing = bp(wow(jing), 180, 6500); jing = dropouts(jing / np.abs(jing).max(), 4)
jing = fade(jing, .02, 2.5) * env(jn, [(0, 1), (8.5, 1), (9.3, .32), (jn / SR, .25)])
put("ambiente", jing * db(-9), 2.0)

# ── 4. VOZ DO SNA (10,2–23 s): limpa, sem mudar o tom; só filtro de alto-falante de projeção ─────────────
sna = voz("sna_alarme", 0, 13.0); sna = reverb(bp(sna, 120, 7000, 2), .5, .12)
put("voz", sna * db(-4), 10.2)

# ── 5. A PARTIR DE 24 s: FITA DE ROLO DA GUARITA (a imagem da câmera de segurança é muda) ───────────────
def vcr(dur, g=1.0):
    n = int(dur * SR); tt = np.arange(n) / SR
    hum = sum(np.sin(2 * np.pi * 60 * k * tt) / k for k in range(1, 7))
    trem = np.zeros(n); per = int(SR / 59.94); trem[::per] = 1; trem = bp(np.convolve(trem, np.hanning(40), "same"), 1000, 6000)
    motor = np.sin(2 * np.pi * 29.97 * tt) * .5 + bp(rng.standard_normal(n), 1100, 1300) * .3
    return (hum * db(-36) + trem * db(-30) + motor * db(-40)) * g
put("midia", fade(vcr(21.5), .25, .08), 24.0)            # para seco às 45,5 (queda de energia)
# motor desacelerando: um "vuum" que cai, 0,25 s
n = int(.25 * SR); tt = np.arange(n) / SR; f = 60 * np.exp(-tt * 9)
put("evento", np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 8) * db(-26), 45.5)

# rádio AM da guarita tocando a notícia (alto-falante pequeno, longe)
def am(x):
    x = np.tanh(bp(x, 280, 3400) * 2.2) * .6
    tt = np.arange(len(x)) / SR; ap = np.sin(2 * np.pi * np.cumsum(1800 + 300 * np.sin(2 * np.pi * .13 * tt)) / SR)
    return reverb(x + ap * db(-38) + bp(rng.standard_normal(len(x)), 300, 3400) * db(-34), .9, .3, 2500)
put("voz", am(voz("radio", 0, 9.3)) * db(-6), 26.0)

# rádio de serviço (VHF): clique de apertar, voz estreita, "kshh" ao soltar
def ptt():
    n = int(.03 * SR); tt = np.arange(n) / SR; return np.sin(2 * np.pi * 1400 * tt) * np.exp(-tt * 300) * db(-16)
def kshh(dur=.2):
    n = int(dur * SR); tt = np.arange(n) / SR; return bp(rng.standard_normal(n), 500, 3200) * np.exp(-tt * 14) * db(-15)
def vhf(x): return np.tanh(bp(x, 320, 2900, 6) * 2.5) * .55 + bp(rng.standard_normal(len(x)), 400, 3000) * db(-36)
g1 = vhf(voz("radio", 9.4, 15.5)); g2 = vhf(voz("radio", 15.6, 17.3))
put("evento", ptt(), 36.0); put("voz", g1 * db(-3), 36.1); put("evento", kshh(), 36.1 + len(g1) / SR)
put("evento", ptt(), 43.0); put("voz", g2 * db(-3), 43.1); put("evento", kshh(), 43.1 + len(g2) / SR)

# ── 6. QUEDA DE ENERGIA (45,5): 2 s só de chiado. Relé de emergência e o ZUMBIDO DE PRESENÇA ────────────
n = int(.35 * SR); tt = np.arange(n) / SR
put("evento", (np.sin(2 * np.pi * 55 * tt) + bp(rng.standard_normal(n), 200, 1500) * .5) * np.exp(-tt * 22) * db(-16), 47.5)
pres_dur = 64.0 - 47.6; n = int(pres_dur * SR); tt = np.arange(n) / SR
ritmo = np.cumsum(np.interp(tt, [0, 6, 12, pres_dur], [1.1, 1.3, 2.0, 2.6])) / SR   # pulso acelera = mais perto
pulso = .55 + .45 * np.sin(2 * np.pi * ritmo) ** 2
hum = sum(np.sin(2 * np.pi * 60 * k * tt + k) / k ** .9 for k in range(1, 11))
put("ambiente", fade(hum * pulso * env(n, [(0, .5), (10, .8), (pres_dur, 1)]) * db(-22), .15, .3), 47.6)

# gravação automática pelo alto-falante do corredor (concreto), em loop, cada vez mais longe
alarme = voz("sna_alarme", 13.6, 20.8)
def pa(x, longe):
    x = np.tanh(bp(x, 450, 4200 - 1500 * longe) * 2) * .6; return reverb(x, 2.2, .45 + .3 * longe, 2600 - 1200 * longe)
put("voz", pa(alarme, 0) * db(-5), 48.6); put("voz", pa(alarme, 1) * db(-12), 57.4)

# o canal fica aberto sozinho (ninguém apertou) — e dentro do chiado, algo farejando
aberto = 9.0; n = int(aberto * SR); tt = np.arange(n) / SR
canal = bp(rng.standard_normal(n), 400, 3000) * db(-31) + np.sin(2 * np.pi * 60 * tt) * db(-44)
fareja = np.zeros(n)
for t0 in (2.2, 2.45, 2.7, 4.6, 4.8, 5.05, 5.3):
    L = int(.13 * SR); e = np.sin(np.linspace(0, np.pi, L)) ** 2; i = int(t0 * SR)
    fareja[i:i + L] += bp(rng.standard_normal(L), 1600, 5200) * e
L = int(1.1 * SR); i = int(6.3 * SR); e = np.sin(np.linspace(0, np.pi, L)) ** 1.5
fareja[i:i + L] += bp(rng.standard_normal(L), 250, 1400) * e * (1 + .4 * np.sin(np.linspace(0, 40, L))) * .8
put("evento", np.tanh(bp(fareja, 320, 2900) * 2) * db(-13), 50.2)
put("ambiente", fade(canal, .005, .2), 50.2)
# o guarda fala na sala (microfone da gravadora, não no rádio), baixo
g3 = voz("radio", 17.5, 20.4); put("voz", reverb(bp(g3, 150, 6000, 2), .6, .25) * db(-6), 59.6)

# ── 7. TRACKING rolando (61,8): o trecho foi assistido muitas vezes. Nunca mais alto que a voz ──────────
n = int(1.6 * SR); tt = np.arange(n) / SR
roll = bp(rng.standard_normal(n), 600, 5000) * (.4 + .6 * np.sin(np.pi * tt / 1.6)) * (1 + np.sin(2 * np.pi * 7 * tt)) / 2
put("evento", roll * db(-22), 61.8)
i0, i1 = int(61.8 * SR), int(63.4 * SR)
for k in ("ambiente", "voz"): pistas[k][i0:i1] = wow(pistas[k][i0:i1], .004, .001, 2.2, 9) if k == "ambiente" else pistas[k][i0:i1]

mix = sum(pistas.values()); mix = lp(mix, 15000)
mix *= db(-3) / np.abs(mix).max()
sf.write(D / "som_demo_bruto.wav", mix.astype(np.float32), SR)
for k, x in pistas.items(): sf.write(D / f"pista_{k}.wav", (x * db(-3) / (np.abs(mix).max() + 1e-9)).astype(np.float32), SR)

# ── legendas: rótulo do que está soando (em cima) + falas (embaixo) ─────────────────────────────────────
def ts(s): return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"
rot = [(0, 2, "Sala do arquivo · projetor de slides"), (2, 10, "Jingle do SNA (1971) · fita gasta"),
       (10.2, 23.5, "Voz institucional · sem mudar o tom"), (24, 26, "Câmera de segurança: NÃO grava som\nO som é a fita de rolo da guarita"),
       (26, 35.5, "Rádio AM da guarita · notícia real da noite de 14/03/1985"), (36, 45, "Rádio de serviço: clique · voz · kshh"),
       (45.5, 47.5, "Queda de energia · só o chiado (nunca silêncio)"), (47.6, 50, "Relé de emergência · ZUMBIDO DE PRESENÇA"),
       (50.2, 57, "O canal abriu sozinho · algo farejando dentro do chiado"), (57.4, 61.7, "Alarme em loop · mais longe · o pulso acelera"),
       (61.8, 63.6, "Tracking: trecho rebobinado muitas vezes"), (63.8, 68, "Fim da fita · volta à sala do arquivo")]
fal = [(10.2, 12.8, "Serviço Nacional de Abrigos."), (13.2, 18.6, "Este material não foi vazado.\nEle é de distribuição pública."),
       (19.4, 23.0, "Assista até o fim. E aprenda a regra."), (26.0, 30.5, "Interrompemos a nossa programação. O presidente eleito\nfoi internado esta noite em Brasília, na véspera da posse."),
       (30.6, 35.3, "A cerimônia de amanhã está mantida."), (36.1, 42.2, "Central, guarita quatro.\nA luz do nível quatro tá piscando de novo…"),
       (43.1, 44.9, "Central?"), (48.6, 55.8, "Atenção. Nível quatro.\nDirigir-se ao ponto de contagem."),
       (57.4, 61.5, "Atenção. Nível quatro.\nDirigir-se ao ponto de contagem."), (59.6, 62.5, "(baixo) Central… alguém tá segurando o canal aberto.")]
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1280", "PlayResY: 720", "", "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Alignment, MarginV, BorderStyle, Outline, Shadow",
       "Style: Rot,DejaVu Sans Mono,26,&H0080FFB0,&H00000000,&H00000000,0,8,40,1,2,0",
       "Style: Fala,DejaVu Sans,34,&H00FFFFFF,&H00000000,&H00000000,0,2,50,1,3,0", "", "[Events]",
       "Format: Layer, Start, End, Style, Text"]
ass += [f"Dialogue: 0,{ts(a)},{ts(b)},Rot,{x.replace(chr(10), chr(92) + 'N')}" for a, b, x in rot]
ass += [f"Dialogue: 0,{ts(a)},{ts(b)},Fala,{x.replace(chr(10), chr(92) + 'N')}" for a, b, x in fal]
(D / "som_demo.ass").write_text("\n".join(ass))
print("ok", D / "som_demo_bruto.wav")
