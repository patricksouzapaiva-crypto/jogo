"""Contos do Abrigo #5 — trilha (26/12): cópia do trilha_c4.py (aprovado). Pela PAUTA, só mudam CAMAS e COR:
o ambiente do começo do ano (chuva fina de inverno no telhado e na varanda, o braseiro, o vento dentro da casa,
as gravações de chuva do #2) e a cor de cada conto.

Histórico do #3 (v3, 15/12):

Usuário (15/12), sobre a v2 só com koto/shakuhachi/shamisen: "não gostei, pegue a trilha do último episódio e faça
algumas melhorias, aquela trilha estava quase perfeita".
Então esta é a trilha do Contos #2 (contos-02/trilha.py, aprovada) chamada SEM MUDAR a composição:
  bordão grave de cordas, shō em cachos, acordes lentos de violas/violoncelo sob a voz, koto (dan tranh gravado)
  nos respiros da voz, segunda menor da tensão, fio agudo, rin/bonshō longe, mesma cadeia final (−22 LUFS).
As melhorias:
  1. SHAKUHACHI GRAVADO (Freesound 159550, CC0, 12 notas reais afinadas em inst2/) no lugar do sopro sintetizado;
  2. o ambiente é o INVERNO destes contos, não a chuva: vento dentro da casa, lareira estalando baixinho,
     vento nos pinheiros, nevasca ao longe, a cascata no conto 3 (gravações Sonniss GDC); sem grilos (é inverno);
  3. uma cor por conto (escala, tensão, sinos), como no #2;
  4. o koto aparece um pouco mais nas pausas.
Uso:
  python3 trilha_c3.py demo          → /tmp/claude-0/contos3/trilha_demo.wav (6 trechos de 42 s, pausas simuladas)
  python3 trilha_c3.py [seção ...]   → episódio, a partir de /tmp/claude-0/contos3/ep/{linha,palavras}.json
(a v2 só-japonesa, recusada, está no histórico do git)"""
import importlib.util, json, subprocess, sys
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt

AQUI = Path(__file__).parent; RAIZ = AQUI.parents[1]
spec = importlib.util.spec_from_file_location("trilha_c2", RAIZ / "ultimo-abrigo" / "contos-02" / "trilha.py")
T2 = importlib.util.module_from_spec(spec); spec.loader.exec_module(T2)
import japao  # noqa: E402  (o caminho das ferramentas já foi posto pela trilha do #2)
from orquestra import midi, reamostrar  # noqa: E402

SR = T2.SR
C3 = Path("/tmp/claude-0/contos3"); SFX = C3 / "sfx"; INST = C3 / "inst2"; EP = Path("/tmp/claude-0/contos5/ep"); MARG = T2.MARG


# ---------------------------------------------------------------- 1. shakuhachi gravado
_SH = {}
def _shaku(n):
    m = midi(n)
    if not _SH:
        for f in INST.glob("shaku_*.wav"):
            x, sr = sf.read(str(f), dtype="float32", always_2d=True)
            if sr != SR: x = reamostrar(x, SR / sr)
            if x.shape[1] == 1: x = np.repeat(x, 2, 1)
            _SH[int(f.stem.split("_")[1])] = x
    k = min(_SH, key=lambda q: abs(q - m)); x = _SH[k]
    if k != m: x = reamostrar(x, 2 ** ((k - m) / 12))
    return x


def shakuhachi_real(self, n, t, d, vel=0.5, pan=-0.2):
    x = _shaku(n); L = min(len(x), int((d + 1.0) * SR)); s = x[:L].copy()
    q = min(int(1.0 * SR), L // 2); s[-q:] *= (np.cos(np.linspace(0, np.pi / 2, q)) ** 2)[:, None]
    s /= np.sqrt(np.mean(s[: int(min(2, d) * SR)] ** 2)) + 1e-9; s *= 0.1   # o mesmo nível do sopro antigo
    self._por(s.astype(np.float32), t, vel, pan, molhado=1.0)


japao.Japao.shakuhachi = shakuhachi_real


# ---------------------------------------------------------------- 2. o inverno no lugar da chuva
_CACHE = {}
CHUVA = Path("/tmp/claude-0/contos2/chuva")   # chuva gravada do #2 (Sonniss GDC): porch, janela, floresta, cabana


def _ler(nome):
    arq = CHUVA / f"{nome[6:]}.wav" if nome.startswith("chuva_") else SFX / f"{nome}.flac"
    if nome not in _CACHE:
        r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arq), "-ac", "2", "-ar", str(SR),
                            "-f", "f32le", "-"], capture_output=True, check=True)
        x = np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()
        x = sosfilt(butter(2, 70, "hp", fs=SR, output="sos"), x, axis=0)
        _CACHE[nome] = (x / (np.sqrt(np.mean(x ** 2)) + 1e-9)).astype(np.float32)
    return _CACHE[nome]


CAMAS = {   # base, [(camada, peso)] — começo do ano, chuva fina de inverno
    "abertura":    ("chuva_porch", [("c3_fogo_lenha", 0.30), ("c3_vento_interior", 0.20)]),   # a varanda e o braseiro
    "tsukumogami": ("chuva_floresta", [("c3_vento_pinheiros", 0.25)]),                       # a estrada, a montanha
    "espelho":     ("chuva_floresta", [("c3_vento_pinheiros", 0.20), ("chuva_porch", 0.25)]),  # o templo nos bambus
    "furisode":    ("chuva_janela", [("c3_fogo_lenha", 0.35), ("c3_vento_interior", 0.25)]),   # o quarto; o fogo
    "kwashin":     ("c3_vento_interior", [("chuva_porch", 0.35), ("c3_fogo_lenha", 0.20)]),    # o salão, o lago
    "sandalias":   ("chuva_porch", [("chuva_cabana", 0.30), ("c3_vento_interior", 0.15)]),     # o depósito na chuva
}
_ATUAL = ["abertura"]


def inverno_real(dur, rng):
    """mesma técnica da chuva do #2: janelas de 10–24 s cruzadas em 5 s, camadas que entram e saem devagar,
    passa-baixa em 5,5 kHz, tudo amaciado (nenhum estalo da lareira salta)"""
    base, camadas = CAMAS[_ATUAL[0]]; n = int(dur * SR); cf = int(5 * SR); tt = np.arange(n) / SR

    def camada(src, seed):
        r = np.random.default_rng(seed); out = np.zeros((n, 2), np.float32); t = 0
        while t < n:
            L = min(int(r.uniform(10, 24) * SR), len(src) - 1); a = int(r.integers(0, max(1, len(src) - L))); p = src[a:a + L].copy()
            if r.random() < 0.5: p = p[:, ::-1]
            e = np.ones(len(p)); q = min(cf, len(p) // 2)
            e[:q] = np.sin(np.linspace(0, np.pi / 2, q)) ** 2; e[-q:] = np.cos(np.linspace(0, np.pi / 2, q)) ** 2
            fim = min(n, t + len(p)); out[t:fim] += (p * e[:, None])[:fim - t]; t += len(p) - q
        return out

    def onda(per, fase): return (0.5 + 0.5 * np.sin(2 * np.pi * tt / per + fase))[:, None].astype(np.float32)
    y = camada(_ler(base), int(rng.integers(1e9)))
    for nome, peso in camadas:
        y += camada(_ler(nome), int(rng.integers(1e9))) * peso * (0.35 + 0.65 * onda(rng.uniform(70, 130), rng.uniform(0, 6)))
    y = sosfilt(butter(3, 5500, fs=SR, output="sos"), y, axis=0)
    return (T2.amaciar(y, 6.0) * 0.1).astype(np.float32)


T2.chuva_real = inverno_real
T2.leito = lambda nomes, dur: np.zeros((int(dur * SR) + SR, 2), np.float32)   # sem grilos/arrozal: é inverno


# ---------------------------------------------------------------- 3. uma cor por conto ("chuva" = nível do inverno)
T2.COR = {
    "abertura":    dict(esc="miy", tensao=0.0, fio=False, chuva=0.30, koto=1.15, sinos=True),   # o sino do templo longe
    "tsukumogami": dict(esc="miy", tensao=0.4, fio=True, chuva=0.24, koto=1.0),                 # os objetos que acordam
    "espelho":     dict(esc="miy", tensao=0.4, fio=False, chuva=0.22, koto=0.95, sinos=True),   # o sino; triste
    "furisode":    dict(esc="miy", tensao=0.7, fio=True, chuva=0.22, koto=0.8, tensao_fim=False),  # o mais pesado
    "kwashin":     dict(esc="yo", tensao=0.2, fio=True, chuva=0.18, koto=1.1),                   # o maravilhamento
    "sandalias":   dict(esc="yo", tensao=0.1, fio=False, chuva=0.18, koto=1.15, sinos=True),     # acalma, para dormir
}


def compor(nome, dur, respiros, saida, seed):
    _ATUAL[0] = nome
    T2.compor(nome, dur, respiros, saida, seed)


# ---------------------------------------------------------------- demo (sem a voz: pausas simuladas como numa fala)
def respiros_falsos(dur, rng):
    out, t = [], 2.0
    while t < dur - 2:
        t += rng.uniform(3.5, 8.0)
        g = float(rng.choice([0.4, 0.7, 1.2, 1.8, 2.6], p=[0.3, 0.25, 0.2, 0.15, 0.1])); out.append((t, t + g)); t += g
    return out


def demo():
    pasta = Path("/tmp/claude-0/contos5/demo"); pasta.mkdir(parents=True, exist_ok=True); pasta.mkdir(exist_ok=True); rng = np.random.default_rng(1503); partes = []
    for k, nome in enumerate(CAMAS):
        s = pasta / f"{nome}.wav"; compor(nome, 42.0, respiros_falsos(42.0, rng), s, 500 + k); partes.append(s)
    ent = sum([["-i", str(p)] for p in partes], []); fil = ""; ant = "0:a"
    for i in range(1, len(partes)):
        fil += f"[{ant}][{i}:a]acrossfade=d=2:c1=qsin:c2=qsin[x{i}];"; ant = f"x{i}"
    subprocess.run(["ffmpeg", "-v", "error", "-y", *ent, "-filter_complex", fil.rstrip(";"), "-map", f"[{ant}]",
                    "-ar", "48000", "/tmp/claude-0/contos5/trilha_demo.wav"], check=True)
    print("ok", "/tmp/claude-0/contos5/trilha_demo.wav", flush=True)


if __name__ == "__main__":
    if sys.argv[1:2] == ["demo"]: demo(); sys.exit()
    lin = json.load(open(EP / "linha.json"))["linha"]; ws = json.load(open(EP / "palavras.json")); so = sys.argv[1:]
    for n, l in enumerate(lin):
        if l["tipo"] != "fala" or (so and l["nome"] not in so): continue
        ini = 0.0 if l["nome"] == "abertura" else l["ini"] - MARG; fim = l["fim"] + MARG
        p = [w for w in ws if w[3] == l["nome"]]
        resp = [(p[i][2] - ini, p[i + 1][1] - ini) for i in range(len(p) - 1)]
        compor(l["nome"], fim - ini, resp, EP / f"trilha_{l['nome']}.wav", 300 + n)
