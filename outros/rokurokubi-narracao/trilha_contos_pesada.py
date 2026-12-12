"""Trilha do short da Rokurokubi no estilo dos CONTOS DO ABRIGO, um pouco mais pesada.

Usa (só leitura) o motor da trilha dos contos: video/episodios/contos01-kaidan/trilha_kaidan.py
(chuva + lugar, koto com motivos em miyako-bushi em ré, shakuhachi respondendo, bordão de cordas, rin e gongo).

O que muda para ficar mais pesado:
  - bordão mais grave e presente: contrabaixo em ré1 + violoncelo em ré2 que incham;
  - biwa grave com sawari (o zumbido) abrindo e fechando a frase;
  - coração lento no tímpano abafado enquanto o pescoço sobe;
  - gongo grave (uma oitava abaixo) em "A cabeça…" e depois de "ou ficou olhando?";
  - um silêncio de verdade antes de "A cabeça estava lá em cima".

Uso: python3 trilha_contos_pesada.py NARRACAO.wav FALA_DELA.wav PASTA_SAIDA
Saídas: trilha_contos_pesada.wav e narracao_com_trilha_contos.wav (prévia, -14 LUFS).
"""
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "video" / "episodios" / "contos01-kaidan"))
import trilha_kaidan as K  # noqa: E402  (só leitura)
from trilha_kaidan import MIYAKO, SR, Mix, amaciar, chuva, frase_flauta, frase_koto, hz, koto, leito, rin  # noqa: E402

K.rng = np.random.default_rng(1704)   # semente própria (as frases do koto saem diferentes das dos contos)
DUR = 41.0

# tempos da narração (Whisper) e da fala dela
CONTAM, DONA, MADRUGADA = 4.82, 8.80, 11.46
LAP = 14.20
PORTA, PESCOCO, SUBIA_FIM, CABECA = 16.44, 18.96, 22.50, 23.26
NAO_MEXEU, DE_MANHA, BAIXINHO_FIM = 26.72, 28.34, 32.80
FALA = 33.40
FALA_FIM = FALA + 2.66


def compor():
    M = Mix(DUR)
    o = K.Orquestra(DUR + 5)

    # cama: chuva + a montanha à noite (o mesmo lugar do conto da Rokurokubi nos Contos)
    cama = chuva(DUR) * 0.40 + leito(["ep10_arrozal_noite", "ep09_mata_noite"], DUR) * 0.45 * 0.6

    # bordão pesado: contrabaixo e violoncelo em ré, em ondas que incham
    o.cresc("cb", "D1", 0.0, 13.0, 0.05, 0.16, pan=-0.1)
    o.cresc("vc", "D2", 2.0, 12.0, 0.03, 0.10, pan=-0.25)
    o.cresc("cb", "D1", 12.0, SUBIA_FIM - 12.0 + 0.3, 0.12, 0.26, pan=-0.1)
    o.cresc("vc_trem", "D2", PORTA, SUBIA_FIM - PORTA + 0.3, 0.02, 0.22, pan=-0.3)
    o.cresc("vla_trem", "A2", PESCOCO, SUBIA_FIM - PESCOCO + 0.3, 0.0, 0.12, pan=0.3)   # quinta que aperta
    o.cresc("vc", "Eb2", PESCOCO + 1.0, SUBIA_FIM - PESCOCO - 0.7, 0.0, 0.08, pan=0.2)  # meio-tom: o desconforto
    o.cresc("cb", "D1", CABECA, 10.0, 0.22, 0.10, pan=-0.1)
    o.cresc("vc", "D2", CABECA + 2.0, 9.0, 0.06, 0.03, pan=-0.2)
    o.cresc("cb", "D1", DE_MANHA + 3.0, DUR - DE_MANHA - 3.0, 0.08, 0.20, pan=-0.1)

    # abertura: nota grave e o tema no koto, uma oitava abaixo. 12/12 (usuário: "som meio metálico que
    # começa tudo, quero menos metálico"): sem o sawari e com os agudos aparados, a abertura fica redonda e quente
    ab = Mix(DUR)
    ab.por(koto(hz("D2"), 0.20, dur=7.0, sawari=0.0), 0.15, pan=-0.1)
    t = frase_koto(ab, 0.9, MIYAKO, vel=0.15, oitava=-1, motivo=[5, 6, 5, 3, 2, 3])
    corte = int(min(DUR, t + 4.0) * SR)
    quente = sosfilt(butter(2, 1600, fs=SR, output="sos"), ab.y[:corte], axis=0)
    quente = sosfilt(butter(1, 90, "hp", fs=SR, output="sos"), quente, axis=0)
    M.y[:corte] += (quente * 1.25).astype(np.float32)
    # "Contam que…": o shakuhachi responde ao tema, devagar
    frase_flauta(M, max(t + 0.4, CONTAM + 0.4), MIYAKO, vel=0.11, motivo=[5, 6, 5, 3])

    # madrugada até o pescoço subir: coração lento no tímpano abafado, acelerando
    batidas, tb, intervalo = [], MADRUGADA - 0.2, 1.5
    while tb < SUBIA_FIM - 0.2:
        batidas.append(tb)
        tb += intervalo
        intervalo = max(0.62, intervalo * 0.93)
    for i, tb in enumerate(batidas):
        for dt, v in ((0.0, 1.0), (0.22, 0.55)):  # tum-tum
            o.golpe("timp", tb + dt, vel=(0.10 + 0.014 * i) * v, k=i, transp=-7)

    # "Lap… lap… lap…": o koto cala (ma); só uma nota de biwa muito grave depois
    M.por(koto(hz("D2"), 0.12, dur=5.0, sawari=0.8), LAP + 2.1, pan=0.2)

    # o pescoço sobe: shakuhachi longo, entrando de baixo (meri), e o koto em trêmolo agudo
    M.por(K.shakuhachi(hz("A4"), SUBIA_FIM - PESCOCO + 0.4, vel=0.13), PESCOCO, pan=0.15)
    for q in range(16):
        tq = PESCOCO + 1.2 + q * 0.14
        M.por(koto(hz("Eb5"), 0.05 + 0.004 * q, dur=1.0), tq, pan=-0.3)

    # "A cabeça estava lá em cima": silêncio, depois gongo grave + biwa + tímpano
    o.golpe("gongo", CABECA - 0.03, vel=0.55, transp=-12)
    o.golpe("timp", CABECA - 0.03, vel=0.45, k=3, transp=-9)
    M.por(koto(hz("D2"), 0.22, dur=8.0, sawari=0.9), CABECA, pan=0.0)

    # "Ele não se mexeu…": a flauta sozinha, baixa
    frase_flauta(M, NAO_MEXEU - 0.2, MIYAKO, vel=0.08, motivo=[3, 2, 3])

    # "De manhã, serviu o chá…": o tema volta no koto, calmo demais
    frase_koto(M, DE_MANHA + 0.3, MIYAKO, vel=0.13, motivo=[5, 6, 5, 3, 2, 3])

    # "E perguntou, baixinho:": tudo afina; só o rin, longe
    M.por(rin(hz("D5"), 0.035), BAIXINHO_FIM - 0.2, pan=0.4)

    # depois de "ou ficou olhando?": gongo grave, tímpano, biwa e o koto em ré grave
    o.golpe("gongo", FALA_FIM + 0.12, vel=0.7, k=1, transp=-12)
    o.golpe("timp", FALA_FIM + 0.12, vel=0.5, k=5, transp=-10)
    M.por(koto(hz("D2"), 0.24, dur=6.0, sawari=0.9), FALA_FIM + 0.14, pan=-0.1)
    M.por(rin(hz("A5"), 0.03), FALA_FIM + 1.6, pan=-0.4)

    # orquestra (com reverb de sala e o silêncio antes de "A cabeça")
    tmp = Path("/tmp/claude-0/outros/rokurokubi-narracao/_orq.wav")
    # 12/12 (usuário: cortes "com som de falha" não combinam): sem silêncio seco; o eco morre sozinho
    o.salvar(str(tmp), rev=0.45, corte=DUR)
    orq, _ = sf.read(str(tmp), always_2d=True)
    tmp.unlink()

    # reverb de madeira e papel nas cordas beliscadas e na flauta (como nos contos)
    ir_n = int(3.8 * SR)
    tt = np.arange(ir_n) / SR
    ir = K.rng.standard_normal((ir_n, 2)).astype(np.float32) * np.exp(-tt / 1.0)[:, None]
    ir = sosfilt(butter(2, 3200, fs=SR, output="sos"), ir, axis=0)
    ir /= np.sqrt((ir ** 2).sum(0))
    mol = np.stack([fftconvolve(M.y[:, c], ir[:, c])[:M.n] for c in range(2)], 1)
    musica = M.y * 0.85 + mol * 0.55 + orq[:M.n] * 0.62

    # conferência: SO_MUSICA=1 ou SO_CAMA=1 (mesmo ganho da mixagem, sem normalizar)
    gc, gm = (0, 1) if os.environ.get("SO_MUSICA") else (1, 0) if os.environ.get("SO_CAMA") else (1, 1)
    y = amaciar(cama, 9.0) * 0.45 * gc + amaciar(musica, 20.0) * 1.1 * gm
    if gc == 0 or gm == 0:
        return y.astype(np.float32)
    # antes de "A cabeça…" tudo baixa (sem cortar)
    t = np.arange(M.n) / SR
    g = np.interp(t, [0, SUBIA_FIM, SUBIA_FIM + 0.6, CABECA - 0.25, CABECA, DUR],
                  [1, 1, 0.40, 0.40, 1, 1])   # a chuva e a música baixam devagar e voltam, sem buraco
    y = y * g[:, None]
    y = sosfilt(butter(2, 9000, fs=SR, output="sos"), y, axis=0)
    y = sosfilt(butter(2, 30, "hp", fs=SR, output="sos"), y, axis=0)
    f_in, f_out = int(0.8 * SR), int(3.0 * SR)
    y[:f_in] *= np.linspace(0, 1, f_in)[:, None]
    y[-f_out:] *= np.linspace(1, 0, f_out)[:, None]
    return (y / (np.abs(y).max() + 1e-9) * 0.89).astype(np.float32)


def voz(caminho):
    v, sr = sf.read(caminho, always_2d=True)
    v = v.mean(1)
    if sr != SR:
        v = resample_poly(v, SR, sr)
    return v / (np.abs(v).max() + 1e-9)


def mixar(trilha, narracao, fala):
    n = len(trilha)
    vz = np.zeros(n)
    nar = voz(narracao)[:n]
    vz[:len(nar)] += nar
    dela = voz(fala)
    i = int(FALA * SR)
    vz[i:i + len(dela)] += dela[:n - i] * 0.95
    nivel = np.convolve(np.abs(vz), np.ones(int(0.3 * SR)) / (0.3 * SR), "same")
    presenca = np.clip(nivel / (nivel.max() * 0.25), 0, 1)
    mix = vz[:, None] * 0.9 + trilha * 0.40 * (1 - 0.4 * presenca)[:, None]
    return mix / (np.abs(mix).max() + 1e-9) * 0.93


def main():
    narracao, fala, saida = sys.argv[1:4]
    os.makedirs(saida, exist_ok=True)
    trilha = compor()
    sf.write(f"{saida}/trilha_contos_pesada.wav", trilha, SR, subtype="PCM_16")
    tmp = f"{saida}/_mix.wav"
    sf.write(tmp, mixar(trilha, narracao, fala), SR, subtype="PCM_16")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                    "-ar", str(SR), f"{saida}/narracao_com_trilha_contos.wav"], check=True)
    os.remove(tmp)
    print("ok", len(trilha) / SR, "s")


if __name__ == "__main__":
    main()
