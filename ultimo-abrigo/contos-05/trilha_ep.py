"""Contos do Abrigo #5 — trilha do episódio (26/12): a mesma v4.1 aprovada do #3 (trilha_ep.py), sobre o trilha_c5.py.
  python3 trilha_ep.py demo → /tmp/claude-0/contos5/trilha_demo.wav (40 s de cada conto, pausas simuladas)

Histórico do #3 (v4, 19/12), no lugar do erhu:

Usuário (19/12), sobre a montagem com o erhu: "a música de fundo está roubando a cena, e tirando o espírito do vídeo
ser de dormir, quero que faça parecido com as outras mas deixe um pouco melhor".
Então volta a trilha v3 (trilha_c3 = a composição aprovada do #2 + shakuhachi gravado + inverno + cor por conto), com
as melhorias para dormir:
  1. cobre o episódio inteiro, sem buracos: cada conto segue tocando por baixo da peça seguinte (o livro, as
     transições, o fecho), e os trechos cruzam devagar (8 s);
  2. mais macia: koto e shakuhachi mais suaves (−3 dB) e mais espaçados (no mínimo 7 s entre um e outro),
     a tensão da segunda menor pela metade;
  3. no mix ela fica mais baixa que no #2 e abaixa mais um pouco enquanto a voz fala.
Saída: /tmp/claude-0/contos5/ep/trilha_<seção>.wav, com o início em <seção>.ini (no JSON trilha_ep.json).
Uso: python3 trilha_ep.py [JOBS]"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

AQUI = Path(__file__).parent; EP = Path("/tmp/claude-0/contos5/ep"); MARG = 4.0
CAMA = {"abertura": "abertura", "conto1": "tsukumogami", "conto2": "espelho", "conto3": "furisode", "conto4": "kwashin", "conto5": "sandalias"}


def _faz(arg):
    nome, dur, resp, saida, seed = arg
    sys.path.insert(0, str(AQUI)); import trilha_c5 as TC
    T2 = TC.T2; orig = T2.koto_frase
    T2.koto_frase = lambda j, t, esc, mot, vel=0.55, pan=0.1: orig(j, t, esc, mot, vel=vel * 0.7, pan=pan)
    sh = TC.japao.Japao.shakuhachi
    TC.japao.Japao.shakuhachi = lambda self, n, t, d, vel=0.5, pan=-0.2: sh(self, n, t, d, vel=vel * 0.7, pan=pan)
    # v4.1 (usuário: "melhore esse som grave que toca o episódio todo, deixe ele mais agradável"): o bordão de
    # violoncelo + contrabaixo em ré1 (D2) tocava sem parar e o laço da amostra reatacava o arco a cada poucos segundos.
    # Agora: sem o contrabaixo, o violoncelo uma oitava acima (D3) e mais baixo, com uma quinta de viola (A3) bem
    # suave por cima, um em cada três respira (fica de fora), e o laço de toda nota longa cruza em 3 s depois do ataque.
    import numpy as np, orquestra as OQ
    def cresc(self, g, n, t, d, v0, v1, pan=0.0, din="p"):
        alvo = OQ.midi(n); x = self._amostra(g, alvo, din); total = int(d * OQ.SR); SRq = OQ.SR
        y = np.zeros((total, 2), np.float32); pos = 0; xf = int(3.0 * SRq); off = int(0.6 * SRq)
        while pos < total:
            seg = x[off if pos else 0:]; k = min(len(seg), total - pos); s = seg[:k].copy()
            if pos: s[:min(xf, k)] *= np.sin(np.linspace(0, np.pi / 2, min(xf, k)))[:, None] ** 2
            if pos + k < total and k > xf: s[-xf:] *= np.cos(np.linspace(0, np.pi / 2, xf))[:, None] ** 2
            y[pos:pos + k] += s
            if pos + k >= total: break
            pos += max(int(0.5 * SRq), k - xf)
        env = np.linspace(v0, v1, total, dtype=np.float32) ** 1.6
        f = min(int(2.0 * SRq), total // 3); env[-f:] *= np.sin(np.linspace(np.pi / 2, 0, f)) ** 2
        f = min(int(1.0 * SRq), total // 4); env[:f] *= np.sin(np.linspace(0, np.pi / 2, f)) ** 2
        self._por(y * env[:, None], t, 1.0, pan)
    conta = [0]
    def cresc_bordao(self, g, n, t, d, v0, v1, pan=0.0, din="p"):
        if n == "D2" and g == "cb": return
        if n == "D2" and g == "vc":
            conta[0] += 1
            if conta[0] % 3 == 0: return
            cresc(self, "vc", "D3", t, d, v0 * 0.6, v1 * 0.6, pan, din)
            cresc(self, "vla", "A3", t + 4, max(6, d - 6), 0.0, v1 * 0.3, -pan, din); return
        cresc(self, g, n, t, d, v0, v1, pan, din)
    OQ.Orquestra.cresc = cresc_bordao
    for c in T2.COR.values(): c["tensao"] = c["tensao"] * 0.5; c["koto"] = c["koto"] * 0.8
    r, ult = [], -99.0                                          # mais espaçado: no mínimo 7 s entre dois enfeites
    for a, b in resp:
        if b - a >= 1.0 and a - ult >= 7.0: r.append((a, b)); ult = a
    TC.compor(CAMA[nome], dur, r, saida, seed)
    return nome


def main(jobs):
    L = json.load(open(EP / "linha.json")); lin = L["linha"]; ws = json.load(open(EP / "palavras.json"))
    falas = [l for l in lin if l["tipo"] == "fala"]; tot = L["total"] + 8; tarefas, info = [], {}
    for i, l in enumerate(falas):
        ini = 0.0 if i == 0 else l["ini"] - MARG
        fim = falas[i + 1]["ini"] + MARG if i + 1 < len(falas) else tot
        p = [w for w in ws if w[3] == l["nome"]]
        resp = [(p[k][2] - ini, p[k + 1][1] - ini) for k in range(len(p) - 1)] + [(p[-1][2] - ini, fim - ini)]
        s = EP / f"trilha_{l['nome']}.wav"; info[l["nome"]] = dict(ini=ini, fim=fim, arquivo=str(s))
        tarefas.append((l["nome"], fim - ini, resp, s, 300 + i))
    json.dump(info, open(EP / "trilha_ep.json", "w"), indent=1)
    with ProcessPoolExecutor(jobs) as ex:
        for n in ex.map(_faz, tarefas): print("trilha ok", n, flush=True)


def demo():
    import subprocess, numpy as np
    sys.path.insert(0, str(AQUI)); import trilha_c5 as TC
    pasta = Path("/tmp/claude-0/contos5/demo4"); pasta.mkdir(parents=True, exist_ok=True); rng = np.random.default_rng(1504)
    tarefas = [(k, 40.0, TC.respiros_falsos(40.0, rng), pasta / f"{k}.wav", 600 + i) for i, k in enumerate(CAMA)]
    with ProcessPoolExecutor(3) as ex: partes = list(ex.map(_faz, tarefas))
    lst = pasta / "lista.txt"; lst.write_text("".join(f"file '{pasta / (k + '.wav')}'\n" for k in partes))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-ar", "48000",
                    "/tmp/claude-0/contos5/trilha_demo.wav"], check=True)
    print("ok demo", flush=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["demo"]: demo(); sys.exit()
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 3)
