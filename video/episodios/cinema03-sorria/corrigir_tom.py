"""01/12 (usuário: "em vários momentos a narração fica diferente, tom de voz, entonação"): o Gemini gravou o bloco das
provas (e um trecho do julgamento) ~2 semitons mais agudo. Mede o tom de cada fala, suaviza (5 falas) e devolve ao tom
médio do episódio com rubberband (formantes preservados, duração intacta). Os cortes caem no silêncio entre as falas.
Uso: python3 corrigir_tom.py   (guarda a original em audio/voz_com_vinheta_limpa_orig.wav)"""
import json, shutil, subprocess, sys
from pathlib import Path
import numpy as np, parselmouth, soundfile as sf
AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI)); sys.path.insert(0, str(AQUI.parents[1] / "painel"))
import falas as F
from gerar import tokens as tk
V = AQUI / "audio/voz_com_vinheta_limpa.wav"; O = AQUI / "audio/voz_com_vinheta_limpa_orig.wav"
if not O.exists(): shutil.copy(V, O)
falas, *_ = F.ler(); ali = json.load(open(AQUI / "audio/alinhamento.json"))
snd = parselmouth.Sound(str(O)); pit = snd.to_pitch(time_step=0.01, pitch_floor=60, pitch_ceiling=350)
f0 = pit.selected_array["frequency"]; ts = pit.xs()
ini, seg = 0, []
for f in falas:
    n = len(tk(f)); a, b = ali[ini][0], ali[min(ini + n, len(ali)) - 1][1]; ini += n
    m = (ts >= a) & (ts <= b) & (f0 > 0)
    seg.append([a, b, float(np.median(12 * np.log2(f0[m] / 100))) if m.sum() >= 20 else np.nan])
med = np.array([s[2] for s in seg]); ref = np.nanmedian(med)
# só a deriva longa (o bloco inteiro mais agudo), nunca a entonação da frase: tom mediano numa janela de ±20 s
v = f0 > 0; stt = np.where(v, 12 * np.log2(np.where(v, f0, 1) / 100), np.nan)
ref = np.nanmedian(stt[(ts > 92) & (ts < 393)])   # o tom "de casa": blocos das pistas e dos suspeitos
sm = np.array([np.nanmedian(stt[(ts >= (s_[0] + s_[1]) / 2 - 20) & (ts <= (s_[0] + s_[1]) / 2 + 20)]) - ref for s_ in seg])
sh = np.where(sm > 1.2, -np.clip(sm, 0, 2.5), 0.0)   # só desce o que ficou agudo (o grave é o tom do Vigia); sh = np.round(sh * 2) / 2
sh[:12] = 0   # o gancho é grave de propósito (o sussurro do começo)
y, sr = sf.read(str(O)); out = y.copy()
cortes = [0.0] + [(seg[i][1] + seg[i + 1][0]) / 2 for i in range(len(seg) - 1)] + [len(y) / sr]
i = 0
while i < len(seg):
    j = i
    while j + 1 < len(seg) and sh[j + 1] == sh[i]: j += 1
    if sh[i] != 0:
        a, b = int(cortes[i] * sr), int(cortes[j + 1] * sr)
        tmp = Path("/tmp/claude-0/tom_in.wav"); sf.write(tmp, y[a:b], sr)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(tmp), "-af",
                        f"rubberband=pitch={2 ** (sh[i] / 12):.5f}:formant=preserved:pitchq=quality", "/tmp/claude-0/tom_out.wav"], check=True)
        z, _ = sf.read("/tmp/claude-0/tom_out.wav"); z = z[:b - a]
        if len(z) < b - a: z = np.concatenate([z, np.zeros((b - a - len(z),) + z.shape[1:])])
        out[a:b] = z
        print(f"falas {i}-{j} ({cortes[i]:.0f}-{cortes[j + 1]:.0f}s): {sh[i]:+.2f} st")
    i = j + 1
sf.write(str(V), out, sr); print("ok", V)
