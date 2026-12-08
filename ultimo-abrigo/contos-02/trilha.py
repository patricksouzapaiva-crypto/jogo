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
        d = rng.uniform(10, 14); M.por(sho(SHO[k % 4], d, 0.06), t, pan=rng.uniform(-0.25, 0.25)); t += d * rng.uniform(0.5, 0.7); k += 1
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
    j.bonsho(0.8, vel=0.07, pan=-0.3)
    if nome == "abertura": koto_frase(j, 2.0, MIY, MOT[0], vel=0.45)
    if cor.get("sinos"):
        for tb in np.arange(40, dur - 20, 75): j.rin(tb + rng.uniform(-6, 6), vel=0.06, pan=rng.uniform(-0.3, 0.3))
    vez = 0                                                     # nos respiros da voz: koto (1–3 notas) ou shakuhachi, pp
    for a, b in respiros:
        if b - a < 2.2: continue
        if rng.random() > 0.55 * cor["koto"] + 0.2: continue
        if vez % 2 == 0: koto_frase(j, a + 0.25, ESC, MOT[int(rng.integers(0, len(MOT)))][-3:], vel=0.30)
        else: j.shakuhachi(rng.choice(["A4", "G4", "D5"] if not yo else ["A4", "E5", "D5"]), a + 0.3, min(3.2, b - a + 0.6), vel=0.20)
        vez += 1
    trans = Path(saida).with_suffix(".orq.wav"); j.salvar(str(trans), rev=0.5, corte=dur)
    orq, _ = sf.read(str(trans), always_2d=True); trans.unlink()
    ir_n = int(3.8 * SR); tt = np.arange(ir_n) / SR
    ir = rng.standard_normal((ir_n, 2)).astype(np.float32) * np.exp(-tt / 1.1)[:, None]
    ir = sosfilt(butter(2, 3800, fs=SR, output="sos"), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
    mol = np.stack([fftconvolve(M.y[:, c], ir[:, c])[:M.n] for c in range(2)], 1)
    L = M.n; orq = orq[:L]
    if len(orq) < L: orq = np.vstack([orq, np.zeros((L - len(orq), 2))])
    musica = amaciar(amaciar((M.y * 0.8 + mol * 0.5) + orq, 7.0), 6.0)
    cama = chuva(dur)[:L] * cor["chuva"] + leito(["ep10_arrozal_noite", "ep09_mata_noite"], dur)[:L] * 0.16
    y = amaciar(cama, 9.0) * 0.4 + amaciar(musica, 12.0)
    y = sosfilt(butter(2, 10000, fs=SR, output="sos"), y, axis=0); y = sosfilt(butter(2, 35, "hp", fs=SR, output="sos"), y, axis=0)
    y = amaciar(y, 8.0)
    a = np.abs(y).mean(1); rms = np.sqrt(sosfilt(butter(1, 0.25, fs=SR, output="sos"), a ** 2).clip(1e-10))
    alvo = np.median(rms[int(4 * SR):-int(4 * SR)]); g = np.clip((alvo / rms) ** 0.5, 0.5, 2.0)
    y = y * sosfilt(butter(1, 0.5, fs=SR, output="sos"), g)[:, None]; y = y / (np.abs(y).max() + 1e-9) * 0.7
    tmp = Path(saida).with_suffix(".tmp.wav"); sf.write(str(tmp), y.astype(np.float32), SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af",
                    "acompressor=threshold=-32dB:ratio=3:attack=8:release=600:makeup=1,alimiter=limit=0.35:attack=3:release=200,"
                    "loudnorm=I=-24:TP=-6:LRA=5", "-ar", str(SR), "-c:a", "pcm_s16le", str(saida)], check=True)
    tmp.unlink(); print("ok", saida, f"{dur:.0f}s", flush=True)


if __name__ == "__main__":
    lin = json.load(open(EP / "linha.json"))["linha"]; ws = json.load(open(EP / "palavras.json"))
    so = sys.argv[1:]
    for n, l in enumerate(lin):
        if l["tipo"] != "fala" or (so and l["nome"] not in so): continue
        ini = 0.0 if l["nome"] == "abertura" else l["ini"] - MARG; fim = l["fim"] + MARG
        p = [w for w in ws if w[3] == l["nome"]]
        resp = [(p[i][2] - ini, p[i + 1][1] - ini) for i in range(len(p) - 1)]
        compor(l["nome"], fim - ini, resp, EP / f"trilha_{l['nome']}.wav", 300 + n)
