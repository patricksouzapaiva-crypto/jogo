"""Ep. 14 Krampus — trilha completa (30/11), em cima da linha do tempo da voz (voz.py → /tmp/claude-0/kr/marcas.json).
Tema único aprovado pelo usuário: "Noite Feliz" do avesso (em Dó menor, piano desafinado + caixinha errada, acordes
graves frios com metais e órgão, fita deformando) — "Noite Feliz é a melhor, vamos usar ela na maior parte do episódio".
Sem tambor e sem chacoalho (usuário, v2). Sai em DUAS faixas: música (vai abaixar sob a voz na montagem) e efeitos
(sinos, correntes, batidas: ficam por cima). Uso: python3 trilha.py → /tmp/claude-0/kr/trilha_musica.wav, trilha_sfx.wav"""
import glob, json, sys
from pathlib import Path
import numpy as np
import soundfile as sf
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "painel" / "ferramentas"))
from orquestra import Orquestra, SR, BASE, midi
from tema import NOITE_FELIZ, sfx, _mp3, SONS
from tema_v2 import melodia, fita, menor

KR = Path("/tmp/claude-0/kr"); M = json.load(open(KR / "marcas.json"))
FIM = M["fim_voz"] + 10
ACS = [["C2", "G2", "Eb3"], ["C2", "G2", "Eb3"], ["G1", "D2", "Ab3"], ["F2", "C3", "Ab3"], ["Ab1", "Eb2", "C3"],
       ["Ab1", "Eb2", "C3"], ["Db2", "Ab2", "F3"], ["G1", "D2", "B2"], ["C2", "G2", "Eb3"], ["C2", "G2", "Eb3"]]
FRASES = [NOITE_FELIZ[0:4], NOITE_FELIZ[4:8], NOITE_FELIZ[8:11], NOITE_FELIZ[11:14], NOITE_FELIZ[14:23],
          NOITE_FELIZ[23:32], NOITE_FELIZ[32:39], NOITE_FELIZ[39:]]


def acorde(o, ac, t, d, v=0.35, metais=True, orgao=True):
    for j, nt in enumerate(ac): o.cresc("cb" if j == 0 else "vc", nt, t, d, v * 0.6, v)
    if metais: o.cresc("trombone", ac[1], t, d, 0.03, v * 0.5); o.cresc("tuba", ac[0], t, d, 0.05, v * 0.7)
    if orgao: o.cresc("orgao_ped", ac[0], t, d, 0.08, v * 0.55)


def drone(o, t, d, n="C2", v=0.3):
    o.cresc("cb", n, t, d, 0.0, v); o.cresc("orgao_ped", n, t, d, 0.0, v * 0.6)


def golpe(o, t, v=1.0, ac=("C1", "C#2", "G2")):
    """impacto SEM tambor: acorde grave que cai (contrabaixo, tuba, trombone, órgão) + violinos agudos em trêmulo"""
    for g, n in (("cb", ac[1]), ("tuba", ac[0]), ("trombone", ac[1]), ("orgao_ped", ac[0]), ("vc", ac[2])):
        o.nota(g, n, t, 4.5, vel=0.8 * v, ataque=0.05, solta=3)
    o.nota("vlns_trem", "C#6", t, 4, vel=0.3 * v, ataque=0.02, solta=2.5)


def main():
    o = Orquestra(FIM); rng = np.random.default_rng(25)
    g, v_, c2, c5, c9, c12, c16, c20, ul = (M[k] for k in ("gancho", "vigia", "c02", "c05", "c09", "c12", "c16", "c20", "ultimo"))
    fe = M.get("fecho", M["fim_voz"] + 2)

    # GANCHO: drone em Dó menor; a Noite Feliz só na caixinha + piano, bem baixo, duas frases; inchaço em "data de hoje"
    drone(o, 0.5, v_ - 1, "C2", 0.32)
    melodia(o, NOITE_FELIZ[:8], g + 1.5, 0.42, oit=1, vel=0.32, rng=rng, piora=0.3)
    o.cresc("vlns_trem", "F#5", v_ - 9, 8, 0.0, 0.3); o.cresc("vc_trem", "C3", v_ - 9, 8.5, 0.0, 0.45)
    golpe(o, v_ - 1.0, 0.8)

    # VIGIA: o tema inteiro, cheio (piano + acordes com metais e órgão) — a "abertura"
    col = 0.31; t0 = v_ - 0.5
    melodia(o, NOITE_FELIZ, t0, col, oit=1, vel=0.5, rng=rng, piora=0.5)
    for k, ac in enumerate(ACS): acorde(o, ac, t0 + 12 * col * k, 12 * col + 0.6, 0.32 + 0.02 * k)
    # (o tema dura 44 s: entra por baixo do começo do Cartão 2 e se dissolve)

    # CARTÃO 2: bordão Mi–Fá e fragmentos da melodia no piano, esparsos; golpe em "casco"
    t = c2 + 30
    while t < c5 - 6:
        drone(o, t, 9, "E2" if int((t - c2) / 9) % 2 == 0 else "F2", 0.26); t += 9
    for k, ph in enumerate((FRASES[2], FRASES[3], FRASES[6])):
        melodia(o, ph, c2 + 34 + 16 * k, 0.5, oit=1, vel=0.3, cx=k != 1, rng=rng, piora=0.8)
    W = json.load(open(KR / "voz_final.json"))
    casco2 = next(b for w, a, b, sec in W if sec == "c02" and w.lower().startswith("casco"))
    golpe(o, casco2 - 0.6, 0.75)                                      # "O outro é casco."

    # CARTÃO 3 (30/11): a Igreja — a Noite Feliz em menor no ÓRGÃO, lenta, como numa capela fria; some em "ninguém parou"
    c3 = M["c03"]; t = c3 + 1.0
    for k, ac in enumerate(ACS[:8]):
        if t > M["ninguem_parou"] - 3: break
        o.cresc("orgao", ac[2], t, 6.0, 0.05, 0.22); o.cresc("orgao_ped", ac[0], t, 6.0, 0.05, 0.25); t += 5.6
    t = c3 + 1.5
    for nt, d in NOITE_FELIZ[:32]:
        if t > M["ninguem_parou"] - 2: break
        o.nota("orgao", midi(menor(nt)), t, d * 0.55 * 0.95, vel=0.22, ataque=0.08, solta=0.6); t += d * 0.55
    golpe(o, M["ninguem_parou"] - 0.8, 0.55)

    # CARTÃO 5: trêmulos que sobem; para quando os sinos param; nota grave no "rio"
    o.cresc("vla_trem", "B3", c5 + 1, M["sinos_param"] - c5, 0.05, 0.5); o.cresc("vlns_trem", "C5", c5 + 6, M["sinos_param"] - c5 - 6, 0.0, 0.4)
    drone(o, M["sinos_param"] + 0.5, M["rio"] - M["sinos_param"] + 3, "C2", 0.3)
    melodia(o, FRASES[4], M["sinos_param"] + 1.5, 0.45, oit=1, vel=0.28, rng=rng, piora=1.0)
    golpe(o, M["rio"] - 1.2, 0.6)

    # CARTÃO 9: o panfleto — a caixinha velha, muito lenta e desafinada (arquivo); golpe forte em "não tem casco"
    for k in range(3): drone(o, c9 + 1 + 16 * k, 17, ("C2", "Db2", "C2")[k], 0.24)
    t = c9 + 2
    for nt, d in NOITE_FELIZ[:14]:
        o.toque("glock", midi(menor(nt)) + 12, t, vel=0.3, desafina=-0.4 + 0.3 * np.sin(t)); t += d * 0.55
    o.cresc("vlns_trem", "G5", M["casco"] - 14, 13, 0.0, 0.45); o.cresc("vc_trem", "F#2", M["casco"] - 12, 11.5, 0.0, 0.6)
    golpe(o, M["casco"] - 1.4, 1.1)

    # CARTÃO 12: a corrida — metais graves em pulsos lentos (sem bateria), a melodia nos trombones, sobe até "reconheceu"
    t, k = c12 + 1.5, 0
    while t < M["reconheceu"] - 2:
        p = (t - c12) / (M["reconheceu"] - c12)
        o.nota("tuba", ("C1", "C1", "Db1", "C1")[k % 4], t, 1.4, vel=0.35 + 0.35 * p, ataque=0.04, solta=0.8)
        o.nota("cb", ("C2", "C2", "Db2", "C2")[k % 4], t, 1.4, vel=0.3 + 0.3 * p, ataque=0.04, solta=0.8)
        t += 2.2 - 0.6 * p; k += 1
    t = c12 + 16
    for nt, d in NOITE_FELIZ[14:32]:
        o.nota("trombone", midi(menor(nt)) - 12, t, d * 0.6 * 0.9, vel=0.45, ataque=0.05, solta=0.4); t += d * 0.6
    o.cresc("vlns_trem", "C#5", M["reconheceu"] - 16, 15, 0.0, 0.7); o.cresc("vla_trem", "G4", M["reconheceu"] - 16, 15, 0.0, 0.6)
    golpe(o, M["reconheceu"] - 1.3, 1.0)

    # CARTÃO 16: a noite — quase nada: um bordão e o vento; inchaço até o portão; SILÊNCIO nas batidas; acorde em "ninguém"
    drone(o, c16 + 1, M["sinos_portao"] - c16 + 1, "C2", 0.22)
    o.cresc("vc_trem", "C3", M["sinos_longe"] - 4, M["sinos_portao"] - M["sinos_longe"] + 4, 0.0, 0.5)
    o.cresc("vlns_trem", "Db5", M["sinos_perto"] - 2, M["sinos_portao"] - M["sinos_perto"] + 2, 0.0, 0.45)
    drone(o, M["sinos_portao"] + 1, M["tres_batidas"] - M["sinos_portao"] - 1.5, "Db2", 0.2)
    golpe(o, M["ninguem"] - 1.0, 0.7, ("C1", "D2", "Ab2"))

    # CARTÃO 20: luto — a Noite Feliz sozinha no piano, lenta, quebrada; queda em "vazia"; sino em "oito anos"
    melodia(o, NOITE_FELIZ[:14], c20 + 1.5, 0.5, oit=1, vel=0.42, cx=False, rng=rng, piora=1.0)
    golpe(o, M["cama_vazia"] - 1.5, 0.85)
    drone(o, M["cama_vazia"] + 1, M["oito_anos"] - M["cama_vazia"] + 6, "C2", 0.3)
    melodia(o, NOITE_FELIZ[32:], M["oito_anos"] + 1.0, 0.5, oit=1, vel=0.34, cx=False, rng=rng, piora=1.4)

    # ÚLTIMO CARTÃO: o tema cresce (cordas + órgão + metais) até o carimbo; corta nas batidas daqui
    for k, ac in enumerate(ACS[:8]):
        t = ul + 1 + 5.6 * k
        if t > M["carimbo"] - 2: break
        acorde(o, ac, t, 6.2, 0.2 + 0.05 * k)
    melodia(o, NOITE_FELIZ[:20], ul + 2, 0.42, oit=1, vel=0.38, rng=rng, piora=0.8)
    o.cresc("vlns_trem", "E5", M["carimbo"] - 10, 10, 0.0, 0.65); o.cresc("vlns_trem", "F5", M["carimbo"] - 10, 10, 0.0, 0.5)
    golpe(o, M["carimbo"] - 1.0, 1.1)

    # FECHO: a caixinha sozinha, e a fita parando no fim
    drone(o, fe + 1, M["fim_voz"] - fe + 6, "C2", 0.22)
    t = fe + 3
    for nt, d in NOITE_FELIZ[:14]:
        o.toque("glock", midi(menor(nt)) + 12, t, vel=0.3); o.toque("piano", midi(menor(nt)) + 12, t, vel=0.2, desafina=-0.2); t += d * 0.45

    # 30/11 (usuário: "não deixe aqueles vazios sem música e sem narração parecendo erro"):
    # (a) um fundo grave contínuo do começo ao fim — a música nunca some de vez
    t = 0.0
    while t < FIM:
        d = min(16.0, FIM - t); o.cresc("cb", "C2", t, d + 1.5, 0.28, 0.28); o.cresc("vc", "G2", t + 0.3, d + 1.2, 0.18, 0.18)
        o.cresc("vla", ("Eb3", "D3", "Eb3", "F3")[int(t / 15) % 4], t + 0.6, d + 1.0, 0.1, 0.1); t += 15.0
    # (b) ponte em cada virada de cartão: um pedaço da Noite Feliz na caixinha + cordas que incham no respiro
    for k in ("c02", "c03", "c05", "c09", "c12", "c16", "c20", "ultimo", "fecho"):
        if k not in M: continue
        t0 = M[k] - 4.2
        for j, (nt, d) in enumerate(NOITE_FELIZ[:4]):
            o.toque("glock", midi(menor(nt)) + 12, t0 + j * 0.62, vel=0.26, desafina=-0.3); o.toque("piano", midi(menor(nt)) + 12, t0 + j * 0.62, vel=0.18, desafina=-0.15)
        o.cresc("vc_trem", "C3", t0 - 0.5, 5.5, 0.05, 0.3); o.cresc("vla_trem", "Eb4", t0, 5.0, 0.0, 0.18)
    o.salvar(str(KR / "_mus.wav"), rev=0.4)
    mus, _ = sf.read(str(KR / "_mus.wav"), dtype="float32"); (KR / "_mus.wav").unlink()
    para = (M["fim_voz"] + 2.5) if "fecho" in M else None
    mus = fita(mus, prof0=8, prof1=22, para=para, dur_para=4.0)
    env = np.ones(len(mus), np.float32)
    for t0, d in ((M["tres_batidas"] - 0.3, 3.9), (M["batidas_aqui"] - 0.3, 4.1)):
        i, j, f = int(t0 * SR), int((t0 + d) * SR), int(0.35 * SR)
        env[i:i + f] = np.minimum(env[i:i + f], np.linspace(1, 0.4, f)); env[i + f:j] = 0.4
        env[j:j + int(0.8 * SR)] = np.linspace(0.4, 1, int(0.8 * SR))
    mus = mus * env[:len(mus), None]
    sf.write(str(KR / "trilha_musica.wav"), mus / np.abs(mus).max() * 0.9, SR)

    # ---------------- EFEITOS ----------------
    y = np.zeros((int(FIM * SR) + SR * 4, 2), np.float32)
    vento = _mp3(SONS / "ep11_vento_pinheiros.mp3"); n = len(vento)
    for i in range(0, len(y), n): k = min(n, len(y) - i); y[i:i + k] += vento[:k] * 0.32
    SINO = BASE / "Percussion/TB_hit_C4_v4_rr1.wav"; VACA = sorted(glob.glob(str(BASE / "VSCO 1 Percussion/varMetal/various/cowbell_*.wav")))
    CORR = BASE / "Miscellania Raw/Misc 1/chain_grind.wav"; BAT = SONS / "ep10_batida_madeira.mp3"
    sfx(y, SINO, 0.4, vel=0.5, transp=6, passa_baixa=2000)
    sfx(y, SINO, M["oito_anos"] - 1.8, vel=0.55, transp=6, passa_baixa=2000)

    def sinos(t0, t1, v0, v1, passo=1.6):
        t, j = t0, 0
        while t < t1:
            p = (t - t0) / max(0.1, t1 - t0); v = v0 + (v1 - v0) * p
            sfx(y, VACA[j % len(VACA)], t, vel=v, transp=-8 + 2 * p, passa_baixa=900 + 4500 * p, pan=float(np.sin(t)) * 0.4)
            t += passo * (0.8 + 0.4 * rng.random()); j += 1
    sinos(c2 + 24, c2 + 32, 0.08, 0.2)                                 # "você ouve ele antes de ver"
    sfx(y, CORR, c2 + 26, vel=0.35, transp=-3, passa_baixa=3000, pan=-0.3)
    sinos(c5 + 8, M["sinos_param"], 0.05, 0.45)                         # ontem os sinos pararam embaixo da janela
    sinos(c12 + 2, M["reconheceu"] - 2, 0.15, 0.6, passo=0.9)           # a corrida (muitos)
    for t in (c12 + 10, c12 + 25, c12 + 40): sfx(y, CORR, t, vel=0.4, transp=-3, passa_baixa=3000)
    sinos(M["sinos_longe"] - 2.5, M["sinos_perto"] - 0.2, 0.04, 0.12, 1.8)
    sinos(M["sinos_perto"] - 0.2, M["sinos_portao"] - 0.2, 0.15, 0.4, 1.4)
    sinos(M["sinos_portao"] - 0.2, M["sinos_portao"] + 1.6, 0.6, 0.7, 0.8)   # chegou… e para
    for t, v in ((0.3, 1.0), (1.5, 1.05), (2.7, 1.15)):                  # as três batidas (lá e aqui)
        sfx(y, BAT, M["tres_batidas"] + t, vel=v, dur=0.9)
        sfx(y, BAT, M["batidas_aqui"] + t, vel=v * 1.1, dur=0.9)
    sfx(y, BASE / "Percussion/susCymb1-bow-2.wav", M["cama_vazia"] + 0.3, vel=0.5)
    if "nao_abri" in M: sinos(M["nao_abri"] - 1.0, M["nao_abri"] + 1.5, 0.35, 0.35, 0.9)  # lá fora, parado
    sf.write(str(KR / "trilha_sfx.wav"), y[: int(FIM * SR)] / max(1e-9, np.abs(y).max()) * 0.9, SR)
    print("ok", round(FIM, 1), "s")


if __name__ == "__main__":
    main()
