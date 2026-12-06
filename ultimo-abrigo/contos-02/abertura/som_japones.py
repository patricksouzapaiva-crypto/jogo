"""Contos do Abrigo #2 — som da ABERTURA no estilo japonês aprovado no fecho (06/12: "Agora sim excelente";
usuário: "coloque um som de abertura novo e mais bem feito"). Mesma paleta e a mesma cadeia final do fecho
(fecho/trilha_fecho.py): shō em cachos, koto gravado (VCSL) com oshide, shakuhachi, rin/bonshō, bordão grave.
Sem sustos: tudo passa pelo amaciar() + compressor lento + loudnorm com pouca dinâmica.

Roteiro (tempos de abertura.py: T_I = 10.0 entra na sala, T_C = 19.4 a luz da chama vira o chão, fim 41.4):
  0–10   o vale: grilos e mata (gravações reais), um fio de rio, bonshō longe; shō em miyako; o shakuhachi
         canta o tema do #1 enquanto a câmera chega na porta;
  ~9.5   atravessa a porta: o shō incha devagar, o ambiente de fora abafa e vira a sala (vela crepitando);
  10–19  a sala: o koto apresenta o tema (rubato, oshide); a câmera entra na chama: shō sobe, rin na luz branca;
  19–41  o livro: papel, a capa assenta (baque macio), o título com duas notas de koto, a ilustração vira o mundo
         (rin + shakuhachi); o shō resolve para yo (ré–mi–lá–si).
Uso: python3 som_japones.py SAIDA.wav"""
import sys, subprocess
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "fecho"))
import trilha_fecho as TF  # noqa: E402  (traz trilha_kaidan, Japao etc.)
from trilha_fecho import (Mix, sho, koto_frase, amaciar, leito, MIY, YOE, SHO_A, SHO_C, MOT, SR, RAIZ)  # noqa: E402
sys.path.insert(0, str(AQUI))
import som as S  # noqa: E402  (efeitos: papel, baque, crepitar, rio, sala)

rng = np.random.default_rng(1902); TF.rng = rng; TF.TK.rng = rng
T_I, T_C, DUR = 10.0, 19.4, 41.4


def mono48(x):
    return np.asarray(x, np.float32)          # som.py já é 48 kHz


def compor(saida):
    sys.path.insert(0, str(RAIZ / "video" / "painel" / "ferramentas"))
    from japao import Japao
    M = Mix(DUR); j = Japao(DUR + 5); j.rng = rng; L = M.n
    # ---- bordão grave
    j.cresc("vc", "D2", 0.5, 22, 0.02, 0.06, pan=-0.2); j.cresc("cb", "D2", 3, 18, 0.0, 0.035)
    j.cresc("vc", "D2", 21, 20, 0.05, 0.03, pan=-0.2); j.cresc("cb", "A1", 22, 18, 0.03, 0.02)
    # ---- shō: miyako até a luz da chama; yo no livro
    t, k = 0.3, 0
    while t < DUR - 5:
        c = (SHO_A if t < T_C - 1 else SHO_C)[k % 4]; d = rng.uniform(9, 12)
        v = 0.07 + (0.03 if T_I - 1.5 < t < T_I + 1 or T_C - 3 < t < T_C else 0)
        M.por(sho(c, d, v), t, pan=rng.uniform(-0.25, 0.25)); t += d * 0.45; k += 1
    # ---- o vale
    j.bonsho(0.8, vel=0.08, pan=-0.35)
    for nm_, d, t0 in (("A4", 3.6, 2.2), ("Bb4", 2.4, 5.6), ("A4", 2.0, 7.8), ("G4", 3.4, 9.6)):
        j.shakuhachi(nm_, t0, d, vel=0.26, pan=-0.15)
    # ---- a sala: o koto apresenta o tema
    tk = koto_frase(j, T_I + 1.4, MIY, MOT[0], vel=0.52)
    koto_frase(j, tk + 2.2, MIY, MOT[3][:4], vel=0.40)
    # ---- entrando na chama: um rin na luz
    j.rin(T_C - 0.1, vel=0.09, pan=0.25)
    # ---- o livro
    j.koto("D4", T_C + 9.2, 0.55 * TF.KV, din="mf", vib=True, pan=0.0)              # o título
    j.koto("A4", T_C + 9.65, 0.45 * TF.KV, din="mf", oshi=1.0, oshi_t=0.5, pan=0.15)
    j.shakuhachi("D5", T_C + 10.6, 4.2, vel=0.22, pan=-0.1)
    j.rin(T_C + 16.4, vel=0.09, k=1, pan=-0.25)                                       # a ilustração vira o mundo
    tk = koto_frase(j, T_C + 16.8, YOE, MOT[1], vel=0.46)
    j.shakuhachi("A4", min(tk + 0.5, DUR - 6), 4.5, vel=0.22)
    trans = Path(saida).with_suffix(".orq.wav"); j.salvar(str(trans), rev=0.5, corte=DUR)
    orq, _ = sf.read(str(trans), always_2d=True); trans.unlink()
    orq = orq[:L] if len(orq) >= L else np.vstack([orq, np.zeros((L - len(orq), 2))])
    ir_n = int(3.8 * SR); tt = np.arange(ir_n) / SR
    ir = rng.standard_normal((ir_n, 2)).astype(np.float32) * np.exp(-tt / 1.1)[:, None]
    ir = sosfilt(butter(2, 3800, fs=SR, output="sos"), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
    mol = np.stack([fftconvolve(M.y[:, c], ir[:, c])[:L] for c in range(2)], 1)
    musica = amaciar(amaciar((M.y * 0.8 + mol * 0.5) + orq, 7.0), 6.0)
    # ---- ambiente: fora (mata + grilos reais + rio) -> dentro (abafado, sala, vela) -> chão (vela perto)
    tt_ = np.arange(L) / SR
    fora = leito(["ep10_arrozal_noite", "ep09_mata_noite"], DUR)[:L] * 0.30
    fora[:, 0] += mono48(S.rio(DUR))[:L] * 0.035; fora[:, 1] += mono48(np.roll(S.rio(DUR), 900))[:L] * 0.035
    dentro_m = mono48(S.sala(DUR))[:L] * 0.03 + mono48(S.crepitar(DUR, 1.6))[:L] * 0.045
    dentro = np.stack([dentro_m, np.roll(dentro_m, 300)], 1)
    abaf = np.stack([sosfilt(butter(2, 1400, fs=SR, output="sos"), fora[:, c]) for c in range(2)], 1) * 0.6
    gf = 1 - TF.np.clip((tt_ - (T_I - 0.8)) / 1.6, 0, 1)                             # sai o de fora
    gd = np.clip((tt_ - (T_I - 0.6)) / 1.6, 0, 1)                                     # entra a sala
    amb = fora * gf[:, None] + (abaf * 0.7 + dentro) * gd[:, None]
    # efeitos do livro (macios)
    ef = np.zeros(L)
    def por(x, t, g):
        i = int(t * SR); x = mono48(x)[: L - i]; ef[i:i + len(x)] += x * g
    por(S.papel(0.8, 0.10), T_C + 5.3, 1.0); por(S.papel(2.6, 0.14), T_C + 5.8, 1.0)
    por(S.baque(), T_C + 8.85, 0.10); por(S.papel(0.6, 0.07), T_C + 9.0, 1.0)
    ef = sosfilt(butter(2, 8000, fs=SR, output="sos"), ef)
    ef2 = np.stack([ef, np.roll(ef, 200)], 1)
    y = amaciar(amb, 9.0) * 0.45 + musica * 1.0 + amaciar(ef2, 10.0) * 0.6
    y = sosfilt(butter(2, 10000, fs=SR, output="sos"), y, axis=0)
    y = sosfilt(butter(2, 35, "hp", fs=SR, output="sos"), y, axis=0)
    y = amaciar(y, 8.0); y = y / (np.abs(y).max() + 1e-9) * 0.7
    tmp = Path(saida).with_suffix(".tmp.wav"); sf.write(str(tmp), y.astype(np.float32), SR)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af",
                    "acompressor=threshold=-32dB:ratio=3:attack=8:release=600:makeup=1,alimiter=limit=0.35:attack=3:release=200,"
                    f"loudnorm=I=-22:TP=-5:LRA=6,afade=t=in:d=2.5,afade=t=out:st={DUR - 3:.2f}:d=3", "-ar", str(SR), str(saida)], check=True)
    tmp.unlink(); print("ok", saida)


if __name__ == "__main__":
    compor(sys.argv[1])
