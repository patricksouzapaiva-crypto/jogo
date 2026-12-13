"""Trilha do short da Yuki-onna no estilo dos CONTOS DO ABRIGO, um pouco mais pesada
(a mesma receita aprovada nos shorts da Rokurokubi e da Hasshaku-sama).

Usa (só leitura) o motor da trilha dos contos: video/episodios/contos01-kaidan/trilha_kaidan.py.
Nevasca e vento nos pinheiros, bordão grave, koto com o tema em miyako-bushi, shakuhachi soprado no "sopro",
coração no tímpano abafado na noite de inverno, gongo depois do "Era eu" e sininhos subindo no "virou neve".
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
from trilha_kaidan import MIYAKO, SR, Mix, amaciar, chuva, frase_flauta, frase_koto, hz, koto, leito, rin  # noqa: E402

K.rng = np.random.default_rng(1111)   # yuki
DUR = 47.0

# tempos da narração (Whisper, narracao.wav Enceladus + "Era eu" Aoede, 43,6 s)
NINGUEM_FIM = 4.30
CONTAM = 4.72
CABANA_FIM = 9.30
PORTA = 10.98
SOPROU = 13.88
CONGELOU = 15.82
SUSSURROU = 17.92
VOLTO_FIM = 22.60
UM_ANO = 23.40
NUNCA_ENVELHECEU = 31.36
NUMA_NOITE = 32.72
COSTURAR_FIM = 36.90
ERA = 37.86
ERA_FIM = 38.95
E_VIROU = 40.70
FIM_VOZ = 43.60


def compor():
    M = Mix(DUR)
    o = K.Orquestra(DUR + 5)

    # cama: a nevasca e o vento nos pinheiros (forte na montanha, quase some no ano feliz, volta no inverno)
    cama = leito(["ep11_nevasca", "ep11_vento_pinheiros"], DUR) * 0.62
    t_ = np.arange(cama.shape[0]) / SR
    cama *= np.interp(t_, [0, PORTA - 0.6, PORTA + 0.4, VOLTO_FIM, UM_ANO + 1.0, NUNCA_ENVELHECEU, NUMA_NOITE + 0.5, DUR],
                      [0.85, 0.85, 1.25, 1.0, 0.30, 0.30, 0.80, 0.95])[:, None]

    # bordão grave em ré
    o.cresc("cb", "D1", 0.0, 12.0, 0.05, 0.15, pan=-0.1)
    o.cresc("vc", "D2", 2.5, 10.0, 0.03, 0.08, pan=-0.25)
    o.cresc("cb", "D1", PORTA - 0.5, VOLTO_FIM - PORTA + 1.5, 0.12, 0.24, pan=-0.1)
    o.cresc("vc_trem", "D2", SOPROU - 0.3, CONGELOU - SOPROU + 1.5, 0.02, 0.18, pan=-0.3)
    o.cresc("vla_trem", "A2", SUSSURROU, VOLTO_FIM - SUSSURROU + 0.6, 0.0, 0.10, pan=0.3)
    o.cresc("vc", "Eb2", 19.5, VOLTO_FIM - 19.5 + 0.5, 0.0, 0.06, pan=0.2)       # meio-tom: a ameaça
    o.cresc("cb", "D1", NUMA_NOITE - 0.5, COSTURAR_FIM - NUMA_NOITE + 1.0, 0.08, 0.24, pan=-0.1)
    o.cresc("vc_trem", "D2", 34.0, COSTURAR_FIM - 34.0 + 0.6, 0.02, 0.18, pan=-0.3)
    o.cresc("cb", "D1", ERA_FIM, DUR - ERA_FIM, 0.24, 0.10, pan=-0.1)

    # abertura fria: nota grave e o tema no koto, uma oitava abaixo, aparado
    ab = Mix(DUR)
    ab.por(koto(hz("D2"), 0.20, dur=7.0, sawari=0.0), 0.1, pan=-0.1)
    t = frase_koto(ab, NINGUEM_FIM - 1.4, MIYAKO, vel=0.15, oitava=-1, motivo=[5, 6, 5, 3, 2, 3])
    corte = int(min(DUR, t + 4.0) * SR)
    quente = sosfilt(butter(2, 1600, fs=SR, output="sos"), ab.y[:corte], axis=0)
    quente = sosfilt(butter(1, 90, "hp", fs=SR, output="sos"), quente, axis=0)
    M.y[:corte] += (quente * 1.25).astype(np.float32)

    # a cabana: a flauta responde, longe
    frase_flauta(M, CABANA_FIM + 0.1, MIYAKO, vel=0.09, motivo=[5, 6, 5, 3])

    # "a porta abriu sozinha": o rin, frio
    M.por(rin(hz("D5"), 0.035), PORTA + 0.4, pan=0.4)

    # o sopro: shakuhachi longo e soprado; "…e ele congelou": gongo grave e baixo
    M.por(K.shakuhachi(hz("A4"), CONGELOU - SOPROU + 0.4, vel=0.11), SOPROU, pan=0.15)
    o.golpe("gongo", CONGELOU + 0.5, vel=0.30, transp=-12)

    # "Se contar o que viu… eu volto.": um golpe surdo de tímpano
    o.golpe("timp", VOLTO_FIM - 0.2, vel=0.30, k=2, transp=-9)

    # "Um ano depois…": o tema volta quente no koto (o casamento, os filhos)
    frase_koto(M, UM_ANO + 0.4, MIYAKO, vel=0.12, motivo=[3, 5, 6, 7, 6, 5])
    frase_koto(M, 28.4, MIYAKO, vel=0.10, motivo=[5, 6, 5, 3, 2, 3])
    # "…e ela nunca envelheceu.": uma nota errada, longa, no violoncelo
    o.cresc("vc", "Eb2", NUNCA_ENVELHECEU - 0.2, 2.2, 0.0, 0.07, pan=0.2)

    # "Numa noite de inverno…": o coração no tímpano abafado, acelerando até "costurar"
    tb, iv, i = NUMA_NOITE + 0.2, 1.3, 0
    while tb < COSTURAR_FIM:
        for dt, v in ((0.0, 1.0), (0.22, 0.55)):
            o.golpe("timp", tb + dt, vel=(0.10 + 0.018 * i) * v, k=i, transp=-7)
        tb += iv
        iv = max(0.62, iv * 0.90)
        i += 1

    # depois de "Era eu.": gongo grave + tímpano + biwa
    o.golpe("gongo", ERA_FIM + 0.05, vel=0.6, transp=-12)
    o.golpe("timp", ERA_FIM + 0.05, vel=0.45, k=3, transp=-9)
    M.por(koto(hz("D2"), 0.22, dur=8.0, sawari=0.9), ERA_FIM + 0.07, pan=0.0)

    # "E virou neve…": sininhos subindo, como flocos
    for k, (nota, dt, pn) in enumerate([("D5", 0.0, -0.4), ("A5", 0.5, 0.3), ("D6", 1.1, -0.2), ("Eb6", 1.8, 0.4)]):
        M.por(rin(hz(nota), 0.022 - 0.003 * k), E_VIROU + dt, pan=pn)

    # o fim: gongo grave, longe
    o.golpe("gongo", FIM_VOZ + 0.2, vel=0.55, k=1, transp=-12)
    M.por(rin(hz("A5"), 0.03), FIM_VOZ + 1.6, pan=-0.4)

    tmp = Path("/tmp/claude-0/outros/yukionna-shorts/_orq.wav")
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
    # "Ela parou de costurar… Era eu.": tudo baixa devagar (sem cortar) e volta com o golpe
    t = np.arange(M.n) / SR
    g = np.interp(t, [0, COSTURAR_FIM, COSTURAR_FIM + 0.6, ERA_FIM - 0.1, ERA_FIM + 0.05, DUR],
                  [1, 1, 0.35, 0.35, 1, 1])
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
