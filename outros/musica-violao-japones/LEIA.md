# Música estilo "violão" com instrumentos japoneses

Referência do usuário (16/12): vídeo de violão acústico tocando uma música pop japonesa (estilo abertura de anime).
Análise do áudio: **Fá# menor / Lá maior**, **~100 BPM**, violão dedilhado e batido, energia constante e emotiva,
crescendo no refrão. A referência é uma música com direitos autorais: aqui só copiamos o **estilo**, e a melodia é
**original**, criada pelo modelo a partir da descrição em texto (o áudio da referência não entra no modelo).

Método aprovado (outros/musica-elegia/LEIA.md): ACE-Step 1.5 turbo + LM 1.7B local (CPU, grátis), caption com o
instrumento principal na frente, estrutura com tags na letra, 3–4 seeds, master −14 LUFS.

Aqui o violão vira **koto** (melodia e acordes dedilhados) + **shamisen** (ritmo batido), e o **shakuhachi** responde no
refrão. Taiko só no último refrão.

Uso: `BPM=100 TOM="F# minor" .../venv/bin/python ../relaxante-1h/gerar_faixas.py VJ SEEDS 90 caption.txt letra.txt PASTA`
