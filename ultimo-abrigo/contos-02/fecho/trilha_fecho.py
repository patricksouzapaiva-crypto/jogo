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


# 06/12 (usuário: "muito crua e pouco bonita… faça mesmo uma orquestra… relaxante e tenso ao mesmo tempo; a do
# primeiro ficou excelente, eleve o nível"): peça orquestral composta. Cordas em acordes com condução de vozes
# (contrabaixo, violoncelos, violas, violinos), harpa arpejando, clarinete e flauta cantando o motivo do #1, trompa
# pp, e o koto/shakuhachi como solistas japoneses. Parte A (velas + voz): ré menor com o mi♭ (miyako) — a tensão
# está nos acordes (E♭ sobre pedal de ré, nonas, sus) e nunca no volume. Parte C (depois de "noventa velas"):
# ré maior / escala yo, aberto, descanso.
# acordes: (baixo cb, [cordas graves→agudas], [arpejo da harpa])
A_ACORDES = [
    ("D2", ["D3", "A3", "F4", "E5"],  ["D3", "A3", "E4", "F4", "A4"]),          # Rém(9)
    ("Bb1", ["F3", "D4", "A4", "D5"], ["Bb2", "F3", "D4", "A4", "C5"]),         # Si♭maj7
    ("G1", ["D3", "Bb3", "F4", "A4"], ["G2", "D3", "Bb3", "F4", "A4"]),         # Solm9
    ("D2", ["Eb3", "G3", "Bb4", "D5"], ["D3", "Eb4", "G4", "Bb4", "D5"]),       # Mi♭/ré (o frio: a 2ª menor)
    ("A1", ["E3", "G3", "C#4", "D5"], ["A2", "E3", "G3", "D4", "E4"]),          # Lá7sus (pede volta)
    ("D2", ["D3", "A3", "F4", "A4"],  ["D3", "A3", "D4", "F4", "A4"]),          # Rém
    ("Eb2", ["Bb2", "G3", "D4", "G4"], ["Eb3", "Bb3", "D4", "G4", "Bb4"]),      # Mi♭maj7 (napolitano)
    ("D2", ["A3", "D4", "F4", "E5"],  ["D3", "A3", "E4", "F4", "A4"]),          # Rém(9)
]
C_ACORDES = [
    ("D2", ["D3", "A3", "E4", "F#4"], ["D3", "A3", "E4", "F#4", "A4"]),         # Ré(9)
    ("G1", ["D3", "B3", "F#4", "A4"], ["G2", "D3", "B3", "F#4", "A4"]),         # Solmaj9
    ("B1", ["F#3", "D4", "A4", "E5"], ["B2", "F#3", "D4", "A4", "E5"]),         # Sim7(11)
    ("A1", ["E3", "A3", "D4", "E4"],  ["A2", "E3", "A3", "D4", "E4"]),          # Lá sus4
    ("D2", ["D3", "A3", "F#4", "E5"], ["D3", "A3", "E4", "F#4", "A4", "D5"]),   # Ré(add9)
]
TEMA_A = ["A4", "Bb4", "A4", "G4", "Eb4", "D4"]        # motivo 1 do #1, em miyako
TEMA_C = ["A4", "B4", "A4", "F#4", "E4", "D4"]         # o mesmo, em yo (resolvido)


def cordas(o, ac, t, d, v, pan0=-0.3):
    cb, vozes, _ = ac; g = ["vc", "vla", "vlns", "vlns"]
    o.nota("cb", cb, t, d, vel=v * 0.55, ataque=2.5, solta=3.0, pan=0.0)
    o.nota("vc", vozes[0] if vozes[0][-1] in "23" else vozes[0], t, d, vel=v * 0.7, ataque=2.2, solta=3.0, pan=-0.35)
    for k, n in enumerate(vozes[1:]):
        o.nota(g[k + 1], n, t + 0.15 * k, d, vel=v * (0.6 if k < 2 else 0.4), ataque=2.6, solta=3.2, pan=pan0 + 0.3 * k)


def harpa(o, ac, t, v, passo=0.42):
    for k, n in enumerate(ac[2]): o.toque("harpa", n, t + k * passo * rng.uniform(0.9, 1.1), vel=v * rng.uniform(0.85, 1.0), pan=-0.2 + 0.1 * k)


def melodia(o, g, notas, t, v, dur=(1.6, 2.6), pan=0.15):
    for k, n in enumerate(notas):
        d = rng.uniform(*dur) * (1.6 if k == len(notas) - 1 else 1.0)
        o.nota(g, n, t, d, vel=v * rng.uniform(0.85, 1.0), ataque=0.35, solta=1.2, pan=pan); t += d * 0.92
    return t


def compor(dur, vi, vf, t90, respiros, saida):
    M = Mix(dur); o = Orquestra(dur + 5)
    PASSO = 7.0
    # parte A: até "noventa velas"
    t, k = 0.0, 0
    while t < t90 - 2:
        ac = A_ACORDES[k % len(A_ACORDES)]; sob_voz = vi - 1 < t < t90
        v = 0.55 if not sob_voz else 0.40
        cordas(o, ac, t, PASSO + 1.5, v)
        if not sob_voz or rng.random() < 0.5: harpa(o, ac, t + 0.3, 0.32 if not sob_voz else 0.2)
        t += PASSO; k += 1
    # o tema antes da voz: clarinete (escuro), e a trompa segurando o ré
    melodia(o, "clarinete", TEMA_A, 2.5, 0.45, pan=0.2)
    o.nota("trompa", "D3", 9.0, 10.0, vel=0.18, ataque=3.0, solta=3.0, pan=-0.15)
    # as velas: o sopro + o koto descendo, e um harmônico de harpa
    for k, ta in enumerate(T_APAGA):
        M.por(sopro(), ta - 0.05, pan=rng.uniform(-0.2, 0.2))
        M.por(koto(hz(DESCE[k]), 0.11, dur=6.0), ta + 0.35, pan=0.1)
    # sob a voz: nos respiros longos, uma frase curta (koto, flauta ou shakuhachi), sempre pp
    vez = 0
    for a, b in respiros:
        if b - a < 2.4 or a > t90: continue
        if vez % 3 == 0: M.por(koto(hz(rng.choice(["D4", "A3", "G3"])), 0.07, dur=5.0), a + 0.3, pan=rng.uniform(-0.3, 0.3))
        elif vez % 3 == 1: melodia(o, "flauta", rng.choice([["A4", "G4"], ["Bb4", "A4"], ["D5", "A4"]]), a + 0.3, 0.22, dur=(0.9, 1.3))
        else: M.por(shakuhachi(hz("A4"), 2.6, 0.05), a + 0.3, pan=0.15)
        vez += 1
    # "noventa velas": o mi♭ vira mi; a harpa abre e a trompa canta
    M.por(rin(hz("A4"), 0.03), t90 - 0.3, pan=0.3)
    t = t90 - 0.5
    for ac in C_ACORDES + C_ACORDES[:2] + [C_ACORDES[-1]]:
        if t > dur - 6: break
        cordas(o, ac, t, 9.0, 0.5, pan0=-0.2); harpa(o, ac, t + 0.2, 0.30, passo=0.5)
        t += 8.0
    o.nota("trompa", "A3", t90 + 2.0, 12.0, vel=0.16, ataque=3.5, solta=4.0, pan=-0.2)
    tm = max(vf + 2.0, t90 + 6.0)
    tm = melodia(o, "flauta", TEMA_C, tm, 0.32, pan=0.2) + 2.0
    if tm < dur - 16: tm = frase_koto(M, tm, YO, vel=0.09, motivo=[8, 7, 5, 3, 5]) + 2.5
    if tm < dur - 14: frase_flauta(M, tm, YO, vel=0.06, motivo=[5, 7, 5])
    trans = Path(saida).with_suffix(".orq.wav"); o.salvar(str(trans), rev=0.55, corte=dur)
    orq, _ = sf.read(str(trans), always_2d=True); trans.unlink()
    ir_n = int(3.8 * SR); tt = np.arange(ir_n) / SR
    ir = rng.standard_normal((ir_n, 2)).astype(np.float32) * np.exp(-tt / 1.0)[:, None]
    ir = sosfilt(butter(2, 3200, fs=SR, output="sos"), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
    mol = np.stack([fftconvolve(M.y[:, c], ir[:, c])[:M.n] for c in range(2)], 1)
    L = M.n; orq = orq[:L]
    if len(orq) < L: orq = np.vstack([orq, np.zeros((L - len(orq), 2))])
    musica = (M.y * 0.85 + mol * 0.55) * 0.8 + orq * 1.0
    cama = chuva(dur)[:L] * 0.22 + leito(["ep10_arrozal_noite", "ep09_mata_noite"], dur)[:L] * 0.16
    y = amaciar(cama, 9.0) * 0.4 + amaciar(musica, 12.0) * 1.0
    y = sosfilt(butter(2, 10000, fs=SR, output="sos"), y, axis=0)
    y = sosfilt(butter(2, 35, "hp", fs=SR, output="sos"), y, axis=0)
    y = amaciar(y, 8.0)
    a = np.abs(y).mean(1); rms = np.sqrt(sosfilt(butter(1, 0.25, fs=SR, output="sos"), a ** 2).clip(1e-10))
    alvo = np.median(rms[int(4 * SR):-int(10 * SR)]); g = np.clip((alvo / rms) ** 0.5, 0.5, 2.0)
    y = y * sosfilt(butter(1, 0.5, fs=SR, output="sos"), g)[:, None]
    env = np.ones(L); f1, f2 = int(3 * SR), int(8 * SR); env[:f1] = np.linspace(0, 1, f1); env[-f2:] = np.linspace(1, 0, f2)
    y = y * env[:, None]; y = y / (np.abs(y).max() + 1e-9) * 0.7
    sf.write(saida, y.astype(np.float32), SR); print("ok", saida, f"{dur:.0f}s")


if __name__ == "__main__":
    dur, vi, vf, t90 = map(float, sys.argv[1:5]); saida = sys.argv[5]
    resp = json.load(open(sys.argv[6])) if len(sys.argv) > 6 else []
    compor(dur, vi, vf, t90, resp, saida)
