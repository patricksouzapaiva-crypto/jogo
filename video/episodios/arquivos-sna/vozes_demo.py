"""Vozes da amostra de som do ep. 1 (Gemini TTS multi-voz, 2 pedidos). Saída: $SNA_TMP/<nome>.wav"""
import base64, io, os, sys, wave, requests
from pathlib import Path
OUT = Path(os.environ.get("SNA_TMP", "/tmp/sna_som")); OUT.mkdir(parents=True, exist_ok=True)
MOD = os.environ.get("MODELO", "gemini-3.8-flash-tts")
PEDIDOS = {
 "sna_alarme": ([("SNA", "Charon"), ("Alarme", "Erinome")],
  "Duas gravações separadas, sem música. SNA é um locutor institucional brasileiro dos anos 1970: calmo, seco, "
  "educado, sem emoção nenhuma, ritmo lento de repartição pública. Alarme é uma gravação automática feminina de "
  "sistema de som de prédio, neutra, pausada, sílaba por sílaba.\n\n"
  "SNA: Serviço Nacional de Abrigos. Este material não foi vazado. Ele é de distribuição pública. "
  "Assista até o fim. E aprenda a regra.\n"
  "Alarme: Atenção. Nível quatro. Dirigir-se ao ponto de contagem."),
 "radio": ([("Locutor", "Iapetus"), ("Guarda", "Puck")],
  "Duas falas de rádio em 1985. Locutor é um apresentador de rádio AM brasileiro dando notícia urgente, sério, "
  "rápido. Guarda é um vigia jovem num rádio de serviço de madrugada, cansado, depois inseguro, falando baixo.\n\n"
  "Locutor: Interrompemos a nossa programação. O presidente eleito foi internado esta noite em Brasília, "
  "na véspera da posse. A cerimônia de amanhã está mantida.\n"
  "Guarda: Central, guarita quatro. A luz do nível quatro tá piscando de novo... Central? ... "
  "Central, alguém tá segurando o canal aberto."),
}
for nome in sys.argv[1:] or PEDIDOS:
    f = OUT / f"{nome}.wav"
    if f.exists(): print("já existe", f); continue
    vozes, txt = PEDIDOS[nome]
    corpo = {"contents": [{"parts": [{"text": txt}]}],
             "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"multiSpeakerVoiceConfig": {
                 "speakerVoiceConfigs": [{"speaker": s, "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": v}}}
                                         for s, v in vozes]}}}}
    r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{MOD}:generateContent",
                      headers={"x-goog-api-key": "proxy"}, json=corpo, timeout=300)
    if r.status_code != 200: print(nome, r.status_code, r.text[:500]); continue
    p = r.json()["candidates"][0]["content"]["parts"][0]["inlineData"]
    b = base64.b64decode(p["data"]); taxa = int(p["mimeType"].split("rate=")[1].split(";")[0]) if "rate=" in p["mimeType"] else 24000
    with wave.open(str(f), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(taxa); w.writeframes(b)
    print("ok", nome, round(len(b) / 2 / taxa, 1), "s")
