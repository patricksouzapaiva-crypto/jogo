"""Vozes da Fita 01 (Gemini TTS). Uso: python3 vozes_ep01.py [nomes...]
Saída: previas/arquivos_sna/ep01/vozes/<nome>.wav  ·  MODELO=gemini-3.1-flash-tts-preview para o reserva."""
import base64, os, sys, wave, requests
from pathlib import Path
RAIZ = Path(__file__).resolve().parents[4]
OUT = RAIZ / "previas/arquivos_sna/ep01/vozes"; OUT.mkdir(parents=True, exist_ok=True)
MOD = os.environ.get("MODELO", "gemini-3.8-flash-tts")

SNA = ("Leia como um locutor institucional brasileiro dos anos 1970, gravando um filme de orientação do governo: "
       "calmo, seco, educado, sem emoção nenhuma, ritmo lento de repartição pública, pausas longas entre as frases. "
       "Nunca dramatize. Leia só o texto, sem música.\n\n")
VALDIR = ("Vigia noturno brasileiro de 34 anos, voz comum de homem do interior, falando sozinho num microfone de "
          "madrugada, numa base subterrânea sem energia. Está com medo, mas tenta manter a calma. Fala baixo, "
          "devagar, com pausas, a voz falhando às vezes. Quando recita os pedidos, fala quase como reza, como "
          "repetindo o jeito de uma velha. Leia só o texto.\n\n")
VELHOS = ("Gravações antigas de pessoas muito idosas do interior do Brasil, de regiões diferentes, cada uma falando "
          "sozinha, devagar, com voz cansada e trêmula de idade, como quem reza ou faz um pedido sério a alguém "
          "que não se vê. Respeitoso, baixo, sem teatro.\n\n")

PEDIDOS = {
 "sna_1": ("Charon", SNA +
  "Serviço Nacional de Abrigos.\n"
  "Este material é de distribuição pública.\n"
  "Assista até o fim. E aprenda a regra.\n\n"
  "Na noite de nove de novembro de mil novecentos e setenta e sete, em cento e doze municípios brasileiros, "
  "ao mesmo tempo, a população foi atacada.\n"
  "Não houve declaração. Não houve motivo.\n"
  "O Serviço chama esse episódio de a Noite das Águas.\n\n"
  "Os agressores não eram estrangeiros. Eram conhecidos.\n"
  "A população brasileira já os conhecia por nome. Conhecia o lugar onde aparecem, a hora... e a regra.\n"
  "Não durma de barriga cheia. Não responda quando chamarem seu nome no mato. Não entre na mata sem pedir licença.\n"
  "O cidadão chama isso de folclore.\n"
  "O Serviço chama de ocorrência.\n\n"
  "Nos meses anteriores, em várias regiões, foram registrados sinais de ataque iminente.\n"
  "Fumo espalhado na porta das casas. Rastros em círculo em volta dos acampamentos. Animais mortos nas cercas.\n"
  "Os sinais foram ignorados.\n\n"
  "O Serviço Nacional de Abrigos, criado em mil novecentos e setenta e um para o estudo do folclore, assumiu "
  "naquela noite a contenção das ocorrências.\n"
  "Nenhuma arma convencional produziu efeito.\n"
  "O que produziu efeito... foi a regra."),
 "sna_2": ("Charon", SNA +
  "O Abrigo 7 entrou em operação em mil novecentos e setenta e oito, na Serra do Roncador, Mato Grosso.\n"
  "Quatro níveis abaixo do solo. Quarenta e uma celas.\n\n"
  "As celas do Abrigo 7 não são fechadas apenas com aço.\n"
  "Cada cela tem um alto-falante. Cada alto-falante toca, vinte e quatro horas por dia, o procedimento de "
  "contenção daquela ocorrência, gravado por moradores da região de origem.\n"
  "Enquanto o procedimento toca, a ocorrência permanece.\n\n"
  "Instrução de serviço número quatro, para o vigia noturno.\n"
  "Um. A cada hora, percorrer os quatro níveis e confirmar que todas as fitas estão tocando. Esta é a contagem.\n"
  "Dois. Se uma fita parar, recomeçar do início. Nunca do meio.\n"
  "Três. Não ouvir as fitas com atenção.\n\n"
  "O vigia noturno da noite de catorze de março de mil novecentos e oitenta e cinco chamava-se Valdir.\n"
  "Trabalhava no Abrigo 7 havia sete anos.\n"
  "A gravadora de rolo da guarita registrava o canal de rádio e o microfone da mesa de som.\n"
  "O que segue é essa fita."),
 "sna_3": ([("SNA", "Charon"), ("Alarme", "Erinome")],
  "Gravações separadas. SNA é um locutor institucional brasileiro dos anos 1970: calmo, seco, educado, sem emoção, "
  "lento, pausas longas. Alarme é uma gravação automática feminina de sistema de som de prédio, neutra, pausada.\n\n"
  "Alarme: Atenção. Nível quatro. Dirigir-se ao ponto de contagem.\n"
  "Alarme: Atenção. Nível quatro. Dirigir-se ao ponto de contagem.\n"
  "SNA: Nota do Serviço. Uma ocorrência sem procedimento não é contida pela história. É alimentada por ela.\n"
  "SNA: O vigia Valdir permaneceu ao microfone por seis horas e onze minutos. Executou, segundo a gravação, "
  "catorze procedimentos completos. Errou nove. Para cada erro, a gravação registra a abertura de uma trava.\n"
  "SNA: O Abrigo 7 foi desativado em agosto de mil novecentos e oitenta e cinco. Vinte e três ocorrências "
  "permanecem fora de contenção. O vigia Valdir não foi localizado. A gravação da cela sete não foi desligada. "
  "Instrução de serviço número quatro.\n"
  "SNA: Desde mil novecentos e oitenta e cinco, o Serviço não dispõe de abrigos suficientes. O Serviço dispõe de você.\n"
  "SNA: A regra desta fita: Se ouvir uma história sendo contada sozinha... não desligue."),
 "radio": ([("Locutor", "Iapetus"), ("Valdir", "Puck")],
  "Março de 1985, madrugada. Locutor é um apresentador de rádio AM brasileiro dando notícia urgente, sério, rápido. "
  "Valdir é um vigia de 34 anos num rádio de serviço numa base subterrânea: no começo rotineiro e cansado, depois "
  "inseguro, depois com medo, falando rápido e baixo quando a energia cai.\n\n"
  "Locutor: Interrompemos a nossa programação. O presidente eleito foi internado esta noite em Brasília, na véspera "
  "da posse. A cerimônia de amanhã está mantida.\n"
  "Valdir: Central, guarita quatro. Contagem das dez e meia, quarenta e uma tocando.\n"
  "Valdir: Central, a luz do nível quatro tá piscando de novo.\n"
  "Valdir: ... Central?\n"
  "Valdir: Sete anos ouvindo velho falar sozinho. A gente não devia ouvir. Mas ouve. A do nível dois, a velha da "
  "Pisadeira... essa eu sei de cor.\n"
  "Valdir: Central, caiu a energia. O gerador não entrou. Central, as fitas pararam. Todas.\n"
  "Valdir: ... Central?\n"
  "Valdir: Recomeçar do início. Nunca do meio. Não tem fita... não tem fita pra recomeçar."),
 "valdir_1": ("Puck", VALDIR +
  "Atenção, nível dois.\n"
  "Boa noite, senhora do telhado.\n"
  "Aqui ninguém comeu do que não era seu.\n"
  "Aqui ninguém deita de barriga cheia.\n"
  "A senhora pode ir embora, que esta casa cumpre.\n\n"
  "... Funcionou.\n\n"
  "Nível três. Nível três, cela... cela catorze. Essa é do Maranhão.\n"
  "Com licença, seu... com licença. A gente... a gente não esqueceu de... do...\n\n"
  "... eu não lembro o resto. Era o velho que sabia. Era o velho que sabia o resto.\n\n"
  "Uma aberta. Uma. Calma. Calma, Valdir. Uma.\n\n"
  "Nível três, cela vinte. Essa tá escrita. Essa tem livro.\n"
  "Saiu do mar um monstro marinho... que os índios da terra chamam em sua língua Ipupiara, que quer dizer "
  "demônio d'água...\n\n"
  "Não. Não é esse. A fita dela não era o livro. A velha da fita dela não falava monstro.\n\n"
  "Desculpa, mar.\n"
  "Desculpa pelo que fizeram na praia.\n"
  "A gente não vai mais.\n\n"
  "A velha dizia que não é pra prender. Que é pra pedir perdão.\n"
  "... tanto faz. Segurou."),
 "valdir_2": ("Puck", VALDIR +
  "Nível três, cela vinte e dois.\n\n"
  "Labatut.\n\n"
  "Esse não tem fita de velho. Não tem licença, não tem desculpa, não tem nada pra pedir.\n"
  "Esse só tem a história. Que ele é grande, que ele tem um olho só, que ele come gente.\n"
  "Lá na chapada do Apodi tem um bicho... do tamanho de duas casas...\n\n"
  "Tá piorando. Tá piorando contando.\n\n"
  "Duas. Ou três. Eu não sei mais quantas.\n\n"
  "Nível quatro. Nível quatro... eu nunca ouvi a fita do nível quatro. Lá não tem velho. Essa não é de ninguém, "
  "essa veio pronta... Ela tá escrita num papel, aqui, na pasta, com o carimbo.\n"
  "Se a contagem der um a mais...\n\n"
  "... não recomece.\n\n"
  "Eu vou contar uma minha, tá?\n"
  "Eu tenho uma filha de sete anos. Ela tem medo do escuro. Ela pede pra eu contar história e eu conto essa daqui, "
  "de um homem que vigia uma casa grande cheia de quarto, e em cada quarto alguém dormindo..."),
 "tecnico": ("Alnilam",
  "Técnico brasileiro de uma equipe de resgate em 1986, gravando um relatório num gravador de fita de mão, dentro de "
  "uma base abandonada e alagada. Voz seca, profissional, cansada, falando baixo; no fim fica inseguro. Leia só o texto.\n\n"
  "Abrigo 7, nível um, catorze de abril de oitenta e seis. Equipe de recuperação. A água tá na canela.\n"
  "Contagem: cela um, fechada. Cela dois, fechada. Três... aberta.\n\n"
  "Dezenove aberta. Vinte fechada. Vinte e um aberta.\n"
  "Total do nível quatro: tudo aberto.\n"
  "Faltam vinte e três.\n\n"
  "Guarita. A mesa de som tá ligada. Sem energia e tá ligada.\n"
  "O vigia não tá aqui. A cadeira tá virada pra porta.\n\n"
  "Tem um alto-falante tocando. Nível quatro. Cela... sete.\n\n"
  "Quem ligou isso?"),
 "velhos_1": ([("Velha", "Gacrux"), ("Velho", "Enceladus")], VELHOS +
  "Velha: Com licença, dona. A gente só vai tirar o que precisa. Não vai cortar a árvore mãe, não vai sujar o igarapé.\n"
  "Velho: Deixo o fumo aqui no toco. Não é pra mim, é pro senhor. Quem passar, que pague.\n"
  "Velha: Se a senhora assoviar, a gente vai embora. Prometido.\n"
  "Velho: Não chamo seu nome na sexta. Não piso no seu caminho."),
 "velhos_2": ([("Velha", "Sulafat"), ("Velho", "Algenib")], VELHOS +
  "Velha: Desculpa, mar. Desculpa pelo que fizeram na praia. A gente não vai mais.\n"
  "Velho: Com licença, seu dono do mato. A gente não esqueceu do senhor. Enquanto tiver velho aqui, ninguém esquece.\n"
  "Velha: Na lua cheia ninguém daqui pesca. Ninguém.\n"
  "Velho: Não se bota fogo onde o senhor dorme. Não se bota."),
}

def voz_cfg(v):
    if isinstance(v, str):
        return {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": v}}}
    return {"multiSpeakerVoiceConfig": {"speakerVoiceConfigs": [
        {"speaker": s, "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": n}}} for s, n in v]}}

for nome in sys.argv[1:] or PEDIDOS:
    f = OUT / f"{nome}.wav"
    if f.exists(): print("já existe", f); continue
    v, txt = PEDIDOS[nome]
    corpo = {"contents": [{"parts": [{"text": txt}]}],
             "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": voz_cfg(v)}}
    r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{MOD}:generateContent",
                      headers={"x-goog-api-key": "proxy"}, json=corpo, timeout=600)
    if r.status_code != 200: print(nome, r.status_code, r.text[:300]); continue
    try: p = r.json()["candidates"][0]["content"]["parts"][0]["inlineData"]
    except Exception: print(nome, "sem audio", str(r.json())[:400]); continue
    b = base64.b64decode(p["data"]); taxa = int(p["mimeType"].split("rate=")[1].split(";")[0]) if "rate=" in p["mimeType"] else 24000
    with wave.open(str(f), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(taxa); w.writeframes(b)
    print("ok", nome, round(len(b) / 2 / taxa, 1), "s", flush=True)
