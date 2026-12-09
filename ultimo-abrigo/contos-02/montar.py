"""Contos do Abrigo #2 — montagem do episódio completo (08/12), com a câmera MULTIPLANO aprovada em todas as gravuras.
Linha do tempo: voz.py (falas + peças). Cada gravura entra na frase do roteiro que ela ilustra (a linha logo depois da
marcação [Kxx] no ROTEIRO.md, achada nas palavras da narração), com cruzamento longo (XF) entre elas. As peças
aprovadas (abertura do livro, transições entre contos, encerramento, sala das velas + fecho) entram com o som delas,
cruzando 1 s com as falas. Áudio: voz a -18 LUFS + trilha.py (-24) nas falas + o som das peças. Legenda PT (.srt).

Uso: python3 montar.py cenas [-j 3]        → renderiza as gravuras que faltam (ep/cenas/Kxx.mp4)
     python3 montar.py juntar              → ep/ContosDoAbrigo02.mp4 + .srt (+ _baixa.mp4 960x540 para conferir)
     python3 montar.py --cena Kxx DUR SAIDA (usado pelos processos de render)"""
import json, os, re, subprocess, sys
from pathlib import Path
import numpy as np
import soundfile as sf

AQUI = Path(__file__).parent; EP = Path("/tmp/claude-0/contos2/ep"); CEN = EP / "cenas"; CEN.mkdir(parents=True, exist_ok=True)
XF, XP = 2.5, 1.0                      # cruzamento entre gravuras · entre uma fala e uma peça
ADIANTA = 1.2                          # a gravura começa a entrar um pouco antes da frase
SR = 48000; SAIDA = EP / "ContosDoAbrigo02.mp4"


def ancoras():
    """[(K, seção, frase)] na ordem do roteiro"""
    sec = None; out = []; pend = None
    nomes = {"## ABERTURA": "abertura", "## 1.": "conto1", "## 2.": "conto2", "## 3.": "conto3", "## 4.": "conto4", "## 5.": "conto5",
             "## FECHO": None}
    for l in (AQUI / "ROTEIRO.md").read_text().split("\n"):
        for p, n in nomes.items():
            if l.startswith(p): sec = n
        m = re.match(r"`\[(K\d+[ab]?):", l.strip())
        if m:
            pend = m.group(1); continue
        s = l.strip()
        if pend and s and not s.startswith(("*(", "`")):
            if sec: out.append((pend, sec, " ".join(re.sub(r"^—\s*", "", s).split()[:7])))
            pend = None
    return out


def planos():
    """{seção: dict(v0, v1, cenas=[(K, ini, dur)])} — v0/v1: o trecho de vídeo da fala (já com as sobras do cruzamento)"""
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


def render_uma(k, dur, saida):
    sys.path.insert(0, str(AQUI))
    import multiplano as MP
    from cenas_ep import CENAS
    MP.render_cena(saida, MP.Cena(**CENAS[k], dur=float(dur)))
    for f in MP.BASE.glob(f"{k}_rig8_*.npz"): f.unlink()            # disco: a camada só serve para esta cena


def cenas(jobs=3):
    pl = planos(); fila = []
    for s, d in pl.items():
        for k, ini, dur in d["cenas"]:
            alvo = CEN / f"{k}.mp4"
            if alvo.exists() and abs(dur_de(alvo) - dur) < 0.2: continue
            fila.append(f"{k} {dur:.3f} {alvo}")
    print(len(fila), "cenas para renderizar", flush=True)
    if fila:
        subprocess.run(["xargs", "-P", str(jobs), "-L", "1", "sh", "-c", f"{sys.executable} {AQUI / 'montar.py'} --cena $0 $1 $2"],
                       input="\n".join(fila).encode(), check=True)


def dur_de(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True).stdout or 0)


def trecho_fala(nome, d):
    """as gravuras de uma fala, cruzando XF (xfade com durações variáveis)"""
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
    """legenda PT: frases curtas (até ~42 caracteres, quebra em pontuação), fora da imagem"""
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


def audio(L, pl):
    """voz (-18 LUFS) + trilha nas falas (com rampa nas bordas) + som das peças; tudo em 48 kHz estéreo"""
    tot = L["total"] + 8; n = int(tot * SR); y = np.zeros((n, 2), np.float32)
    def por(x, t, rampa=0.0):
        i = int(t * SR); x = x[:max(0, n - i)].copy()
        if rampa:
            r = int(rampa * SR); x[:r] *= np.linspace(0, 1, r)[:, None]; x[-r:] *= np.linspace(1, 0, r)[:, None]
        y[i:i + len(x)] += x
    for l in L["linha"]:
        if l["tipo"] == "fala":
            tmp = EP / "trilha48.wav"                           # a trilha sai em 44,1 kHz: reamostrar (antes tocava 9% rápida)
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(EP / f"trilha_{l['nome']}.wav"), "-ar", str(SR), str(tmp)], check=True)
            tr, _ = sf.read(str(tmp), dtype="float32", always_2d=True); tmp.unlink()
            por(tr, 0.0 if l["nome"] == "abertura" else l["ini"] - 4.0, rampa=2.5)
        else:
            tmp = EP / "peca.wav"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", l["arquivo"], "-vn", "-ac", "2", "-ar", str(SR), str(tmp)], check=True)
            x, _ = sf.read(str(tmp), dtype="float32", always_2d=True); tmp.unlink(); por(x, l["ini"], rampa=0.6)
    vz = EP / "voz_norm.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(EP / "voz.wav"), "-af", "loudnorm=I=-18:TP=-3:LRA=7", "-ar", str(SR),
                    "-ac", "1", str(vz)], check=True)
    v, _ = sf.read(str(vz), dtype="float32"); por(np.repeat(v[:, None], 2, 1), 0.0)
    # nunca silêncio digital: um piso de chuva baixíssimo por baixo de tudo
    import trilha as TR                                         # a mesma chuva gravada da trilha (v2), bem baixinha
    from scipy.signal import resample_poly
    piso = resample_poly(TR.chuva_real(90.0, np.random.default_rng(5)), 160, 147, axis=0).astype(np.float32) * 0.03
    reps = int(np.ceil(n / len(piso)))
    y += np.tile(piso, (reps, 1))[:n]
    sf.write(str(EP / "mix.wav"), y, SR, subtype="PCM_16")
    return EP / "mix.wav"


def juntar():
    L = json.load(open(EP / "linha.json")); pl = planos(); lin = L["linha"]
    segs = []                                                   # (arquivo, início na linha do tempo)
    for l in lin:
        if l["tipo"] == "fala": segs.append((trecho_fala(l["nome"], pl[l["nome"]]), pl[l["nome"]]["v0"]))
        else: segs.append((Path(l["arquivo"]), l["ini"]))
    if os.environ.get("APAGA_CENAS"):                           # disco: com as falas prontas, as cenas soltas não servem mais
        for c in CEN.glob("K*.mp4"): c.unlink()
    ent = sum([["-i", str(a)] for a, _ in segs], []); f = []; ant = "0:v"
    for j in range(len(segs)):
        f.append(f"[{j}:v]fps=30,scale=1920:1080,setsar=1,format=yuv420p[s{j}]")
    ant = "s0"
    for j in range(1, len(segs)):
        f.append(f"[{ant}][s{j}]xfade=transition=fade:duration={XP}:offset={segs[j][1]:.3f}[x{j}]"); ant = f"x{j}"
    tot = L["total"] + 8
    f.append(f"[{ant}]fade=t=in:d=1.5,tpad=stop_mode=clone:stop_duration=10,trim=0:{tot:.3f}[vo]")
    sys.path.insert(0, str(AQUI / "fecho"))
    mix = audio(L, pl)
    subprocess.run(["ffmpeg", "-y", "-v", "error", *ent, "-i", str(mix), "-filter_complex", ";".join(f), "-map", "[vo]",
                    "-map", f"{len(segs)}:a", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(SAIDA)], check=True)
    # legenda: falas + a fala do fecho (fecho.json, deslocada para dentro da peça)
    ws = json.load(open(EP / "palavras.json")); extra = []
    fe = next(l for l in lin if l["nome"] == "fecho"); vi = float(os.environ.get("FECHO_VOZ_INI", "19.7"))   # a voz entra aos 19,7 s da peça
    if vi:
        extra = [(w, a + fe["ini"] + vi, e + fe["ini"] + vi) for w, a, e in json.load(open("/tmp/claude-0/contos2/narr/fecho.json"))]
    srt([(w, a, e) for w, a, e, _ in ws], SAIDA.with_suffix(".srt"), extra)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(SAIDA), "-vf", "scale=960:540", "-c:v", "libx264", "-preset", "medium",
                    "-crf", "27", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart", str(EP / "ContosDoAbrigo02_baixa.mp4")], check=True)
    print("ok", SAIDA, f"{dur_de(SAIDA) / 60:.1f} min", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "--cena": render_uma(sys.argv[2], sys.argv[3], sys.argv[4])
    elif sys.argv[1] == "plano":
        for s, d in planos().items():
            print(s, f"{d['v0']:.1f}–{d['v1']:.1f}"); [print("   ", k, f"{i:.1f}", f"{du:.1f}s") for k, i, du in d["cenas"]]
    elif sys.argv[1] == "audio":                                # só refaz o mix.wav (trilha nova, mesma imagem)
        sys.path.insert(0, str(AQUI / "fecho")); print("ok", audio(json.load(open(EP / "linha.json")), planos()))
    elif sys.argv[1] == "cenas": cenas(int(sys.argv[3]) if len(sys.argv) > 3 else 3)
    elif sys.argv[1] == "juntar": juntar()
