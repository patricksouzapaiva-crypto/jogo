"""Trilha do short da Hasshaku-sama no estilo dos CONTOS DO ABRIGO, um pouco mais pesada
(a mesma receita aprovada no short da Rokurokubi: outros/rokurokubi-narracao/trilha_contos_pesada.py).

Usa (só leitura) o motor da trilha dos contos: video/episodios/contos01-kaidan/trilha_kaidan.py.
Chuva + o interior do Japão à noite, bordão grave de contrabaixo/violoncelo, koto com o tema em miyako-bushi
(abertura quente, sem sawari), shakuhachi respondendo, coração no tímpano abafado, gongo grave nos dois golpes.
Sem silêncio seco e sem nada com cara de "falha" (pedido do usuário, 12/12): onde a história prende o fôlego,
a chuva e a música só baixam e voltam.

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
from trilha_kaidan import MIYAKO, SR, Mix, amaciar, chuva, frase_flauta, frase_koto, hz, koto, leito, rin  # noqa: E402

K.rng = np.random.default_rng(808)   # 8 shaku
DUR = 41.0

# tempos da narração (Whisper, narracao.wav Enceladus 38,3 s)
PO = [0.68, 1.38, 2.06]
OLHOU_FIM = 8.70
CHAPEU = 11.42
SEM_COR = 14.12
TRANCARAM = 15.06
ORDEM = 17.86
UMA_DA_MANHA = 21.42
BATERAM = 22.60
PODE_SAIR_FIM = 26.12
SAL_PRETO = 27.26
PRETO_FIM = 28.22
DE_MANHA = 28.94
DEZ_ANOS = 31.74
JUSTO = 35.78
FIM_VOZ = 38.10


def compor():
    M = Mix(DUR)
    o = K.Orquestra(DUR + 5)

    # cama: chuva + o campo à noite (arrozal e mata)
    cama = chuva(DUR) * 0.40 + leito(["ep10_arrozal_noite", "ep09_mata_noite"], DUR) * 0.45 * 0.6

    # bordão pesado em ré
    o.cresc("cb", "D1", 0.0, 14.0, 0.05, 0.16, pan=-0.1)
    o.cresc("vc", "D2", 2.5, 12.0, 0.03, 0.09, pan=-0.25)
    o.cresc("cb", "D1", 13.5, UMA_DA_MANHA - 13.5 + 1.0, 0.10, 0.18, pan=-0.1)
    o.cresc("cb", "D1", UMA_DA_MANHA, PODE_SAIR_FIM - UMA_DA_MANHA + 0.6, 0.16, 0.28, pan=-0.1)
    o.cresc("vc_trem", "D2", BATERAM - 0.5, PODE_SAIR_FIM - BATERAM + 1.0, 0.02, 0.22, pan=-0.3)
    o.cresc("vla_trem", "A2", 24.0, PODE_SAIR_FIM - 24.0 + 0.6, 0.0, 0.12, pan=0.3)
    o.cresc("vc", "Eb2", 24.6, PODE_SAIR_FIM - 24.6 + 0.5, 0.0, 0.07, pan=0.2)    # meio-tom: o desconforto
    o.cresc("cb", "D1", PRETO_FIM, 9.0, 0.22, 0.10, pan=-0.1)
    o.cresc("vc", "D2", PRETO_FIM + 2.0, 8.0, 0.06, 0.03, pan=-0.2)
    o.cresc("cb", "D1", DEZ_ANOS + 1.0, DUR - DEZ_ANOS - 1.0, 0.08, 0.22, pan=-0.1)

    # abertura quente (sem sawari, agudos aparados): nota grave e o tema no koto, uma oitava abaixo
    ab = Mix(DUR)
    ab.por(koto(hz("D2"), 0.20, dur=7.0, sawari=0.0), 0.1, pan=-0.1)
    t = frase_koto(ab, 2.6, MIYAKO, vel=0.15, oitava=-1, motivo=[5, 6, 5, 3, 2, 3])   # entra depois do "pô… pô… pô"
    corte = int(min(DUR, t + 4.0) * SR)
    quente = sosfilt(butter(2, 1600, fs=SR, output="sos"), ab.y[:corte], axis=0)
    quente = sosfilt(butter(1, 90, "hp", fs=SR, output="sos"), quente, axis=0)
    M.y[:corte] += (quente * 1.25).astype(np.float32)

    # "…olhou.": o shakuhachi responde, longo
    frase_flauta(M, OLHOU_FIM + 0.2, MIYAKO, vel=0.11, motivo=[5, 6, 5, 3])

    # "O avô ficou sem cor": um gongo bem grave e baixo, longe
    o.golpe("gongo", SEM_COR + 0.1, vel=0.22, transp=-12)

    # "Trancaram o garoto… sal nos quatro cantos": o koto lembra o tema, baixinho
    frase_koto(M, TRANCARAM + 0.6, MIYAKO, vel=0.10, motivo=[3, 5, 6, 7, 6, 5])

    # depois da uma da manhã: o coração no tímpano abafado, acelerando até "Pode sair"
    tb, iv, i = UMA_DA_MANHA - 0.1, 1.4, 0
    while tb < PODE_SAIR_FIM:
        for dt, v in ((0.0, 1.0), (0.22, 0.55)):
            o.golpe("timp", tb + dt, vel=(0.10 + 0.016 * i) * v, k=i, transp=-7)
        tb += iv
        iv = max(0.62, iv * 0.92)
        i += 1

    # "Uma voz igual à do avô… Pode sair.": a flauta entra de baixo (meri), longa
    M.por(K.shakuhachi(hz("A4"), PODE_SAIR_FIM - 23.8 + 0.4, vel=0.12), 23.8, pan=0.15)

    # "O sal ficou preto." (dito com tudo baixo) e o golpe logo depois: gongo grave + tímpano + biwa
    o.golpe("gongo", PRETO_FIM + 0.03, vel=0.55, transp=-12)
    o.golpe("timp", PRETO_FIM + 0.03, vel=0.45, k=3, transp=-9)
    M.por(koto(hz("D2"), 0.22, dur=8.0, sawari=0.9), PRETO_FIM + 0.05, pan=0.0)

    # "De manhã, o avô jurou…": a flauta sozinha, baixa
    frase_flauta(M, DE_MANHA + 0.4, MIYAKO, vel=0.08, motivo=[3, 2, 3])

    # "Dez anos depois…": o tema volta no koto
    frase_koto(M, DEZ_ANOS + 0.2, MIYAKO, vel=0.12, motivo=[5, 6, 5, 3, 2, 3])
    M.por(rin(hz("D5"), 0.03), JUSTO - 0.3, pan=0.4)

    # depois de "…a casa dele.": gongo grave, tímpano, biwa e o rin longe
    o.golpe("gongo", FIM_VOZ + 0.15, vel=0.7, k=1, transp=-12)
    o.golpe("timp", FIM_VOZ + 0.15, vel=0.5, k=5, transp=-10)
    M.por(koto(hz("D2"), 0.24, dur=6.0, sawari=0.9), FIM_VOZ + 0.17, pan=-0.1)
    M.por(rin(hz("A5"), 0.03), FIM_VOZ + 1.6, pan=-0.4)

    tmp = Path("/tmp/claude-0/outros/hasshaku-narracao/_orq.wav")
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
    # "Pode sair… O sal ficou preto": tudo baixa devagar (sem cortar) e volta com o golpe
    t = np.arange(M.n) / SR
    g = np.interp(t, [0, PODE_SAIR_FIM, PODE_SAIR_FIM + 0.6, PRETO_FIM - 0.2, PRETO_FIM + 0.03, DUR],
                  [1, 1, 0.40, 0.40, 1, 1])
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
