"""Narração da abertura e do caso da tamarutaca (piloto do canal), numa chamada só. Voz Sadaltager, plano gratuito.
Uso: python3 gerar_narracao.py SAIDA.wav [VOZ] [MODELO]"""
import base64, json, sys, os, wave, urllib.request, urllib.error
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from voz_wav import pcm_limpo
DIRECAO = """Leia em português do Brasil, com sotaque brasileiro neutro (nunca português de Portugal).
Você narra um canal de curiosidades no YouTube, para toda a família. Fale como quem conta uma história inacreditável para um amigo: voz calorosa, viva, rápida e bem-humorada, com sorriso, respiração natural e muita variação de ritmo. Nada de leitura robótica, nada de tom de locutor de rádio.
Ritmo animado, sem arrastar. Reticências são pausas de suspense de verdade, de cerca de um segundo.
"No soco." é seco e divertido. "Um buraco. No vidro." é espanto quase sussurrado. As piadas são ditas com naturalidade, sem avisar que são piadas. Na explicação do braço, fale com encantamento e clareza.
Pronúncias: tamarutaca é ta-ma-ru-TA-ca. Great Yarmouth, Sea Life Centre e Tyson em inglês natural."""
LINHAS = [
"Em abril de mil novecentos e noventa e oito, um bicho de dez centímetros abriu um buraco no vidro do próprio aquário. No soco.",
"Ele é o último desta lista. Antes, tem uma coruja que ensinou um trem a fazer silêncio, uma falcoa que perseguia um paraquedista, um polvo fugitivo e um peixe que derrubou cavalos.",
"Parece mentira. Mas aconteceu.",
"Chegou a hora de tirar o pano.",
"Great Yarmouth, Inglaterra, abril de mil novecentos e noventa e oito. Num tanque do Sea Life Centre vive um bichinho verde, de dez centímetros. Parece um camarão que se arrumou para o carnaval. No Brasil, a gente chama de tamarutaca.",
"O tanque dele tem um vidro de seis milímetros. Um dia, ele encara o vidro. Levanta os braços. E...",
"Um buraco. No vidro.",
"Os funcionários ficaram sem acreditar. Segundo o gerente, ninguém tinha coragem de tocar nele. O bicho foi para um tanque reforçado e ganhou um nome à altura: Tyson. O gerente ainda explicou que os visitantes morriam de medo dos tubarões, mas que, perto do Tyson, os tubarões eram uns gatinhos.",
"Como é que um bicho desse tamanho faz isso? Ele não empurra. Ele dispara.",
"Dentro do braço existe uma peça curva, em forma de sela, que funciona como mola. O músculo aperta a mola devagar, e uma trava segura. Quando a trava solta, o martelo sai a até oitenta quilômetros por hora. O golpe inteiro dura menos de três milésimos de segundo. Quando você pisca, ele já bateu faz tempo e está olhando para a sua cara.",
"Numa espécie famosa, a força passou de duas mil e quinhentas vezes o peso do próprio bicho. Se você batesse assim... melhor nem pensar.",
"E tem mais. O martelo é tão rápido que a água não consegue acompanhar. Abrem-se bolhas em volta dele. Quando essas bolhas se fecham, estouram com força e batem na concha de novo. Ou seja: ele dá um soco, e a água dá outro.",
"E por que ele não quebra a própria mão? O martelo é feito em camadas torcidas, que espalham a pancada antes que uma rachadura atravesse.",
"Um trem silencioso, uma queda recorde, uma fuga perfeita, oitocentos e sessenta volts. E quem fica com o cinturão é um bicho que cabe na sua mão. Só não coloca ele na sua mão.",
]
if __name__ == "__main__":
    c = {"contents": [{"parts": [{"text": DIRECAO + "\n\nTexto:\n" + "\n\n".join(LINHAS)}]}], "generationConfig": {"responseModalities": ["AUDIO"], "temperature": .9, "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": sys.argv[2] if len(sys.argv) > 2 else "Sadaltager"}}}}}
    r = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{sys.argv[3] if len(sys.argv) > 3 else 'gemini-3.8-flash-tts'}:generateContent", json.dumps(c).encode(), {"Content-Type": "application/json"})
    try: d = json.load(urllib.request.urlopen(r, timeout=500))
    except urllib.error.HTTPError as e: sys.exit(f"{e.code} {e.read().decode()[:900]}")
    pcm, tx = pcm_limpo(base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"]))
    with wave.open(sys.argv[1], "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(tx); w.writeframes(pcm)
    print(tx, round(len(pcm) / 2 / tx, 1), "s", d["candidates"][0].get("finishReason"))
