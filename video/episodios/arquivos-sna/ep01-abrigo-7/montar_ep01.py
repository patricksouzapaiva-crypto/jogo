"""Montagem da Fita 01 — Abrigo 7. Lê as falas cortadas (cortes_ep01.py) e as imagens (previas/.../img), monta a
linha do tempo do roteiro, sintetiza todo o som (regras de ../SOM.md) e renderiza o vídeo.
Falas que ainda não foram gravadas entram como espaço com legenda "(voz pendente)".
Uso: python3 montar_ep01.py [previa|final]   (prévia = 1280x720 leve; final = 1920x1080)"""
import json, os, subprocess, sys, shutil
import numpy as np, soundfile as sf
from pathlib import Path
from scipy import signal as S
from concurrent.futures import ThreadPoolExecutor

MODO = sys.argv[1] if len(sys.argv) > 1 else "previa"
RAIZ = Path(__file__).resolve().parents[4]; EP = RAIZ / "previas/arquivos_sna/ep01"
FALAS = EP / "falas"; IMG = EP / "img"; TMP = EP / "tmp"; TMP.mkdir(exist_ok=True)
META = json.loads((FALAS / "falas.json").read_text())
SR = 48000; rng = np.random.default_rng(14)

# ── texto de cada fala (legenda) ───────────────────────────────────────────────────────────────────
TXT = {
 "s_abre1": "Serviço Nacional de Abrigos.", "s_abre2": "Este material é de distribuição pública.", "s_abre3": "Assista até o fim. E aprenda a regra.",
 "s_noite1": "Na noite de nove de novembro de 1977, em cento e doze municípios brasileiros,\nao mesmo tempo, a população foi atacada.",
 "s_noite2": "Não houve declaração. Não houve motivo.", "s_noite3": "O Serviço chama esse episódio de a Noite das Águas.",
 "s_agres1": "Os agressores não eram estrangeiros. Eram conhecidos.",
 "s_agres2": "A população brasileira já os conhecia por nome.\nConhecia o lugar onde aparecem, a hora… e a regra.",
 "s_regras": "Não durma de barriga cheia. Não responda quando chamarem seu nome no mato.\nNão entre na mata sem pedir licença.",
 "s_folc1": "O cidadão chama isso de folclore.", "s_folc2": "O Serviço chama de ocorrência.",
 "s_sinais1": "Nos meses anteriores, em várias regiões,\nforam registrados sinais de ataque iminente.",
 "s_sinais2": "Fumo espalhado na porta das casas. Rastros em círculo em volta dos acampamentos.\nAnimais mortos nas cercas.",
 "s_sinais3": "Os sinais foram ignorados.",
 "s_cont1": "O Serviço Nacional de Abrigos, criado em 1971 para o estudo do folclore,\nassumiu naquela noite a contenção das ocorrências.",
 "s_cont2": "Nenhuma arma convencional produziu efeito.", "s_cont3": "O que produziu efeito… foi a regra.",
 "s_ab7a": "O Abrigo 7 entrou em operação em 1978, na Serra do Roncador, Mato Grosso.", "s_ab7b": "Quatro níveis abaixo do solo. Quarenta e uma celas.",
 "s_celas1": "As celas do Abrigo 7 não são fechadas apenas com aço.",
 "s_celas2": "Cada cela tem um alto-falante. Cada alto-falante toca, vinte e quatro horas por dia,\no procedimento de contenção daquela ocorrência, gravado por moradores da região de origem.",
 "s_celas3": "Enquanto o procedimento toca, a ocorrência permanece.",
 "s_instr0": "Instrução de serviço número quatro, para o vigia noturno.",
 "s_instr1": "Um. A cada hora, percorrer os quatro níveis e confirmar que todas as fitas estão tocando.\nEsta é a contagem.",
 "s_instr2": "Dois. Se uma fita parar, recomeçar do início. Nunca do meio.", "s_instr3": "Três. Não ouvir as fitas com atenção.",
 "s_vald1": "O vigia noturno da noite de catorze de março de 1985 chamava-se Valdir.", "s_vald2": "Trabalhava no Abrigo 7 havia sete anos.",
 "s_vald3": "A gravadora de rolo da guarita registrava o canal de rádio e o microfone da mesa de som.", "s_vald4": "O que segue é essa fita.",
 "loc": "Interrompemos a nossa programação. O presidente eleito foi internado esta noite em Brasília,\nna véspera da posse. A cerimônia de amanhã está mantida.",
 "v_r1": "Central, guarita quatro. Contagem das dez e meia, quarenta e uma tocando.", "v_r2": "Central, a luz do nível quatro tá piscando de novo.",
 "v_r3": "… Central?", "v_r4": "Sete anos ouvindo velho falar sozinho. A gente não devia ouvir. Mas ouve.\nA do nível dois, a velha da Pisadeira… essa eu sei de cor.",
 "v_r5": "Central, caiu a energia. O gerador não entrou.\nCentral, as fitas pararam. Todas.", "v_r6": "… Central?",
 "v_r7": "Recomeçar do início. Nunca do meio.\nNão tem fita… não tem fita pra recomeçar.",
 "a_1": "Atenção. Nível quatro. Dirigir-se ao ponto de contagem.", "a_2": "Atenção. Nível quatro. Dirigir-se ao ponto de contagem.",
 "p_n2": "Atenção, nível dois.", "p_pis1": "Boa noite, senhora do telhado.", "p_pis2": "Aqui ninguém comeu do que não era seu.",
 "p_pis3": "Aqui ninguém deita de barriga cheia.", "p_pis4": "A senhora pode ir embora, que esta casa cumpre.", "p_func": "… Funcionou.",
 "p_cap0": "Nível três. Nível três, cela… cela catorze. Essa é do Maranhão.", "p_cap1": "Com licença, seu… com licença.\nA gente… a gente não esqueceu de… do…",
 "p_cap2": "… eu não lembro o resto. Era o velho que sabia. Era o velho que sabia o resto.",
 "p_uma": "Uma aberta. Uma. Calma. Calma, Valdir. Uma.", "p_ipu0": "Nível três, cela vinte. Essa tá escrita. Essa tem livro.",
 "p_ipu1": "“… saiu do mar um monstro marinho… que os índios da terra chamam\nem sua língua Ipupiara, que quer dizer demônio d'água…”",
 "p_ipu2": "Não. Não é esse. A fita dela não era o livro.\nA velha da fita dela não falava “monstro”.",
 "p_desc1": "Desculpa, mar.", "p_desc2": "Desculpa pelo que fizeram na praia.", "p_desc3": "A gente não vai mais.",
 "p_velha": "A velha dizia que não é pra prender.", "p_perdao": "Que é pra ████", "p_segurou": "… tanto faz. Segurou.",
 "l_0": "Nível três, cela vinte e dois.", "l_1": "Labatut.", "l_2": "Esse não tem fita de velho.\nNão tem licença, não tem desculpa, não tem nada pra pedir.",
 "l_3": "Esse só tem a história. Que ele é grande, que ele tem um olho só, que ele come gente.",
 "l_4": "Lá na chapada do Apodi tem um bicho… do tamanho de duas casas…", "l_5": "Tá piorando. Tá piorando contando.",
 "s_nota": "Nota do Serviço. Uma ocorrência sem procedimento não é contida pela história.\nÉ alimentada por ela.",
 "l_6": "Duas. Ou três. Eu não sei mais quantas.",
 "s_mic1": "O vigia Valdir permaneceu ao microfone por seis horas e onze minutos.", "s_mic2": "Executou, segundo a gravação, catorze procedimentos completos.",
 "s_mic3": "Errou nove.", "s_mic4": "Para cada erro, a gravação registra a abertura de uma trava.",
 "l_7": "Nível quatro. Nível quatro… eu nunca ouvi a fita do nível quatro. Lá não tem velho.\nEssa não é de ninguém, essa veio pronta… Ela tá escrita num papel, aqui, na pasta, com o carimbo.",
 "l_8": "“Se a contagem der um a mais…”", "l_9": "“… não recomece.”", "l_10": "Eu vou contar uma minha, tá?",
 "l_11": "Eu tenho uma filha de sete anos. Ela tem medo do escuro.\nEla pede pra eu contar história e eu conto essa daqui,",
 "l_loop": "de um homem que vigia uma casa grande cheia de quarto,\ne em cada quarto alguém dormindo…",
 "t1": "Abrigo 7, nível um, catorze de abril de oitenta e seis. Equipe de recuperação.\nA água tá na canela.",
 "t2": "Contagem: cela um, fechada. Cela dois, fechada. Três… aberta.", "t3": "Dezenove aberta. Vinte fechada. Vinte e um aberta.",
 "t4": "Total do nível quatro: tudo aberto.", "t5": "Faltam vinte e três.", "t6": "Guarita. A mesa de som tá ligada. Sem energia e tá ligada.",
 "t7": "O vigia não tá aqui. A cadeira tá virada pra porta.", "t8": "Tem um alto-falante tocando. Nível quatro. Cela… sete.", "t9": "Quem ligou isso?",
 "s_fim1": "O Abrigo 7 foi desativado em agosto de 1985.", "s_fim2": "Vinte e três ocorrências permanecem fora de contenção.",
 "s_fim3": "O vigia Valdir não foi localizado.", "s_fim4": "A gravação da cela sete não foi desligada.", "s_fim5": "Instrução de serviço número quatro.",
 "s_fim6": "Desde 1985, o Serviço não dispõe de abrigos suficientes.", "s_fim7": "O Serviço dispõe de você.",
 "s_regra1": "A regra desta fita:", "s_regra2": "Se ouvir uma história sendo contada sozinha… não desligue.",
}
VELHOS = ["vel1", "vel2", "vel3", "vel4", "vel5", "vel6", "vel7", "vel8"]

# ── utilidades de som ──────────────────────────────────────────────────────────────────────────────
def bp(x, lo, hi, o=4): return S.sosfilt(S.butter(o, [lo, hi], "band", fs=SR, output="sos"), x)
def lp(x, f, o=4): return S.sosfilt(S.butter(o, f, "low", fs=SR, output="sos"), x)
def hp(x, f, o=2): return S.sosfilt(S.butter(o, f, "high", fs=SR, output="sos"), x)
def db(v): return 10 ** (v / 20)
def fade(x, a=0.01, b=0.01):
    x = x.copy(); na, nb = min(int(a * SR), len(x) // 2), min(int(b * SR), len(x) // 2)
    if na: x[:na] *= np.linspace(0, 1, na)
    if nb: x[-nb:] *= np.linspace(1, 0, nb)
    return x
def env(n, pts): tt = np.arange(n) / SR; a = np.array(pts, float); return np.interp(tt, a[:, 0], a[:, 1])
def ruido(n): return rng.standard_normal(n)
def reverb(x, dur=1.6, mix=0.35, cor=3000):
    n = int(dur * SR); ir = ruido(n) * np.exp(-np.arange(n) / SR * 6.9 / dur); ir = lp(ir, cor)
    w = S.fftconvolve(x, ir); w /= np.abs(w).max() + 1e-9
    y = np.zeros(len(w)); y[: len(x)] = x; return (1 - mix) * y + mix * w * (np.abs(x).max() + 1e-9)
def wow(x, d1=0.0018, d2=0.00035, f1=0.55, f2=6.5):
    tt = np.arange(len(x)) / SR; dd = d1 * np.sin(2 * np.pi * f1 * tt) + d2 * np.sin(2 * np.pi * f2 * tt + 1)
    return np.interp(tt + dd, tt, x)
_cache = {}
def carregar(fid):
    if fid not in _cache:
        x, sr = sf.read(FALAS / f"{fid}.wav"); x = x if x.ndim == 1 else x.mean(1)
        x = S.resample_poly(x, SR, sr); _cache[fid] = fade(x / (np.abs(x).max() + 1e-9), .01, .04)
    return _cache[fid].copy()
def existe(fid): return (FALAS / f"{fid}.wav").exists()
def dur_fala(fid):
    if existe(fid): return len(carregar(fid)) / SR
    return max(1.2, len(TXT.get(fid, "x").split()) / 2.4 + .3)

# filtros de voz (cada mídia tem a sua; nunca mudar o tom da voz)
def fx_sna(x): return reverb(bp(x, 120, 7000, 2), .5, .12) * db(-4)
def fx_pa(x, longe=0.0): x = np.tanh(bp(x, 450, 4200 - 1500 * longe) * 2) * .6; return reverb(x, 2.2, .45 + .3 * longe, 2600 - 1200 * longe)
def fx_alarme(x, longe=0.0): return fx_pa(x, longe) * db(-6 - 7 * longe)
def fx_am(x):
    x = np.tanh(bp(x, 280, 3400) * 2.2) * .6; tt = np.arange(len(x)) / SR
    ap = np.sin(2 * np.pi * np.cumsum(1800 + 300 * np.sin(2 * np.pi * .13 * tt)) / SR)
    return reverb(x + ap * db(-38) + bp(ruido(len(x)), 300, 3400) * db(-34), .9, .3, 2500) * db(-7)
def fx_vhf(x): return (np.tanh(bp(x, 320, 2900, 6) * 2.5) * .55 + bp(ruido(len(x)), 400, 3000) * db(-36)) * db(-3)
def fx_sala(x): return reverb(bp(x, 150, 6000, 2), .6, .25) * db(-7)
def fx_mic(x):  # microfone da mesa de som + a própria voz voltando pelos alto-falantes de concreto
    seco = bp(x, 90, 8000, 2); y = np.zeros(len(x) + int(.6 * SR)); y[: len(x)] += seco
    e1 = fx_pa(x, .2) * db(-13); i = int(.11 * SR); y[i:i + len(e1)] += e1[: len(y) - i]
    e2 = fx_pa(x, .8) * db(-21); i = int(.42 * SR); y[i:i + len(e2)] += e2[: len(y) - i]
    return y * db(-4)
def fx_k7(x): return reverb(np.tanh(bp(x, 250, 5000, 2) * 1.8) * .6, 1.8, .3, 3000) * db(-4)
def fx_cela(x): return fx_pa(x, 1.0) * db(-12)
def fx_velho(x): return reverb(np.tanh(bp(x, 300, 3400) * 2) * .6, .9, .4, 2600)
def fx_bipe(x): n = len(x); tt = np.arange(n) / SR; return fade(np.sin(2 * np.pi * 1000 * tt), .01, .01) * db(-16)
FX = {"sna": fx_sna, "alarme": fx_alarme, "alarme_longe": lambda x: fx_alarme(x, 1), "am": fx_am, "vhf": fx_vhf, "sala": fx_sala,
      "mic": fx_mic, "k7": fx_k7, "cela": fx_cela, "bipe": fx_bipe}

# ── eventos sonoros ───────────────────────────────────────────────────────────────────────────────
def tt_(d): n = int(d * SR); return n, np.arange(n) / SR
# ── peso (07/12, usuário: "mais sinistro, mais pesado"): sem susto, só grave que aperta ─────────────────────────
def grave(n, tt, nivel=-26):
    """sub-grave de concreto: ré1 contra mi♭1 (segunda menor) batendo devagar + ronco abaixo de 80 Hz que respira"""
    bat = .6 + .4 * np.sin(2 * np.pi * .07 * tt + 1) ** 2
    d = (np.sin(2 * np.pi * 36.7 * tt) + .8 * np.sin(2 * np.pi * 38.9 * tt + .5) + .35 * np.sin(2 * np.pi * 73.4 * tt)) * bat
    ronco = lp(ruido(n), 80) * 4 * (.7 + .3 * np.sin(2 * np.pi * .043 * tt) ** 2)
    return fade((np.tanh(d * .9) + ronco * .5) * db(nivel), 2.0, 2.0)
def canos(n, tt, nivel=-31, cada=(11, 22)):
    """canos e vigas gemendo dentro do concreto: ataque lento (nunca estala), longe, de vez em quando"""
    x = np.zeros(n); t0 = rng.uniform(2, 6)
    while t0 < n / SR - 4:
        d = rng.uniform(2.5, 4.5); m = int(d * SR); i = int(t0 * SR); t2 = np.arange(m) / SR
        f = rng.uniform(70, 140) * (1 + .25 * np.sin(np.pi * t2 / d) * rng.choice([-1, 1]))
        ph = 2 * np.pi * np.cumsum(f * (1 + .01 * np.sin(2 * np.pi * 9 * t2))) / SR
        g = sum(np.sin(k * ph) * (.7 ** k) for k in range(1, 9)) + bp(ruido(m), 200, 1200) * .3
        e = np.sin(np.pi * t2 / d) ** 2; seg = reverb(lp(g * e, 1400), 3.0, .65, 900)
        x[i:i + len(seg)] += seg[: n - i]; t0 += d + rng.uniform(*cada)
    return x * db(nivel)
def ev_clac():
    n, tt = tt_(.25); a = bp(ruido(n), 900, 4000) * np.exp(-tt * 60) + np.sin(2 * np.pi * 85 * tt) * np.exp(-tt * 25) * .7
    return (a + np.roll(a * .6, int(.09 * SR))) * db(-24)
def ev_ptt(): n, tt = tt_(.03); return np.sin(2 * np.pi * 1400 * tt) * np.exp(-tt * 300) * db(-16)
def ev_kshh(): n, tt = tt_(.22); return bp(ruido(n), 500, 3200) * np.exp(-tt * 14) * db(-15)
def ev_trava(abre=False, longe=.7):
    n, tt = tt_(.9); f0 = 140 if abre else 95
    golpe = (np.sin(2 * np.pi * f0 * tt) + .6 * np.sin(2 * np.pi * f0 * 2.7 * tt) + .4 * np.sin(2 * np.pi * f0 * 5.2 * tt)) * np.exp(-tt * 9)
    golpe += bp(ruido(n), 700, 3500) * np.exp(-tt * 40) * (.9 if abre else .5)
    if abre:  # rangido curto antes do estalo
        r = bp(ruido(n), 300, 900) * np.exp(-((tt - .05) / .05) ** 2) * .5; golpe = np.roll(golpe, int(.12 * SR)) + r
    golpe += np.sin(2 * np.pi * np.cumsum(np.interp(tt, [0, .9], [48, 38])) / SR) * np.exp(-tt * 4) * 1.1   # o aço inteiro vibra
    return reverb(lp(golpe, 3000 - 1500 * longe), 4.5, .6 + .3 * longe, 900) * db(-19 - 4 * longe)
def ev_rele():
    n, tt = tt_(.35); return (np.sin(2 * np.pi * 55 * tt) + bp(ruido(n), 200, 1500) * .5) * np.exp(-tt * 22) * db(-16)
def ev_queda():
    n, tt = tt_(.4); f = 60 * np.exp(-tt * 9); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 7) * db(-24)
def ev_estalo():
    n, tt = tt_(.5); return reverb((np.sin(2 * np.pi * 48 * tt) * np.exp(-tt * 14) + bp(ruido(n), 80, 400) * np.exp(-tt * 30)) * .9, 2, .4, 1500) * db(-17)
def ev_microfonia():
    n, tt = tt_(1.1); return np.sin(2 * np.pi * 2350 * tt) * env(n, [(0, 0), (.25, 1), (.7, .6), (1.1, 0)]) * db(-32)
def ev_fareja():
    n, tt = tt_(5.5); x = np.zeros(n)
    for t0 in (.2, .45, .7, 2.6, 2.8, 3.05, 3.3):
        L = int(.13 * SR); e = np.sin(np.linspace(0, np.pi, L)) ** 2; i = int(t0 * SR); x[i:i + L] += bp(ruido(L), 1600, 5200) * e
    L = int(1.1 * SR); i = int(4.2 * SR); e = np.sin(np.linspace(0, np.pi, L)) ** 1.5
    x[i:i + L] += bp(ruido(L), 250, 1400) * e * .8
    return np.tanh(bp(x, 320, 2900) * 2) * db(-14)
def ev_respira(d=6.0):
    n, tt = tt_(d); e = (np.sin(2 * np.pi * tt / 2.6) * .5 + .5) ** 3
    return np.tanh(bp(bp(ruido(n), 200, 1800) * e, 320, 2900) * 2) * db(-17)
def ev_gemido(sobe=True, d=7.0):
    n, tt = tt_(d); f = np.interp(tt, [0, d * .5, d], [38, 62, 78] if sobe else [62, 48, 32])
    ph = 2 * np.pi * np.cumsum(f * (1 + .02 * np.sin(2 * np.pi * 3 * tt))) / SR
    s = sum(np.sin(k * ph) / k for k in range(1, 7)); s = bp(s, 30, 900) + bp(s, 250, 600) * 1.5
    e = env(n, [(0, 0), (1.2, .7), (d * .6, 1 if sobe else .7), (d, 0)])
    return reverb(s * e, 3.5, .6, 1200) * db(-20)
def ev_urro(d=4.0):
    n, tt = tt_(d); r = lp(ruido(n), 260) * (1 + .5 * np.sin(2 * np.pi * 7 * tt)) + np.sin(2 * np.pi * np.cumsum(np.interp(tt, [0, d], [34, 26])) / SR) * .9
    return reverb(r * env(n, [(0, 0), (.8, 1), (d * .7, .8), (d, 0)]), 4, .7, 600) * db(-24)
def ev_papel():
    n, tt = tt_(.6); return bp(ruido(n), 1500, 7000) * env(n, [(0, 0), (.05, 1), (.25, .3), (.4, .8), (.6, 0)]) * db(-30)
def ev_bipe(d=.55): n, tt = tt_(d); return fade(np.sin(2 * np.pi * 1000 * tt), .01, .01) * db(-16)
def ev_tracking(d=1.8):
    n, tt = tt_(d); return bp(ruido(n), 600, 5000) * (.4 + .6 * np.sin(np.pi * tt / d)) * (1 + np.sin(2 * np.pi * 7 * tt)) / 2 * db(-22)
def ev_rabo(d=6.0):
    n, tt = tt_(d); x = np.zeros(n); per = int(SR / np.interp(np.arange(0, d, .01), [0, d], [6, 3]).mean())
    for i in range(int(.3 * SR), n, per):
        L = int(.02 * SR); x[i:i + L] += bp(ruido(L), 800, 4000)[: n - i] * np.exp(-np.arange(L) / SR * 200)[: n - i]
    return x * env(n, [(0, 1), (d, .4)]) * db(-22)
def ev_k7():
    n, tt = tt_(.18); return (bp(ruido(n), 1000, 5000) * np.exp(-tt * 80) + np.sin(2 * np.pi * 120 * tt) * np.exp(-tt * 40) * .5) * db(-18)
def ev_nota(d=7.0):  # o jingle reduzido a uma nota só, segurada e gasta
    n, tt = tt_(d); s = sum(np.sin(2 * np.pi * 261.6 * h * tt) / h for h in (1, 2, 3)) * (1 + .25 * np.sin(2 * np.pi * 5.5 * tt))
    return fade(bp(wow(np.tanh(s)), 180, 5000), .05, 2.0) * db(-20)
def ev_jingle():
    bt = 60 / 112; mel = "C5 E5 G5 E5|F5 A5 G5 -|E5 G5 C6 G5|A5 G5 E5 -|D5 F5 A5 F5|G5 F5 D5 -|E5 D5 C5 G4|C5 - - -"
    ac = ["C3 E3 G3", "F3 A3 C4", "C3 E3 G3", "F3 A3 C4", "D3 F3 A3", "G2 B2 D3", "C3 E3 G3", "C3 E3 G3"]
    def hz(n):
        k = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}; return 440 * 2 ** ((k[n[0]] + 12 * (int(n[-1]) + 1) - 69) / 12)
    jn = int(32 * bt * SR + SR); j = np.zeros(jn)
    def vib(f, d):
        n, tt = tt_(d); s = (np.sin(2 * np.pi * f * tt) + .25 * np.sin(2 * np.pi * 4 * f * tt) * np.exp(-tt * 9)) * np.exp(-tt * 2.2)
        return s * (1 + .25 * np.sin(2 * np.pi * 5.5 * tt)) * np.minimum(1, tt / .004)
    def org(fs, d): n, tt = tt_(d); return fade(sum(sum(np.sin(2 * np.pi * f * h * tt) / h for h in (1, 2, 3)) for f in fs) / len(fs), .06, .12)
    for bi, barra in enumerate(mel.split("|")):
        t0 = bi * 4 * bt; fs = [hz(n) for n in ac[bi].split()]; i = int(t0 * SR); o = org(fs, 4 * bt) * .22; j[i:i + len(o)] += o
        for q in range(4): b = vib(fs[0] / 2, bt * .9) * (.5 if q % 2 == 0 else .3); ii = int((t0 + q * bt) * SR); j[ii:ii + len(b)] += b
        ns = barra.split(); q = 0
        while q < 4:
            L = 1
            while q + L < 4 and ns[q + L] == "-": L += 1
            if ns[q] != "-": v = vib(hz(ns[q]), L * bt + .6) * .5; ii = int((t0 + q * bt) * SR); j[ii:ii + len(v)] += v[: jn - ii]
            q += L
    j = bp(wow(np.tanh(j * 1.4)), 180, 6500); j /= np.abs(j).max()
    return fade(j, .02, 2.5) * env(jn, [(0, 1), (8.5, 1), (9.5, .3), (jn / SR, .2)]) * db(-10)
EV = {k[3:]: v for k, v in globals().items() if k.startswith("ev_")}

# ── linha do tempo (o roteiro) ─────────────────────────────────────────────────────────────────────
class TL:
    def __init__(s): s.t = 0.0; s.falas = []; s.evs = []; s.camas = {}; s.planos = []; s.pulso = [(0, 1.0, 0)]; s.legs = []
    def img(s, cod, med="arq", **kw): s.planos.append(dict(t=s.t, cod=cod, med=med, **kw))
    def fala(s, fid, fx, gap=.6, leg=None):
        d = dur_fala(fid); s.falas.append((s.t, fid, fx))
        txt = TXT.get(fid, fid) if leg is None else leg
        if not existe(fid): txt = "(voz pendente) " + txt
        if txt: s.legs.append((s.t, s.t + d, txt))
        s.t += d + gap; return d
    def p(s, d): s.t += d
    def ev(s, nome, dt=0.0, **kw): s.evs.append((s.t + dt, nome, kw))
    def cama(s, nome, liga=True, **kw):
        if liga: s.camas.setdefault(nome, []).append([s.t, None, kw])
        else: s.camas[nome][-1][1] = s.t
    def pul(s, ritmo, nivel=None, dt=0.0):
        s.pulso.append((s.t + dt, ritmo, s.pulso[-1][2] if nivel is None else nivel))

L = TL()
# 0. ABERTURA ----------------------------------------------------------------------------------------
L.cama("hiss_arq"); L.cama("sala")
L.img("C_abertura", "card"); L.ev("clac", .3); L.ev("jingle", .9); L.p(7.0)
L.img("A01", "film"); L.p(2.6)
L.fala("s_abre1", "sna", .5); L.fala("s_abre2", "sna", .4); L.fala("s_abre3", "sna", 1.4); L.ev("clac"); L.p(.6)
# 1. A NOITE DAS ÁGUAS --------------------------------------------------------------------------------
L.img("A18", "arq"); L.p(.8); L.fala("s_noite1", "sna", .8); L.fala("s_noite2", "sna", .6); L.fala("s_noite3", "sna", 1.4)
L.ev("clac"); L.img("F1", "papel"); L.p(.4); L.fala("s_agres1", "sna", .6)
L.ev("clac"); L.img("F2", "papel"); L.fala("s_agres2", "sna", .6)
L.ev("clac"); L.img("F3", "papel"); L.fala("s_regras", "sna", .8)
L.ev("clac"); L.img("F4", "papel"); L.fala("s_folc1", "sna", .5); L.fala("s_folc2", "sna", 1.4)
L.ev("clac"); L.img("A19", "papel"); L.p(.4); L.fala("s_sinais1", "sna", .6); L.fala("s_sinais2", "sna", .7); L.fala("s_sinais3", "sna", 1.5)
L.ev("clac"); L.img("A02", "arq"); L.p(.4); L.fala("s_cont1", "sna", .7); L.fala("s_cont2", "sna", .6); L.fala("s_cont3", "sna", .25)
L.ev("bipe"); L.p(1.6)
# 2. O ABRIGO 7 ---------------------------------------------------------------------------------------
L.ev("clac"); L.img("A03", "cftv", cam="CAM 03 · NÍVEL 1", data="11-03-85", hora="03:12:40"); L.p(.8)
L.fala("s_ab7a", "sna", .5); L.fala("s_ab7b", "sna", 1.0); L.fala("s_celas1", "sna", .6)
L.cama("fitas", nivel=-30); L.fala("s_celas2", "sna", .5); L.fala("s_celas3", "sna", .6)
L.cama("fitas_sobe"); L.p(5.5); L.cama("fitas_sobe", False)                     # deixa ouvir os velhos
L.img("A05", "cftv", cam="CAM 07 · ESCADA", data="11-03-85", hora="03:13:02")
L.fala("s_instr0", "sna", .8); L.fala("s_instr1", "sna", .6); L.fala("s_instr2", "sna", .6); L.fala("s_instr3", "sna", 1.6)
L.ev("clac"); L.img("A04", "arq"); L.fala("s_vald1", "sna", .6); L.fala("s_vald2", "sna", .6); L.fala("s_vald3", "sna", .6); L.fala("s_vald4", "sna", 1.0)
L.cama("fitas", False); L.cama("sala", False); L.cama("hiss_arq", False); L.ev("clac")
# 3. A FITA DA GUARITA --------------------------------------------------------------------------------
L.cama("hiss_rolo"); L.img("C_rolo", "card"); L.ev("motor"); L.p(4.0)
L.img("A04", "arq", zoom=.06); L.cama("radio_musica"); L.cama("fitas_longe"); L.p(3.0)
L.cama("radio_musica", False); L.fala("loc", "am", .3); L.cama("radio_musica"); L.p(2.2)
L.ev("ptt"); L.p(.05); d = L.fala("v_r1", "vhf", 0); L.ev("kshh"); L.p(2.6)
L.ev("ptt"); L.p(.05); L.fala("v_r2", "vhf", 0); L.ev("kshh"); L.p(3.2)
L.ev("ptt"); L.p(.05); L.fala("v_r3", "vhf", 0); L.ev("kshh"); L.p(2.0)
L.img("A05", "cftv", cam="CAM 07 · ESCADA", data="14-03-85", hora="23:46:12"); L.fala("v_r4", "sala", 1.6)
# 23:47 — queda de energia
L.ev("queda"); L.cama("radio_musica", False); L.cama("fitas_longe", False); 
L.img("PRETO", "preto"); L.p(3.2)
L.img("A06", "cftv_escuro", cam="CAM 03 · NÍVEL 1", data="14-03-85", hora="23:47:31")
L.ev("rele"); L.cama("presenca"); L.pul(1.0, 1.0); L.p(1.0)
L.fala("a_1", "alarme", 1.0); L.ev("ptt"); L.p(.05); L.fala("v_r5", "vhf", 0); L.ev("kshh"); L.p(1.0)
L.ev("canal_abre"); L.cama("canal"); L.p(3.5); L.fala("v_r6", "sala", 2.0); L.pul(1.3); L.fala("v_r7", "sala", 1.2)
L.ev("estalo"); L.ev("microfonia", .3); L.p(1.8)
L.img("A04", "arq", zoom=.08)
L.fala("p_n2", "mic", .9); L.fala("p_pis1", "mic", .6); L.fala("p_pis2", "mic", .5); L.fala("p_pis3", "mic", .5); L.fala("p_pis4", "mic", 1.0)
L.ev("trava_fecha"); L.pul(1.0, dt=.3); L.p(2.0); L.fala("p_func", "sala", 1.6)
L.img("A07", "cftv_escuro", cam="CAM 14 · NÍVEL 3", data="14-03-85", hora="23:58:07")
L.fala("p_cap0", "mic", .5); L.fala("p_cap1", "mic", .4); L.ev("fareja"); L.pul(1.5); L.p(5.0); L.fala("p_cap2", "mic", .8)
L.ev("trava_abre"); L.pul(1.7, dt=.3); L.p(1.6); L.fala("a_2", "alarme_longe", .8); L.fala("p_uma", "sala", 1.2)
L.img("A09", "cftv_escuro", cam="CAM 16 · NÍVEL 3 · CELA 20", data="15-03-85", hora="00:21:44")
L.fala("p_ipu0", "mic", .5); L.ev("papel"); L.p(.3); L.fala("p_ipu1", "mic", .2); L.ev("gemido_sobe"); L.pul(2.1, dt=2); L.p(3.0)
L.fala("p_ipu2", "mic", .5); L.ev("papel"); L.p(.8); L.fala("p_desc1", "mic", .6); L.fala("p_desc2", "mic", .5); L.fala("p_desc3", "mic", .6)
L.ev("gemido_desce"); L.pul(1.4, dt=3); L.p(4.5); L.fala("p_velha", "sala", 0); L.fala("p_perdao", "bipe", .3); L.fala("p_segurou", "sala", 1.6)
L.img("A16b", "cftv", cam="CAM 15 · NÍVEL 3", data="15-03-85", hora="00:40:18")
L.fala("l_0", "mic", 1.4); L.fala("l_1", "mic", 1.6); L.fala("l_2", "mic", .6); L.fala("l_3", "mic", .6); L.pul(2.0)
L.fala("l_4", "mic", .4); L.ev("urro"); L.pul(2.6, dt=1); L.p(2.4); L.fala("l_5", "mic", 1.0)
L.fala("s_nota", "sna", 2.0); L.fala("l_6", "sala", 1.6)
L.img("A08", "cftv_escuro", cam="CAM 09 · NÍVEL 2", data="15-03-85", hora="02:13:55")
L.fala("s_mic1", "sna", .5); L.fala("s_mic2", "sna", .5); L.fala("s_mic3", "sna", .8); L.fala("s_mic4", "sna", .6)
L.ev("tracking"); L.img("A08", "cftv_track", cam="CAM 09 · NÍVEL 2", data="15-03-85", hora="02:14:14"); L.p(1.9)
L.img("A05", "cftv_escuro", cam="CAM 07 · ESCADA", data="15-03-85", hora="05:31:09"); L.pul(1.6); L.p(.6)
L.fala("l_7", "mic", .6); L.ev("papel"); L.p(.4); L.fala("l_8", "mic", .4); L.ev("respira"); L.pul(2.8, dt=1); L.p(3.0)
L.fala("l_9", "mic", 2.4)
L.img("A04", "arq", zoom=.1); L.fala("l_10", "mic", .9); L.fala("l_11", "mic", 0); L.fala("l_loop", "mic", .4)
L.cama("presenca", False); L.cama("canal", False); L.ev("rabo"); L.p(5.5); L.cama("hiss_rolo", False)  # o chiado fica sob o rabo da fita: nunca silêncio
# 4. O RETORNO — 1986 ---------------------------------------------------------------------------------
L.cama("hiss_k7"); L.img("C_k7", "card"); L.ev("k7"); L.p(3.0)
L.img("A11", "hi8"); L.cama("agua"); L.p(1.0); L.fala("t1", "k7", .6); L.fala("t2", "k7", .9)
L.img("A12", "arq"); L.fala("t3", "k7", .5); L.fala("t4", "k7", .7); L.fala("t5", "k7", 1.8)
L.img("A10", "arq", zoom=.05); L.p(3.5)
L.img("A17", "arq"); L.fala("t6", "k7", .6); L.fala("t7", "k7", 1.2); L.cama("presenca_fraca"); L.p(2.0); L.fala("t8", "k7", 1.0)
L.img("A13", "arq", zoom=.12); L.p(.8); L.fala("l_loop", "cela", .8, leg="(alto-falante da cela 7) de um homem que vigia uma casa grande cheia de quarto,\ne em cada quarto alguém dormindo…")
L.fala("t9", "k7", .4); L.ev("loop_meio"); L.p(dur_fala("l_loop") * .55 + .4)
L.ev("k7"); L.cama("agua", False); L.cama("presenca_fraca", False); L.img("PRETO", "preto"); L.p(1.4); L.cama("hiss_k7", False)
# 5. FECHAMENTO ---------------------------------------------------------------------------------------
L.cama("hiss_arq"); L.cama("sala"); L.img("A14", "arq"); L.ev("clac"); L.p(.9)
L.fala("s_fim1", "sna", .6); L.fala("s_fim2", "sna", .6); L.fala("s_fim3", "sna", .8); L.fala("s_fim4", "sna", .5); L.fala("s_fim5", "sna", 1.4)
L.fala("s_fim6", "sna", .5); L.fala("s_fim7", "sna", 1.8)
L.img("A15", "card"); L.ev("nota"); L.p(.6); L.fala("s_regra1", "sna", .7); L.fala("s_regra2", "sna", 2.6)
L.ev("clac"); L.img("A16", "papel"); L.p(3.5); L.img("PRETO", "preto"); L.ev("clac"); L.p(2.5)
L.cama("hiss_arq", False); L.cama("sala", False)
FIM = L.t
for nome, lst in L.camas.items():
    for c in lst:
        if c[1] is None: c[1] = FIM
print(f"duração: {FIM / 60:.1f} min · falas pendentes: {sum(not existe(f) for _, f, _ in L.falas)} de {len(L.falas)}")

# ── render do som ─────────────────────────────────────────────────────────────────────────────────
N = int(FIM * SR); P = {k: np.zeros(N) for k in ("midia", "ambiente", "voz", "evento")}
def put(k, x, t0, g=1.0):
    i = int(t0 * SR)
    if i >= N: return
    x = x[: N - i]; P[k][i:i + len(x)] += x * g
def cama_sinal(nome, a, b, kw):
    n, tt = tt_(b - a)
    if nome.startswith("hiss"):
        cor = {"hiss_arq": (300, 9000, -44), "hiss_rolo": (200, 11000, -42), "hiss_k7": (400, 7000, -38)}[nome]
        x = lp(hp(ruido(n), cor[0]), cor[1]) * db(cor[2])
        if nome == "hiss_rolo": x += (np.sin(2 * np.pi * 50 * tt) * .5 + bp(ruido(n), 90, 300) * .5) * db(-50)   # motor do rolo
        if nome == "hiss_k7": x += bp(ruido(n), 2500, 3500) * db(-50) * (1 + .3 * np.sin(2 * np.pi * 1.3 * tt))
        return "midia", fade(x, .05, .05)
    if nome == "sala":
        zum = sum(np.sin(2 * np.pi * 120 * k * tt) / k ** 1.3 for k in range(1, 9)); vent = bp(ruido(n), 180, 900) * .6 + .3 * np.sin(2 * np.pi * 47 * tt)
        return "ambiente", fade(zum * db(-38) + vent * db(-36), .4, .4)
    if nome in ("fitas", "fitas_longe"):
        extra = int(3.5 * SR) if nome == "fitas_longe" else 0; x = np.zeros(n + extra); vs = [v for v in VELHOS if existe(v)] or []
        for k, v in enumerate(vs * 2):
            y = fx_velho(carregar(v)); pos = int(rng.uniform(0, 3) * SR) + k * int(1.1 * SR); camada = np.zeros(n + extra)
            while pos < n + extra:
                L_ = min(len(y), n + extra - pos); camada[pos:pos + L_] += y[:L_] * db(rng.uniform(-4, 0)); pos += len(y) + int(rng.uniform(1.5, 6) * SR)
            if extra: camada[n + int(rng.uniform(.3, 3.3) * SR):] = 0   # cada fita para num momento, no meio da palavra
            x += camada
        if nome == "fitas_longe":  # atrás das paredes; quando a energia cai, param uma por uma, no meio da palavra
            x = lp(x, 1200) * db(-36); return "ambiente", fade(x, 1.5, .01)
        g = env(n, [(0, 0), (2, 1), (n / SR, 1)]) * db(kw.get("nivel", -30))
        x = x[:n] * g + reverb(lp(x[:n] * g, 700), 4.0, .9, 500)[:n] * .5   # as vozes voltam graves, do fundo do corredor
        return "ambiente", fade(x + grave(n, tt, -32) + canos(n, tt, -34, (16, 30)), .5, 1.5)
    if nome == "fitas_sobe": return None
    if nome == "radio_musica":
        sem = 60 / 96; x = np.zeros(n); acs = [[220, 277, 330], [196, 247, 294], [175, 220, 262], [196, 247, 294]]
        for i in range(int((b - a) / (2 * sem)) + 1):
            fs = acs[i % 4]; m, t2 = tt_(2 * sem); s = sum(np.sin(2 * np.pi * f * t2) for f in fs) * np.exp(-t2 * 1.5)
            j = int(i * 2 * sem * SR); x[j:j + m] += s[: n - j] if j < n else 0
        return "ambiente", fade(fx_am(x / (np.abs(x).max() + 1e-9)) * db(-14), .3, .02)
    if nome == "presenca":
        pts = [(t - a, r, l) for t, r, l in L.pulso if t >= a - 1e-6] or [(0, 1, 1)]
        if pts[0][0] > 0: pts.insert(0, (0, pts[0][1], pts[0][2]))
        ritmo = np.cumsum(np.interp(tt, [p[0] for p in pts], [p[1] for p in pts])) / SR
        pulso = .55 + .45 * np.sin(2 * np.pi * ritmo) ** 2
        hum = sum(np.sin(2 * np.pi * 60 * k * tt + k) / k ** .9 for k in range(1, 11))
        return "ambiente", fade(hum * pulso * env(n, [(0, .5), (8, .8), (n / SR, 1)]) * db(-24) + grave(n, tt, -24) * pulso + canos(n, tt, -30), .2, 1.0)
    if nome == "presenca_fraca":
        pulso = .55 + .45 * np.sin(2 * np.pi * 1.2 * tt) ** 2; hum = sum(np.sin(2 * np.pi * 60 * k * tt) / k for k in range(1, 8))
        return "ambiente", fade(hum * pulso * db(-34) + grave(n, tt, -30), 1.5, .5)
    if nome == "canal":
        x = bp(ruido(n), 400, 3000) * db(-33) + np.sin(2 * np.pi * 60 * tt) * db(-46); return "ambiente", fade(x, .01, .3)
    if nome == "agua":
        x = lp(ruido(n), 700) * db(-38) * (1 + .5 * np.sin(2 * np.pi * .7 * tt))
        for t0 in np.cumsum(rng.uniform(.5, 1.4, int((b - a) / .5) + 2)):   # passos na água
            i = int(t0 * SR); m = int(.35 * SR)
            if i + m < n: x[i:i + m] += bp(ruido(m), 300, 2500) * np.exp(-np.arange(m) / SR * 9) * db(-30)
        for t0 in rng.uniform(0, b - a, int((b - a) / 1.5)):                 # gotas
            i = int(t0 * SR); m = int(.06 * SR)
            if i + m < n: x[i:i + m] += np.sin(2 * np.pi * rng.uniform(900, 1600) * np.arange(m) / SR) * np.exp(-np.arange(m) / SR * 70) * db(-34)
        return "ambiente", fade(reverb(x, 1.5, .3, 2500)[:n] + grave(n, tt, -28) + canos(n, tt, -29, (8, 16)), .5, .5)
    raise ValueError(nome)

for nome, lst in L.camas.items():
    for a, b, kw in lst:
        r = cama_sinal(nome, a, b, kw)
        if r: put(r[0], r[1], a)
# "fitas_sobe": os velhos ficam mais altos na pausa do ato 2
for a, b, kw in L.camas.get("fitas_sobe", []):
    for fa, fb, _ in L.camas["fitas"]:
        i0, i1 = int(a * SR), int(b * SR); e = np.ones(i1 - i0) * db(8); r = int(1.2 * SR); e[:r] = np.linspace(1, db(8), r); e[-r:] = np.linspace(db(8), 1, r)
        # sobe só a cama dos velhos: refaz a cama nesse trecho com ganho (aproximação: aplica no "ambiente" inteiro, que ali só tem sala+velhos)
        P["ambiente"][i0:i1] *= e

for t, fid, fx in L.falas:
    if not existe(fid): continue
    put("voz", FX[fx](carregar(fid)), t)
for t, nome, kw in L.evs:
    if nome == "motor": n, tt = tt_(.8); put("evento", np.sin(2 * np.pi * np.cumsum(np.interp(tt, [0, .8], [8, 50])) / SR) * env(n, [(0, 0), (.8, 1)]) * db(-30), t); continue
    if nome == "canal_abre": put("evento", ev_kshh() * .7, t); continue
    if nome == "trava_fecha": put("evento", ev_trava(False), t); continue
    if nome == "trava_abre": put("evento", ev_trava(True), t); continue
    if nome == "gemido_sobe": put("evento", ev_gemido(True), t); continue
    if nome == "gemido_desce": put("evento", ev_gemido(False, 6), t); continue
    if nome == "loop_meio":
        if existe("l_loop"): x = carregar("l_loop"); put("voz", fx_cela(x[int(len(x) * .45):]), t)
        continue
    if nome == "tracking":  # o trecho foi rebobinado muitas vezes: chiado de tracking + o ambiente embola
        put("evento", ev_tracking(1.9), t); i0, i1 = int(t * SR), int((t + 1.9) * SR); P["ambiente"][i0:i1] = wow(P["ambiente"][i0:i1], .004, .001, 2.2, 9); continue
    put("evento", EV[nome](), t)
# queda de energia: tudo que é elétrico some de uma vez (a sala do arquivo nunca está ligada aqui)
for k in ("ambiente", "evento"): P[k] = P[k] + lp(P[k], 110) * .6        # +4 dB abaixo de 110 Hz: peso
mix = sum(P.values()); mix = lp(mix, 15000); mix = hp(mix, 22); mix *= db(-3) / (np.abs(mix).max() + 1e-9)
wav = TMP / "som.wav"; sf.write(wav, mix.astype(np.float32), SR)
# loudnorm em 2 passadas (a de 1 passada ficava ~2 dB abaixo do alvo)
_m = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(wav), "-af", "loudnorm=I=-15.5:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"], capture_output=True, text=True).stderr
_m = json.loads(_m[_m.rindex("{"):_m.rindex("}") + 1])
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(wav), "-af",
                f"loudnorm=I=-15.5:TP=-1.5:LRA=11:measured_I={_m['input_i']}:measured_TP={_m['input_tp']}:measured_LRA={_m['input_lra']}:measured_thresh={_m['input_thresh']}:offset={_m['target_offset']}:linear=true",
                "-ar", "48000", str(TMP / "som_ln.wav")], check=True)
if MODO == "som": print("ok som", TMP / "som_ln.wav"); sys.exit()   # só o som (para ouvir/medir antes de renderizar)

# ── legendas (ASS): falas embaixo + carimbo de hora das câmeras ─────────────────────────────────────
def ts(s): return f"{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}"
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1920", "PlayResY: 1080", "WrapStyle: 2", "", "[V4+ Styles]",
       "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, Alignment, MarginL, MarginR, MarginV, BorderStyle, Outline, Shadow",
       "Style: Fala,DejaVu Sans,40,&H00F0F0F0,&H00000000,&H90000000,0,2,260,260,60,1,3,1",
       "Style: Cam,DejaVu Sans Mono,34,&H00E8E8E8,&H00000000,&H00000000,1,7,290,0,50,1,2,0", "", "[Events]",
       "Format: Layer, Start, End, Style, MarginL, MarginR, MarginV, Text"]
for a, b, x in L.legs: ass.append(f"Dialogue: 0,{ts(a)},{ts(b)},Fala,0,0,0,{x.replace(chr(10), chr(92) + 'N')}")
planos = L.planos + [dict(t=FIM, cod=None)]
for k, pl in enumerate(L.planos):
    pl["fim"] = planos[k + 1]["t"]
    if pl["med"].startswith("cftv"):
        h, m, s_ = map(int, pl["hora"].split(":")); base = h * 3600 + m * 60 + s_; n = int(pl["fim"] - pl["t"]) + 1
        for i in range(n):
            a = pl["t"] + i; b = min(pl["fim"], a + 1); c = (base + i) % 86400
            ass.append(f"Dialogue: 1,{ts(a)},{ts(b)},Cam,0,0,0,{pl['cam']}\\N{pl['data']}  {c // 3600:02d}:{c % 3600 // 60:02d}:{c % 60:02d}")
(TMP / "leg.ass").write_text("\n".join(ass))

# ── render do vídeo: um clipe por plano, depois junta ──────────────────────────────────────────────
if MODO == "final": FW, FH, IW, CRF, PRE = 1920, 1080, 1440, 20, "medium"
else: FW, FH, IW, CRF, PRE = 1280, 720, 960, 30, "veryfast"
IH = FH
def vf(pl, d):
    med = pl["med"]; nfr = int(round(d * 25)) + 1; z = pl.get("zoom", .04 if med in ("arq", "film", "papel") else 0)
    src = IMG / f"{pl['cod']}.png"
    if pl["cod"] == "A16b" and not src.exists(): src = IMG / "A16b_tmp.png"
    pre = f"crop='min(iw,ih*4/3)':ih,scale={IW * 2}:{IH * 2}"
    if med == "preto": return None, f"color=c=0x060607:s={IW}x{IH}:r=25:d={d:.3f},noise=alls=14:allf=t+u"
    zp = (f",zoompan=z='1+{z}*on/{nfr}':x='iw/2-(iw/zoom/2){'+6*sin(on/9)' if med == 'film' else ''}{'+10*sin(on/23)' if med == 'hi8' else ''}'"
          f":y='ih/2-(ih/zoom/2){'+7*sin(on/31)' if med == 'hi8' else ''}':d=1:s={IW}x{IH}:fps=25") if (z or med in ("film", "hi8")) else f",scale={IW}:{IH},fps=25"
    pos = {"arq": "hue=s=0,noise=alls=12:allf=t+u,vignette=PI/5,eq=brightness='0.012*sin(t*23)':eval=frame",
           "papel": "noise=alls=10:allf=t+u,vignette=PI/5,eq=brightness='0.012*sin(t*23)':eval=frame",
           "film": "colorbalance=rs=.06:gs=.01:bs=-.06,noise=alls=18:allf=t+u,vignette=PI/4,eq=brightness='0.025*sin(t*29)':eval=frame",
           "cftv": "hue=s=0,eq=contrast=1.18:brightness=-0.03,noise=alls=24:allf=t+u,drawgrid=w=iw:h=4:t=1:c=black@0.3,vignette=PI/4",
           "cftv_escuro": "hue=s=0,eq=contrast=1.35:brightness=-0.13:eval=frame,noise=alls=28:allf=t+u,drawgrid=w=iw:h=4:t=1:c=black@0.35,vignette=PI/3.5",
           "cftv_track": "hue=s=0,eq=contrast=1.3:brightness=-0.1,scroll=vertical=0.035,noise=alls=55:allf=t+u,drawgrid=w=iw:h=4:t=1:c=black@0.4",
           "hi8": "eq=saturation=1.15,chromashift=cbh=4:crh=-4,noise=alls=16:allf=t+u,drawgrid=w=iw:h=4:t=1:c=black@0.12,vignette=PI/5",
           "card": "noise=alls=10:allf=t+u,chromashift=cbh=3:crh=-2,drawgrid=w=iw:h=4:t=1:c=black@0.22"}[med]
    return src, pre + zp + "," + pos + ",format=yuv420p"
def render(k):
    pl = L.planos[k]; d = pl["fim"] - pl["t"]; out = TMP / f"p{k:03d}.mp4"; src, cad = vf(pl, d)
    if os.environ.get("REUSAR") and out.exists() and out.stat().st_size > 0: return out   # reaproveita planos já renderizados
    entrada = ["-f", "lavfi", "-i", cad] if src is None else ["-loop", "1", "-framerate", "25", "-i", str(src), "-vf", cad]
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *entrada, "-t", f"{d:.3f}", "-r", "25", "-c:v", "libx264", "-preset", PRE, "-crf", str(CRF),
                    "-pix_fmt", "yuv420p", str(out)], check=True)
    return out
with ThreadPoolExecutor(4) as ex: outs = list(ex.map(render, range(len(L.planos))))
(TMP / "lista.txt").write_text("".join(f"file '{o}'\n" for o in outs))
saida = EP / ("fita01_previa.mp4" if MODO != "final" else "fita01_abrigo7.mp4")
pad = (FW - IW) // 2
# 07/12: lê os planos direto pela lista (sem o video.mp4 intermediário, que dobrava o espaço em disco);
# no final, crf+2 na passada de saída: o grão dos planos a crf 20 deixava o arquivo com ~4 GB
subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(TMP / "lista.txt"), "-i", str(TMP / "som_ln.wav"),
                "-vf", f"pad={FW}:{FH}:{pad}:0:black,ass={TMP / 'leg.ass'}", "-c:v", "libx264", "-preset", PRE, "-crf", str(CRF + (2 if MODO == "final" else 0)),
                "-c:a", "aac", "-b:a", "160k" if MODO == "final" else "96k", "-shortest", "-movflags", "+faststart", str(saida)], check=True)
print("ok", saida, f"{saida.stat().st_size / 1e6:.0f} MB")
