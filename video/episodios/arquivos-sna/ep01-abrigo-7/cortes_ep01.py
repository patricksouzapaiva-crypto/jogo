"""Corta as gravações da Fita 01 em falas. Cada fala é achada pela primeira(s) palavra(s) na transcrição
(faster_whisper com tempo por palavra), em ordem. O que vem antes da 1ª fala (a instrução de estilo que o Gemini
lê em voz alta) fica de fora. Saída: previas/arquivos_sna/ep01/falas/<id>.wav + falas.json (duração de cada uma).
Uso: python3 cortes_ep01.py [takes...]"""
import json, re, sys, unicodedata, difflib
import numpy as np, soundfile as sf
from pathlib import Path
from scipy.signal import resample_poly

RAIZ = Path(__file__).resolve().parents[4]
V = RAIZ / "previas/arquivos_sna/ep01/vozes"; OUT = RAIZ / "previas/arquivos_sna/ep01/falas"; OUT.mkdir(parents=True, exist_ok=True)
CACHE = RAIZ / "previas/arquivos_sna/ep01/transcricoes"; CACHE.mkdir(exist_ok=True)

# take -> [(id, palavras-chave do começo da fala)]
FALAS = {
 "sna_1": [("s_abre1", "serviço nacional de abrigos"), ("s_abre2", "este material"), ("s_abre3", "assista até"),
           ("s_noite1", "na noite de"), ("s_noite2", "não houve declaração"), ("s_noite3", "o serviço chama esse"),
           ("s_agres1", "os agressores"), ("s_agres2", "a população brasileira já"), ("s_regras", "não durma"),
           ("s_folc1", "o cidadão chama"), ("s_folc2", "o serviço chama de"), ("s_sinais1", "nos meses anteriores"),
           ("s_sinais2", "fumo espalhado"), ("s_sinais3", "os sinais foram"), ("s_cont1", "o serviço nacional"),
           ("s_cont2", "nenhuma arma"), ("s_cont3", "o que produziu")],
 "sna_2": [("s_ab7a", "o abrigo sete entrou"), ("s_ab7b", "quatro níveis"), ("s_celas1", "as celas do"),
           ("s_celas2", "cada cela tem"), ("s_celas3", "enquanto o procedimento"), ("s_instr0", "instrução de serviço"),
           ("s_instr1", "um a cada"), ("s_instr2", "dois se uma"), ("s_instr3", "três não ouvir"),
           ("s_vald1", "o vigia noturno da"), ("s_vald2", "trabalhava no"), ("s_vald3", "a gravadora de"),
           ("s_vald4", "o que segue")],
 "sna_3": [("a_1", "atenção nível"), ("a_2", "atenção nível"), ("s_nota", "nota do serviço"),
           ("s_mic1", "o vigia valdir permaneceu"), ("s_mic2", "executou"), ("s_mic3", "errou"), ("s_mic4", "para cada erro"),
           ("s_fim1", "o abrigo sete foi"), ("s_fim2", "vinte e três ocorrências"), ("s_fim3", "o vigia valdir não"),
           ("s_fim4", "a gravação da"), ("s_fim5", "instrução de serviço"), ("s_fim6", "desde"),
           ("s_fim7", "o serviço dispõe"), ("s_regra1", "a regra desta"), ("s_regra2", "se ouvir")],
 "radio": [("loc", "interrompemos"), ("v_r1", "central guarita"), ("v_r2", "central a luz"), ("v_r3", "central"),
           ("v_r4", "sete anos"), ("v_r5", "central caiu"), ("v_r6", "central recomeça"), ("v_r7", "recomeça do início")],
 "valdir_1": [("p_n2", "atenção nível dois"), ("p_pis1", "boa noite senhora"), ("p_pis2", "aqui ninguém comeu"),
              ("p_pis3", "aqui ninguém deita"), ("p_pis4", "a senhora pode"), ("p_func", "funcionou"),
              ("p_cap0", "nível três nível"), ("p_cap1", "com licença seu"), ("p_cap2", "eu não lembro"),
              ("p_uma", "uma aberta"), ("p_ipu0", "nível três cela vinte"), ("p_ipu1", "saiu do mar"),
              ("p_ipu2", "não não é esse"), ("p_desc1", "desculpa mar"), ("p_desc2", "desculpa pelo"),
              ("p_desc3", "a gente não vai"), ("p_velha", "a velha dizia"), ("p_perdao", "que é pra pedir"),
              ("p_segurou", "tanto faz")],
 "valdir_2": [("l_0", "nível três cela"), ("l_1", "labatut"), ("l_2", "esse não tem"), ("l_3", "esse só tem"),
              ("l_4", "lá na chapada"), ("l_5", "tá piorando"), ("l_6", "duas ou três"), ("l_7", "nível quatro nível"),
              ("l_8", "se a contagem"), ("l_9", "não recomece"), ("l_10", "eu vou contar"), ("l_11", "eu tenho uma filha"),
              ("l_loop", "de um homem que")],
 "tecnico": [("t1", "abrigo sete nível"), ("t2", "contagem cela um"), ("t3", "dezenove"), ("t4", "total do nível"),
             ("t5", "faltam"), ("t6", "guarita a mesa"), ("t7", "o vigiano está"), ("t8", "tem um alto"), ("t9", "quem negoiza")],
 "velhos_1": [("vel1", "com licença dona"), ("vel2", "deixo o fumo"), ("vel3", "se a senhora"), ("vel4", "não chamo")],
 "velhos_2": [("vel5", "desculpa amá desculpa"), ("vel6", "com licença seu"), ("vel7", "na lua cheia"), ("vel8", "não se bota")],
}

UN = "zero um dois três quatro cinco seis sete oito nove dez onze doze treze catorze quinze dezesseis dezessete dezoito dezenove".split()
DZ = {2: "vinte", 3: "trinta", 4: "quarenta", 5: "cinquenta", 6: "sessenta", 7: "setenta", 8: "oitenta", 9: "noventa"}
def num(n):
    if n < 20: return UN[n]
    if n < 100: return DZ[n // 10] + ("" if n % 10 == 0 else " e " + UN[n % 10])
    return str(n)
def norm(s):
    s = unicodedata.normalize("NFC", s.lower())
    s = re.sub(r"\d+", lambda m: num(int(m.group())), s)
    return re.sub(r"[^\wà-ú\s]", " ", s).split()

def palavras(take):
    c = CACHE / f"{take}.json"
    if c.exists(): return json.loads(c.read_text())
    from faster_whisper import WhisperModel
    global _M
    if "_M" not in globals(): _M = WhisperModel("small", compute_type="int8")
    a, sr = sf.read(V / f"{take}.wav", dtype="float32"); a = a if a.ndim == 1 else a.mean(1)
    seg, _ = _M.transcribe(resample_poly(a, 16000, sr).astype("float32"), language="pt", word_timestamps=True)
    ws = []
    for s in seg:
        for w in s.words:
            for k, p in enumerate(norm(w.word)):  # "23" vira 3 palavras com o mesmo tempo
                ws.append([p, w.start, w.end])
    c.write_text(json.dumps(ws, ensure_ascii=False)); return ws

ROTULOS = {"alarme", "sna", "velha", "velho", "valdir", "locutor"}
def parece(a, b): return a == b or difflib.SequenceMatcher(None, a, b).ratio() >= 0.75

def achar(ws, chave, de):
    k = norm(chave)
    for i in range(de, len(ws) - len(k) + 1):
        if all(parece(ws[i + j][0], k[j]) for j in range(len(k))): return i
    return None

meta = json.loads((OUT / "falas.json").read_text()) if (OUT / "falas.json").exists() else {}
for take in sys.argv[1:] or FALAS:
    if not (V / f"{take}.wav").exists(): print("falta gravação:", take); continue
    ws = palavras(take); a, sr = sf.read(V / f"{take}.wav", dtype="float32"); a = a if a.ndim == 1 else a.mean(1)
    pos, idx = 0, []
    for fid, ch in FALAS[take]:
        i = achar(ws, ch, pos)
        if i is None: print(f"  {take}: não achei '{ch}' ({fid})"); idx.append(None); continue
        idx.append(i); pos = i + 1
    ok = [(f, i) for (f, _), i in zip(FALAS[take], idx) if i is not None]
    for n, (fid, i) in enumerate(ok):
        t0 = max(0, ws[i][1] - 0.12)
        if n + 1 < len(ok):
            j = ok[n + 1][1]; k = j
            while k - 1 > i and ws[k - 1][0] in ROTULOS: k -= 1  # nome do personagem lido em voz alta
            fim_ult = max(w[2] for w in ws[i:k]); t1 = min(fim_ult + 0.35, ws[j][1] - 0.04)
        else:
            t1 = min(len(a) / sr, ws[-1][2] + 0.6)
        x = a[int(t0 * sr): int(t1 * sr)].copy(); r = int(0.01 * sr); x[:r] *= np.linspace(0, 1, r); x[-r * 4:] *= np.linspace(1, 0, r * 4)
        sf.write(OUT / f"{fid}.wav", x, sr); meta[fid] = round(len(x) / sr, 2)
    print(take, "→", len(ok), "falas")
(OUT / "falas.json").write_text(json.dumps(meta, indent=1, ensure_ascii=False))
