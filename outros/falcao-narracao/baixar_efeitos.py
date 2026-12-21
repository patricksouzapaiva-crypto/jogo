"""Baixa do banco Sonniss (índice em video/painel/sons/sonniss/indice.json, só leitura) os sons do vídeo do falcão.
Licença Sonniss: royalty-free, uso comercial liberado. Só sons naturais e contínuos: nada de whoosh, chiado ou glitch."""
import json, subprocess, urllib.parse
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
IDX = json.load(open(RAIZ / "video/painel/sons/sonniss/indice.json"))
DEST = Path("/tmp/claude-0/outros/falcao-narracao/sfx")
DEST.mkdir(parents=True, exist_ok=True)
EFEITOS = {
    "falcao": "Soundmind - Predatory Birds/PRB216 Saker Falcon (Tosia) - Call",
    "vento_montanha": "VSCRL FX - The Snow/EXT_Sunset_Mountain_DistantHighway_DistantRiver_SteadyWind_Stereo",
    "vento_forte": "Soundrangers - Wind/wind_harsh_mountain_02_30_loop",
    "queda_livre": "Pole Position - The Skydiving and Parachute Library/Skydiver - ONBRD - FLYING - Exit Plane Jump and Flying 2",
}
for nome, arq in EFEITOS.items():
    f = next(x for x in IDX if x["arq"].startswith(arq))
    url = f"https://archive.org/download/{f['id']}/" + urllib.parse.quote(f["arq"])
    d = DEST / f"{nome}.flac"
    if not d.exists():
        subprocess.run(["curl", "-sL", "--fail", "--retry", "3", "-o", str(d), url], check=True)
    print("ok", nome, f"{d.stat().st_size / 1e6:.1f} MB")
