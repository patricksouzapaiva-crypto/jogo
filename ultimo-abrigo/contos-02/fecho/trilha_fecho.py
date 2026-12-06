"""Contos do Abrigo #2 — trilha do FECHO (a sala das cem velas + a fala do Vigia). 06/12, usuário: "caprichar na
trilha sonora pra realmente ser um vídeo de terror com narração boa e para dormir" + "não pode dar sustos".

Terror sem susto: o medo vem do que fica parado e grave, nunca de pancada.
  - volume quase constante: tudo passa por amaciar() (nenhum pico 9 dB acima da média) + compressor + limitador;
  - a tensão é a SEGUNDA MENOR (ré contra mi♭) em cordas reais pp, que incha e desincha em 20–30 s, e um fio de
    violinos agudíssimo, quase inaudível (o "frio na nuca");
  - cada vela apagada: o sopro + uma nota de koto que DESCE (ré4 → si♭3 → lá3 → sol3 → mi♭3), como uma contagem;
  - sob a voz: só o bordão e o koto nos respiros (nunca por cima de uma palavra);
  - em "noventa velas" o mi♭ some e a música resolve para a escala yo (ré–mi–sol–lá–si): descanso;
  - cama: chuva + grilos + a sala de madeira; no fim, só o ambiente, para quem dormiu.
Uso: python3 trilha_fecho.py DUR VOZ_INI VOZ_FIM T_90 SAIDA.wav [PAUSAS_JSON]"""
import json, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / "video" / "episodios" / "contos01-kaidan"))
import trilha_kaidan as TK  # noqa: E402
from trilha_kaidan import Mix, koto, shakuhachi, rin, amaciar, leito, chuva, frase_koto, frase_flauta, MIYAKO, YO, SR, hz  # noqa: E402
from orquestra import Orquestra  # noqa: E402

rng = np.random.default_rng(206); TK.rng = rng
T_APAGA = [5.0 + 3.2 * n for n in range(5)]          # = velas.py
DESCE = ["D4", "Bb3", "A3", "G3", "Eb3"]


def sopro():
    n = int(0.9 * SR); t = np.arange(n) / SR
    x = sosfilt(butter(2, [250, 2400], "band", fs=SR, output="sos"), rng.standard_normal(n))
    return x * np.minimum(1, t / 0.06) * np.exp(-t * 4.5) * 0.06


def compor(dur, vi, vf, t90, respiros, saida):
    M = Mix(dur); o = Orquestra(dur + 5)
    # bordão: ré grave contínuo (violoncelos + contrabaixo), ondas lentas
    t = 0.5
    while t < dur - 8:
        d = rng.uniform(22, 28)
        o.cresc("vc", "D2", t, d + 4, 0.03, 0.08, pan=-0.2)
        o.cresc("cb", "D2", t + 2, d, 0.02, 0.05, pan=0.0)
        t += d
    # a segunda menor (o medo), só até "noventa velas"
    t = 2.0
    while t < t90 - 10:
        d = rng.uniform(16, 22)
        o.cresc("vla", "Eb3", t, d, 0.0, 0.045, pan=0.25)
        if rng.random() < 0.7: o.cresc("vlns", rng.choice(["A5", "Bb5"]), t + 4, d - 2, 0.0, 0.018, pan=-0.3)
        t += d + rng.uniform(2, 6)
    # resolução: yo, aberto (lá + mi), depois de "noventa velas"
    o.cresc("vla", "A3", t90 + 0.5, 24, 0.0, 0.04, pan=0.25)
    o.cresc("vlns", "E5", t90 + 3, 20, 0.0, 0.015, pan=-0.3)
    # as velas
    for k, ta in enumerate(T_APAGA):
        M.por(sopro(), ta - 0.05, pan=rng.uniform(-0.2, 0.2))
        M.por(koto(hz(DESCE[k]), 0.12, dur=6.0), ta + 0.35, pan=0.1)
    M.por(rin(hz("D5"), 0.04), T_APAGA[-1] + 1.4, pan=-0.3)
    # antes da voz: uma frase de koto (miyako) e a flauta respondendo, bem baixas
    frase_flauta(M, 1.0, MIYAKO, vel=0.07, motivo=[5, 3, 2])
    # sob a voz: koto só nos respiros longos, baixo
    for a, b in respiros:
        if b - a >= 2.4 and a < t90: M.por(koto(hz(rng.choice(["D4", "A3", "G3"])), 0.07, dur=5.0), a + 0.4, pan=rng.uniform(-0.3, 0.3))
    M.por(rin(hz("A4"), 0.035), t90 - 0.3, pan=0.3)                    # "noventa velas": um sino longe
    # depois da voz: koto em yo e a flauta, devagar, e só o ambiente no fim
    t = vf + 2.5
    t = frase_koto(M, t, YO, vel=0.10, motivo=[8, 7, 5, 3, 5]) + 3
    if t < dur - 14: frase_flauta(M, t, YO, vel=0.07, motivo=[5, 7, 5])
    trans = Path(saida).with_suffix(".orq.wav"); o.salvar(str(trans), rev=0.5, corte=dur)
    orq, _ = sf.read(str(trans), always_2d=True); trans.unlink()
    ir_n = int(3.8 * SR); tt = np.arange(ir_n) / SR
    ir = rng.standard_normal((ir_n, 2)).astype(np.float32) * np.exp(-tt / 1.0)[:, None]
    ir = sosfilt(butter(2, 3200, fs=SR, output="sos"), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
    mol = np.stack([fftconvolve(M.y[:, c], ir[:, c])[:M.n] for c in range(2)], 1)
    musica = M.y * 0.85 + mol * 0.55 + orq[:M.n] * 0.6
    # cama: chuva fina + grilos + sala
    L = M.n; cama = chuva(dur)[:L] * 0.30 + leito(["ep10_arrozal_noite", "ep09_mata_noite"], dur)[:L] * 0.22
    y = amaciar(cama, 9.0) * 0.5 + amaciar(musica, 12.0) * 1.0
    y = sosfilt(butter(2, 9000, fs=SR, output="sos"), y, axis=0)
    y = sosfilt(butter(2, 35, "hp", fs=SR, output="sos"), y, axis=0)
    y = amaciar(y, 8.0)
    # nivelador lento: puxa o volume de 2 s para perto da média (±), sem bombear — nada cresce de repente
    a = np.abs(y).mean(1); rms = np.sqrt(sosfilt(butter(1, 0.25, fs=SR, output="sos"), a ** 2).clip(1e-10))
    alvo = np.median(rms[int(4 * SR):-int(10 * SR)]); g = np.clip((alvo / rms) ** 0.6, 0.5, 2.0)
    y = y * sosfilt(butter(1, 0.5, fs=SR, output="sos"), g)[:, None]
    env = np.ones(L); f1, f2 = int(3 * SR), int(8 * SR); env[:f1] = np.linspace(0, 1, f1); env[-f2:] = np.linspace(1, 0, f2)
    y = y * env[:, None]; y = y / (np.abs(y).max() + 1e-9) * 0.7
    sf.write(saida, y.astype(np.float32), SR); print("ok", saida, f"{dur:.0f}s")


if __name__ == "__main__":
    dur, vi, vf, t90 = map(float, sys.argv[1:5]); saida = sys.argv[5]
    resp = json.load(open(sys.argv[6])) if len(sys.argv) > 6 else []
    compor(dur, vi, vf, t90, resp, saida)
