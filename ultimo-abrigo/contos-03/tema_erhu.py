"""Contos do Abrigo — o TEMA DO ERHU adaptado para dormir (19/12).

Usuário (19/12): mandou "Erhu_estilo_ref1_principal.mp3" (criada por ele no outro chat): "se achar que essa música
combina com o vídeo bem baixinha, crie uma versão igual (...) faça a adaptação necessária pro vídeo dos contos com
estilo pra dormir". Análise: 123 BPM com bumbo, −14 LUFS, banda cheia, silêncio digital aos 26 s → como está, não.
"Faça a adaptação agora."

A adaptação:
  · a MELODIA é a dele: transcrita da gravação (pyin, ver transcrever()), em si menor pentatônico (si ré mi fá# lá + dó#),
    as 7 frases principais com o mesmo contorno, as mesmas notas e os mesmos deslizes do erhu;
  · METADE DO ANDAMENTO e mais solto (rubato, fim de frase alargado), com respiros de 4–7 s entre as frases;
  · SEM batida, sem baixo, sem banda: só a linha do arco, como um kokyū (o arco japonês, timbre irmão do erhu),
    tocada por um violino solo GRAVADO de verdade (VSCO-2, arco com vibrato, piano), com portamento entre as notas,
    o "escorregão" de baixo nas notas longas, passa-baixa (som de tasto, abafado) e sala longa;
  · por baixo, a BASE DO CONTOS #2 sem mudar a composição (bordão de cordas em ré, shō, acordes lentos), na cor "yo"
    — que é exatamente o mesmo conjunto de notas da melodia (ré mi fá# lá si), por isso nada choca —, e o inverno do #3;
  · tudo amaciado, sem ataque, nada salta; −24 LUFS, e o ar do inverno por baixo do começo ao fim (sem silêncio digital).
Uso:
  python3 tema_erhu.py transcrever REF.mp3      → imprime as notas da gravação (a fonte das frases abaixo)
  python3 tema_erhu.py demo                     → /tmp/claude-0/contos3/erhu/Tema_erhu_para_dormir.wav (~2 min)
  python3 tema_erhu.py frase N SAIDA.wav        → só a linha do arco da frase N (para encaixar no episódio)"""
import importlib.util, json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

AQUI = Path(__file__).parent
spec = importlib.util.spec_from_file_location("trilha_c3", AQUI / "trilha_c3.py")
T3 = importlib.util.module_from_spec(spec); spec.loader.exec_module(T3)
T2 = T3.T2
import orquestra as ORQ  # noqa: E402  (o caminho das ferramentas foi posto pela trilha do #2)

SR = T2.SR
OUT = Path("/tmp/claude-0/contos3/erhu"); OUT.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- a melodia dele (MIDI, unidades de ~0,6 s)
# tiradas da transcrição (tempos na gravação original entre parênteses)
FRASES = [
    [(71, 3), (74, 2), (76, 1), (78, 5)],                                                         # (0,0–4,8)
    [(66, 2), (69, 1), (71, 3), (69, 1), (71, 1), (76, 4)],                                       # (7,6–12,6)
    [(66, 1), (71, 1), (74, 3), (76, 1), (74, 1), (73, 2), (74, 2), (73, 1), (71, 5)],             # (15,2–22,0)
    [(71, 1), (74, 3), (74, 1), (71, 1), (69, 1), (71, 1), (69, 1), (66, 1), (64, 2), (66, 4)],    # (38,8–44,6)
    [(71, 1), (73, 1), (74, 3), (76, 1), (78, 1), (81, 2), (78, 5)],                              # (46,5–49,6)
    [(64, 1), (66, 2), (64, 1), (66, 3), (74, 2), (71, 1), (74, 4)],                              # (57,0–62,0)
    [(76, 1), (74, 1), (71, 2), (69, 1), (71, 1), (69, 1), (66, 1), (69, 2), (71, 7)],             # (63,6–67,3), o fim
]
U = 0.62   # a unidade: o "colcheia" do original (0,244 s a 123 BPM) × ~2,5 → metade do andamento e mais solto


# ---------------------------------------------------------------- o arco (violino solo gravado, tocado como kokyū)
_O = [None]
def amostra(m):
    if _O[0] is None: _O[0] = ORQ.Orquestra(1.0)
    x = _O[0]._amostra("vln", m, "p")                    # a gravação mais próxima, já transposta (≤ 1,5 st)
    if ORQ.SR != SR: x = ORQ.reamostrar(x, SR / ORQ.SR)
    return x


def ler_com_deslize(x, n, de_st, g):
    """lê n amostras de x; nos primeiros g s a altura vem de de_st semitons até 0 (curva suave) = portamento real
    (a gravação é tocada mais rápida/lenta, como o dedo escorregando na corda)"""
    gi = max(1, int(g * SR)); s = np.ones(n)
    if de_st:
        k = np.arange(min(gi, n)) / gi; c = k * k * (3 - 2 * k)
        s[:len(k)] = 2 ** (de_st * (1 - c) / 12)
    pos = np.concatenate([[0.0], np.cumsum(s)[:-1]]); pos = np.minimum(pos, len(x) - 2)
    i = pos.astype(int); f = (pos - i)[:, None]
    return (x[i] * (1 - f) + x[i + 1] * f).astype(np.float32)


def frase(notas, rng, u=U, vel=1.0):
    durs = [d * u * rng.uniform(0.93, 1.08) for _, d in notas]
    durs[-1] *= 1.35; durs[-2] *= 1.15                    # o fim da frase alarga
    total = sum(durs) + 2.5; y = np.zeros((int(total * SR), 2), np.float32); t = 0.0; ant = None
    for k, ((m, _), d) in enumerate(zip(notas, durs)):
        if ant is None: de, g = (-2 if d > 1.5 else 0), 0.30   # a 1ª nota longa entra escorregando de baixo
        else:
            salto = m - ant; de = -salto
            g = 0.24 if abs(salto) >= 3 else 0.14
            if salto < 0: g = 0.16
        if d > 2.5 and ant is not None and abs(m - ant) < 3: de, g = -1, 0.22   # nota longa: o "escorregão" do erhu
        ultima = k == len(notas) - 1; xf = 0.09                 # troca de arco: 0,09 s (antes 0,35 s encobria as notas curtas)
        x = amostra(m); n = int((d + (1.1 if ultima else xf)) * SR)
        s = ler_com_deslize(x, n, de, g)
        e = np.ones(n); a = int((0.26 if ant is None else xf) * SR); r = int((1.1 if ultima else xf) * SR)
        e[:a] = np.sin(np.linspace(0, np.pi / 2, a)) ** 2; e[-r:] *= np.cos(np.linspace(0, np.pi / 2, r)) ** 2
        tt = np.arange(n) / SR; inc = 0.82 + 0.18 * np.sin(np.pi * np.clip(tt / max(d, 0.3), 0, 1))  # o arco respira
        s = s * (e * inc * vel)[:, None]
        i = int(t * SR); y[i:i + n] += s[: len(y) - i]; t += d; ant = m
    y = sosfilt(butter(2, 3000, fs=SR, output="sos"), y, axis=0)        # tasto: abafado, sem brilho
    y = sosfilt(butter(2, 220, "hp", fs=SR, output="sos"), y, axis=0)
    return y, t


def sala(y, rng, seg=4.5, mix=0.42):
    n = int(seg * SR); tt = np.arange(n) / SR
    ir = rng.standard_normal((n, 2)).astype(np.float32) * np.exp(-tt / 1.4)[:, None]
    ir = sosfilt(butter(2, 3200, fs=SR, output="sos"), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
    mol = np.stack([fftconvolve(y[:, c], ir[:, c])[: len(y)] for c in range(2)], 1)
    return y * (1 - mix) + mol * mix * 1.6


# ---------------------------------------------------------------- a peça inteira (demo)
T2.COR["tema"] = dict(esc="yo", tensao=0.0, fio=False, chuva=0.16, koto=0.0)
T3.CAMAS["tema"] = ("c3_vento_interior", [("c3_fogo_lenha", 0.35), ("c3_vento_pinheiros", 0.22)])


def linha_do_arco(rng, ini=9.0):
    """as 7 frases com respiros; devolve (áudio, duração)"""
    partes, t = [], ini
    for k, f in enumerate(FRASES):
        y, d = frase(f, rng, vel=0.9 if k in (4,) else 1.0)
        partes.append((t, y)); t += d + rng.uniform(4.0, 7.0) + (3.0 if k in (2, 4) else 0.0)   # pausa maior entre as partes
    fim = t + 10.0; out = np.zeros((int(fim * SR) + SR * 5, 2), np.float32)
    for t0, y in partes:
        i = int(t0 * SR); out[i:i + len(y)] += y
    return out, fim


def demo():
    rng = np.random.default_rng(1912)
    arco, dur = linha_do_arco(rng)
    base = OUT / "base_tema.wav"
    PRE = 4.0   # a base começa 4 s antes e esse trecho sai: abre já com o inverno soando e o bonshō só ressoando (sem golpe)
    T3.compor("tema", dur + PRE, [], base, 1912)           # a base do #2 (cor yo) + inverno, sem koto (a melodia é o arco)
    b, _ = sf.read(str(base), dtype="float32", always_2d=True); b = b[int(PRE * SR):]
    arco = sala(arco[: len(b)], rng)
    if len(arco) < len(b): arco = np.vstack([arco, np.zeros((len(b) - len(arco), 2), np.float32)])
    arco = T2.amaciar(arco, 7.0)
    rb = np.sqrt(np.mean(b ** 2)) + 1e-9; ra = np.sqrt(np.mean(arco[arco.any(1)] ** 2)) + 1e-9
    y = b + arco * (rb / ra) * 1.25                       # o arco ~2 dB sobre a base: presente, mas longe
    # entrada e saída sem chegar a zero (nunca silêncio digital): de −30 dB até o nível cheio
    f = int(6 * SR); y[-f:] *= (0.03 + 0.97 * np.cos(np.linspace(0, np.pi / 2, f)) ** 2)[:, None]
    f = int(3 * SR); y[:f] *= (0.03 + 0.97 * np.sin(np.linspace(0, np.pi / 2, f)) ** 2)[:, None]
    bruto = OUT / "tema_bruto.wav"; sf.write(str(bruto), y, SR, subtype="FLOAT")
    saida = OUT / "Tema_erhu_para_dormir.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(bruto), "-af", "loudnorm=I=-24:TP=-6:LRA=5",
                    "-ar", "48000", "-c:a", "pcm_s24le", str(saida)], check=True)
    bruto.unlink(); base.unlink()
    print("ok", saida, round(dur, 1), "s", flush=True)


def transcrever(ref):
    import librosa
    y, sr = librosa.load(ref, sr=22050, mono=True)
    y = sosfilt(butter(4, [280, 2600], "bp", fs=sr, output="sos"), y)
    f0, vf, vp = librosa.pyin(y, fmin=250, fmax=1400, sr=sr, frame_length=2048, hop_length=256)
    t = librosa.times_like(f0, sr=sr, hop_length=256); nm = "C C# D D# E F F# G G# A A# B".split(); ult = None
    for ti, f, v, p in zip(t, f0, vf, vp):
        if v and p > 0.35 and f == f:
            m = int(round(librosa.hz_to_midi(f)))
            if m != ult: print(f"{ti:6.2f} {nm[m % 12]}{m // 12 - 1}"); ult = m


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["transcrever"]: transcrever(a[1])
    elif a[:1] == ["frase"]:
        y, d = frase(FRASES[int(a[1])], np.random.default_rng(int(a[1])))
        sf.write(a[2], y if a[3:4] == ["seco"] else sala(y, np.random.default_rng(7)), SR, subtype="PCM_24")
    else: demo()
