"""Baixa do banco Sonniss (índice em video/painel/sons/sonniss/indice.json, só leitura) os efeitos do vídeo do farol.
Licença Sonniss: royalty-free, uso comercial liberado. Destino: /dev/shm/farol/sfx/<nome>.flac"""
import json, subprocess, urllib.parse
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
IDX = json.load(open(RAIZ / "video/painel/sons/sonniss/indice.json"))
DEST = Path("/tmp/claude-0/outros/farol-narracao/sfx")  # /dev/shm é apagado de tempos em tempos
DEST.mkdir(parents=True, exist_ok=True)
# whooshes, brilho e sininhos removidos de vez: soavam como falha (proibidos em todos os projetos)
EFEITOS = {
    "ondas": "justsoundeffects - Ocean Waves/JSE_Ocean Waves Gentle Sand_07.flac",
    "corda_barco": "Rogue Waves - Yacht & Marina/AMBNaut_Atmos, EXT Marina, boats, rope creaking,_RogueWaves_YachtMarina_11.flac",
    "engrenagem": "Hzandbits - Elegant Machines/Rotation,Metal,Crank,Gears,Scrape,Squeak,Purposeful,Organic,Loop.flac",
    "engrenagem_mini": "Justsoundeffects - Steampunk Gadgets/MECHGear_Tiny Rotation 01_JSE_SG_Stereo.flac",
}
for nome, arq in EFEITOS.items():
    f = next(x for x in IDX if x["arq"].startswith(arq))
    url = f"https://archive.org/download/{f['id']}/" + urllib.parse.quote(f["arq"])
    d = DEST / f"{nome}.flac"
    if not d.exists():
        subprocess.run(["curl", "-sL", "--fail", "--retry", "3", "-o", str(d), url], check=True)
    print("ok", nome, f"{d.stat().st_size / 1e6:.1f} MB")
