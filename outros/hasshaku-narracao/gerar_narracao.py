"""Gera a narração do short Hasshaku-sama com o TTS do Gemini (mesmas vozes do AI Studio).
uso: python3 gerar_narracao.py PASTA_SAIDA [voz ...]
A chave vem do proxy do ambiente (nenhuma chave no código). Sempre plano gratuito do Gemini.

Acabamento (feito depois, ver README): o modelo lê devagar (~50 s); a narração é acelerada sem mudar o tom
(ffmpeg atempo, até 1,35x) para ~38 s, e o "Pode sair" é recortado palavra a palavra com Whisper local."""
import base64, json, sys, urllib.request, wave, os
import sys as _s, os as _o; _s.path.insert(0, _o.path.join(_o.path.dirname(_o.path.abspath(__file__)), ".."))
from voz_wav import pcm_limpo   # sem isto o selo C2PA do fim do arquivo vira chiado

MODELO = os.environ.get("MODELO_TTS", "gemini-3.8-flash-tts")
DIRECAO = """Leia em português do Brasil, com sotaque brasileiro neutro (nunca português de Portugal).
Você é um narrador de terror contando uma lenda em voz baixa, perto do ouvinte, como quem conta um segredo à noite.
Tom grave, calmo e tenso. Nada de animação, nada de tom de locutor de rádio.
Fale um pouco mais rápido, mantendo as pausas: ritmo de quem conta uma história em voz baixa, sem arrastar as palavras. A leitura inteira deve durar cerca de 35 segundos. Respeite as pausas marcadas com reticências e as quebras de linha: cada linha é uma respiração.
A primeira frase é uma ordem dita quase sussurrando, firme.
Em "po… po… po…", fale o som devagar, seco, como se imitasse algo do lado de fora.
Na frase "O sal ficou preto." faça uma pausa antes e fale mais baixo.
A última frase sai mais lenta, quase parando, e termina sem subir o tom."""
TEXTO = """Se ouvir "po… po… po…" do outro lado da cerca… não olhe por cima.

Contam que um garoto, no interior do Japão… olhou.

A cerca viva tinha dois metros. O chapéu branco passava por cima dela.

O avô ficou sem cor.

Trancaram o garoto num quarto com sal nos quatro cantos.

A ordem era uma só: não abra antes das sete.

Depois da uma da manhã… bateram na janela.
Uma voz igual à do avô: Pode sair.

… O sal ficou preto.

De manhã, o avô jurou que não tinha chamado ninguém.

Dez anos depois, a estátua de pedra que prendia ela na vila apareceu quebrada.

Justo a da estrada… que levava até a casa dele."""
DIRECAO_AVO = "Português do Brasil. Voz de um homem idoso, calma e carinhosa demais, chamando alguém de trás de uma porta. Fale devagar."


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


if __name__ == "__main__":
    pasta = sys.argv[1]; vozes = sys.argv[2:] or ["Charon", "Algenib", "Enceladus"]
    for v in vozes:
        s = falar(DIRECAO, TEXTO, v, os.path.join(pasta, f"narracao_{v}.wav"))
        print(f"narracao_{v}.wav  {s:.1f} s", flush=True)
        s = falar(DIRECAO_AVO, "Pode sair.", v, os.path.join(pasta, f"pode-sair_{v}.wav"))
        print(f"pode-sair_{v}.wav  {s:.1f} s", flush=True)
