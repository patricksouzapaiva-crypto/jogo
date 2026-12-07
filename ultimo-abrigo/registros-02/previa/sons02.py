"""Som das PASSADAS do #2 (pedido de 07/12: o vídeo inteiro não pode ficar no vazio). Tudo sintetizado aqui.
Cada passada ganha (1) um AMBIENTE que combina com a cena (moto na avenida, rua à noite, casa, porão, quarto com babá
eletrônica) e (2) o leito da série que vai SUBINDO devagar até o momento em que a coisa aparece ("pico") e depois
fica baixo e tenso. Sem pancada no susto: a subida só respira e desce."""
import numpy as np
from sons import SR, tt, lp, hp, bp, ruido, env, norm, leito, vidro, RNG


def grilos(d, dens=1.0):
    x = np.zeros(int(d * SR))
    for _ in range(int(d * 2.2 * dens)):
        f = RNG.uniform(3800, 5200); p = int(RNG.uniform(0, d) * SR); n = int(RNG.uniform(0.25, 0.6) * SR)
        s = np.arange(n) / SR; am = (np.sin(2 * np.pi * RNG.uniform(22, 32) * s) > 0.2).astype(float)
        c = np.sin(2 * np.pi * f * s) * am * env(n, 0.03, 0.08) * RNG.uniform(0.2, 1)
        x[p:p + n] += c[:max(0, len(x) - p)]
    return lp(x, 7000) * 0.5


def moto(d):
    """motor de baixa cilindrada em marcha constante, vento no microfone, ronco do asfalto"""
    t = tt(d); rpm = 38 * (1 + 0.04 * np.sin(2 * np.pi * 0.21 * t) + 0.02 * np.sin(2 * np.pi * 1.7 * t))
    ph = 2 * np.pi * np.cumsum(rpm) / SR
    mot = sum(np.sign(np.sin(k * ph)) / k ** 1.3 for k in range(1, 7))
    mot = lp(mot, 900) * (0.85 + 0.15 * np.sin(ph * 0.5))
    vento = hp(lp(ruido(d), 2500), 120) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 0.37 * t)))
    asfalto = lp(ruido(d), 250)
    return norm(mot) * 0.5 + norm(vento) * 0.35 + norm(asfalto) * 0.3 + grilos(d, 0.6) * 0.15


def rua(d):
    t = tt(d); trafego = lp(ruido(d), 160) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.05 * t))
    return norm(grilos(d, 1.4)) * 0.45 + norm(trafego) * 0.35 + norm(hp(lp(ruido(d), 1200), 200)) * 0.06


def casa(d):
    t = tt(d); geladeira = sum(np.sin(2 * np.pi * 60 * k * t) / k for k in (1, 2, 3)) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.1 * t))
    return norm(lp(ruido(d), 300)) * 0.4 + norm(geladeira) * 0.12


def porao(d):
    x = norm(lp(ruido(d), 120)) * 0.5
    for st in np.arange(1.3, d, 2.9):                                  # gota d'água, macia
        n = int(0.25 * SR); s = np.arange(n) / SR; f = 1400 - 900 * s
        g = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-s * 30) * 0.18; p = int((st + RNG.uniform(-0.4, 0.4)) * SR)
        if 0 <= p < len(x): x[p:p + n] += g[:len(x) - p]
    return x


def quarto(d):
    t = tt(d); hum = sum(np.sin(2 * np.pi * 50 * k * t) / k ** 1.5 for k in (1, 3, 5))
    chiado = bp(ruido(d), 1500, 6000) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.6 * t))
    return norm(chiado) * 0.25 + norm(hum) * 0.1 + norm(lp(ruido(d), 200)) * 0.3


AMB = dict(moto=moto, rua=rua, casa=casa, porao=porao, quarto=quarto)


def passada_som(d, amb, pico, g_amb=0.8, g_leito=1.0):
    t = tt(d); pico = max(1.0, min(pico, d))
    sobe = np.clip(t / pico, 0, 1) ** 1.6
    curva = np.where(t <= pico, 0.45 + 0.55 * sobe, 1 - 0.35 * np.clip((t - pico) / 1.5, 0, 1))
    tensao = vidro(d) * np.where(t <= pico, sobe, np.clip(1 - (t - pico) / 2.0, 0.4, 1))
    x = norm(leito(d)) * curva * g_leito + norm(tensao) * 0.12 + norm(AMB[amb](d)) * g_amb
    return x * env(len(t), 0.4, 0.6)
