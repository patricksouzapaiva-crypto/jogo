"""Baixa do banco Sonniss (índice em video/painel/sons/sonniss/indice.json, só leitura) os sons do vídeo do poraquê.
Licença Sonniss: royalty-free, uso comercial liberado. Só água, bolhas e um baque grave submerso para a descarga: nada de whoosh, chiado, estalo ou glitch."""
import json, subprocess, urllib.parse
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
IDX = json.load(open(RAIZ / "video/painel/sons/sonniss/indice.json"))
DEST = Path("/tmp/claude-0/outros/poraque-narracao/sfx")
DEST.mkdir(parents=True, exist_ok=True)
EFEITOS = {
    "rio": "Ivo Vicic - Underwater textures/91",
    "bolhas": "Justsoundeffects - Water in Motion/WATRUndwtr_Evolving Underwater Bubbles",
    "baque": "Soundrangers - Hydrology Underwater/explosion_underwater_blast_04",
    "nado": "Soundopolis - Underwater/Underwater_Motion_Fienup_024",
    "vira": "Soundrangers - Hydrology Underwater/underwater_object_movement_quick_deep_15",
    "zumbido": "BluezoneCorp - High Voltage/Bluezone_BC0299_electricity_transformer_hum_low_003",
    "respingo": "Soundrangers - Hydrology Underwater/underwater_splash_large_06",
    "bolha": "Soundrangers - Hydrology Bubbles and Splashes/water_bubble_19",
    "lago": "Soundrangers - Hydrology Streams, Rivers And Lakes/lake_waves_lapping_gentle_02_60_loop",
}
for nome, arq in EFEITOS.items():
    f = next(x for x in IDX if x["arq"].startswith(arq))
    url = f"https://archive.org/download/{f['id']}/" + urllib.parse.quote(f["arq"])
    d = DEST / f"{nome}.flac"
    if not d.exists():
        subprocess.run(["curl", "-sL", "--fail", "--retry", "3", "-o", str(d), url], check=True)
    print("ok", nome, f"{d.stat().st_size / 1e6:.1f} MB")
