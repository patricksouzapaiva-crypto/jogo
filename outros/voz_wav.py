"""Leitura correta do áudio que o Gemini devolve.
O modelo 3.8 manda um arquivo WAV inteiro, com um bloco de metadados (selo C2PA) DEPOIS do áudio. Gravar tudo como PCM faz o selo
tocar como um chiado de rádio de ~0,2 s no fim da fala. Aqui só entra o bloco "data" do WAV."""
import re, struct


def pcm_limpo(dados: bytes, mime: str = ""):
    """-> (pcm 16 bits mono, taxa)"""
    if dados[:4] != b"RIFF":
        m = re.search(r"rate=(\d+)", mime)
        return dados, int(m.group(1)) if m else 24000
    pos, taxa = 12, 24000
    while pos + 8 <= len(dados):
        nome, tam = dados[pos:pos + 4], struct.unpack("<I", dados[pos + 4:pos + 8])[0]
        if nome == b"fmt ":
            taxa = struct.unpack("<I", dados[pos + 12:pos + 16])[0]
        elif nome == b"data":
            return dados[pos + 8:pos + 8 + tam], taxa
        pos += 8 + tam + (tam & 1)
    raise ValueError("WAV sem bloco de áudio")
