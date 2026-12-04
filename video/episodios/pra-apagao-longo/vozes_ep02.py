"""Custódia EP02 "PRA-034 · Os Que Seguram" (04/12): vozes.
A cota diária do Gemini direto acabou: as vozes saíram pelo Speko (o MESMO gemini-3.8-flash-tts), uma chamada por
papel, com o texto de PAPEIS e a direção de cada um. Os brutos ficam em /tmp/claude-0/pra-longo/ep02/vozes/bruto_<papel>.wav.
Este script: (1) se o bruto não existe e a cota voltou, gera pelo Gemini direto; (2) corta cada fala com o Whisper.
Uso: python3 vozes_ep02.py [papel ...]. Nunca mexer no tom: tomada ruim se regrava."""
import base64, json, re, subprocess, sys, time, unicodedata, wave
from pathlib import Path
import numpy as np, requests

D = Path("/tmp/claude-0/pra-longo/ep02/vozes"); D.mkdir(parents=True, exist_ok=True)
URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash-tts:generateContent"
BR = "Leia em português do Brasil, natural, sem teatro, como uma gravação real. "

P_NEIDE = ("Português do Brasil. Uma técnica de enfermagem de uns quarenta e cinco anos, voz cansada e grave, gravando um "
           "diário num microcassete na copa do hospital durante o plantão da madrugada. Fala baixo, desconfiada, às vezes com "
           "medo, como quem conta pra si mesma. Real, sem teatro.")
PAPEIS = {
    "neide_a": ("Gacrux", P_NEIDE, [
        "Seu Amadeu, do leito doze. Câncer terminal, a família já tinha se despedido. Hoje de manhã ele pediu café. Pediu café e comeu pão. O médico disse que acontece. Eu tô nessa há vinte e dois anos. Não acontece.",
        "Tem uma enfermeira nova no plantão. Irene. Ninguém sabe de que setor ela veio. Ela é... boa. Boa demais. Os pacientes dela não chamam de madrugada. Nenhum. Eles dormem.",
        "Eu peguei na mão dela sem querer, passando o termômetro. A mão dela não é fria nem quente. É igual à sala. Igual a encostar na mesa.",
        "Ela não come. Ela nunca vai na copa. Fica no corredor, perto do doze, em pé, a cabeça meio de lado, escutando. Uma hora inteira.",
        "Fui no RH. Pedi a ficha dela pra cobrir uma escala. A foto do crachá... a foto é igual à foto da enfermeira que inaugurou a ala nova. Em mil novecentos e setenta e quatro. Igual. A mesma pinta. O mesmo cabelo.",
        "O elevador tem um botão que não tem número. Entre o onze e o treze. Hoje a Irene desceu com o seu Amadeu de madrugada, de cadeira de rodas, e quando ele voltou... ele tava pesado. Eu ajudei a botar ele na cama. Ele era só osso, e pesava como um homem de cem quilos. E tava calmo. Muito calmo.",
        "Eu reparei uma coisa. Quando eu pisco, ela não pisca. Ela pisca depois. Sempre depois. Como se precisasse lembrar."]),
    "neide_b": ("Gacrux", "Português do Brasil. A mesma técnica de enfermagem cansada, agora escondida num depósito de roupa, "
                "sussurrando bem baixo e rápido no microcassete, com muito medo, a respiração curta. Real, sem teatro.", [
        "Tô no depósito de roupa. Hoje ela me perguntou se eu dormi bem. E depois perguntou quanto eu peso. Assim, sorrindo. Quanto você pesa, Neide?",
        "Eu vou levar essas fitas pra fora do hospital amanhã."]),
    "irene": ("Vindemiatrix", "Português do Brasil. Uma enfermeira calma demais, gentil, sem pressa, voz suave e baixa, quase "
              "carinhosa, mas sem nenhuma emoção de verdade por trás, como se tivesse aprendido a ser gentil. Lenta.", [
        "Você dormiu bem?", "Você foi muito bem, Neide."]),
    "amadeu": ("Enceladus", "Português do Brasil. Um senhor muito idoso e fraco, deitado numa cama de hospital, voz arrastada "
               "e calma demais, quase sonolenta.", ["Moça... quanto eu tô pesando?"]),
    "narradora_a": ("Laomedeia", "Português do Brasil. A apresentadora de um vídeo de treinamento de funcionários dos anos "
                    "oitenta: voz sorridente, animada, didática, simpática demais, como comercial antigo ou vídeo institucional "
                    "de empresa. Sempre alegre, nunca assustada, mesmo quando o conteúdo é estranho.", [
        "Seja bem-vindo à sua nova casca! Este vídeo vai ajudar você nos primeiros plantões entre eles. Lembre-se: um rebanho calmo é um rebanho saudável. E um rebanho saudável... pesa mais!",
        "Vamos conhecer o seu corpo de verdade! Por dentro da casca, você mede mais de dois metros. Por isso, cuidado ao se espreguiçar: eles ouvem os estalos.",
        "Você tem quatro braços. O segundo par fica dobrado junto às costelas. É com ele que você segura.",
        "Suas mãos dobram em lugares onde as deles não dobram. Mantenha os dedos calmos, meio fechados.",
        "Sua pele não esquenta. Evite apertos de mão demorados!",
        "A piscada é aprendida. Treine! Uma piscada atrasada é o erro mais comum dos novatos.",
        "Você não precisa comer. Mas beba um pouco de água morna, de vez em quando, para que eles vejam.",
        "E a sua balança! Quando chegar perto de alguém, você vai sentir o peso. Incline a cabeça, sinta, e anote.",
        "Sua casca não muda o seu corpo. Ela muda o que eles enxergam! Por isso, cuidado com câmeras antigas, com o flash, e com os espelhos às três e doze.",
        "E atenção: bebês e cachorros veem através da casca. Se um bebê chorar, saia do quarto!",
        "Agora, os erros mais comuns. Vamos corrigir juntos!",
        "Erro número um: pisque junto com eles.",
        "Erro número dois: boceje quando eles bocejarem.",
        "Erro número três: não pergunte o peso.",
        "Erro número quatro: não pergunte se dormiram bem.",
        "Erro número cinco: coma em público pelo menos uma vez por plantão.",
        "Erro número seis: não fique atrás deles na fila.",
        "Erro número sete: não incline a cabeça por mais de três segundos.",
        "Erro número oito: não pare os relógios.",
        "Erro número nove: disfarce o cheiro.",
        "Erro número dez: não conte em voz alta.",
        "Erro número onze: não seja gentil demais.",
        "Erro número doze: se um bebê chorar, saia do quarto.",
        "Lembre-se: você está ali para cuidar. Cuide bem! Cure tudo o que puder. Eles precisam chegar inteiros na hora certa. Nunca antes. Nunca depois."]),
    "narradora_b": ("Laomedeia", "Português do Brasil. A mesma apresentadora de vídeo de treinamento, mas agora a voz fica seca, "
                    "lenta e baixa, ainda educada, sem o sorriso, quase um sussurro frio. Pausas longas.", [
        "Se um deles reconhecer você... não reaja. Seja gentil. Anote o nome. Reconhecer é bom. Quem reconhece... pesa mais."]),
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
