"""PADRÃO de entrega (usuário, 03/12): todo vídeo longo vai em partes < 400 MiB + um zip "juntar_<NOME>.zip" que junta
tudo sozinho (Windows: juntar_windows.bat · Mac: juntar_mac.command), sem perder qualidade (ffmpeg concat -c copy).

Uso:
  python3 partes.py VIDEO.mp4 [PASTA_SAIDA]        → corta em partes NOME_parte00.mp4… e cria juntar_NOME.zip
  python3 partes.py --so-zip PASTA NOME            → só cria o zip para partes que já existem (NOME_parte*.mp4)
Depois: mandar ao usuário as partes + o zip (+ .srt/capas) e dizer "coloque tudo na mesma pasta e dê dois cliques".
"""
import math
import subprocess
import sys
import zipfile
from pathlib import Path

LIMITE = 380 * 2 ** 20                                  # folga abaixo dos 400 MiB


def dur(f):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(f)],
                                capture_output=True, text=True).stdout)


def cortar(video, pasta):
    video, pasta = Path(video), Path(pasta); pasta.mkdir(parents=True, exist_ok=True)
    nome = video.stem; n = max(1, math.ceil(video.stat().st_size / LIMITE))
    seg = dur(video) / n
    # segment muxer: corta no quadro-chave sem repetir trecho (com -ss/-t por parte as emendas se sobrepõem)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(video), "-map", "0", "-c", "copy", "-f", "segment",
                    "-segment_time", f"{seg:.3f}", "-reset_timestamps", "1", "-segment_format_options", "movflags=+faststart",
                    str(pasta / f"{nome}_parte%02d.mp4")], check=True)
    for saida in sorted(pasta.glob(f"{nome}_parte*.mp4")):
        if saida.stat().st_size > 400 * 2 ** 20: raise SystemExit(f"{saida.name} passou de 400 MiB: rode de novo com LIMITE menor")
    return nome


BAT = r"""@echo off
REM Junta as partes de {nome} num arquivo so, sem perder qualidade. Deixe este arquivo na MESMA pasta das partes.
cd /d "%~dp0"
where ffmpeg >nul 2>nul || (
  echo Instalando o ffmpeg ^(so na primeira vez^)...
  winget install -e --id Gyan.FFmpeg --accept-source-agreements --accept-package-agreements
  echo.
  echo Se deu certo, FECHE esta janela e de dois cliques de novo neste arquivo.
  pause
  exit /b
)
if exist lista.txt del lista.txt
for %%f in ({nome}_parte*.mp4) do echo file '%%f'>> lista.txt
ffmpeg -y -f concat -safe 0 -i lista.txt -c copy "{nome}.mp4"
del lista.txt
echo.
echo Pronto: {nome}.mp4
pause
"""

MAC = """#!/bin/bash
# Junta as partes de {nome} num arquivo só, sem perder qualidade. Deixe este arquivo na MESMA pasta das partes.
cd "$(dirname "$0")"
if ! command -v ffmpeg >/dev/null; then
  command -v brew >/dev/null && brew install ffmpeg || {{ echo "Instale o ffmpeg: https://ffmpeg.org/download.html"; exit 1; }}
fi
ls {nome}_parte*.mp4 | sort | sed "s/.*/file '&'/" > lista.txt
ffmpeg -y -f concat -safe 0 -i lista.txt -c copy "{nome}.mp4"
rm lista.txt
echo "Pronto: {nome}.mp4"
"""


def zipar(pasta, nome):
    pasta = Path(pasta); z = pasta / f"juntar_{nome}.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as f:
        f.writestr("juntar_windows.bat", BAT.format(nome=nome).replace("\n", "\r\n"))
        info = zipfile.ZipInfo("juntar_mac.command"); info.external_attr = 0o100755 << 16
        f.writestr(info, MAC.format(nome=nome))
    return z


if __name__ == "__main__":
    if sys.argv[1] == "--so-zip":
        print(zipar(sys.argv[2], sys.argv[3]))
    else:
        v = Path(sys.argv[1]); pasta = Path(sys.argv[2]) if len(sys.argv) > 2 else v.parent / "partes"
        nome = cortar(v, pasta); print(zipar(pasta, nome))
        for p in sorted(pasta.glob(f"{nome}_parte*.mp4")): print(p.name, f"{p.stat().st_size / 2 ** 20:.0f} MiB")
