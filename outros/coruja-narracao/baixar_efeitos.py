"""Baixa do banco Sonniss (índice em video/painel/sons/sonniss/indice.json, só leitura) os sons do vídeo da coruja.
Licença Sonniss: royalty-free, uso comercial liberado. Só sons naturais e contínuos: nada de whoosh, chiado ou glitch."""
import json, subprocess, urllib.parse
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
IDX = json.load(open(RAIZ / "video/painel/sons/sonniss/indice.json"))
DEST = Path("/tmp/claude-0/outros/coruja-narracao/sfx")
DEST.mkdir(parents=True, exist_ok=True)
EFEITOS = {
    "grilos": "Discover Oregon - Wilderness Crickets/Crickets quiet lime hill 1",
    "mata_noite": "Justsoundeffects - Forest Ambiences/BIRDPrey_Spring Night Deciduous Forest Many Tawny Owls",
    "capim": "Articulated Sounds - Rustle Tones/RUSTLE Outdoor bush green foliage susurrate LOOP",
    "rato": "TheWorkRoom Audio Post - Animal Footsteps Foley - Reptiles & Rodents/ANF045",
}
for nome, arq in EFEITOS.items():
    f = next(x for x in IDX if x["arq"].startswith(arq))
    url = f"https://archive.org/download/{f['id']}/" + urllib.parse.quote(f["arq"])
    d = DEST / f"{nome}.flac"
    if not d.exists():
        subprocess.run(["curl", "-sL", "--fail", "--retry", "3", "-o", str(d), url], check=True)
    print("ok", nome, f"{d.stat().st_size / 1e6:.1f} MB")
