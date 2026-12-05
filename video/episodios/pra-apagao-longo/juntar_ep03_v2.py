"""Gera montar_ep03_v2.py = cabeça do montar_ep03.py (peças) + roteiro_ep03_v2.py + áudio/quadro do v1 com os defeitos novos.
Uso: python3 juntar_ep03_v2.py && python3 montar_ep03_v2.py [--audio | --quadros ... | --render K N]"""
import re
src = open("montar_ep03.py").read(); rot = open("roteiro_ep03_v2.py").read()
i_rot = src.index("# ================================================================== O ROTEIRO")
i_dur = src.index("DUR = t\nN = int(DUR * SR)"); i_aud = src.index("# ================================================================== áudio")
head, meio, tail = src[:i_rot], src[i_dur:i_aud], src[i_aud:]
head = head.replace('"""ARQUIVOS DA CUSTÓDIA #3', '"""GERADO por juntar_ep03_v2.py (não editar: editar roteiro_ep03_v2.py). v2 de 05/12 (ROTEIRO_EP03_v2.md).\nFalas novas ainda sem voz entram só como legenda (falta()).\n\nARQUIVOS DA CUSTÓDIA #3', 1)
# legenda: só a mais recente (nunca duas falas por cima uma da outra)
old = "def legenda(d, t):\n    for (a, b, txt, quem) in LEG:\n        if a <= t < b:\n"
new = "def legenda(d, t):\n    ativas = [e for e in LEG if e[0] <= t < e[1]]\n    for (a, b, txt, quem) in sorted(ativas)[-1:]:\n        if True:\n"
assert old in head; head = head.replace(old, new, 1)
meio = meio.replace("DUR = t\n", "", 1)
meio = re.sub(r"\ndef _docseg_at.*?\n_docseg_at\(PLAN_I[^\n]*\n", "\n", meio, flags=re.S); assert "_docseg_at" not in meio
tail = tail.replace('E / "audio.m4a"', 'E / "audio_v2.m4a"').replace('E / "tempo.txt"', 'E / "tempo_v2.txt"')
tail = tail.replace('PAS = Path("/home/user/jogo/previas/custodia_ep03")', 'PAS = Path("/home/user/jogo/previas/custodia_ep03/v2")')
tail = tail.replace('f"Custodia_EP03_parte{K:02d}.mp4"', 'f"Custodia_EP03v2_parte{K:02d}.mp4"').replace('E / f"q_{x}.jpg"', 'E / f"v2q_{x}.jpg"')
tail = tail.replace("img = enq(foto(nome, 0.9), 0.5, 0.45, 1.05)", "img = enq(foto(nome, 0.9), 0.62, 0.45, 1.05)")
old = "    img = base_vis(t)\n"
new = """    tb = t
    for (a_, b_, src_, per_) in LOOPS:                                       # defeito: a fita trava e repete
        if a_ <= t < b_: tb = src_ + ((t - a_) % per_)
    img = base_vis(tb)
    for (a_, b_) in NEG:                                                      # defeito: negativo, com o áudio rolando
        if a_ <= t < b_: img = (255 - img) * np.array([0.9, 1.0, 1.05], np.float32)
"""
assert old in tail; tail = tail.replace(old, new, 1)
old = "    img = vhs(img, t, k, falha, rr)"
new = """    for (a_, b_) in ROLL:                                                     # defeito: perdeu o tracking, a imagem rola
        if a_ <= t < b_:
            u_ = (t - a_) / (b_ - a_); off = int(H * 2.3 * u_ ** 0.8) % H
            img = np.roll(img, off, axis=0); img[max(0, off - 30):off + 30] *= 0.05; falha = max(falha, 0.7)
""" + old
assert old in tail; tail = tail.replace(old, new, 1)
open("montar_ep03_v2.py", "w").write(head + rot + "\n" + meio + tail); print("montar_ep03_v2.py gerado")
