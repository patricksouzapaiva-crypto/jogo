"""Prova das cenas multiplano do Contos #3: python3 prova_cenas.py DUR K01 K02 ... → /tmp/claude-0/contos3/prova/K..mp4"""
import sys, time
from pathlib import Path
from cenas_ep import CENAS, C3
import multiplano as MP
out = C3 / "prova"; out.mkdir(exist_ok=True); dur = float(sys.argv[1])
for k in sys.argv[2:]:
    t = time.time(); MP.render_cena(str(out / f"{k}.mp4"), MP.Cena(**CENAS[k], dur=dur)); print("ok", k, f"{time.time() - t:.0f}s", flush=True)
