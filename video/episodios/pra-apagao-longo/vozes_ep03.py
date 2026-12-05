"""Custódia EP03 "PRA-047 · Os de Sangue Frio" (05/12): vozes (molde do vozes_ep02.py).
A cota diária do Gemini direto acabou: as vozes saíram pelo Speko (o MESMO gemini-3.8-flash-tts), uma chamada por
papel, com o texto de PAPEIS e a direção de cada um. Os brutos ficam em /tmp/claude-0/pra-longo/ep03/vozes/bruto_<papel>.wav.
Este script: (1) se o bruto não existe e a cota voltou, gera pelo Gemini direto; (2) corta cada fala com o Whisper.
Uso: python3 vozes_ep03.py [papel ...]. Nunca mexer no tom: tomada ruim se regrava."""
import base64, json, re, subprocess, sys, time, unicodedata, wave
from pathlib import Path
import numpy as np, requests

D = Path("/tmp/claude-0/pra-longo/ep03/vozes"); D.mkdir(parents=True, exist_ok=True)
URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash-tts:generateContent"
BR = "Leia em português do Brasil, natural, sem teatro, como uma gravação real. "

P_JOEL = ("Português do Brasil. Um vigia noturno de uns sessenta anos, voz rouca e simples, do interior, gravando um "
          "diário num gravador de fita cassete na guarita de um prédio público de madrugada. Fala devagar, com medo crescente, "
          "como quem conta pra si mesmo. Fala do jeito do povo (as luz, essas fita). Real, sem teatro.")
PAPEIS = {
    "joel_a": ("Algenib", P_JOEL, [
        "Vinte e três anos de vigia aqui. Nunca vi isso. Depois do apagão, as luz do salão não apaga mais. Eu apago no quadro, eu volto na guarita, tão acesa. E o ar-condicionado. Frio, frio. Eu desligo, ele liga.",
        "Hoje à tarde teve confusão no guichê doze. Um homem esperou o dia inteiro, quando chegou a vez dele faltava um papel. Ele gritou, bateu no vidro. A dona Célia nem piscou. Ficou olhando ele, calminha, até ele parar.",
        "Quando ele saiu, ele tava... murcho. Andando devagar. Como quem saiu do velório.",
        "A dona Célia não foi embora. Eu fiz a ronda às duas, ela tava no guichê. Mesma roupa. Sentada. Eu falei: dona Célia, o posto tá fechado. Ela disse: eu sei, seu Joel. Não virou pra mim.",
        "Tem uma luz roxa no caixa, de conferir nota falsa. Eu passei ela no balcão do doze pra ver se tinha sujeira, por causa do cheiro. Tinha umas marca. Parecendo... pele de cobra. Escama. Do jeito que alguém encosta o braço.",
        "O painel de senha chamou sozinho. Três e doze. Senha zero quatro sete, guichê doze. Não tem ninguém pra chamar. Não tem papel na máquina. E tinha... tinha gente sentada na sala de espera.",
        "Era ele. O do grito. Calmo. Parado. Esperando. Eu acho que ele não foi pra casa.",
        "Tem ficha de todo mundo lá embaixo. Não é de processo. É de gente. Nome, endereço e duas coluna: tempo de espera acumulado, e temperatura. Tem a minha. Tá escrito: vinte e três anos, maduro. Eu peguei e trouxe."]),
    "joel_b": ("Algenib", "Português do Brasil. O mesmo vigia de sessenta anos, voz rouca, agora cochichando muito baixo, "
               "com muito medo, a respiração curta, num lugar fechado e quente. Real, sem teatro.", [
        "Eu desci no arquivo morto. Menos três. Ninguém desce. A escada é quente. Quanto mais desce, mais quente. Tem caixa até o teto. E entre as caixa, no chão, tem uma coisa seca, fina, que eu achei que era papel. Não é papel. É pele. Inteira. Do tamanho de uma pessoa. Com o formato da mão.",
        "A dona Célia veio na guarita. Ela perguntou se eu tava esperando alguma coisa. Eu disse que não. Ela disse: todo mundo tá esperando alguma coisa, seu Joel. E ficou ali. Parada. Do lado de fora do vidro. O vidro embaçou do meu lado. Do lado dela, não.",
        "Amanhã eu levo essas fita pra minha filha."]),
    "celia": ("Callirrhoe", "Português do Brasil. Uma atendente de repartição pública, calma demais, sem pressa nenhuma, "
              "voz baixa e educada, sem nenhuma emoção, sem mudar o tom nunca. Lenta, quase monótona.", [
        "O senhor pode voltar amanhã.", "Pode sentar, seu Joel. Não tem pressa."]),
    "cidadao": ("Fenrir", "Português do Brasil. Um homem de quarenta anos, exausto e furioso, gritando no balcão de uma "
                "repartição depois de esperar o dia inteiro. Grito real, rouco, desesperado.", [
        "Seis horas! Eu tô aqui desde as seis da manhã!"]),
    "painel": ("Kore", "Português do Brasil. Voz feminina gravada de painel de senhas de repartição dos anos noventa, "
               "neutra, robótica, pausada, separando cada número.", [
        "Senha zero quatro sete. Guichê doze.", "Senha zero zero zero. Guichê doze."]),
    "narrador": ("Charon", "Português do Brasil. O locutor de um vídeo institucional de treinamento dos anos noventa: voz "
                 "masculina grave, lenta, educada, didática e completamente sem emoção, nunca muda o tom, como quem lê um "
                 "manual de procedimentos. Pausado.", [
        "Bom dia. Você está recebendo o seu primeiro balcão. Lembre-se: a colheita é dos Antigos. A rotina é sua. O rebanho que espera... não olha pra cima.",
        "Seu corpo é baixo e comprido. Dentro da casca, fique de pé por educação.",
        "Suas escamas só aparecem em luz negra. Por isso, a luz roxa de conferir nota nunca fica perto do balcão.",
        "Sua pupila é vertical. A casca mostra uma pupila redonda. Mas a fita, às vezes, pega um quadro.",
        "Entre os seus olhos estão as fossetas. Elas sentem o calor. Você vai sentir a raiva chegando antes de ele abrir a boca.",
        "Você não tem calor próprio. Por isso, a sala é sempre gelada. Frio é paciência.",
        "A cada sete anos, a pele sai inteira. Guarde a muda no arquivo morto, para conferência.",
        "Você não bebe pela boca. Respire. Uma inspiração longa e lenta, perto de quem está nervoso.",
        "O seu balcão foi desenhado para você. Respeite o desenho.",
        "A cadeira do rebanho é mais baixa que o balcão. O relógio fica atrás do cidadão. Ele não pode ver o tempo passando. Você pode.",
        "O ar-condicionado fica em dezessete graus. O plim do painel é a parte mais importante do salão: o rebanho para de pensar quando escuta o plim.",
        "Técnicas de maturação.",
        "Um. Nunca demonstre pressa.",
        "Dois. Sempre falta um documento.",
        "Três. Diga: o sistema caiu.",
        "Quatro. Chame a senha seguinte à dele. Uma vez basta.",
        "Cinco. Transfira a ligação. Depois, transfira de novo.",
        "Seis. Peça para ele aguardar ser chamado.",
        "Sete. Quando ele levantar a voz, não responda. Respire.",
        "Oito. Não beba verde. Espere ele ficar quente.",
        "Nove. Tristeza não serve. Se ele chorar, pare. Choro esfria.",
        "Dez. Diga: volte amanhã. É a frase mais importante do padrão. O rebanho que volta amanhã... volta quente.",
        "Onze. Nunca deixe a luz roxa perto do balcão.",
        "Doze. Despeça-se com: tenha um bom dia.",
        "Sua casca é boa. Mas cuidado com a luz roxa, com a fita velha, com a sua sombra, e com o relógio. Mexa-se devagar.",
        "Cada cidadão tem uma ficha. Anote o tempo de espera. Anote a temperatura. O cidadão maduro deve ser encaminhado.",
        "Obrigado por aguardar. Sua solicitação foi atendida."]),
}
# (a contagem por baixo reaproveita as falas da VOZ QUE CONTA do EP01: ../ep01/vozes/fala_contagem_*.wav)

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


def cortar_pausas(papel, wav, falas):
    """corta nas N-1 maiores pausas (o TTS recebeu pausa de 2 s entre os trechos); o Whisper só confere o texto"""
    with wave.open(str(wav)) as w: sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    h = int(sr * 0.02); e = np.sqrt(np.convolve(x ** 2, np.ones(h) / h, "same"))[::h]
    voz = e > max(0.006, np.percentile(e, 60) * 0.08)
    idx = np.flatnonzero(voz); ini_v, fim_v = idx[0], idx[-1]
    gaps, k = [], ini_v
    while k <= fim_v:
        if not voz[k]:
            j = k
            while j <= fim_v and not voz[j]: j += 1
            gaps.append((j - k, k, j)); k = j
        else: k += 1
    cortes = sorted(sorted(gaps, reverse=True)[:len(falas) - 1], key=lambda g: g[1])
    bordas = [ini_v] + [c for g in cortes for c in (g[1], g[2])] + [fim_v + 1]
    marcas = []
    for i in range(len(falas)):
        a = max(0, bordas[2 * i] * h / sr - 0.12); b = min(len(x) / sr, bordas[2 * i + 1] * h / sr + 0.2)
        out = D / f"fala_{papel}_{i + 1:02d}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", str(wav), "-af", "afade=t=in:d=0.015,afade=t=out:st=%.3f:d=0.08" % max(0, b - a - 0.08), str(out)], check=True)
        marcas.append({"n": i + 1, "ini": round(a, 3), "fim": round(b, 3), "roteiro": falas[i]})
        print(f"  {out.name} {b - a:5.1f}s | {falas[i][:70]}", flush=True)
    (D / f"{papel}.json").write_text(json.dumps(marcas, ensure_ascii=False, indent=1))


def cortar_alinhado(papel, wav, falas):
    """alinha o roteiro inteiro com a transcrição (difflib) para achar a 1ª palavra de cada fala; o corte cai na
    maior pausa entre a palavra anterior e essa"""
    import difflib
    ws = palavras(wav); tn = [(nz(w[0]) or [""])[0] for w in ws]
    rn, dono = [], []
    for i, f in enumerate(falas):
        for p in nz(f): rn.append(p); dono.append(i)
    mapa = {}
    for a, b, n in difflib.SequenceMatcher(None, rn, tn, autojunk=False).get_matching_blocks():
        for k in range(n): mapa[a + k] = b + k
    with wave.open(str(wav)) as w: sr = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    h = int(sr * 0.01); e = np.sqrt(np.convolve(x ** 2, np.ones(h) / h, "same"))[::h]
    def corte(t0, t1):                          # meio do trecho mais silencioso entre t0 e t1
        a, b = int(t0 * 100), max(int(t0 * 100) + 1, int(t1 * 100))
        seg = e[a:b]; lim = seg.min() * 3 + 1e-4; q = np.flatnonzero(seg <= lim)
        runs = np.split(q, np.flatnonzero(np.diff(q) > 1) + 1); r = max(runs, key=len)
        return (a + (r[0] + r[-1]) / 2) / 100
    inicio = []
    for i in range(len(falas)):
        js = [j for j in range(len(rn)) if dono[j] == i]
        ok = [j for j in js if j in mapa]          # palavra(s) do começo mal ouvidas: recua o mesmo tanto
        inicio.append(max(0, mapa[ok[0]] - (ok[0] - js[0])) if ok else None)
    dur = len(x) / sr; marcas = []
    for i in range(len(falas)):
        k = inicio[i]
        if k is None: print("  !! sem alinhamento:", falas[i][:40]); continue
        a = 0.0 if k == 0 else corte(ws[max(0, k - 2)][2], ws[k][1])   # janela de 2 palavras: palavra partida pelo Whisper
        prox = next((inicio[j] for j in range(i + 1, len(falas)) if inicio[j] is not None), None)
        b = dur if prox is None else corte(ws[max(0, prox - 2)][2], ws[prox][1])
        out = D / f"fala_{papel}_{i + 1:02d}.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", str(wav), "-af", "silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse,afade=t=in:d=0.015,apad=pad_dur=0.15", str(out)], check=True)
        ouvido = " ".join(w[0] for w in ws[k:(prox or len(ws))])
        marcas.append({"n": i + 1, "ini": round(a, 3), "fim": round(b, 3), "roteiro": falas[i], "ouvido": ouvido})
        print(f"  {out.name} {b - a:5.1f}s | {ouvido[:60]} ... {ouvido[-30:]}", flush=True)
    (D / f"{papel}.json").write_text(json.dumps(marcas, ensure_ascii=False, indent=1))


def tom(wav):
    import parselmouth
    p = parselmouth.Sound(str(wav)).to_pitch(time_step=0.01, pitch_floor=60, pitch_ceiling=400); f0 = p.selected_array["frequency"]
    return float(np.median(12 * np.log2(f0[f0 > 0] / 100)))



pedidos = sys.argv[1:] or list(PAPEIS)
for papel in pedidos:
    bruto = D / f"bruto_{papel}.wav"
    voz, jeito, falas = PAPEIS[papel]
    if not bruto.exists():
        texto = BR + jeito + " Deixe uma pausa de dois segundos entre cada trecho. Diga:\n\n" + "\n\n".join(falas)
        corpo = {"contents": [{"parts": [{"text": texto}]}],
                 "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voz}}}}}
        if not chamar(corpo, bruto): sys.exit("cota do dia acabou")
    print(f"{papel}: tom mediano {tom(bruto):+.2f} st", flush=True)
    cortar_alinhado(papel, bruto, falas)
