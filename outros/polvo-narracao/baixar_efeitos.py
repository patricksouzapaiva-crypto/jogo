"""Baixa do banco Sonniss (índice em video/painel/sons/sonniss/indice.json, só leitura) os sons do vídeo da polvo.
Licença Sonniss: royalty-free, uso comercial liberado. Só sons naturais e contínuos: nada de whoosh, chiado ou glitch."""
import json, subprocess, urllib.parse
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
IDX = json.load(open(RAIZ / "video/painel/sons/sonniss/indice.json"))
DEST = Path("/tmp/claude-0/outros/polvo-narracao/sfx")
DEST.mkdir(parents=True, exist_ok=True)
EFEITOS = {
    "fundo": "Justsoundeffects - Water in Motion/WATRUndwtr_Evolving Underwater Bubbles",
    "bolhas_lentas": "Charlie Atanasyan - Sonic Transmission by Faunethic/STFX Underwater Liquid very slow and low bubbles",
    "bolhas_a": "Soundopolis - Underwater/Underwater_Bubbles_Deep_Fienup_016",
    "bolhas_b": "Soundopolis - Underwater/Underwater_Bubbles_Fienup_026",
    "mov_a": "TheWorkRoom Audio Post - Underwater Movement/UWM008",
    "mov_b": "TheWorkRoom Audio Post - Underwater Movement/UWM027",
}
for nome, arq in EFEITOS.items():
    f = next(x for x in IDX if x["arq"].startswith(arq))
    url = f"https://archive.org/download/{f['id']}/" + urllib.parse.quote(f["arq"])
    d = DEST / f"{nome}.flac"
    if not d.exists():
        subprocess.run(["curl", "-sL", "--fail", "--retry", "3", "-o", str(d), url], check=True)
    print("ok", nome, f"{d.stat().st_size / 1e6:.1f} MB")
