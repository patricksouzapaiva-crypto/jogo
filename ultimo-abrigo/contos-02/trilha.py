"""Contos do Abrigo #2 — trilha das FALAS (abertura do Vigia + os 5 contos), 08/12. Mesma paleta e a mesma cadeia
final do fecho aprovado (fecho/trilha_fecho.py, 06/12 "Agora sim excelente"): bordão grave de cordas reais, shō em
cachos, koto gravado só nos respiros da voz (nunca por cima de uma palavra), shakuhachi, rin/bonshō bem longe;
cama de chuva + grilos/mata. Terror sem susto: nada ataca, tudo passa por amaciar() + compressor lento + loudnorm.
Cada conto tem uma cor:
  abertura  miyako, o tema no koto, chuva mais presente
  conto1    miyako + a segunda menor (ré contra mi♭) em violas pp, inchando devagar (o rosto na xícara)
  conto2    yo (ternura, a promessa), mais koto, a segunda menor só perto do fim (o fantasma)
  conto3    o mais escuro: segunda menor mais frequente + o fio agudo de violinos quase inaudível; pouca melodia
  conto4    calmo-estranho: rin e bonshō, shō em miyako, a tensão se desfaz no fim (o segredo queimado)
  conto5    yo, luminoso, quase sem tensão (o sonho; acalma para dormir)
Saída: /tmp/claude-0/contos2/ep/trilha_<seção>.wav (4 s a mais de cada lado, para cruzar com as peças; a da abertura
começa em 0).
v2 (09/12, pedido do usuário: o som contínuo "muito seco, nada bonito" e os instrumentos "acontecem pouco demais"):
chuva gravada (chuva_real) no lugar da sintetizada, acordes lentos de cordas por baixo da voz, shō mais presente,
koto/shakuhachi em quase toda pausa de 1 s ou mais, trilha em −22 LUFS (antes −24).
v2.1 (09/12): a chuva mais baixa (~10 dB sob a música) para não abafar a narração.
Uso: python3 trilha.py [seção ...]"""
import json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

AQUI = Path(__file__).parent; RAIZ = AQUI.parents[1]
sys.path.insert(0, str(AQUI / "fecho")); sys.path.insert(0, str(RAIZ / "video" / "painel" / "ferramentas"))
import trilha_fecho as TF  # noqa: E402
from trilha_fecho import Mix, amaciar, leito, chuva, SR, sho, koto_frase, MIY, YOE, SHO_A, SHO_C, MOT, KV  # noqa: E402

EP = Path("/tmp/claude-0/contos2/ep"); MARG = 4.0
CHUVA = Path("/tmp/claude-0/contos2/chuva")   # gravações Sonniss GDC (royalty-free, uso comercial), 44,1 kHz


def chuva_real(dur, rng):
    """v2 (09/12, usuário: a chuva sintetizada "muito seca, nada bonita"): chuva GRAVADA, quente e macia, que embala.
    Base: chuva fina na varanda (Borg Sound, a mais grave e macia); por cima, em camadas que entram e saem devagar,
    gotas grossas na janela (toneglow) e chuva nas folhas (Faunethic). Janelas de 10–24 s cruzadas em 5 s, passa-baixa
    em 5,5 kHz (tira o chiado), sem nada que estale."""
    fontes = {}
    for nome in ("porch", "janela", "floresta"):
        x, _ = sf.read(str(CHUVA / f"{nome}.wav"), dtype="float32", always_2d=True)
        x = sosfilt(butter(2, 70, "hp", fs=SR, output="sos"), x, axis=0)
        fontes[nome] = x / (np.sqrt(np.mean(x ** 2)) + 1e-9)
    n = int(dur * SR); cf = int(5 * SR)

    def camada(src, seed):
        r = np.random.default_rng(seed); out = np.zeros((n, 2), np.float32); t = 0
        while t < n:
            L = min(int(r.uniform(10, 24) * SR), len(src) - 1); a = int(r.integers(0, len(src) - L)); p = src[a:a + L].copy()
            if r.random() < 0.5: p = p[:, ::-1]
            e = np.ones(len(p)); q = min(cf, len(p) // 2)
            e[:q] = np.sin(np.linspace(0, np.pi / 2, q)) ** 2; e[-q:] = np.cos(np.linspace(0, np.pi / 2, q)) ** 2
            fim = min(n, t + len(p)); out[t:fim] += (p * e[:, None])[:fim - t]; t += len(p) - q
        return out
    tt = np.arange(n) / SR
    def onda(per, fase): return (0.5 + 0.5 * np.sin(2 * np.pi * tt / per + fase))[:, None].astype(np.float32)
    y = camada(fontes["porch"], int(rng.integers(1e9))) * 1.0
    y += camada(fontes["janela"], int(rng.integers(1e9))) * 0.45 * (0.35 + 0.65 * onda(rng.uniform(70, 110), rng.uniform(0, 6)))
    y += camada(fontes["floresta"], int(rng.integers(1e9))) * 0.35 * (0.3 + 0.7 * onda(rng.uniform(90, 140), rng.uniform(0, 6)))
    y = sosfilt(butter(3, 5500, fs=SR, output="sos"), y, axis=0)
    return (amaciar(y, 6.0) * 0.1).astype(np.float32)
COR = {"abertura": dict(esc="miy", tensao=0.0, fio=False, chuva=0.30, koto=1.0),
       "conto1": dict(esc="miy", tensao=0.5, fio=False, chuva=0.20, koto=0.8),
       "conto2": dict(esc="yo", tensao=0.25, fio=False, chuva=0.18, koto=1.0, tensao_fim=True),
       "conto3": dict(esc="miy", tensao=0.9, fio=True, chuva=0.22, koto=0.5),
       "conto4": dict(esc="miy", tensao=0.4, fio=False, chuva=0.24, koto=0.7, sinos=True),
       "conto5": dict(esc="yo", tensao=0.0, fio=False, chuva=0.12, koto=1.0)}


def compor(nome, dur, respiros, saida, seed):
    from japao import Japao
    rng = np.random.default_rng(seed); TF.rng = rng; TF.TK.rng = rng
    cor = COR[nome]; yo = cor["esc"] == "yo"; ESC = YOE if yo else MIY; SHO = SHO_C if yo else SHO_A
    M = Mix(dur); j = Japao(dur + 5); j.rng = rng
    t = 0.5                                                     # bordão grave
    while t < dur - 8:
        d = rng.uniform(22, 30); j.cresc("vc", "D2", t, d + 4, 0.02, 0.055, pan=-0.2); j.cresc("cb", "D2", t + 3, d, 0.0, 0.03); t += d
    t, k = 0.0, 0                                               # shō respirando
    while t < dur - 6:
        d = rng.uniform(10, 14); M.por(sho(SHO[k % 4], d, 0.085), t, pan=rng.uniform(-0.25, 0.25)); t += d * rng.uniform(0.5, 0.7); k += 1
    # a tensão: segunda menor (ré4 contra mi♭4) em violas, inchando e desinchando em 20–30 s
    if cor["tensao"]:
        t = rng.uniform(25, 50); ini = dur * 0.6 if cor.get("tensao_fim") else 0
        while t < dur - 30:
            if t > ini and rng.random() < cor["tensao"]:
                d = rng.uniform(20, 28); j.cresc("vla", "D4", t, d, 0.0, 0.028, pan=-0.3); j.cresc("vla", "D#4", t + 2, d - 2, 0.0, 0.022, pan=0.3)
            t += rng.uniform(40, 70)
    if cor["fio"]:                                              # o "frio na nuca": violinos agudíssimos, quase inaudíveis
        t = 30.0
        while t < dur - 25:
            d = rng.uniform(18, 24); j.cresc("vlns", rng.choice(["E6", "D#6"]), t, d, 0.0, 0.010, pan=rng.uniform(-0.4, 0.4)); t += d + rng.uniform(30, 60)
    # v2: a cama de cordas — acordes lentos (violas + violoncelo) inchando e sumindo a cada 14–22 s, por baixo da voz
    ACORDES = ([("vc", "D3"), ("vla", "A3"), ("vla", "F4")], [("vc", "A2"), ("vla", "E3"), ("vla", "C4")],
               [("vc", "G2"), ("vla", "D3"), ("vla", "A#3")], [("vc", "D3"), ("vla", "A3"), ("vla", "D4")]) if not yo else \
              ([("vc", "D3"), ("vla", "A3"), ("vla", "F#4")], [("vc", "B2"), ("vla", "F#3"), ("vla", "D4")],
               [("vc", "G2"), ("vla", "D3"), ("vla", "B3")], [("vc", "A2"), ("vla", "E3"), ("vla", "C#4")])
    t, k = rng.uniform(4, 10), 0
    while t < dur - 18:
        d = rng.uniform(16, 22)
        for g, nn in ACORDES[k % 4]: j.cresc(g, nn, t + rng.uniform(0, 1.5), d, 0.0, 0.026, pan=rng.uniform(-0.35, 0.35))
        t += d * rng.uniform(0.75, 0.95); k += 1
    j.bonsho(0.8, vel=0.07, pan=-0.3)
    if nome == "abertura": koto_frase(j, 2.0, MIY, MOT[0], vel=0.45)
    if cor.get("sinos"):
        for tb in np.arange(40, dur - 20, 75): j.rin(tb + rng.uniform(-6, 6), vel=0.06, pan=rng.uniform(-0.3, 0.3))
    vez = 0                                                     # nos respiros da voz: koto (1–3 notas) ou shakuhachi, pp
    ult = -99.0                                                 # v2: pausas a partir de 1 s (antes só > 2,2 s: 21 no episódio)
    for a, b in respiros:
        g = b - a
        if g < 1.0 or a - ult < 4.0: continue
        if rng.random() > 0.45 * cor["koto"] + 0.4: continue
        mot = MOT[int(rng.integers(0, len(MOT)))]
        if g < 1.6: koto_frase(j, a + 0.2, ESC, mot[-2:], vel=0.34)
        elif vez % 3 != 2: koto_frase(j, a + 0.2, ESC, mot[-3:], vel=0.36)
        else: j.shakuhachi(rng.choice(["A4", "G4", "D5"] if not yo else ["A4", "E5", "D5"]), a + 0.3, min(4.0, g + 1.2), vel=0.24)
        vez += 1; ult = a
    trans = Path(saida).with_suffix(".orq.wav"); j.salvar(str(trans), rev=0.5, corte=dur)
    orq, _ = sf.read(str(trans), always_2d=True); trans.unlink()
    ir_n = int(3.8 * SR); tt = np.arange(ir_n) / SR
    ir = rng.standard_normal((ir_n, 2)).astype(np.float32) * np.exp(-tt / 1.1)[:, None]
    ir = sosfilt(butter(2, 3800, fs=SR, output="sos"), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
    mol = np.stack([fftconvolve(M.y[:, c], ir[:, c])[:M.n] for c in range(2)], 1)
    L = M.n; orq = orq[:L]
    if len(orq) < L: orq = np.vstack([orq, np.zeros((L - len(orq), 2))])
    musica = amaciar(amaciar((M.y * 0.8 + mol * 0.5) + orq, 7.0), 6.0)
    cama = chuva_real(dur, rng)[:L] * (0.6 + cor["chuva"]) + leito(["ep10_arrozal_noite", "ep09_mata_noite"], dur)[:L] * 0.05
    musica = amaciar(musica, 12.0); rm = np.sqrt(np.mean(musica ** 2)) + 1e-9; rc = np.sqrt(np.mean(cama ** 2)) + 1e-9
    y = cama * (0.3 * rm / rc) + musica                         # v2.1: a chuva ~10 dB abaixo da música (usuário: "muito alto")
    y = sosfilt(butter(2, 10000, fs=SR, output="sos"), y, axis=0); y = sosfilt(butter(2, 35, "hp", fs=SR, output="sos"), y, axis=0)
    y = amaciar(y, 8.0)
    a = np.abs(y).mean(1); rms = np.sqrt(sosfilt(butter(1, 0.25, fs=SR, output="sos"), a ** 2).clip(1e-10))
    alvo = np.median(rms[int(4 * SR):-int(4 * SR)]); g = np.clip((alvo / rms) ** 0.5, 0.5, 2.0)
    y = y * sosfilt(butter(1, 0.5, fs=SR, output="sos"), g)[:, None]; y = y / (np.abs(y).max() + 1e-9) * 0.7
    tmp = Path(saida).with_suffix(".tmp.wav"); sf.write(str(tmp), y.astype(np.float32), SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af",
                    "acompressor=threshold=-32dB:ratio=3:attack=8:release=600:makeup=1,alimiter=limit=0.35:attack=3:release=200,"
                    "loudnorm=I=-22:TP=-6:LRA=5", "-ar", str(SR), "-c:a", "pcm_s16le", str(saida)], check=True)
    tmp.unlink(); print("ok", saida, f"{dur:.0f}s", flush=True)


if __name__ == "__main__":
    PREV = None
    if sys.argv[1:2] == ["--previa"]: PREV = float(sys.argv[2]); sys.argv[1:] = sys.argv[3:]
    lin = json.load(open(EP / "linha.json"))["linha"]; ws = json.load(open(EP / "palavras.json"))
    so = sys.argv[1:]
    for n, l in enumerate(lin):
        if l["tipo"] != "fala" or (so and l["nome"] not in so): continue
        ini = 0.0 if l["nome"] == "abertura" else l["ini"] - MARG; fim = l["fim"] + MARG
        p = [w for w in ws if w[3] == l["nome"]]
        resp = [(p[i][2] - ini, p[i + 1][1] - ini) for i in range(len(p) - 1)]
        if PREV: fim = ini + PREV
        compor(l["nome"], fim - ini, resp, EP / (f"previa_{l['nome']}.wav" if PREV else f"trilha_{l['nome']}.wav"), 300 + n)
