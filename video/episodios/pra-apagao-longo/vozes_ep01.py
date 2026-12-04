"""Custódia EP01 "4 minutos e 12 segundos" (04/12): vozes de todos os papéis no Gemini TTS.
Cada papel sai numa chamada só (tom igual do começo ao fim; nunca mexer no tom depois: tomada ruim se regrava).
O 190 (mãe + atendente) sai numa chamada de DOIS locutores, para a conversa soar de verdade.
Depois o Whisper transcreve e acha o começo de cada fala → cortes em fala_<papel>_<n>.wav.
Uso: python3 vozes_ep01.py [papel ...]   (sem papel: todos os que ainda não existem)
Saída: /tmp/claude-0/pra-longo/ep01/vozes/ (fora do git)."""
import base64, json, re, subprocess, sys, time, unicodedata, wave
from pathlib import Path
import numpy as np, requests

D = Path("/tmp/claude-0/pra-longo/ep01/vozes"); D.mkdir(parents=True, exist_ok=True)
URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash-tts:generateContent"
BR = "Leia em português do Brasil, natural, sem teatro, como uma gravação real. "

# papel: (voz, direção, [falas])  — as falas na ordem em que aparecem no vídeo
PAPEIS = {
    "operador": ("Algenib",
        "Um operador de rádio de uns cinquenta anos, no interior, fazendo informes de rotina no microfone da estação, "
        "voz calma e cansada, profissional, mas com um medo contido que ele tenta esconder. Pausas longas entre as frases.", [
        "Estação PRA-013, informe de rotina. Meia-noite em ponto. Queda total de energia na região... de novo.",
        "A energia voltou aqui. Lá fora, não.",
        "Informe de rotina, segunda parte. Gerador não entrou. Mesmo assim o transmissor está no ar. Eu não liguei o transmissor.",
        "Tem uma outra transmissão entrando na nossa frequência. É uma voz... lendo números. E nomes. Eu vou desligar.",
        "Não desliga.",
        "Informe de rotina. Hoje vieram dois senhores de terno, da Custódia. Levaram o receptor e as fitas.",
        "Foram muito educados.",
        "Perguntaram se eu tinha escutado a transmissão. Eu disse que não.",
        "Um deles sorriu e disse: tudo bem. Vai ter um aviso dizendo que é ficção."]),
    "enfermeira": ("Kore",
        "Uma enfermeira de uns quarenta e cinco anos, voz grave e cansada, gravando um depoimento num gravador de fita, "
        "três dias depois de ver uma coisa horrível. Ela fala baixo, devagar, controlando o choro, às vezes a voz falha. "
        "Não é teatral: é alguém traumatizado contando com cuidado para ser acreditada.", [
        "Eu estava no plantão da madrugada. Quando apagou, o gerador do hospital não entrou. Nunca tinha acontecido isso.",
        "Eu peguei a lanterna e fui ver o quarto doze, que tinha um senhor de noventa e poucos anos, bem no fim.",
        "A lanterna não acendeu. Fiquei no escuro mesmo, no corredor.",
        "E aí eu vi que tinha alguém dentro do quarto doze.",
        "Alto. Muito alto. Tinha que estar curvado pra caber debaixo do teto.",
        "Ele estava segurando a mão do senhor. Com cuidado. Como a gente segura a mão de um paciente.",
        "E tinha mais um, na porta, com uma prancheta. Anotando.",
        "Eu fiquei parada. Eu não respirei.",
        "Quando a luz voltou, os dois eram médicos. Eu conheço os dois. Faz onze anos que eu trabalho com os dois.",
        "O senhor do doze morreu à meia-noite e quatro.",
        "A prancheta, eu vi no dia seguinte. Não tinha nome, não tinha remédio. Tinha só um número.",
        "Vinte e um vírgula quatro."]),
    "motorista": ("Charon",
        "Um motorista de ônibus de uns cinquenta e cinco anos, homem simples do interior, voz rouca, gravando no celular "
        "num lugar fechado. Ele conta devagar, com o medo de quem ainda não entendeu o que viu, às vezes para para respirar.", [
        "Eu parei o ônibus porque apagou até o semáforo. Tinha nove passageiros. Eu contei, porque é o último horário e a gente conta.",
        "No escuro, eu olhei no espelho.",
        "Eram nove pessoas sentadas. Mas três... três não eram gente. Estavam no mesmo lugar, com a mesma roupa, a mesma bolsa no colo. Só que não eram gente.",
        "E os três estavam olhando pra mim. Pelo espelho. Sem piscar.",
        "Um deles começou a contar baixinho. Um, dois, três. Contando os outros passageiros.",
        "Quando a luz voltou, todo mundo era normal. Uma moça, um rapaz de uniforme, um senhor.",
        "O senhor desceu no ponto dele e me disse boa noite.",
        "Eu dirijo essa linha faz dezoito anos. Esse senhor pega o meu ônibus faz dezoito anos.",
        "Ele não envelheceu nada."]),
    "contagem": ("Algenib",
        "Uma voz muito grave, lenta, sem nenhuma emoção, quase sussurrada, como alguém contando para si mesmo no escuro. "
        "Cada número separado por uma pausa longa.", [
        "um... dois... três...",
        "quatro...",
        "dez... onze... doze.",
        "oito bilhões... quatrocentos milhões... setecentos e doze mil...",
        "um."]),
}
# o 190 (04/12: a cota diária do Gemini acabou; as vozes saíram pelo Speko, que roteia o MESMO gemini-3.8-flash-tts.
# O Speko não faz dois locutores numa chamada: mãe e atendente saem separados e a conversa é montada na edição.)
PAPEIS["mae"] = ("Leda", "", ["Alô? Polícia? Tem alguém no quarto do meu filho. A babá eletrônica... a câmera é de pilha, ela ainda funciona... "
                             "tem alguém sentado no peito dele. Ele está dormindo. Tem alguém sentado no peito dele e está contando.",
                             "Como assim? Só eu. Manda alguém, pelo amor de Deus."])
PAPEIS["atendente"] = ("Schedar", "", ["Senhora. Fique calma. Quantas pessoas estão acordadas na casa?",
                                       "Uma acordada. Obrigado. Não acenda a luz.", "Já tem alguém aí."])
# (antes: dois locutores numa chamada só)
LIGACAO = {"Mae": "Leda", "Atendente": "Schedar"}
LIG_TXT = ("Uma ligação para a polícia de madrugada. A Mae é uma mulher jovem, sussurrando apavorada, quase chorando, "
           "falando rápido para o filho não acordar. O Atendente é um homem calmo demais, educado, sem nenhuma emoção, lento, "
           "como quem preenche um formulário.\n\n"
           "Mae: Alô? Polícia? Tem alguém no quarto do meu filho. A babá eletrônica... a câmera é de pilha, ela ainda funciona... "
           "tem alguém sentado no peito dele. Ele está dormindo. Tem alguém sentado no peito dele e está contando.\n"
           "Atendente: Senhora. Fique calma. Quantas pessoas estão acordadas na casa?\n"
           "Mae: Como assim? Só eu. Manda alguém, pelo amor de Deus.\n"
           "Atendente: Uma acordada. Obrigado. Não acenda a luz.\n"
           "Atendente: Já tem alguém aí.")
LIG_FALAS = ["Alô? Polícia? Tem alguém no quarto do meu filho.", "Senhora. Fique calma.", "Como assim? Só eu.",
             "Uma acordada. Obrigado.", "Já tem alguém aí."]


def chamar(corpo, saida):
    for k in range(6):
        r = requests.post(URL, headers={"x-goog-api-key": "proxy"}, json=corpo, timeout=600)
        if r.status_code == 200:
            p = r.json()["candidates"][0]["content"]["parts"][0]["inlineData"]
            with wave.open(str(saida), "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000); w.writeframes(base64.b64decode(p["data"]))
            print("ok", saida.name, flush=True); return True
        print(r.status_code, r.text[:200], flush=True)
        if r.status_code == 429 and "PerDay" in r.text: return False
        time.sleep(30 * (k + 1))
    return False


nz = lambda t: re.sub(r"[^a-z0-9 ]", "", unicodedata.normalize("NFKD", t.lower()).encode("ascii", "ignore").decode()).split()


def palavras(wav):
    from faster_whisper import WhisperModel
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(wav), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    seg, _ = WhisperModel("small", compute_type="int8").transcribe(np.frombuffer(raw, np.float32), language="pt", word_timestamps=True)
    return [(w.word.strip(), w.start, w.end) for s in seg for w in s.words]


def cortar(papel, wav, falas):
    """acha o começo de cada fala (as 2 primeiras palavras, em ordem) e corta; grava a transcrição para conferir"""
    ws = palavras(wav); n = [nz(w[0]) for w in ws]; n = [x[0] if x else "" for x in n]
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(wav)], capture_output=True, text=True).stdout)
    ini, k0 = [], 0
    for f in falas:
        alvo = nz(f)[:2]; achou = None
        for k in range(k0, len(n) - len(alvo) + 1):
            if n[k:k + len(alvo)] == alvo: achou = k; break
        if achou is None:
            alvo = alvo[:1]
            achou = next((k for k in range(k0, len(n)) if n[k] == alvo[0]), None)
        if achou is None: print(f"  !! não achei: {f[:40]}"); ini.append(None); continue
        ini.append(achou); k0 = achou + 1
    marcas = []
    for i, k in enumerate(ini):
        if k is None: continue
        prox = next((x for x in ini[i + 1:] if x is not None), None)
        a = max(0, ws[k][1] - 0.15); b = (ws[prox - 1][2] + 0.25) if prox else dur
        if prox: b = min(b, ws[prox][1] - 0.05)
        out = D / f"fala_{papel}_{i + 1:02d}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", str(wav), "-af", "afade=t=in:d=0.015,afade=t=out:st=%.3f:d=0.08" % max(0, b - a - 0.08), str(out)], check=True)
        texto = " ".join(w[0] for w in ws[k:(prox or len(ws))])
        marcas.append({"n": i + 1, "ini": round(a, 3), "fim": round(b, 3), "roteiro": falas[i], "ouvido": texto})
        print(f"  {out.name} {b - a:5.1f}s | {texto[:90]}", flush=True)
    (D / f"{papel}.json").write_text(json.dumps(marcas, ensure_ascii=False, indent=1))


def tom(wav):
    import parselmouth
    p = parselmouth.Sound(str(wav)).to_pitch(time_step=0.01, pitch_floor=60, pitch_ceiling=400); f0 = p.selected_array["frequency"]
    return float(np.median(12 * np.log2(f0[f0 > 0] / 100)))


pedidos = sys.argv[1:] or list(PAPEIS)
for papel in pedidos:
    bruto = D / f"bruto_{papel}.wav"
    if papel == "ligacao":
        if not bruto.exists():
            corpo = {"contents": [{"parts": [{"text": BR + LIG_TXT}]}],
                     "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"multiSpeakerVoiceConfig": {"speakerVoiceConfigs": [
                         {"speaker": s, "voiceConfig": {"prebuiltVoiceConfig": {"voiceName": v}}} for s, v in LIGACAO.items()]}}}}
            if not chamar(corpo, bruto): sys.exit("cota do dia acabou")
        cortar(papel, bruto, LIG_FALAS); continue
    voz, jeito, falas = PAPEIS[papel]
    if not bruto.exists():
        texto = BR + jeito + " Deixe uma pausa de dois segundos entre cada trecho. Diga:\n\n" + "\n\n".join(falas)
        corpo = {"contents": [{"parts": [{"text": texto}]}],
                 "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voz}}}}}
        if not chamar(corpo, bruto): sys.exit("cota do dia acabou")
    print(f"{papel}: tom mediano {tom(bruto):+.2f} st", flush=True)
    cortar(papel, bruto, falas)
