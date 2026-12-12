"""Trilha sinistra para o short do Hasshaku-sama, feita só com instrumentos reais.

Samples gravados (VCSL e VSCO-2, licença CC0) são mudados de tom, esticados,
postos em camadas e sincronizados com as palavras da narração (Enceladus).
Nada é gerado por IA; não tem custo.

Uso:
  python3 trilha_sinistra.py NARRACAO.wav PASTA_SAIDA

Saídas: trilha.wav (só música) e narracao_com_trilha.wav (prévia mixada).
"""
import os
import sys

import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, resample_poly, sosfilt

SR = 44100
DUR = 42.0
VCSL = os.path.expanduser("~/.cache/vcsl")
VSCO = os.path.expanduser("~/.cache/vsco")
rng = np.random.default_rng(8)  # 8 shaku

# Tempos das palavras (Whisper, narracao.wav Enceladus 38,3 s)
PO = [0.68, 1.38, 2.06]          # "pô, pô, pô"
OLHOU = 7.94
CHAPEU = 11.42
SEM_COR = 14.12
ORDEM = 17.86
BATERAM = 22.60
PODE_SAIR_FIM = 26.12
SAL_PRETO = 27.26
PRETO_FIM = 28.22               # o impacto vem logo depois da frase, que fica no silêncio
DEZ_ANOS = 31.74
JUSTO = 35.78
FIM_VOZ = 38.10


# ---------------------------------------------------------------- utilidades
def carregar(caminho):
    a, sr = sf.read(caminho, always_2d=True)
    a = a.mean(1)
    if sr != SR:
        a = resample_poly(a, SR, sr)
    return a / (np.abs(a).max() + 1e-9)


def tom(a, semitons):
    """Muda o tom como uma fita (mais grave = mais lento)."""
    if semitons == 0:
        return a
    r = 2 ** (semitons / 12)
    n = int(len(a) / r)
    return np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a)


def somar(*partes):
    """Soma sons de durações diferentes: somar(a, 0.7, b, ...) ou somar(a, b)."""
    itens, g = [], 1.0
    for x in partes:
        if np.isscalar(x):
            g = x
        else:
            itens.append(x * g)
            g = 1.0
    out = np.zeros(max(len(x) for x in itens))
    for x in itens:
        out[:len(x)] += x
    return out


def filtro(a, tipo, f, ordem=2):
    sos = butter(ordem, f, btype=tipo, fs=SR, output="sos")
    return sosfilt(sos, a)


def sustentar(a, dur, grao=1.6, ini=0.25, fim=0.75):
    """Estica um sample sustentado em grãos sobrepostos (som contínuo)."""
    corpo = a[int(len(a) * ini):int(len(a) * fim)]
    g = min(int(grao * SR), len(corpo) - 1)
    passo = g // 2
    n = int(dur * SR)
    out = np.zeros(n + g)
    jan = np.hanning(g)
    for p in range(0, n, passo):
        o = rng.integers(0, len(corpo) - g)
        out[p:p + g] += corpo[o:o + g] * jan
    return out[:n]


def envelope(n, pontos):
    """pontos = [(tempo_s, ganho), ...] interpolados."""
    t = np.arange(n) / SR
    ts, gs = zip(*pontos)
    return np.interp(t, ts, gs)


def eco(a, rt=3.5, mistura=0.35, brilho=3500):
    """Reverb de sala grande: ruído com decaimento exponencial."""
    n = int(rt * SR)
    t = np.arange(n) / SR
    ir = rng.standard_normal((2, n)) * np.exp(-6.9 * t / rt)
    ir = np.stack([filtro(c, "low", brilho) for c in ir])
    ir /= np.abs(ir).sum(1, keepdims=True) ** 0.5 * 30
    seco = a if a.ndim == 2 else np.stack([a, a])
    molhado = np.stack([fftconvolve(seco[i], ir[i])[:seco.shape[1]] for i in range(2)])
    molhado *= np.abs(seco).max() / (np.abs(molhado).max() + 1e-9)
    return seco * (1 - mistura) + molhado * mistura


class Mesa:
    def __init__(self):
        self.l = np.zeros(int(DUR * SR))
        self.r = np.zeros(int(DUR * SR))

    def por(self, a, t, ganho=1.0, pan=0.0):
        i = int(t * SR)
        if i >= len(self.l):
            return
        a = a[:len(self.l) - i] * ganho
        f = min(int(0.006 * SR), len(a) // 2)  # micro-fades contra estalos
        a[:f] *= np.linspace(0, 1, f)
        a[len(a) - f:] *= np.linspace(1, 0, f)
        self.l[i:i + len(a)] += a * np.sqrt((1 - pan) / 2)
        self.r[i:i + len(a)] += a * np.sqrt((1 + pan) / 2)


# ------------------------------------------------------------------ samples
def amostras():
    s = {}
    st = f"{VCSL}/Idiophones/Struck Idiophones"
    s["gongo"] = carregar(f"{st}/Gong 1/gong_f.wav")
    s["gongo_forte"] = carregar(f"{st}/Gong 1/gong_fff.wav")
    s["raspa"] = carregar(f"{st}/Gong 1/gong_scrape_mf.wav")
    s["sino"] = carregar(f"{st}/Hand Bells, Nepalese/HB_2.wav")
    s["sino2"] = carregar(f"{st}/Hand Bells, Nepalese/HB_3.wav")
    s["tubo"] = carregar(f"{st}/Tubular Bells 1/chimes_C3_f_rr1.wav")
    s["madeira"] = carregar(f"{st}/Slit Drum/" + sorted(os.listdir(f"{st}/Slit Drum"))[0])
    mb = f"{VCSL}/Membranophones/Struck Membranophones"
    s["timpano"] = carregar(f"{mb}/Timpani 1/Hit/Timpani1_Hit_v4_rr1_Sum.wav")
    s["bumbo"] = carregar(f"{mb}/Bass Drum 1/BDrumNew_hit_v5_rr1_Sum.wav")
    taca = f"{VCSL}/Idiophones/Friction Idiophones/Wine Glasses/Sustains/Slow"
    s["taca"] = carregar(f"{taca}/" + sorted(os.listdir(taca))[0])
    cb = f"{VSCO}/Strings/Solo Contrabass/SusNV"
    s["baixo"] = carregar(f"{cb}/BKCtbss_SusNV_E0_v3_rr1.wav")
    s["baixo_f"] = carregar(f"{cb}/BKCtbss_SusNV_F#0_v1_rr1.wav")
    s["cello_trem"] = carregar(f"{VSCO}/Strings/Cello Section/trem/trem_E1_v2_1.wav")
    vs = f"{VSCO}/Strings/Violin Section/susVib"
    s["vln_d5"] = carregar(f"{vs}/VlnEns_susVib_D5_v1.wav")
    s["vln_e4"] = carregar(f"{vs}/VlnEns_susVib_E4_v1.wav")
    s["vln_trem"] = carregar(f"{VSCO}/Strings/Violin Section/Trem/VlnEns_Trem_D5_v2.wav")
    s["vln_solo"] = carregar(f"{VSCO}/Strings/Solo Violin/Arco Vib/LLVln_ArcoVib_A6_p.wav")
    return s


# ------------------------------------------------------------------- compor
def compor(s):
    m = Mesa()
    n = len(m.l)

    # 1) Drone grave: contrabaixo E0 e F#0 descidos, mais um sopro de vento.
    drone = sustentar(tom(s["baixo"], -2), DUR) + 0.6 * sustentar(tom(s["baixo_f"], -3), DUR)
    vento = filtro(filtro(rng.standard_normal(n), "low", 420), "high", 70)
    vento *= 0.5 + 0.5 * np.sin(2 * np.pi * np.arange(n) / SR / 9.0) ** 2
    camada = filtro(drone, "low", 900) + 0.25 * vento / np.abs(vento).max()
    env = envelope(n, [(0, 0), (0.4, 0.55), (ORDEM, 0.6), (BATERAM, 0.85),
                       (PODE_SAIR_FIM, 1.0), (PODE_SAIR_FIM + 0.12, 0),
                       (PRETO_FIM, 0), (PRETO_FIM + 0.05, 0.9), (DEZ_ANOS, 0.55),
                       (JUSTO, 0.75), (FIM_VOZ, 0.9), (DUR - 2.5, 0.4), (DUR, 0)])
    m.por(camada * env, 0, 0.35, -0.1)
    m.por(filtro(drone, "low", 300) * env, 0.03, 0.2, 0.3)

    # 2) Cordas agudas em cluster (meio-tom de distância, levemente desafinadas).
    alto = (sustentar(s["vln_d5"], DUR) + 0.8 * sustentar(tom(s["vln_d5"], 1.15), DUR)
            + 0.5 * sustentar(tom(s["vln_e4"], 13.0), DUR))
    alto = filtro(alto, "high", 400)
    env = envelope(n, [(0, 0), (OLHOU, 0), (OLHOU + 3, 0.35), (SEM_COR, 0.5),
                       (ORDEM, 0.3), (BATERAM, 0.5), (PODE_SAIR_FIM - 0.3, 1.0),
                       (PODE_SAIR_FIM + 0.08, 0), (PRETO_FIM + 1.5, 0),
                       (DEZ_ANOS, 0.25), (JUSTO, 0.45), (FIM_VOZ, 0.8),
                       (FIM_VOZ + 0.1, 0), (DUR, 0)])
    m.por(alto * env, 0, 0.13, 0.35)
    solo = sustentar(tom(s["vln_solo"], 0.4), DUR) * env
    m.por(filtro(solo, "high", 900), 0.02, 0.05, -0.5)

    # 3) Taça de vidro: brilho fantasma quando aparece o chapéu branco.
    taca = sustentar(tom(s["taca"], -12), 9.0, grao=1.2)
    taca *= envelope(len(taca), [(0, 0), (2.5, 1), (6, 0.6), (9, 0)])
    m.por(taca, CHAPEU - 1.0, 0.12, 0.6)
    m.por(taca[::-1], DEZ_ANOS - 1.5, 0.08, -0.6)

    # 4) "pô... pô... pô": batidas graves e abafadas (bumbo + tímpano descidos).
    for i, t in enumerate(PO):
        golpe = filtro(somar(tom(s["bumbo"], -7), 0.7, tom(s["timpano"], -9)), "low", 180)
        m.por(golpe, t - 0.03, 0.55 + 0.1 * i, 0.0)

    # 5) "olhou": raspagem de gongo subindo até um sino.
    raspa = tom(s["raspa"], -5)
    subida = raspa[::-1][-int(3.0 * SR):]
    subida *= envelope(len(subida), [(0, 1), (2.75, 1), (3.0, 0)])
    m.por(subida, OLHOU - 2.4, 0.25, -0.3)
    m.por(tom(s["sino"], -3), OLHOU + 0.6, 0.35, 0.4)

    # 6) "sem cor": sino tubular grave.
    m.por(tom(s["tubo"], -12), SEM_COR - 0.05, 0.4, -0.2)

    # 7) Violoncelos em trêmulo a partir da "ordem".
    trem = sustentar(tom(s["cello_trem"], 0), DUR - ORDEM, grao=0.9)
    trem *= envelope(len(trem), [(0, 0), (3, 0.4), (BATERAM - ORDEM, 0.6),
                                 (PODE_SAIR_FIM - ORDEM, 1.0),
                                 (PODE_SAIR_FIM - ORDEM + 0.1, 0), (DUR, 0)])
    m.por(filtro(trem, "low", 2500), ORDEM, 0.22, -0.4)
    vtrem = sustentar(s["vln_trem"], PODE_SAIR_FIM - BATERAM + 0.1, grao=0.8)
    vtrem *= np.linspace(0, 1, len(vtrem)) ** 2
    m.por(vtrem, BATERAM, 0.12, 0.5)

    # 8) "bateram na janela": duas batidas de madeira secas.
    for t, p in [(BATERAM + 0.85, -0.6), (BATERAM + 1.15, -0.55)]:
        m.por(filtro(tom(s["madeira"], -5), "low", 1800), t, 0.4, p)

    # 9) Silêncio em "pode sair... o sal ficou preto", impacto logo depois.
    impacto = somar(tom(s["gongo_forte"], -7), 0.9, tom(s["bumbo"], -10),
                    0.6, tom(s["timpano"], -12))
    m.por(impacto, PRETO_FIM - 0.04, 0.9, 0.0)
    m.por(tom(s["sino2"], -8), PRETO_FIM + 0.02, 0.25, 0.3)

    # 10) Sinos distantes enquanto o conto termina.
    m.por(tom(s["sino"], -10), DEZ_ANOS, 0.18, -0.5)
    m.por(tom(s["tubo"], -13), JUSTO, 0.3, 0.4)

    # 11) Golpe final depois da última palavra, deixando soar.
    final = somar(tom(s["gongo"], -9), 0.8, tom(s["timpano"], -12), 0.5, tom(s["tubo"], -24))
    m.por(final, FIM_VOZ + 0.15, 0.85, 0.0)

    mix = np.stack([m.l, m.r])
    mix = eco(mix, rt=4.0, mistura=0.4)
    mix = np.stack([filtro(c, "high", 28) for c in mix])
    # silêncio de verdade (até o eco) entre "pode sair" e "o sal ficou preto"
    mix *= envelope(n, [(0, 1), (PODE_SAIR_FIM + 0.05, 1), (PODE_SAIR_FIM + 0.35, 0.03),
                        (PRETO_FIM - 0.06, 0.03), (PRETO_FIM - 0.04, 1),
                        (DUR - 1.5, 1), (DUR, 0)])
    mix /= np.abs(mix).max() + 1e-9
    return mix * 0.89  # pico perto de -1 dB


def mixar(trilha, narracao_path):
    voz, sr = sf.read(narracao_path, always_2d=True)
    voz = voz.mean(1)
    if sr != SR:
        voz = resample_poly(voz, SR, sr)
    voz /= np.abs(voz).max() + 1e-9
    n = trilha.shape[1]
    voz = np.pad(voz, (0, max(0, n - len(voz))))[:n]
    # abaixa a trilha (~5 dB) enquanto a voz fala
    nivel = np.convolve(np.abs(voz), np.ones(int(0.25 * SR)) / (0.25 * SR), "same")
    presenca = np.clip(nivel / (nivel.max() * 0.25), 0, 1)
    abaixar = 1 - 0.45 * presenca
    mix = voz * 0.9 + trilha * 0.32 * abaixar
    return mix / (np.abs(mix).max() + 1e-9) * 0.93


def main():
    narracao, saida = sys.argv[1], sys.argv[2]
    os.makedirs(saida, exist_ok=True)
    trilha = compor(amostras())
    sf.write(f"{saida}/trilha.wav", trilha.T, SR, subtype="PCM_16")
    sf.write(f"{saida}/narracao_com_trilha.wav", mixar(trilha, narracao).T, SR,
             subtype="PCM_16")
    print("ok", trilha.shape[1] / SR, "s")


if __name__ == "__main__":
    main()
