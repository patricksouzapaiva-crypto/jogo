"""Contos do Abrigo #2 — trilha do FECHO (a sala das cem velas + a fala do Vigia). 06/12, usuário: "caprichar na
trilha sonora pra realmente ser um vídeo de terror com narração boa e para dormir" + "não pode dar sustos".

Terror sem susto: o medo vem do que fica parado e grave, nunca de pancada.
  - volume quase constante: tudo passa por amaciar() (nenhum pico 9 dB acima da média) + compressor + limitador;
  - a tensão é a SEGUNDA MENOR (ré contra mi♭) em cordas reais pp, que incha e desincha em 20–30 s, e um fio de
    violinos agudíssimo, quase inaudível (o "frio na nuca");
  - cada vela apagada: o sopro + uma nota de koto que DESCE (ré4 → si♭3 → lá3 → sol3 → mi♭3), como uma contagem;
  - sob a voz: só o bordão e o koto nos respiros (nunca por cima de uma palavra);
  - em "noventa velas" o mi♭ some e a música resolve para a escala yo (ré–mi–sol–lá–si): descanso;
  - cama: chuva + grilos + a sala de madeira; no fim, só o ambiente, para quem dormiu.
Uso: python3 trilha_fecho.py DUR VOZ_INI VOZ_FIM T_90 SAIDA.wav [PAUSAS_JSON]"""
import json, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

RAIZ = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(RAIZ / "video" / "episodios" / "contos01-kaidan"))
import trilha_kaidan as TK  # noqa: E402
from trilha_kaidan import Mix, koto, shakuhachi, rin, amaciar, leito, chuva, frase_koto, frase_flauta, MIYAKO, YO, SR, hz  # noqa: E402
from orquestra import Orquestra  # noqa: E402

rng = np.random.default_rng(206); TK.rng = rng
T_APAGA = [5.0 + 3.2 * n for n in range(5)]          # = velas.py
DESCE = ["D4", "Bb3", "A3", "G3", "Eb3"]


def sopro():
    n = int(0.9 * SR); t = np.arange(n) / SR
    x = sosfilt(butter(2, [250, 2400], "band", fs=SR, output="sos"), rng.standard_normal(n))
    return x * np.minimum(1, t / 0.06) * np.exp(-t * 4.5) * 0.06


# 06/12 (2ª revisão, usuário: "não lembra em nada o tema japonês, tem que adaptar aos instrumentos japoneses e
# estilo japonês"): agora é música japonesa de verdade. APROVADA (06/12: "Agora sim excelente") — manter este estilo.
#   SHŌ (órgão de boca do gagaku): a cama harmônica, em cachos (aitake) que respiram em ondas de 8–12 s — o som mais
#        "japonês antigo" que existe; em miyako (ré–mi♭–sol–lá) na parte tensa, em yo (ré–mi–lá–si) no descanso;
#   KOTO gravado (VCSL, dan tranh, família do koto) com oshide (a mão aperta a corda e a nota sobe), trêmulo e o
#        motivo do #1 em rubato; nas velas, a contagem que desce;
#   SHAKUHACHI respondendo o koto (meri, sopro, vibrato no fim);
#   RIN e BONSHŌ (sinos de templo gravados) raros, longe, sempre baixos;
#   e, como no #1, só um bordão grave de violoncelo/contrabaixo por baixo, quase inaudível.
MIY = ["D3", "Eb3", "G3", "A3", "Bb3", "D4", "Eb4", "G4", "A4", "Bb4", "D5", "Eb5", "G5"]
YOE = ["D3", "E3", "G3", "A3", "B3", "D4", "E4", "G4", "A4", "B4", "D5", "E5", "G5"]
SHO_A = [["D4", "Eb4", "A4", "D5"], ["G4", "A4", "D5", "Eb5"], ["D4", "G4", "A4", "Bb4"], ["Eb4", "G4", "A4", "D5"]]
SHO_C = [["D4", "E4", "A4", "B4", "E5"], ["G4", "A4", "D5", "E5"], ["E4", "A4", "B4", "E5"], ["D4", "A4", "B4", "E5"]]
KV = 0.45                                          # o koto gravado ataca forte: tudo nele x0.45
MOT = [[8, 9, 8, 7, 6, 5], [5, 7, 8, 10, 9, 8], [10, 9, 8, 7, 8], [5, 6, 5, 3, 2, 3], [7, 8, 9, 8, 7, 6, 5]]


def sho(notas, d, vel=0.05):
    """palheta livre do shō: harmônicos ímpares fortes, um leve zumbido de palheta, entra e sai respirando"""
    n = int(d * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for nm in notas:
        f = hz(nm) * (1 + rng.uniform(-0.0015, 0.0015))
        ph = rng.random() * 6
        for h, a in ((1, 1.0), (2, 0.35), (3, 0.55), (4, 0.15), (5, 0.3), (7, 0.12), (9, 0.06)):
            if f * h < 9000: y += a * np.sin(2 * np.pi * f * h * t * (1 + 0.0007 * np.sin(2 * np.pi * 0.21 * t + ph)) + ph * h)
    ar = sosfilt(butter(2, [1500, 6000], "band", fs=SR, output="sos"), rng.standard_normal(n)) * 0.04
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.4            # o fôlego: cresce e some
    y = (y / len(notas) + ar) * env
    y = sosfilt(butter(2, 5500, fs=SR, output="sos"), y)
    return y / (np.abs(y).max() + 1e-9) * vel


def koto_frase(j, t, esc, mot, vel=0.55, pan=0.1):
    vel *= KV
    """o motivo no koto gravado: rubato, oshide na penúltima, às vezes trêmulo na nota final"""
    for k, g in enumerate(mot):
        nm = esc[max(0, min(len(esc) - 1, g))]; ult = k == len(mot) - 1
        oshi = 1.0 if (k == len(mot) - 2 and rng.random() < 0.6) else 0.0
        j.koto(nm, t, vel * rng.uniform(0.8, 1.0), din="mf", oshi=oshi, oshi_t=rng.uniform(0.3, 0.6),
               vib=ult and rng.random() < 0.5, pan=pan + rng.uniform(-0.15, 0.15))
        t += (rng.uniform(1.8, 2.6) if ult else rng.uniform(0.6, 1.15)) * (1 + 0.07 * k)
    return t


def compor(dur, vi, vf, t90, respiros, saida):
    sys.path.insert(0, str(RAIZ / "video" / "painel" / "ferramentas"))
    from japao import Japao
    M = Mix(dur); j = Japao(dur + 5); j.rng = rng
    # bordão grave (como no #1)
    t = 0.5
    while t < dur - 8:
        d = rng.uniform(22, 28); j.cresc("vc", "D2", t, d + 4, 0.02, 0.06, pan=-0.2); j.cresc("cb", "D2", t + 3, d, 0.0, 0.035); t += d
    # shō: cachos respirando, sobrepostos
    t, k = 0.0, 0
    while t < dur - 6:
        c = (SHO_A if t < t90 - 3 else SHO_C)[k % 4]; d = rng.uniform(9, 12)
        M.por(sho(c, d, 0.07 if vi - 1 < t < t90 else 0.09), t, pan=rng.uniform(-0.25, 0.25)); t += d * 0.45; k += 1
    # antes das velas: o bonshō bem longe e o koto apresentando o tema
    j.bonsho(0.6, vel=0.09, pan=-0.3)
    koto_frase(j, 1.6, MIY, MOT[0], vel=0.5)
    # as velas: sopro + o koto que desce (com a corda afrouxando: hiki)
    for n, ta in enumerate(T_APAGA):
        M.por(sopro(), ta - 0.05, pan=rng.uniform(-0.2, 0.2))
        j.koto(DESCE[n], ta + 0.35, 0.45 * KV, din="mf", oshi=-0.5 if n % 2 else 0.0, oshi_t=0.8, vib=True, pan=0.15)
    j.shakuhachi("A4", T_APAGA[-1] + 1.0, 4.0, vel=0.35)
    j.rin(T_APAGA[-1] + 0.6, vel=0.10, pan=0.3)
    # antes da voz começar, o shakuhachi responde
    # sob a voz: nos respiros, koto (1–3 notas) ou shakuhachi, pp
    vez = 0
    for a, b in respiros:
        if b - a < 2.2 or a > t90 + 0.5: continue
        if vez % 2 == 0: koto_frase(j, a + 0.25, MIY, MOT[int(rng.integers(0, len(MOT)))][-3:], vel=0.32)
        else: j.shakuhachi(rng.choice(["A4", "G4", "D5"]), a + 0.3, min(3.2, b - a + 0.6), vel=0.22)
        vez += 1
    # "noventa velas": o rin, e o yo se abre
    j.rin(t90 - 0.2, vel=0.09, k=1, pan=0.3)
    j.koto_trem("A3", t90 + 0.4, 3.0, vel=0.3 * KV, pan=-0.1)
    tm = max(vf + 2.0, t90 + 5.0)
    tm = koto_frase(j, tm, YOE, MOT[1], vel=0.45) + 1.5
    if tm < dur - 16:
        j.shakuhachi("A4", tm, 4.0, vel=0.3); j.shakuhachi("E5", tm + 4.3, 3.2, vel=0.26); j.shakuhachi("D5", tm + 7.8, 5.0, vel=0.28)
        tm += 13.5
    if tm < dur - 12: koto_frase(j, tm, YOE, [8, 7, 5, 3, 5], vel=0.38)
    j.bonsho(dur - 11, vel=0.07, pan=0.2)
    trans = Path(saida).with_suffix(".orq.wav"); j.salvar(str(trans), rev=0.5, corte=dur)
    orq, _ = sf.read(str(trans), always_2d=True); trans.unlink()
    ir_n = int(3.8 * SR); tt = np.arange(ir_n) / SR
    ir = rng.standard_normal((ir_n, 2)).astype(np.float32) * np.exp(-tt / 1.1)[:, None]
    ir = sosfilt(butter(2, 3800, fs=SR, output="sos"), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
    mol = np.stack([fftconvolve(M.y[:, c], ir[:, c])[:M.n] for c in range(2)], 1)
    L = M.n; orq = orq[:L]
    if len(orq) < L: orq = np.vstack([orq, np.zeros((L - len(orq), 2))])
    musica = (M.y * 0.8 + mol * 0.5) + orq * 1.0
    musica = amaciar(amaciar(musica, 7.0), 6.0)              # nenhum ataque de corda salta da cama
    cama = chuva(dur)[:L] * 0.22 + leito(["ep10_arrozal_noite", "ep09_mata_noite"], dur)[:L] * 0.16
    y = amaciar(cama, 9.0) * 0.4 + amaciar(musica, 12.0) * 1.0
    y = sosfilt(butter(2, 10000, fs=SR, output="sos"), y, axis=0)
    y = sosfilt(butter(2, 35, "hp", fs=SR, output="sos"), y, axis=0)
    y = amaciar(y, 8.0)
    a = np.abs(y).mean(1); rms = np.sqrt(sosfilt(butter(1, 0.25, fs=SR, output="sos"), a ** 2).clip(1e-10))
    alvo = np.median(rms[int(4 * SR):-int(10 * SR)]); g = np.clip((alvo / rms) ** 0.5, 0.5, 2.0)
    y = y * sosfilt(butter(1, 0.5, fs=SR, output="sos"), g)[:, None]
    env = np.ones(L); f1, f2 = int(3 * SR), int(8 * SR); env[:f1] = np.linspace(0, 1, f1); env[-f2:] = np.linspace(1, 0, f2)
    y = y / (np.abs(y).max() + 1e-9) * 0.7
    # a mesma cadeia final da trilha do #1 (compressor lento + limitador + loudnorm com pouca dinâmica)
    import subprocess
    tmp = Path(saida).with_suffix(".tmp.wav"); sf.write(str(tmp), y.astype(np.float32), SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af",
                    "acompressor=threshold=-32dB:ratio=3:attack=8:release=600:makeup=1,alimiter=limit=0.35:attack=3:release=200,"
                    f"loudnorm=I=-24:TP=-6:LRA=5,afade=t=in:d=3,afade=t=out:st={dur - 8:.2f}:d=8", "-ar", str(SR), str(saida)], check=True)
    tmp.unlink(); print("ok", saida, f"{dur:.0f}s")


if __name__ == "__main__":
    dur, vi, vf, t90 = map(float, sys.argv[1:5]); saida = sys.argv[5]
    resp = json.load(open(sys.argv[6])) if len(sys.argv) > 6 else []
    compor(dur, vi, vf, t90, resp, saida)
