"""Gera a narração do short Rokurokubi com o TTS do Gemini (plano gratuito; chave vem do proxy).
uso: python3 gerar_narracao.py PASTA_SAIDA
Narração na voz do canal (Enceladus) e a fala dela em Kore, Leda e Aoede.
Usa a função falar() do gerador da Hasshaku-sama."""
import os, sys, time, urllib.error

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hasshaku-narracao"))
from gerar_narracao import falar  # noqa: E402

DIRECAO = """Leia em português do Brasil, com sotaque brasileiro neutro (nunca português de Portugal).
Você é um narrador de terror contando uma lenda antiga em voz baixa, perto do ouvinte, como quem conta um segredo à noite.
Tom grave, calmo e tenso. Nada de animação, nada de tom de locutor de rádio.
Fale um pouco mais rápido, mantendo as pausas: ritmo de quem conta uma história em voz baixa, sem arrastar as palavras. A leitura inteira deve durar cerca de 32 segundos. Respeite as reticências e as quebras de linha: cada linha é uma respiração.
A primeira frase é um aviso dito quase sussurrando, firme.
Em "Lap… lap… lap…", fale bem baixo e devagar, molhado, como se imitasse um som que vem do corredor.
Em "e subia, subia…", vá desacelerando e baixando a voz.
Pare antes de "A cabeça estava lá em cima" e fale essa frase mais baixo.
"E perguntou, baixinho:" termina suspenso, sem fechar o tom."""
TEXTO = """Se a lamparina do seu quarto amanhecer sem óleo… não durma outra noite ali.

Contam que um viajante dormiu numa pousada de estrada, no velho Japão.

A dona era jovem… e não levantava os olhos.

De madrugada, ele acordou com um som baixinho.

Lap… lap… lap…

Pela porta entreaberta, viu a dona dormindo.

Mas o pescoço dela saía do travesseiro… e subia, subia…

… A cabeça estava lá em cima, lambendo o óleo da lamparina.

Ele não se mexeu até o sol nascer.

De manhã, ela serviu o chá como se nada fosse.

E perguntou, baixinho:"""
DIRECAO_DELA = ('Português do Brasil. Voz de uma mulher jovem, suave, educada e calma demais, falando bem perto, '
                'quase sussurrando, com um sorriso na voz. Fale devagar, com uma pausa antes de "ou ficou olhando"')
FALA_DELA = "O senhor dormiu bem… ou ficou olhando?"

def com_espera(*args, tentativas=6):
    """O plano gratuito limita pedidos por minuto (erro 429): espera e tenta de novo."""
    for i in range(tentativas):
        try:
            return falar(*args)
        except urllib.error.HTTPError as e:
            if e.code != 429 or i == tentativas - 1:
                raise
            time.sleep(40)


if __name__ == "__main__":
    pasta = sys.argv[1]  # opção: --so-dela gera só a fala dela
    so_dela = "--so-dela" in sys.argv
    if not so_dela:
        s = com_espera(DIRECAO, TEXTO, "Enceladus", os.path.join(pasta, "narracao_Enceladus.wav"))
        print(f"narracao_Enceladus.wav  {s:.1f} s", flush=True)
    for v in ["Kore", "Leda", "Aoede"]:
        s = com_espera(DIRECAO_DELA, FALA_DELA, v, os.path.join(pasta, f"fala-dela_{v}.wav"))
        print(f"fala-dela_{v}.wav  {s:.1f} s", flush=True)
