"""Short 6 do Junji Ito — a versão VIVA do Short 1 (02/12; o usuário aprovou como um 6º Short, além dos 5 de shorts.py): motor painel/ferramentas/short_vivo.py (tela cheia vertical, gancho no 1º segundo, cortes no ritmo da fala,
impacto nas palavras fortes, legenda palavra a palavra, loop). O estilo padrão dos Shorts do canal continua o de shorts.py.
Narração: /tmp/claude-0/ji/shorts/sN.wav (+ sN.json do Whisper, sN.txt do roteiro). 1–3 o menino (Fenrir), 4–5 a Reiko (Leda).
Uso: python3 shorts_vivo.py → /tmp/claude-0/ji/shorts/JunjiIto_short_6_vivo.mp4 (mesma narração do Short 1)"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "painel" / "ferramentas"))
from short_vivo import render  # noqa: E402

KR = Path("/tmp/claude-0/ji"); SH = KR / "shorts"
D = lambda n: str(KR / "drive" / f"{n}.png")      # noqa: E731
A = lambda n: str(KR / "anim" / f"{n}.mp4")       # noqa: E731

SHORTS = {
    1: dict(gancho=dict(fonte=D("sorriso_janela_vizinha"), linhas=["NÃO OLHE", "PRA JANELA."], cx=0.63, cy=0.4),
            cenas=[dict(em=None, fonte=D("duas_casas"), mov="pan_dir"),
                   dict(em="Só uma", fonte=D("janela_negra_casas"), mov="entra", cx=0.5),
                   dict(em="E ela fica de frente", fonte=D("vao_casas"), mov="entra", cx=0.5),
                   dict(em="Ninguém nunca viu", fonte=D("rua_janelas"), mov="pan_esq"),
                   dict(em="Essa noite uma voz", fonte=A("fresta_cortinas"), mov="entra", cx=0.6),
                   dict(em="Disse que a porta", fonte=A("sombra_porta_entreaberta"), mov="lento", cx=0.65),
                   dict(em="e que estava me esperando", fonte=D("janela_sorriso_estranho"), mov="entra", cx=0.5),
                   dict(em="Eu olhei", fonte=D("mao_cortina"), mov="entra", cx=0.8),
                   dict(em="sorrindo", fonte=D("sorriso_janela_vizinha"), mov="sai", cx=0.63, cy=0.4, impacto=True)],
            trilha=(str(KR / "trilha_musica.wav"), 30, 0.25)),
}


def fazer(n):
    s = dict(SHORTS[n]); s.update(voz=str(SH / f"s{n}.wav"), palavras=str(SH / f"s{n}.json"),
                                 texto=(SH / f"s{n}.txt").read_text(), saida=str(SH / "JunjiIto_short_6_vivo.mp4"))
    render(s)


if __name__ == "__main__":
    for n in (map(int, sys.argv[1:]) if sys.argv[1:] else SHORTS): fazer(n)
