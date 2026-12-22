"""Tira um silêncio do meio da música emendando batida com batida: python3 emendar.py IN.flac OUT.flac INI FIM (s, em volta do buraco)."""
import sys, numpy as np, soundfile as sf, librosa
ent, sai, g0, g1 = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
x, sr = sf.read(ent, dtype="float32", always_2d=True); m = x.mean(1); h = 512
o = librosa.onset.onset_strength(y=m, sr=sr, hop_length=h); C = librosa.feature.chroma_cqt(y=m, sr=sr, hop_length=h)
tempo, bt = librosa.beat.beat_track(onset_envelope=o, sr=sr, hop_length=h); bs = bt * h / sr; per = float(np.median(np.diff(bs)))
rms = librosa.feature.rms(y=m, hop_length=h, frame_length=2048)[0]; T = lambda t: int(t * sr / h)
best = None
for a in np.arange(g0 - 5, g0, .01):          # sai aqui ...
    for b in np.arange(g1, g1 + 4, .02):       # ... e entra aqui
        if abs(((b - a) / per) - round((b - a) / per)) > .03: continue
        i, j, w = T(a), T(b), T(1.0)
        if i - w < 0 or j + w >= len(o): continue
        # o que viria depois de a tem de parecer com o que vem depois de b, e o mesmo antes
        ant = np.corrcoef(o[i - w:i], o[max(0, j - w):j])[0, 1] if b - 1 > g1 else 0
        cr = float(np.mean(np.sum(C[:, i - T(.4):i] * C[:, j:j + T(.4)], 0)) / (np.linalg.norm(C[:, i - T(.4):i]) * np.linalg.norm(C[:, j:j + T(.4)]) / T(.4) + 1e-9))
        amp = -abs(20 * np.log10((rms[i - T(.4):i].mean() + 1e-6) / (rms[j:j + T(.4)].mean() + 1e-6))) / 6
        at = o[max(0, j - 2):j + 3].max() / (o.max() + 1e-9)
        s = cr + amp + .8 * at + .3 * ant - .3 * (b - a)
        if best is None or s > best[0]: best = (s, a, b, cr, amp, at)
s, a, b, *r = best; f = int(.06 * sr); ia, ib = int(a * sr), int(b * sr)
k = np.linspace(0, np.pi / 2, f)[:, None]
y = np.vstack([x[:ia - f], x[ia - f:ia] * np.cos(k) + x[ib - f:ib] * np.sin(k), x[ib:]])
sf.write(sai, y, sr); print(f"andamento {60/per:.1f}, tirou {a:.2f}-{b:.2f} s ({(b-a)/per:.2f} batidas), nota {s:.2f}", [round(float(v), 2) for v in r], f"fica {len(y)/sr:.1f} s")
e = lambda t: 20 * np.log10(np.sqrt(np.mean(y[int(t * sr):int((t + .25) * sr)] ** 2)) + 1e-9)
print(" ".join("%d" % e(t) for t in np.arange(a - 3, a + 3, .25)))
