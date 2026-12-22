"""Baixa do banco Sonniss (índice em video/painel/sons/sonniss/indice.json, só leitura) os sons do vídeo do Squirtle.
Licença Sonniss: royalty-free, uso comercial liberado. Só sons naturais e contínuos: nada de whoosh, chiado ou glitch."""
import json, subprocess, urllib.parse
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
IDX = json.load(open(RAIZ / "video/painel/sons/sonniss/indice.json"))
DEST = Path("/tmp/claude-0/outros/squirtle-narracao/sfx")
DEST.mkdir(parents=True, exist_ok=True)
EFEITOS = {
    "jato": "Articulated Sounds - 100 Fountains/FOUNTAIN Underwater, Generous Gushing Flow",
    "despeja": "Sound Spark LLC",
    "enche": "Sound Ex Machina - Kitchen Sounds 1.2/Filling a Glass with Water 02",
    "splash": "Soundopolis - Water 01/Water_Splash_SeaLion_Fienup_001",
    "splash_sub": "Soundrangers - Hydrology Underwater/underwater_splash_large_06",
    "peixe": "Soundrangers - Hydrology Bubbles and Splashes/fish_small_jump_04",
    "gotas": "Soundrangers - Hydrology Bubbles and Splashes/cave_drips_05_30_loop",
    "bolha": "Soundrangers - Hydrology Bubbles and Splashes/water_bubble_19",
    "lago": "Soundrangers - Hydrology Streams, Rivers And Lakes/lake_waves_lapping_gentle_02_60_loop",
}
for nome, arq in EFEITOS.items():
    f = next(x for x in IDX if x["arq"].startswith(arq) and (nome != "despeja" or "Water_Pouring_02" in x["arq"]))
    url = f"https://archive.org/download/{f['id']}/" + urllib.parse.quote(f["arq"])
    d = DEST / f"{nome}.flac"
    if not d.exists():
        subprocess.run(["curl", "-sL", "--fail", "--retry", "3", "-o", str(d), url], check=True)
    print("ok", nome, f"{d.stat().st_size / 1e6:.1f} MB")
