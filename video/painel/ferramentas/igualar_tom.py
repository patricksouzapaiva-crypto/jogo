"""Iguala o tom da narração do Gemini (01/12). O TTS grava cada bloco num tom um pouco diferente (no Sorria, o bloco
das provas saiu ~2 semitons mais agudo e o usuário percebeu: "a narração fica diferente, tom de voz").
Mede o tom mediano numa janela de ±20 s e baixa só a DERIVA LONGA que passou de `--limite` semitons acima do tom do
Vigia (`--ref`, em semitons sobre 100 Hz; o grave é o tom natural dele e fica). A entonação de cada frase não muda.
Corta nos silêncios (>0,25 s), aplica rubberband com formantes preservados e mantém a duração exata.
Uso: python3 igualar_tom.py bloco.wav [mais.wav ...] [--ref 1.2] [--limite 1.0]
     (guarda o original em <nome>_orig.wav; rodar de novo parte sempre do original)"""
import argparse, shutil, subprocess, tempfile
from pathlib import Path
import numpy as np, parselmouth, soundfile as sf

ap = argparse.ArgumentParser()
ap.add_argument("wavs", nargs="+"); ap.add_argument("--ref", type=float, default=1.2)
ap.add_argument("--limite", type=float, default=1.0); ap.add_argument("--max", type=float, default=3.0)
a = ap.parse_args()
TMP = Path(tempfile.mkdtemp())


def pedacos(y, sr, min_sil=0.25):
    """[(ini, fim)] em amostras: fala separada por silêncio"""
    m = y if y.ndim == 1 else y.mean(1)
    e = np.sqrt(np.convolve(m ** 2, np.ones(int(0.02 * sr)) / int(0.02 * sr), "same"))
    voz = e > max(1e-4, np.percentile(e, 95) * 0.03)
    cortes, i, n = [0], 0, len(voz)
    while i < n:
        if not voz[i]:
            j = i
            while j < n and not voz[j]: j += 1
            if (j - i) / sr >= min_sil and i > 0 and j < n: cortes.append((i + j) // 2)
            i = j
        else: i += 1
    cortes.append(n)
    return list(zip(cortes[:-1], cortes[1:]))


for w in map(Path, a.wavs):
    orig = w.with_name(w.stem + "_orig.wav")
    if not orig.exists(): shutil.copy(w, orig)
    y, sr = sf.read(orig); out = y.copy()
    p = parselmouth.Sound(str(orig)).to_pitch(time_step=0.01, pitch_floor=60, pitch_ceiling=350)
    f0 = p.selected_array["frequency"]; ts = p.xs()
    st = np.where(f0 > 0, 12 * np.log2(np.where(f0 > 0, f0, 1) / 100), np.nan)
    mud = []
    for i0, i1 in pedacos(y, sr):
        c = (i0 + i1) / 2 / sr; jan = st[(ts >= c - 20) & (ts <= c + 20)]
        if np.isfinite(jan).sum() < 50: continue
        d = np.nanmedian(jan) - a.ref
        if d <= a.limite: continue
        s = -min(d, a.max)
        f_in, f_out = TMP / "i.wav", TMP / "o.wav"; sf.write(f_in, y[i0:i1], sr)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(f_in), "-af",
                        f"rubberband=pitch={2 ** (s / 12):.5f}:formant=preserved:pitchq=quality", str(f_out)], check=True)
        z, _ = sf.read(f_out); z = z[:i1 - i0]
        if len(z) < i1 - i0: z = np.concatenate([z, np.zeros((i1 - i0 - len(z),) + z.shape[1:])])
        out[i0:i1] = z; mud.append(s)
    sf.write(w, out, sr)
    print(f"{w.name}: {len(mud)} trechos baixados" + (f" (média {np.mean(mud):+.2f} st)" if mud else ""))
