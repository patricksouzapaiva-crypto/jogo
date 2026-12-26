"""Contos do Abrigo #5 — montagem (26/12): cópia do contos-04/montar.py (aprovado). Muda: a pasta, as camas de chuva
e braseiro (trilha_c5), a sala parada com 80 acesas, os efeitos das frases do #5 e o sino longe só no começo e no fim
(roteiro: "sinos só no começo e no fim, bem longe").

Histórico do #3 (19/12): Mesmo princípio do contos-02/montar.py (aprovado):
cada gravura entra na frase que ela ilustra (a linha logo depois do [Kxx] no ROTEIRO.md), cruzando XF; as peças
(livro abrindo, transições, encerramento, sala das velas 90 → 85 + fecho) entram cruzando 1 s.
O que muda no #3:
  - as 15 cenas que o usuário animou (k03, k05, k07, k10, k13, k14, k20, k21, k23, k27, k29, k30, k33, k36, k37,
    todas aprovadas, câmera travada) entram no lugar da câmera multiplano: o clipe de 10 s a 0,8× (quadros
    interpolados), em laço com dissolve de 2,5 s (a câmera é travada, então o laço não aparece);
  - a sala das velas PARADA (90 acesas, as 10 da frente frias) entra no meio da fala de abertura (marca SALA DAS VELAS);
  - SOM: a música é a trilha_ep.py (v4: a trilha aprovada do #2/#3, mais macia, cobrindo o episódio inteiro). O erhu
    saiu (usuário, 19/12: "a música de fundo está roubando a cena ... faça parecido com as outras mas um pouco melhor");
    por baixo, o inverno gravado de trilha_c3 (vento, lareira, pinheiros, nevasca, cascata no conto 3), uma cama por
    conto; efeitos ElevenLabs baixos e sem susto nas frases (porta de correr, chaleira, gelo, passos, pedra), a página
    virando nas transições, o livro fechando, e os 5 sopros das velas no fecho. As peças são vídeo sem som.
Uso: python3 montar.py plano | cenas [-j 3] | audio | juntar | --cena Kxx DUR SAIDA"""
import json, os, re, subprocess, sys
from pathlib import Path
import numpy as np
import soundfile as sf

AQUI = Path(__file__).parent; C3 = Path("/tmp/claude-0/contos5"); EP = C3 / "ep"; CEN = EP / "cenas"; CEN.mkdir(parents=True, exist_ok=True)
XF, XP = 2.5, 1.0
ADIANTA = 1.2
SR = 48000; SAIDA = EP / "ContosDoAbrigo05.mp4"
ANIM = C3 / "anim"
# as 16 cenas do PEDIDO_ANIMACOES.md: entram com o clipe do usuário assim que ele chegar em anim/<k>.mp4
PEDIDAS = {"K00b", "K02", "K04", "K05", "K11", "K13", "K15", "K16", "K20", "K22", "K26", "K31", "K32", "K35", "K37", "K39"}
ANIMADAS = {k for k in PEDIDAS if (ANIM / f"{k.lower()}.mp4").exists()}
PARADA = C3 / "pecas" / "sala_parada_120s.mp4"
MUS_LUFS = -27.0                        # a trilha inteira antes das rampas (falas −30, e −32 sob as palavras)
SONS = Path("/home/user/jogo/previas/biblioteca_sons/prontos_elevenlabs")
FECHO_VOZ_INI = 21.0                    # a voz do fecho entra depois das 5 velas apagarem (5,0 … 17,8 s) e a fumaça subir
CAMA = {"abertura": "abertura", "conto1": "tsukumogami", "conto2": "espelho", "conto3": "furisode", "conto4": "kwashin", "conto5": "sandalias"}
SINO = Path("/tmp/claude-0/contos3/inst2/bonsho.wav")   # o bonshō gravado (o mesmo dos sinos da trilha)
# (seção, frase, som, dB) — sempre baixos, por cima da cama de inverno, nunca um susto
EFEITOS = [
    ("abertura", "Entra. Pode deixar o guarda-chuva", "contos/porta_shoji_deslizando", -10),
    ("abertura", "Senta aqui, perto do braseiro.", "contos/chaleira_ferro_fogo", -11),
    ("abertura", "As velas estão acesas outra", "SINO", -15),             # o sino do templo, longe (o do começo)
    ("conto2", "Uma noite, eles soltaram o", "contos/pedra_arrastando_leve", -14),
    ("abertura", "Fecha a porta do depósito,", "contos/porta_shoji_deslizando", -12),
]
# (peça, segundos dentro dela, som, dB)
EFEITOS_PECA = [("abertura", 25.0, "objetos/pagina_livro_antigo", -6)] + \
    [(f"t{a}{a + 1}", 6.7, "objetos/pagina_livro_antigo", -6) for a in range(1, 5)] + \
    [("encerramento", 8.8, "objetos/livro_antigo_fechando", -7)] + \
    [("fecho", 5.0 + 3.2 * n - 0.25, "objetos/vela_apagando_sopro", -6 - 1.5 * (n % 2)) for n in range(5)] + \
    [("fecho", 104.0, "SINO", -18)]   # o sino do fim, bem longe, já na tela escura


def ancoras():
    """[(K, seção, frase)] na ordem do roteiro; a marca SALA DAS VELAS da abertura vira a cena VELAS"""
    sec = None; out = []; pend = None
    nomes = {"## ABERTURA": "abertura", "## 1.": "conto1", "## 2.": "conto2", "## 3.": "conto3", "## 4.": "conto4", "## 5.": "conto5",
             "## FECHO": None}
    for l in (AQUI / "ROTEIRO.md").read_text().split("\n"):
        for p, n in nomes.items():
            if l.startswith(p): sec = n
        m = re.match(r"`\[(K\d+[ab]?|SALA DAS VELAS):", l.strip())
        if m:
            pend = "VELAS" if m.group(1).startswith("SALA") else m.group(1); continue
        s = l.strip()
        if pend and s and not s.startswith(("*(", "`")):
            if sec: out.append((pend, sec, " ".join(re.sub(r"^—\s*", "", s).split()[:7])))
            pend = None
    return out


def planos():
    from voz import acha
    L = json.load(open(EP / "linha.json")); lin = L["linha"]; ws = json.load(open(EP / "palavras.json"))
    out = {}
    for i, l in enumerate(lin):
        if l["tipo"] != "fala": continue
        v0 = 0.0 if i == 0 else lin[i - 1]["fim"] - XP
        v1 = lin[i + 1]["ini"] + XP if i + 1 < len(lin) else L["total"] + 8
        p = [w for w in ws if w[3] == l["nome"]]; ks = [(k, f) for k, s, f in ancoras() if s == l["nome"]]
        ini = [v0]; de = 0
        for k, f in ks[1:]:
            j = acha(p, f, de); de = j + 1; ini.append(max(ini[-1] + 6.0, p[j][1] - ADIANTA))
        cenas = []
        for n, (k, f) in enumerate(ks):
            fim = ini[n + 1] + XF if n + 1 < len(ks) else v1
            cenas.append((k, round(ini[n], 3), round(fim - ini[n], 3)))
        out[l["nome"]] = dict(v0=v0, v1=v1, cenas=cenas)
    return out


def dur_de(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True).stdout or 0)


def animada(k, dur, saida):
    """o clipe do usuário (10 s, 1248x704) → 1920x1080 30 fps, a 0,8× com quadros interpolados, grão leve como as
    gravuras; repetido em laço com dissolve de 2,5 s até cobrir a cena"""
    if (ANIM / f"{k.lower()}.vivo").exists():   # do motor vivo.py: 1920x1080 30 fps, laço perfeito -> só repetir
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", str(ANIM / f"{k.lower()}.mp4"), "-an", "-t", f"{dur:.3f}",
                        "-vf", "noise=alls=3:allf=t,format=yuv420p", "-r", "30", "-c:v", "libx264", "-preset", "medium",
                        "-crf", os.environ.get("MP_CRF", "19"), str(saida)], check=True)
        print("ok", saida, "(vivo)", flush=True); return
    base = Path(str(saida) + ".base.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(ANIM / f"{k.lower()}.mp4"), "-an", "-vf",
                    "setpts=PTS/0.8,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,"
                    "scale=1920:1083:flags=lanczos,crop=1920:1080,setsar=1,noise=alls=3:allf=t,format=yuv420p",
                    "-c:v", "libx264", "-preset", "medium", "-crf", "17", str(base)], check=True)
    L = dur_de(base); n = max(1, int(np.ceil((dur - XF) / (L - XF)))); f = []; ant = "0:v"
    for j in range(1, n):
        f.append(f"[{ant}][{j}:v]xfade=transition=fade:duration={XF}:offset={j * (L - XF):.3f}[v{j}]"); ant = f"v{j}"
    f.append(f"[{ant}]trim=0:{dur:.3f},setpts=PTS-STARTPTS[vo]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *sum([["-i", str(base)] for _ in range(n)], []), "-filter_complex", ";".join(f),
                    "-map", "[vo]", "-r", "30", "-c:v", "libx264", "-preset", "medium", "-crf", os.environ.get("MP_CRF", "19"), "-pix_fmt", "yuv420p",
                    str(saida)], check=True)
    base.unlink(); print("ok", saida, flush=True)


def render_uma(k, dur, saida):
    dur = float(dur)
    if k in ANIMADAS: return animada(k, dur, saida)
    if k == "VELAS":                    # a sala parada já renderizada (120 s): o trecho do começo (com o fade de entrada)
        assert dur <= 118, dur
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(PARADA), "-t", f"{dur:.3f}", "-c:v", "libx264", "-preset", "medium",
                        "-crf", "16", "-pix_fmt", "yuv420p", str(saida)], check=True); return
    sys.path.insert(0, str(AQUI))
    from cenas_ep import CENAS                                  # põe o contos-02 no caminho (multiplano)
    import multiplano as MP
    MP.render_cena(saida, MP.Cena(**CENAS[k], dur=dur))
    for f in MP.BASE.glob(f"{k}_rig8_*.npz"): f.unlink()


def cenas(jobs=3, so=None):
    pl = planos(); fila = []
    for s, d in pl.items():
        if so and s != so: continue
        for k, ini, dur in d["cenas"]:
            if os.environ.get("SEM_PEDIDAS") and k in PEDIDAS and k not in ANIMADAS: continue   # espera o clipe
            alvo = CEN / f"{k}.mp4"
            if alvo.exists() and abs(dur_de(alvo) - dur) < 0.2: continue
            fila.append(f"{k} {dur:.3f} {alvo}")
    print(len(fila), "cenas para renderizar", flush=True)
    if fila:
        subprocess.run(["xargs", "-P", str(jobs), "-L", "1", "sh", "-c", f"{sys.executable} {AQUI / 'montar.py'} --cena $0 $1 $2"],
                       input="\n".join(fila).encode(), check=True)


def trecho_fala(nome, d):
    saida = EP / f"fala_{nome}.mp4"
    if saida.exists(): return saida
    cs = d["cenas"]; ent = sum([["-i", str(CEN / f"{k}.mp4")] for k, _, _ in cs], []); f = []; ant = "0:v"
    for j in range(1, len(cs)):
        off = cs[j][1] - d["v0"]
        f.append(f"[{ant}][{j}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}[v{j}]"); ant = f"v{j}"
    f.append(f"[{ant}]trim=0:{d['v1'] - d['v0']:.3f},setpts=PTS-STARTPTS[vo]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ent, "-filter_complex", ";".join(f), "-map", "[vo]", "-r", "30",
                    "-c:v", "libx264", "-preset", "medium", "-crf", os.environ.get("CRF_FALA", "18"), "-pix_fmt", "yuv420p", str(saida)],
                   check=True)
    return saida


def srt(ws, saida, extra=()):
    blocos, cur = [], []
    for w in list(ws) + list(extra):
        cur.append(w)
        txt = " ".join(x[0] for x in cur)
        if re.search(r"[.?!…]$", w[0]) or len(txt) > 42 or (re.search(r"[,;:]$", w[0]) and len(txt) > 24):
            blocos.append(cur); cur = []
    if cur: blocos.append(cur)
    tc = lambda t: f"{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(t * 1000 % 1000):03d}"
    with open(saida, "w") as fo:
        for n, b in enumerate(blocos, 1):
            a, e = b[0][1], b[-1][2] + 0.4
            if n < len(blocos): e = min(e, blocos[n][0][1] - 0.05)
            fo.write(f"{n}\n{tc(a)} --> {tc(e)}\n{' '.join(x[0] for x in b)}\n\n")


def ler48(p):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()


def lufs(x):
    import pyloudnorm as pyln
    return pyln.Meter(SR).integrated_loudness(x.astype(np.float64))


def rampa(n_tot, pontos):
    """envelope por pontos (t, ganho) com interpolação linear"""
    ts, gs = zip(*pontos); return np.interp(np.arange(n_tot) / SR, ts, gs).astype(np.float32)


def audio(L):
    from voz import acha
    tot = L["total"] + 8; n = int(tot * SR); lin = L["linha"]; ws = json.load(open(EP / "palavras.json"))
    fe = next(l for l in lin if l["nome"] == "fecho"); vi = fe["ini"] + FECHO_VOZ_INI
    def por(y, x, t, g=1.0):
        i = int(t * SR); x = x[:max(0, n - i)]; y[i:i + len(x)] += x * g

    # 1. voz: as falas + a fala do fecho, cada uma a -18 LUFS
    voz = np.zeros((n, 2), np.float32)
    for src, t in ((EP / "voz.wav", 0.0), (C3 / "narr" / "fecho.wav", vi)):
        tmp = EP / "vz_norm.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-af", "loudnorm=I=-18:TP=-3:LRA=7", "-ar", str(SR), "-ac", "2", str(tmp)],
                       check=True)
        v, _ = sf.read(str(tmp), dtype="float32", always_2d=True); tmp.unlink(); por(voz, v, t)
    fim_voz = vi + sf.info(str(C3 / "narr" / "fecho.wav")).duration

    # 2. a trilha (v4, trilha_ep.py: a do #2/#3 aprovada, mais macia), cobrindo o episódio inteiro, trechos cruzando
    #    8 s; mais baixa que no #2 (usuário, 19/12: o erhu "roubando a cena"), abaixa mais 2 dB enquanto a voz fala
    info = json.load(open(EP / "trilha_ep.json")); secs = sorted(info.values(), key=lambda d: d["ini"]); musica = np.zeros((n, 2), np.float32)
    for k, d in enumerate(secs):
        x = ler48(d["arquivo"]); q = int(8 * SR); e = np.ones(len(x), np.float32)
        if k: e[:q] = np.sin(np.linspace(0, np.pi / 2, q)) ** 2
        if k < len(secs) - 1: e[-q:] = np.cos(np.linspace(0, np.pi / 2, q)) ** 2
        por(musica, x * e[:, None], d["ini"])
    from scipy.signal import butter, sosfiltfilt                # v4.1: tira o ronco abaixo de 60 Hz e amacia o grave entre 80 e 200 Hz
    musica = sosfiltfilt(butter(2, 60, "hp", fs=SR, output="sos"), musica, axis=0).astype(np.float32)
    gr = sosfiltfilt(butter(2, [80, 200], "bp", fs=SR, output="sos"), musica, axis=0).astype(np.float32); musica -= 0.3 * gr
    musica *= 10 ** ((MUS_LUFS - lufs(musica)) / 20)
    G_FALA, G_PECA = 10 ** (-3.0 / 20), 1.0
    pts = [(0.0, G_PECA)]
    for l in lin:
        g = G_FALA if l["tipo"] == "fala" else G_PECA
        pts += [(l["ini"] + (0.0 if l["tipo"] == "fala" else 1.0), g), (l["fim"] - (2.0 if l["tipo"] == "fala" else 1.0), g)]
    pts = sorted(p for p in pts if p[0] < vi - 2) + [(vi - 2, G_PECA), (vi + 1.0, G_FALA), (fim_voz, G_FALA), (fim_voz + 14, 0.0), (tot, 0.0)]
    fala = np.zeros(int(tot * 20) + 1, np.float32)              # a voz falando (de 50 em 50 ms), alisada em ~0,6 s
    for w in ws: fala[int(w[1] * 20):int(w[2] * 20) + 1] = 1.0
    fala = np.convolve(fala, np.hanning(25) / np.hanning(25).sum(), "same")
    duck = 10 ** (-2.0 * np.interp(np.arange(n) / SR, np.arange(len(fala)) / 20, fala) / 20)
    musica = musica * (rampa(n, pts) * duck)[:, None]

    # 3. a chuva gravada (trilha_c5.inverno_real, com as camas de chuva), uma cama por conto, cruzando 6 s nas trocas; nunca silêncio digital
    sys.path.insert(0, str(AQUI)); import trilha_c5 as TC
    from scipy.signal import resample_poly
    rng = np.random.default_rng(1912); cama = np.zeros((n, 2), np.float32)
    secs = [l for l in lin if l["tipo"] == "fala"]
    bordas = [0.0] + [secs[i + 1]["ini"] - 6.0 for i in range(len(secs) - 1)] + [tot]
    for i, l in enumerate(secs):
        a, b = max(0.0, bordas[i] - 3.0), min(tot, bordas[i + 1] + 3.0)
        TC._ATUAL[0] = CAMA[l["nome"]]; x = TC.inverno_real(b - a + 1, rng)
        if TC.SR != SR: x = resample_poly(x, SR, TC.SR, axis=0).astype(np.float32)
        m = min(len(x), int((b - a) * SR)); x = x[:m]; q = int(6 * SR)
        env = np.ones(m, np.float32)
        if i: env[:q] = np.sin(np.linspace(0, np.pi / 2, q)) ** 2
        if i < len(secs) - 1: env[-q:] = np.cos(np.linspace(0, np.pi / 2, q)) ** 2
        por(cama, x * env[:, None], a)
    TC._ATUAL[0] = "abertura"                                  # o fecho: dentro de casa, a lareira e o vento
    cama *= 10 ** ((-38.0 - lufs(cama)) / 20)          # a trilha já traz o inverno dentro; esta é só a base contínua
    cama *= rampa(n, [(0, 1.0), (fim_voz, 1.0), (fim_voz + 6, 1.5), (tot, 1.5)])[:, None]   # no fim, só a neve e o vento

    # 4. efeitos: nas frases (achadas nas palavras da narração) e dentro das peças
    fx = np.zeros((n, 2), np.float32); cache = {}
    def som(nome, db):
        if nome not in cache:
            if nome == "SINO":                                 # longe: só o corpo grave do sino, sem o ataque metálico
                from scipy.signal import butter, sosfiltfilt
                x = ler48(SINO); x = sosfiltfilt(butter(2, 1800, fs=SR, output="sos"), x, axis=0).astype(np.float32)
                q = int(0.08 * SR); x[:q] *= np.linspace(0, 1, q)[:, None]
            else: x = ler48(SONS / f"{nome}.wav")
            cache[nome] = x * 10 ** ((-24.0 - lufs(x)) / 20)
        return cache[nome] * 10 ** (db / 20)
    for sec, frase, nome, db in EFEITOS:
        p = [w for w in ws if w[3] == sec]; j = acha(p, frase); por(fx, som(nome, db), p[j][1] - 0.3)
    for peca, t, nome, db in EFEITOS_PECA:
        l = next(l for l in lin if l["nome"] == peca); por(fx, som(nome, db), l["ini"] + t)

    y = voz + musica + cama + fx
    k = int(3 * SR)                                            # o começo da cama nasce do zero: preenche com a neve de mais adiante
    y[:k] += cama[10 * SR:10 * SR + k] * np.cos(np.linspace(0, np.pi / 2, k))[:, None] ** 2
    y = y * (0.99 / max(0.99, float(np.abs(y).max())))
    sf.write(str(EP / "mix.wav"), y, SR, subtype="PCM_24")
    print(f"mix: total {lufs(y):.1f} LUFS · voz {lufs(voz):.1f} · trilha {lufs(musica):.1f} · inverno {lufs(cama):.1f} · "
          f"mín {20 * np.log10(np.abs(y).max(1) + 1e-12)[:n - SR].min():.0f} dBFS", flush=True)
    return EP / "mix.wav"


def juntar():
    L = json.load(open(EP / "linha.json")); pl = planos(); lin = L["linha"]
    segs = []
    for l in lin:
        if l["tipo"] == "fala": segs.append((trecho_fala(l["nome"], pl[l["nome"]]), pl[l["nome"]]["v0"]))
        else: segs.append((Path(l["arquivo"]), l["ini"]))
    if os.environ.get("APAGA_CENAS"):
        for c in CEN.glob("*.mp4"): c.unlink()
    ent = sum([["-i", str(a)] for a, _ in segs], []); f = []
    for j in range(len(segs)):
        f.append(f"[{j}:v]fps=30,scale=1920:1080,setsar=1,format=yuv420p[s{j}]")
    ant = "s0"
    for j in range(1, len(segs)):
        f.append(f"[{ant}][s{j}]xfade=transition=fade:duration={XP}:offset={segs[j][1]:.3f}[x{j}]"); ant = f"x{j}"
    tot = L["total"] + 8
    f.append(f"[{ant}]fade=t=in:d=1.5,tpad=stop_mode=clone:stop_duration=10,trim=0:{tot:.3f}[vo]")
    mix = EP / "mix.wav" if (EP / "mix.wav").exists() else audio(L)
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ent, "-i", str(mix), "-filter_complex", ";".join(f), "-map", "[vo]",
                    "-map", f"{len(segs)}:a", "-c:v", "libx264", "-preset", "medium", "-crf", os.environ.get("CRF_FINAL", "20"), "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(SAIDA)], check=True)
    ws = json.load(open(EP / "palavras.json"))
    fe = next(l for l in lin if l["nome"] == "fecho"); vi = fe["ini"] + FECHO_VOZ_INI
    extra = [(w, a + vi, e + vi) for w, a, e in json.load(open(C3 / "narr" / "fecho.json"))]
    srt([(w, a, e) for w, a, e, _ in ws], SAIDA.with_suffix(".srt"), extra)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(SAIDA), "-vf", "scale=960:540", "-c:v", "libx264", "-preset", "medium",
                    "-crf", "27", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(EP / "ContosDoAbrigo05_baixa.mp4")], check=True)
    print("ok", SAIDA, f"{dur_de(SAIDA) / 60:.1f} min", flush=True)


def previa_abertura():
    """a abertura sozinha: fala do Vigia (K00a + sala parada) → o livro abrindo, com o som final do episódio"""
    L = json.load(open(EP / "linha.json")); lin = L["linha"]; pl = planos()
    cenas(2, "abertura"); fala = trecho_fala("abertura", pl["abertura"])
    pe = next(l for l in lin if l["nome"] == "abertura" and l["tipo"] == "peca"); fim = pe["fim"] + 3.0
    mix = EP / "mix.wav" if (EP / "mix.wav").exists() else audio(L)
    out = Path("/home/user/jogo/previas/contos05/Contos05_abertura_previa.mp4")
    f = (f"[0:v]fps=30,scale=1920:1080,setsar=1,format=yuv420p[a];[1:v]fps=30,scale=1920:1080,setsar=1,format=yuv420p[b];"
         f"[a][b]xfade=transition=fade:duration={XP}:offset={pe['ini']:.3f},fade=t=in:d=1.5,fade=t=out:st={fim - 2.5:.3f}:d=2.5,"
         f"trim=0:{fim:.3f},scale=1280:720[vo];[2:a]atrim=0:{fim:.3f},afade=t=out:st={fim - 2.5:.3f}:d=2.5[ao]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(fala), "-i", pe["arquivo"], "-i", str(mix), "-filter_complex", f,
                    "-map", "[vo]", "-map", "[ao]", "-c:v", "libx264", "-preset", "medium", "-crf", "23", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", str(out)], check=True)
    print("ok", out, flush=True)


if __name__ == "__main__":
    sys.path.insert(0, str(AQUI))
    if sys.argv[1] == "--cena": render_uma(sys.argv[2], sys.argv[3], sys.argv[4])
    elif sys.argv[1] == "plano":
        for s, d in planos().items():
            print(s, f"{d['v0']:.1f}–{d['v1']:.1f}"); [print("   ", k, f"{i:.1f}", f"{du:.1f}s", "(animada)" if k in ANIMADAS else "") for k, i, du in d["cenas"]]
    elif sys.argv[1] == "audio": print("ok", audio(json.load(open(EP / "linha.json"))))
    elif sys.argv[1] == "cenas": cenas(int(sys.argv[3]) if len(sys.argv) > 3 else 3)
    elif sys.argv[1] == "juntar": juntar()
    elif sys.argv[1] == "previa_abertura": previa_abertura()
    elif sys.argv[1] == "secoes":                                # disco: uma fala por vez → fala_X.mp4, e apaga as cenas soltas
        os.environ.setdefault("MP_CRF", "19"); pl = planos(); jobs = int(sys.argv[2]) if len(sys.argv) > 2 else 2
        for s in (sys.argv[3:] or pl):
            if (EP / f"fala_{s}.mp4").exists(): continue
            cenas(jobs, s); trecho_fala(s, pl[s])
            for k, _, _ in pl[s]["cenas"]: (CEN / f"{k}.mp4").unlink(missing_ok=True)
            print("FALA_OK", s, flush=True)
