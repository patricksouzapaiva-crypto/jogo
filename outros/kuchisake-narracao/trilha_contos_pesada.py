"""Trilha do short da Kuchisake-onna no estilo dos CONTOS DO ABRIGO, pesada
(a mesma receita aprovada nos shorts da Rokurokubi, Hasshaku-sama e Yuki-onna).

Usa (só leitura) o motor da trilha dos contos: video/episodios/contos01-kaidan/trilha_kaidan.py.
Rua de bairro ao anoitecer, bordão grave, koto com o tema em miyako-bushi, rin frio na esquina, tímpano surdo no
"não volta para casa", o tema quente na lembrança da avó, coração acelerando na corrida até a cozinha,
tudo baixa em "de costas" e o golpe final (gongo + tímpano + biwa) entra no susto depois do "Eu sou bonita?".
Sem silêncio seco e sem nada com cara de "falha": onde a história prende o fôlego, tudo só baixa e volta.

Uso: python3 trilha_contos_pesada.py NARRACAO.wav PASTA_SAIDA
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
from trilha_kaidan import MIYAKO, SR, Mix, amaciar, frase_flauta, frase_koto, hz, koto, leito, rin  # noqa: E402

K.rng = np.random.default_rng(1979)   # kuchisake
DUR = 47.0

# tempos da narração (Whisper, narracao.wav = Enceladus com pausas apertadas + "Eu sou bonita?" Aoede)
AVISO_FIM = 4.75
ESQUINA = 9.75
ABAIXOU = 14.85
PERGUNTOU = 16.95
BONITA1 = 19.57
DIZEM = 21.11
CASA_FIM = 23.95
E_QUEM = 24.11
MASCARA1 = 26.19
MENINO = 26.94
RESPONDEU = 29.02
MAIS_OU_MENOS = 30.77
CONFUSA = 31.67
CORREU = 33.60
CHEGOU = 34.37
COSTAS_FIM = 38.05
VIROU = 38.77
MASCARA2 = 39.88
DELA = 40.73
DELA_FIM = 42.45
SUSTO = 42.60


def compor():
    M = Mix(DUR)
    o = K.Orquestra(DUR + 5)

    # cama: a rua do bairro ao anoitecer; em casa, a cozinha (a panela no fogo)
    rua = leito(["ep06_rua_noite"], DUR) * 0.62
    coz = leito(["ep09_cozinha"], DUR) * 0.55
    t_ = np.arange(rua.shape[0]) / SR
    rua *= np.interp(t_, [0, CHEGOU - 0.8, CHEGOU + 0.8, DUR], [0.9, 0.9, 0.0, 0.0])[:, None]
    coz *= np.interp(t_, [0, CHEGOU - 0.8, CHEGOU + 0.8, COSTAS_FIM, VIROU, DUR], [0, 0, 0.9, 0.9, 0.45, 0.3])[:, None]
    cama = rua + coz

    # bordão grave em ré
    o.cresc("cb", "D1", 0.0, 10.0, 0.05, 0.15, pan=-0.1)
    o.cresc("vc", "D2", 2.5, 8.0, 0.03, 0.08, pan=-0.25)
    o.cresc("cb", "D1", ESQUINA - 0.5, CASA_FIM - ESQUINA + 1.0, 0.10, 0.22, pan=-0.1)
    o.cresc("vc_trem", "D2", ABAIXOU - 0.3, BONITA1 - ABAIXOU + 1.2, 0.02, 0.18, pan=-0.3)
    o.cresc("vla_trem", "A2", PERGUNTOU, CASA_FIM - PERGUNTOU + 0.6, 0.0, 0.10, pan=0.3)
    o.cresc("vc", "Eb2", BONITA1 - 0.5, CASA_FIM - BONITA1 + 0.5, 0.0, 0.07, pan=0.2)     # meio-tom: a ameaça
    o.cresc("vc_trem", "Eb2", E_QUEM, MASCARA1 - E_QUEM + 1.0, 0.02, 0.20, pan=-0.2)
    o.cresc("cb", "D1", CORREU - 0.3, COSTAS_FIM - CORREU + 0.4, 0.08, 0.24, pan=-0.1)
    o.cresc("vc_trem", "D2", CHEGOU, COSTAS_FIM - CHEGOU + 0.4, 0.02, 0.16, pan=-0.3)
    o.cresc("cb", "D1", VIROU, DELA_FIM - VIROU, 0.04, 0.16, pan=-0.1)
    o.cresc("vc", "Eb2", MASCARA2 - 0.2, DELA_FIM - MASCARA2 + 0.2, 0.0, 0.08, pan=0.2)
    o.cresc("cb", "D1", SUSTO, DUR - SUSTO, 0.26, 0.10, pan=-0.1)

    # abertura fria: nota grave e o tema no koto, uma oitava abaixo, aparado
    ab = Mix(DUR)
    ab.por(koto(hz("D2"), 0.20, dur=7.0, sawari=0.0), 0.1, pan=-0.1)
    t = frase_koto(ab, AVISO_FIM - 1.6, MIYAKO, vel=0.15, oitava=-1, motivo=[5, 6, 5, 3, 2, 3])
    corte = int(min(DUR, t + 4.0) * SR)
    quente = sosfilt(butter(2, 1600, fs=SR, output="sos"), ab.y[:corte], axis=0)
    quente = sosfilt(butter(1, 90, "hp", fs=SR, output="sos"), quente, axis=0)
    M.y[:corte] += (quente * 1.25).astype(np.float32)

    # a volta da escola: a flauta, longe
    frase_flauta(M, AVISO_FIM + 1.2, MIYAKO, vel=0.08, motivo=[5, 6, 5, 3])

    # "Na esquina, uma mulher alta…": o rin, frio
    M.por(rin(hz("D5"), 0.035), ESQUINA + 0.3, pan=0.4)

    # "…eu sou bonita?": shakuhachi soprado e gongo grave baixo
    M.por(K.shakuhachi(hz("A4"), 2.4, vel=0.10), BONITA1 - 0.3, pan=0.15)
    o.golpe("gongo", BONITA1 + 1.2, vel=0.26, transp=-12)

    # "…não volta para casa.": um golpe surdo de tímpano
    o.golpe("timp", CASA_FIM - 0.1, vel=0.32, k=2, transp=-9)

    # "…vê ela tirar a máscara.": gongo e biwa graves (o rosto dela aparece)
    o.golpe("gongo", MASCARA1 + 0.35, vel=0.42, k=1, transp=-12)
    M.por(koto(hz("D2"), 0.18, dur=4.0, sawari=0.9), MASCARA1 + 0.37, pan=0.0)

    # "O menino lembrou do que a avó dizia.": o tema volta quente no koto
    frase_koto(M, MENINO + 0.6, MIYAKO, vel=0.11, motivo=[3, 5, 6, 7, 6, 5])
    # "…mais ou menos.": uma nota no ar, suspensa
    M.por(rin(hz("A5"), 0.025), MAIS_OU_MENOS + 0.6, pan=-0.3)

    # "E ele correu.": o coração no tímpano abafado, acelerando até a cozinha
    tb, iv, i = CORREU + 0.1, 0.95, 0
    while tb < COSTAS_FIM - 0.3:
        for dt, v in ((0.0, 1.0), (0.2, 0.55)):
            o.golpe("timp", tb + dt, vel=(0.12 + 0.016 * i) * v, k=i, transp=-7)
        tb += iv
        iv = max(0.58, iv * 0.92)
        i += 1

    # "Ela se virou. Estava de máscara.": o rin de novo, o mesmo da esquina
    M.por(rin(hz("D5"), 0.03), MASCARA2 + 0.2, pan=0.4)

    # o susto: gongo grave + tímpano + biwa
    o.golpe("gongo", SUSTO, vel=0.62, transp=-12)
    o.golpe("timp", SUSTO, vel=0.48, k=3, transp=-9)
    M.por(koto(hz("D2"), 0.24, dur=8.0, sawari=0.9), SUSTO + 0.02, pan=0.0)
    M.por(rin(hz("Eb6"), 0.02), SUSTO + 1.4, pan=-0.4)

    tmp = Path("/tmp/claude-0/outros/kuchisake-shorts/_orq.wav")
    tmp.parent.mkdir(parents=True, exist_ok=True)
    o.salvar(str(tmp), rev=0.45, corte=DUR)
    orq, _ = sf.read(str(tmp), always_2d=True)
    tmp.unlink()

    ir_n = int(3.8 * SR)
    tt = np.arange(ir_n) / SR
    ir = K.rng.standard_normal((ir_n, 2)).astype(np.float32) * np.exp(-tt / 1.0)[:, None]
    ir = sosfilt(butter(2, 3200, fs=SR, output="sos"), ir, axis=0)
    ir /= np.sqrt((ir ** 2).sum(0))
    mol = np.stack([fftconvolve(M.y[:, c], ir[:, c])[:M.n] for c in range(2)], 1)
    musica = M.y * 0.85 + mol * 0.55 + orq[:M.n] * 0.62

    gc, gm = (0, 1) if os.environ.get("SO_MUSICA") else (1, 0) if os.environ.get("SO_CAMA") else (1, 1)
    y = amaciar(cama, 9.0) * 0.45 * gc + amaciar(musica, 20.0) * 1.1 * gm
    if gc == 0 or gm == 0:
        return y.astype(np.float32)
    # "de costas… Ela se virou… Eu sou bonita?": tudo baixa devagar (sem cortar) e volta com o golpe
    t = np.arange(M.n) / SR
    g = np.interp(t, [0, COSTAS_FIM, COSTAS_FIM + 0.6, SUSTO - 0.08, SUSTO + 0.04, DUR],
                  [1, 1, 0.38, 0.38, 1, 1])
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


def mixar(trilha, narracao):
    n = len(trilha)
    vz = np.zeros(n)
    nar = voz(narracao)[:n]
    vz[:len(nar)] += nar
    nivel = np.convolve(np.abs(vz), np.ones(int(0.3 * SR)) / (0.3 * SR), "same")
    presenca = np.clip(nivel / (nivel.max() * 0.25), 0, 1)
    mix = vz[:, None] * 0.9 + trilha * 0.40 * (1 - 0.4 * presenca)[:, None]
    return mix / (np.abs(mix).max() + 1e-9) * 0.93


def main():
    narracao, saida = sys.argv[1:3]
    os.makedirs(saida, exist_ok=True)
    trilha = compor()
    sf.write(f"{saida}/trilha_contos_pesada.wav", trilha, SR, subtype="PCM_16")
    tmp = f"{saida}/_mix.wav"
    sf.write(tmp, mixar(trilha, narracao), SR, subtype="PCM_16")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-af", "loudnorm=I=-14:TP=-1.5:LRA=11",
                    "-ar", str(SR), f"{saida}/narracao_com_trilha_contos.wav"], check=True)
    os.remove(tmp)
    print("ok", len(trilha) / SR, "s")


if __name__ == "__main__":
    main()
