"""Trilha sinistra com instrumentos japoneses para o short da Rokurokubi.

Só gravações reais em CC0 (Freesound): shakuhachi, koto, shamisen, taiko,
kotsuzumi, mokugyo, o sino do templo Daitoku-ji (Kyoto) e tigela/rin.
As notas melódicas usam a escala miyako-bushi (Mi Fá Lá Si Dó), a escala
"in" das canções tradicionais japonesas. Sincronizada com narracao.wav
(Enceladus, 33,2 s) e com fala-dela.wav (Leda), que entra depois.

Uso:
  python3 trilha_japonesa.py PASTA_AMOSTRAS NARRACAO.wav FALA_DELA.wav PASTA_SAIDA
Saídas: trilha_japonesa.wav e narracao_com_trilha_japonesa.wav (prévia).
"""
import os
import sys

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hasshaku-narracao"))
from trilha_sinistra import SR, eco, envelope, filtro, somar, sustentar, tom  # noqa: E402

DUR = 41.0
rng = np.random.default_rng(3)

# Tempos das palavras (Whisper sobre narracao.wav)
AVISO = 0.0
CONTAM = 4.82
DONA = 8.80
MADRUGADA = 11.46
LAP = [14.20, 14.92, 15.60]
PORTA = 16.44
PESCOCO = 18.96
SUBIA_FIM = 22.50
CABECA = 23.26
NAO_MEXEU = 26.72
DE_MANHA = 28.34
BAIXINHO_FIM = 32.80
FALA = 33.40            # onde a fala dela entra na mixagem
FALA_FIM = FALA + 2.66  # fim de "olhando?"

# miyako-bushi: graus da escala como índices do koto (0 = Dó3)
MI, FA, LA, SI, DO = 4, 5, 9, 11, 12


class Mesa:
    def __init__(self, dur):
        self.c = np.zeros((2, int(dur * SR)))

    def por(self, a, t, ganho=1.0, pan=0.0):
        i = int(t * SR)
        if i >= self.c.shape[1] or len(a) == 0:
            return
        a = a[:self.c.shape[1] - i] * ganho
        f = min(int(0.006 * SR), len(a) // 2)
        a[:f] *= np.linspace(0, 1, f)
        a[len(a) - f:] *= np.linspace(1, 0, f)
        self.c[0, i:i + len(a)] += a * np.sqrt((1 - pan) / 2)
        self.c[1, i:i + len(a)] += a * np.sqrt((1 + pan) / 2)


def carregar(pasta, prefixo):
    nome = next(f for f in sorted(os.listdir(pasta)) if f.startswith(prefixo + "_"))
    a, sr = sf.read(os.path.join(pasta, nome), always_2d=True)
    a = a.mean(1)
    if sr != SR:
        a = resample_poly(a, SR, sr)
    a = a[np.argmax(np.abs(a) > 0.02 * np.abs(a).max()):]  # tira o silêncio do início
    return a / (np.abs(a).max() + 1e-9)


def deslizar(a, semitons_ini, semitons_fim):
    """Muda o tom ao longo do som (como o pescoço que sobe)."""
    n = len(a)
    st = np.linspace(semitons_ini, semitons_fim, n)
    passo = 2 ** (st / 12)
    pos = np.cumsum(passo)
    pos = pos[pos < n - 1]
    return np.interp(pos, np.arange(n), a)


def amostras(p):
    s = {k: carregar(p, k) for k in [
        "shaku_grave", "shaku_sopro24", "shaku_sopro6", "shaku_harmonicos", "shaku_vibrato",
        "shaku_esticado", "koto_golpe", "koto_ruido", "shamisen", "shamisen_knto", "taiko1",
        "taiko2", "sino_daitokuji", "sino_kyoto", "mokugyo", "kotsuzumi", "rin_suave"]}
    koto, sr = sf.read(os.path.join(p, next(f for f in os.listdir(p) if f.startswith("koto_notas"))),
                       always_2d=True)
    koto = koto.mean(1)
    s["koto"] = lambda k: koto[int(4 * k * sr):int((4 * k + 3.9) * sr)] / (np.abs(koto).max() + 1e-9)
    return s


def compor(s):
    m = Mesa(DUR)
    n = m.c.shape[1]

    # 1) Chão: shakuhachi grave esticado e tigela, com ar de corredor vazio.
    chao = sustentar(tom(s["shaku_grave"], -12), DUR, grao=2.0) \
        + 0.5 * sustentar(tom(s["rin_suave"], -12), DUR, grao=2.5, ini=0.3, fim=0.9)
    ar = filtro(filtro(rng.standard_normal(n), "low", 600), "high", 120)
    chao = filtro(chao, "low", 1400) + 0.12 * ar / np.abs(ar).max()
    env = envelope(n, [(0, 0), (0.8, 0.5), (PESCOCO, 0.6), (SUBIA_FIM, 1.0),
                       (SUBIA_FIM + 0.1, 0), (CABECA - 0.05, 0), (CABECA, 0.9),
                       (DE_MANHA, 0.45), (BAIXINHO_FIM, 0.25), (FALA_FIM, 0.25),
                       (FALA_FIM + 0.05, 1.0), (DUR - 2.5, 0.4), (DUR, 0)])
    m.por(chao * env, 0, 0.30, -0.15)

    # 2) Sino do templo ao longe, na abertura e no fim.
    m.por(filtro(s["sino_daitokuji"], "low", 3000), AVISO + 0.05, 0.40, -0.4)

    # 3) Sopro de shakuhachi (muraiki) na primeira frase.
    sopro = s["shaku_sopro6"][:int(4.5 * SR)]
    m.por(filtro(sopro * np.hanning(len(sopro)), "high", 200), 0.3, 0.22, 0.35)

    # 4) "Contam que...": koto lento em miyako-bushi, como uma canção antiga.
    frase = [(CONTAM - 0.2, LA, 0.55), (CONTAM + 1.1, FA, 0.4), (CONTAM + 2.0, MI, 0.5),
             (DONA - 0.1, SI, 0.35), (DONA + 0.9, DO, 0.3), (DONA + 1.9, SI, 0.25)]
    for t, k, g in frase:
        m.por(s["koto"](k), t, g, 0.25)

    # 5) Madrugada: mokugyo lento, como alguém rezando na pousada.
    for i, t in enumerate([MADRUGADA - 0.3, MADRUGADA + 1.2]):
        m.por(tom(s["mokugyo"], -4), t, 0.35 - 0.1 * i, -0.5)

    # 6) "Lap… lap… lap…": shamisen abafado e grave depois de cada "lap" (som molhado).
    for i, t in enumerate(LAP):
        nota = filtro(tom(s["shamisen_knto"], -10), "low", 900)[:int(0.6 * SR)]
        m.por(nota, t + 0.38, 0.35 + 0.05 * i, 0.4 - 0.4 * i)

    # 7) O pescoço sobe: shakuhachi esticado subindo de tom + tigela friccionada.
    sobe = sustentar(s["shaku_esticado"], SUBIA_FIM - PESCOCO + 0.6, grao=1.0)
    sobe = deslizar(sobe, -7, 5)
    sobe *= envelope(len(sobe), [(0, 0), (1.0, 0.5), (len(sobe) / SR - 0.15, 1.0),
                                 (len(sobe) / SR, 0)])
    m.por(filtro(sobe, "high", 250), PESCOCO, 0.30, 0.3)
    harm = deslizar(sustentar(s["shaku_harmonicos"], SUBIA_FIM - PESCOCO + 0.6), 0, 7)
    harm *= np.linspace(0, 1, len(harm)) ** 2
    m.por(harm, PESCOCO, 0.14, -0.4)
    for i, t in enumerate(np.arange(PORTA + 0.4, SUBIA_FIM, 0.9)):  # kotsuzumi acelerando o coração
        m.por(tom(s["kotsuzumi"][:int(0.5 * SR)], -3), t + 0.08 * i, 0.10 + 0.03 * i, 0.15)

    # 8) "A cabeça estava lá em cima": taiko grave + sino, depois de um silêncio.
    golpe = somar(tom(s["taiko1"], -6), 0.8, tom(s["taiko2"], -9))
    m.por(filtro(golpe, "low", 400), CABECA - 0.06, 0.8, 0.0)
    sino = s["sino_kyoto"][:int(3.2 * SR)]  # depois disso a gravação pega a corda e as pessoas
    sino = sino * envelope(len(sino), [(0, 1), (2.2, 0.8), (3.2, 0)])
    m.por(tom(sino, -5), CABECA + 0.02, 0.30, 0.3)
    m.por(tom(s["koto_ruido"], -5), CABECA + 0.1, 0.25, -0.5)

    # 9) "Ele não se mexeu até o sol nascer": vibrato de shakuhachi bem baixo.
    vib = s["shaku_vibrato"][:int((DE_MANHA - NAO_MEXEU + 1.5) * SR)]
    vib = vib * envelope(len(vib), [(0, 0), (0.8, 1), (len(vib) / SR - 1.2, 0.8), (len(vib) / SR, 0)])
    m.por(filtro(vib, "low", 3000), NAO_MEXEU - 0.3, 0.16, -0.3)

    # 10) "De manhã, serviu o chá…": koto calmo demais, com uma nota errada no fim.
    manha = [(DE_MANHA + 0.4, MI + 12, 0.30), (DE_MANHA + 1.2, SI, 0.25),
             (DE_MANHA + 2.0, LA, 0.25), (DE_MANHA + 2.8, FA, 0.22),
             (DE_MANHA + 3.7, MI, 0.22), (DE_MANHA + 4.5, FA + 1, 0.18)]  # Fá# fora da escala
    for t, k, g in manha:
        m.por(s["koto"](k), t, g, 0.3)

    # 11) "E perguntou, baixinho:" suspenso: só a tigela vibrando, alta e fina.
    susp = sustentar(tom(s["rin_suave"], 5), FALA_FIM - BAIXINHO_FIM + 0.3, grao=1.2)
    susp *= envelope(len(susp), [(0, 0), (0.6, 1), (len(susp) / SR - 0.2, 1), (len(susp) / SR, 0)])
    m.por(filtro(susp, "high", 600), BAIXINHO_FIM - 0.4, 0.10, 0.5)

    # 12) Depois de "ou ficou olhando?": taiko, sino do templo e o koto raspado.
    fim = somar(tom(s["taiko2"], -7), 0.9, tom(s["taiko1"], -11))
    m.por(filtro(fim, "low", 500), FALA_FIM + 0.15, 0.9, 0.0)
    m.por(tom(s["sino_daitokuji"], -2), FALA_FIM + 0.18, 0.55, 0.0)
    m.por(tom(s["koto_ruido"], -9), FALA_FIM + 0.2, 0.35, 0.4)
    m.por(tom(s["shaku_sopro24"], -5)[:int(4 * SR)], FALA_FIM + 0.5, 0.18, -0.4)

    mix = eco(m.c, rt=3.2, mistura=0.35, brilho=4500)
    mix = np.stack([filtro(c, "high", 30) for c in mix])
    # silêncio antes de "A cabeça…" e enquanto ela fala só o fiozinho da tigela
    mix *= envelope(n, [(0, 1), (SUBIA_FIM + 0.05, 1), (SUBIA_FIM + 0.3, 0.03),
                        (CABECA - 0.08, 0.03), (CABECA - 0.06, 1),
                        (DUR - 1.2, 1), (DUR, 0)])
    mix /= np.abs(mix).max() + 1e-9
    return mix * 0.89


def ler_voz(caminho, n):
    v, sr = sf.read(caminho, always_2d=True)
    v = v.mean(1)
    if sr != SR:
        v = resample_poly(v, SR, sr)
    return v / (np.abs(v).max() + 1e-9)


def mixar(trilha, narracao, fala):
    n = trilha.shape[1]
    voz = np.zeros(n)
    nar = ler_voz(narracao, n)[:n]
    voz[:len(nar)] += nar
    dela = ler_voz(fala, n)
    dela = eco(dela, rt=1.8, mistura=0.3)[0]  # um pouco de eco na fala dela (só na prévia)
    i = int(FALA * SR)
    voz[i:i + len(dela)] += dela[:n - i] * 0.95
    nivel = np.convolve(np.abs(voz), np.ones(int(0.25 * SR)) / (0.25 * SR), "same")
    presenca = np.clip(nivel / (nivel.max() * 0.25), 0, 1)
    mix = voz * 0.9 + trilha * 0.34 * (1 - 0.45 * presenca)
    return mix / (np.abs(mix).max() + 1e-9) * 0.93


def main():
    amostras_dir, narracao, fala, saida = sys.argv[1:5]
    os.makedirs(saida, exist_ok=True)
    trilha = compor(amostras(amostras_dir))
    sf.write(f"{saida}/trilha_japonesa.wav", trilha.T, SR, subtype="PCM_16")
    sf.write(f"{saida}/narracao_com_trilha_japonesa.wav", mixar(trilha, narracao, fala).T, SR,
             subtype="PCM_16")
    print("ok", trilha.shape[1] / SR, "s")


if __name__ == "__main__":
    main()
