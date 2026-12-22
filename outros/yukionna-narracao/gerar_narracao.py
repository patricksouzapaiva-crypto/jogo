"""Gera a narração do short Yuki-onna com o TTS do Gemini (mesmas vozes do AI Studio).
uso: python3 gerar_narracao.py PASTA_SAIDA [voz ...]
A chave vem do proxy do ambiente (nenhuma chave no código). Sempre plano gratuito do Gemini.

Acabamento (feito depois, ver README): o modelo lê devagar (~50 s); a narração é acelerada sem mudar o tom
(ffmpeg atempo, até 1,35x) para ~38 s, e o "Era eu" (voz dela) entra depois de "Ela parou de costurar", recortado palavra a palavra com Whisper local."""
import base64, json, sys, time, urllib.error, urllib.request, wave, os
import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), ".."))
from voz_wav import pcm_limpo   # sem isto o selo C2PA do fim do arquivo vira chiado

MODELO = os.environ.get("MODELO_TTS", "gemini-3.8-flash-tts")
DIRECAO = """Leia em português do Brasil, com sotaque brasileiro neutro (nunca português de Portugal).
Você é um narrador de terror contando uma lenda em voz baixa, perto do ouvinte, como quem conta um segredo à noite.
Tom grave, calmo e tenso. Nada de animação, nada de tom de locutor de rádio.
Fale um pouco mais rápido, mantendo as pausas: ritmo de quem conta uma história em voz baixa, sem arrastar as palavras. A leitura inteira deve durar cerca de 38 segundos. Respeite as pausas marcadas com reticências e as quebras de linha: cada linha é uma respiração.
A primeira frase é um aviso dito quase sussurrando, firme.
O que a mulher diz na cabana, fale mais baixo, frio, devagar, como um sopro.
Antes de "Ela parou de costurar." faça uma pausa.
A última frase sai mais lenta, quase parando, e termina sem subir o tom."""
TEXTO = """Se uma mulher de branco te poupar na neve… nunca conte isso a ninguém.

Contam que dois lenhadores, no velho Japão, se abrigaram de uma nevasca numa cabana.

De madrugada, a porta abriu sozinha.

Uma mulher toda de branco soprou no rosto do velho… e ele congelou.

Para o jovem, ela sussurrou: você é bonito demais. Se contar o que viu… eu volto.

Um ano depois, ele casou com uma moça pálida chamada Yuki. Yuki quer dizer neve.

Tiveram dez filhos. E ela nunca envelheceu.

Numa noite de inverno, ele contou a história para ela.

Ela parou de costurar.

… E virou neve, pela fresta do telhado."""
DIRECAO_DELA = ("Português do Brasil. Voz de uma mulher jovem, fria e muito calma, quase um sussurro gelado, "
                "falando bem perto. Fale devagar, com uma pausa curta entre as duas palavras")
FALA_DELA = "Era eu."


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
