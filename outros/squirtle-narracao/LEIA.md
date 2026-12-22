# Squirtle: narração do "Anatomia de Anime 01" (54 s, vídeo do usuário)

- **Voz:** Sadaltager, `gerar_narracao.py` numa chamada só (12 frases, uma por cena), `recortar_direcao.py` tira a direção lida.
- **Som original descartado:** os jatos eram ruído branco sintético, igual a estática. Trocado por água real (`baixar_efeitos.py`, Sonniss).
- **Música:** ACE-Step, `capMusica.txt`/`letraMusica.txt`, 100 BPM, Sol maior, semente 2, 68 s, `nivelar.py` levanta só o trecho calmo (cena do peixe).
- **Montagem:** `montar.py VIDEO NARRACAO MUSICA SAIDA`. O vídeo vem deitado com matriz de rotação: conferir que a saída segue em pé.
