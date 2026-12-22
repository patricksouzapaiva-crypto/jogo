"""Gera a narração do short Kuchisake-onna com o TTS do Gemini (mesmas vozes do AI Studio).
uso: python3 gerar_narracao.py PASTA_SAIDA [voz ...]
A chave vem do proxy do ambiente (nenhuma chave no código). Sempre plano gratuito do Gemini.
A fala final dela ("Eu sou bonita?") sai numa voz feminina separada e entra depois de "Estava de máscara."
"""
import base64, json, sys, time, urllib.error, urllib.request, wave, os
import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), ".."))
from voz_wav import pcm_limpo   # sem isto o selo C2PA do fim do arquivo vira chiado

MODELO = os.environ.get("MODELO_TTS", "gemini-3.8-flash-tts")
DIRECAO = """Leia em português do Brasil, com sotaque brasileiro neutro (nunca português de Portugal).
Você é um narrador de terror contando uma lenda urbana em voz baixa, perto do ouvinte, como quem conta um segredo à noite.
Tom grave, calmo e tenso. Nada de animação, nada de tom de locutor de rádio.
Fale um pouco mais rápido, mantendo as pausas: a leitura inteira deve durar cerca de 40 segundos. Cada linha é uma respiração.
A primeira frase é um aviso dito quase sussurrando, firme.
A pergunta da mulher ("eu sou bonita?") sai mais baixa, abafada, lenta, como atrás de uma máscara.
Antes de "Ela se virou." faça uma pausa. A última frase termina sem subir o tom."""
TEXTO = """Se uma mulher de máscara te perguntar se ela é bonita… não responda nem sim, nem não.

Contam que, em 1979, no Japão, um menino voltava sozinho da escola.

Na esquina, uma mulher alta, de casaco comprido e máscara, esperava parada.

Ela se abaixou até ficar da altura dele.

E perguntou, com a voz abafada: eu sou bonita?

Dizem que quem responde não… não volta para casa.

E quem responde sim… vê ela tirar a máscara.

O menino lembrou do que a avó dizia.

Ele respondeu: a senhora é… mais ou menos.

Ela ficou confusa. E ele correu.

Chegou em casa sem fôlego. A mãe estava na cozinha, de costas.

… Ela se virou. Estava de máscara."""
DIRECAO_DELA = ("Português do Brasil. Voz de uma mulher jovem, calma e doce demais, abafada como atrás de uma máscara, "
                "quase um sussurro, falando bem perto. Fale devagar")
FALA_DELA = "Eu sou bonita?"


def falar(instrucao, texto, voz, saida, temperatura=0.6):
    # frase curta: no formato "instrução: fala", senão o modelo lê a instrução em voz alta
    prompt = f"{instrucao}\n\nTexto:\n{texto}" if len(texto) > 60 else f"{instrucao.rstrip('.')}. Diga apenas: {texto}"
    corpo = {"contents": [{"parts": [{"text": prompt}]}],
             "generationConfig": {"responseModalities": ["AUDIO"], "temperature": temperatura,
                                  "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voz}}}}}
    req = urllib.request.Request(
        f"https://generativelanguage.googleapis.com/v1beta/models/{MODELO}:generateContent",
        data=json.dumps(corpo).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as r:
        d = json.load(r)
    parte = d["candidates"][0]["content"]["parts"][0]["inlineData"]
    pcm, taxa = pcm_limpo(base64.b64decode(parte["data"]), parte.get("mimeType", ""))
    with wave.open(saida, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(taxa); w.writeframes(pcm)
    return len(pcm) / 2 / taxa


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
    pasta = sys.argv[1]; vozes = sys.argv[2:] or ["Charon", "Algenib", "Enceladus"]
    for v in vozes:
        s = com_espera(DIRECAO, TEXTO, v, os.path.join(pasta, f"narracao_{v}.wav"))
        print(f"narracao_{v}.wav  {s:.1f} s", flush=True)
    for v in ["Kore", "Leda", "Aoede"]:
        s = com_espera(DIRECAO_DELA, FALA_DELA, v, os.path.join(pasta, f"fala-dela_{v}.wav"))
        print(f"fala-dela_{v}.wav  {s:.1f} s", flush=True)
