"""(Cópia de outros/videos-da-lala/scripts/kawaii.py com o cravo a mais.)
Banda "kawaii" com gravações REAIS, estendendo o motor de orquestra (video/painel/ferramentas/orquestra.py, só leitura).

Bibliotecas CC0, fora do repositório:
- VSCO-2 CE em ~/.cache/vsco (git clone https://github.com/sgossner/VSCO-2-CE)
- VCSL em ~/.cache/vcsl (git clone https://github.com/sgossner/VCSL)

Instrumentos novos: piano de cauda Steinway (com e sem pedal), glockenspiel, vibrafone, marimba, xilofone, kalimba,
ocarina (com e sem vibrato), strumstick dedilhado; bateria pop: bumbo, caixa, palmas, chimbal (fechado/aberto),
cajón, chocalho, pandeiro, sinos de vento. A sala é menor e mais seca que a da orquestra (estúdio pequeno, ~0,9 s).

Uso: k = Kawaii(dur); k.toque("glock_k", "D6", t, vel); k.golpe("palma", t, vel); k.salvar(arq)
"""
import glob, re, sys
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "video/painel/ferramentas"))
from orquestra import Orquestra, SR, midi  # noqa: E402

V = Path.home() / ".cache" / "vcsl"
I = V / "Idiophones/Struck Idiophones"

# nome -> (padrão, regex com (nota)(dinâmica))
TONAIS = {
    "piano_k": ("Chordophones/Zithers/Grand Piano, Steinway B/Sus/*_rr1.wav", r"Close_([A-G]#?\d)_vl(\d)"),
    "piano_seco": ("Chordophones/Zithers/Grand Piano, Steinway B/NoSus/*_rr1.wav", r"Close_([A-G]#?\d)_vl(\d)"),
    "glock_k": ("Idiophones/Struck Idiophones/Glockenspiel/*.wav", r"glock_(soft|medium|loud)_([A-G]#?\d)"),
    "vibra": ("Idiophones/Struck Idiophones/Vibraphone/Soft Mallets/*_rr1_*.wav", r"soft_([A-G]#?\d)_v(\d)"),
    "vibra_duro": ("Idiophones/Struck Idiophones/Vibraphone/Hard Mallets/*_rr1_*.wav", r"hard_([A-G]#?\d)_v(\d)"),
    "marimba": ("Idiophones/Struck Idiophones/Marimba/*.wav", r"_([A-G]#?\d)_(soft|med|loud)"),
    "xilo": ("Idiophones/Struck Idiophones/Xylophone/Hard Mallets/*.wav", r"Hard_([A-G]#?\d)_(pp|ff)"),
    "kalimba": ("Idiophones/Plucked Idiophones/Kalimba, Tanzania/*.wav", r"Main_([A-G]#?\d)_k\d+_()"),
    "ocarina": ("Aerophones/Edge-blown Aerophones/Ocarina, Typical/Sustains/Sus/*.wav", r"Sus_([A-G]#?\d)()"),
    "ocarina_vib": ("Aerophones/Edge-blown Aerophones/Ocarina, Typical/Sustains/SusVib/*.wav", r"SusVib_([A-G]#?\d)()"),
    # canal de curiosidades: cravo flamengo (clima de manuscrito antigo) e celesta
    "cravo": ("Chordophones/Zithers/Harpsichord, Flemish/Sustains/*/*_rr1.wav", r"Far_([A-G]#?\d)_rr1()"),
    "strum": ("Chordophones/Composite Chordophones/Strumstick/Finger/*_rr1.wav", r"Main_([A-G]#?\d)_vl(\d)"),
}
DIN = {"1": "p", "2": "p", "3": "m", "4": "f", "soft": "p", "medium": "m", "med": "m", "loud": "f", "pp": "p", "ff": "f", "": "p"}

PERC = {
    "bumbo_k": "Membranophones/Struck Membranophones/Bass Drum 1/BDrumNew_hit_*.wav",
    "caixa_k": "Membranophones/Struck Membranophones/Snare Drum, Modern 1/Snare2_HitNS_*.wav",
    "palma": "Idiophones/Struck Idiophones/Claps/Clap_rr*.wav",
    "chimbal": "Idiophones/Struck Idiophones/Hi-Hat Cymbal/HiHat_HitC_v*_rr*_Mid.wav",
    "chimbal_aberto": "Idiophones/Struck Idiophones/Hi-Hat Cymbal/HiHat_HitO_rr*_Mid.wav",
    "cajon_grave": "Idiophones/Struck Idiophones/Cajon/Cajon_hit1_*.wav",
    "cajon_agudo": "Idiophones/Struck Idiophones/Cajon/Cajon_hit2_*.wav",
    "chocalho": "Idiophones/Struck Idiophones/Shaker, Small/Mid_ShakerDouble_*.wav",
    "pandeiro": "Idiophones/Struck Idiophones/Tambourine 1/Tamb1_Hit_*.wav",
    "pandeiro_rolo": "Idiophones/Struck Idiophones/Tambourine 1/Tamb1_Roll_*.wav",
    "sinos_vento": "Idiophones/Struck Idiophones/Mark Trees/Legacy/windchimes_*Asc1.wav",
    "triangulo": "Idiophones/Struck Idiophones/Triangles/*.wav",
}


class Kawaii(Orquestra):
    def __init__(self, dur, seed=7):
        super().__init__(dur)
        for g, (pad, rx) in TONAIS.items():
            for f in glob.glob(str(V / pad)):
                m = re.search(rx, Path(f).name)
                if not m:
                    continue
                a, b = m.group(1), m.group(2)
                nota, din = (b, a) if g == "glock_k" else (a, b)   # glock: dinâmica vem antes da nota
                self.tab.setdefault(g, []).append((midi(nota), DIN.get(din, "p"), f))
        for g, pad in PERC.items():
            self.perc[g] = sorted(glob.glob(str(V / pad)))
        faltando = [g for g in list(TONAIS) if not self.tab.get(g)] + [g for g in PERC if not self.perc.get(g)]
        if faltando:
            raise SystemExit(f"amostras não encontradas: {faltando} (clonar VCSL em ~/.cache/vcsl)")
        self.rng = np.random.default_rng(seed)

    # humanização leve: tempo e força variam um pouco
    def h(self, t, vel, dt=0.008, dv=0.12):
        return t + self.rng.normal(0, dt), vel * (1 + self.rng.uniform(-dv, dv))

    def bater(self, tipo, t, vel=0.7, pan=0.0, transp=0):
        t, vel = self.h(t, vel)
        self.golpe(tipo, max(0, t), vel, int(self.rng.integers(0, 99)), pan, transp)

    def tocar(self, g, n, t, vel=0.7, pan=0.0, din="m", dur=None, molhado=0.7):
        t, vel = self.h(t, vel, 0.006, 0.1)
        self.toque(g, n, max(0, t), vel, pan, din, dur, molhado=molhado)

    def acorde(self, g, notas, t, vel=0.5, pan=0.0, din="m", dur=None, arpejo=0.012):
        for k, n in enumerate(notas):
            self.tocar(g, n, t + k * arpejo, vel, pan + (k - len(notas) / 2) * 0.08, din, dur)

    def sub(self, n, t, d, vel=0.5):
        """grave senoidal (só reforça o contrabaixo real por baixo, abaixo de 120 Hz)"""
        f = 440 * 2 ** ((midi(n) - 69) / 12)
        k = int(d * SR); tt = np.arange(k) / SR
        env = np.minimum(1, tt / 0.005) * np.exp(-tt * 3.0) * np.minimum(1, (d - tt) / 0.03).clip(0)
        x = (np.sin(2 * np.pi * f * tt) * env * 0.12).astype(np.float32)
        self._por(np.stack([x, x], 1), t, vel, 0.0, molhado=0.0)

    def salvar(self, arq, rev=0.18, sala=0.9, brilho=9000, quente=False, fade_in=0.0, fade_out=2.0, corte=None):
        n = int(sala * 2.5 * SR); tt = np.arange(n) / SR; rng = np.random.default_rng(11)
        ir = rng.standard_normal((n, 2)).astype(np.float32) * np.exp(-tt / (sala / 3))[:, None]
        ir = sosfilt(butter(2, 6000, fs=SR, output="sos"), ir, axis=0)
        ir[: int(0.012 * SR)] *= np.linspace(0, 1, int(0.012 * SR))[:, None]
        ir /= np.sqrt((ir ** 2).sum(0))
        mol = np.stack([fftconvolve(self.buf[:, c], ir[:, c])[: len(self.buf)] for c in range(2)], 1)
        y = self.seco + self.buf * (1 - rev) + mol * rev * 2.0
        y = sosfilt(butter(2, 35, "hp", fs=SR, output="sos"), y, axis=0)
        y = sosfilt(butter(2, brilho, fs=SR, output="sos"), y, axis=0)
        if quente:   # lo-fi: tira um pouco do agudo e satura de leve
            y = sosfilt(butter(1, 5200, fs=SR, output="sos"), y, axis=0)
            y = np.tanh(y / (np.abs(y).max() + 1e-9) * 1.6) / np.tanh(1.6)
        if corte:
            y = y[: int(corte * SR)]
        else:
            e = np.abs(y).max(1); y = y[: int(np.nonzero(e > e.max() * 0.003)[0][-1]) + SR // 2]
        if fade_in:
            k = int(fade_in * SR); y[:k] *= np.linspace(0, 1, k)[:, None]
        if fade_out:
            k = int(fade_out * SR); y[-k:] *= np.linspace(1, 0, k)[:, None] ** 1.5
        # compressão suave (cola a mistura) + normalização
        pico = np.abs(y).max() + 1e-9; y = y / pico
        y = np.tanh(y * 1.3) / np.tanh(1.3)
        y *= 0.89 / (np.abs(y).max() + 1e-9)
        sf.write(arq, y.astype(np.float32), SR)
        return arq


if __name__ == "__main__":
    k = Kawaii(6)
    for i, g in enumerate(TONAIS):
        print(g, len(k.tab[g]), "amostras, faixa", min(m for m, _, _ in k.tab[g]), "-", max(m for m, _, _ in k.tab[g]))
    for g in PERC:
        print(g, len(k.perc[g]))
