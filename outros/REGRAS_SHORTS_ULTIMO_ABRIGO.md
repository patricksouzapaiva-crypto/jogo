# Regras dos shorts do Último Abrigo (pedidos do usuário)

Valem para todo short novo, além de `video/REGRAS_SHORTS.md` (só leitura).

## Legendas sempre no chat (21/12)
Nunca mandar legenda/título/descrição como arquivo: escrever direto na resposta, cada texto num bloco de código
(caixa de copiar). Sempre só 5 hashtags.

## Nenhum som de falha (13/12; reforçado em 20/12: vale para TODOS os projetos)
**Proibidos de vez, em qualquer vídeo:** whoosh/swoosh de transição (inclusive os "Airy Whooshes" do Sonniss),
chiado de TV/rádio (`ep08_tv_chiado.mp3`), efeito "glitch", sininhos de vento (windchimes) e "shimmer/brilho" de
power-up. No farol eles caíam bem na troca das falas e soavam como falha. Transição = só imagem; som de fundo
contínuo e natural (mar, vento, ambiente). Os scripts de `canal-curiosidades/` já não tocam esses sons.

Nenhum short pode ter som com cara de falha: chiado curto, estalo, "glitch", pedaço de palavra cortado,
corte seco para o silêncio.

- Falas recortadas do gerador de voz (ex.: o "Era eu" da Yuki-onna, o "Pode sair" da Hasshaku-sama) passam por
  `rokurokubi-narracao/recortar_fala.py`. Ele corta das bordas qualquer trecho só de agudo (a ponta do "s" de
  "apenas" e o chiado que o gerador deixa no fim) e só mantém a fala a partir da voz de verdade.
- Antes de mandar o short, ouvir/conferir as emendas: o início e o fim de cada fala colada e o fim da narração.
- Na trilha: onde a história prende o fôlego, tudo só baixa e volta (nada de silêncio seco).

## Também já pedido (12/12)
- Na imagem: sem tremor, sem cores separadas, sem clarão, sem impacto seco nas trocas. Trocas suaves.
- Até 45 s (meta de 30 a 40 s).

## Prompts (pedido do usuário, 13/12)
- Todo prompt entregue já vem INTEIRO, numa caixa só: estilo, objetos fixos e negativo ("Avoid: ...") embutidos.
- Nada de blocos separados para copiar e juntar. Um plano = uma caixa de imagem + uma caixa de vídeo.
- Sempre mandar o arquivo de prompts para baixar.

## Canal Ame no Daidokoro (comida em anime), pedido do usuário em 13/12
- Os vídeos saem SEM MÚSICA, para ele pôr os sons em alta do TikTok e do Instagram no app, mas COM os sons da cozinha sincronizados (faca, chiado, ovo, talheres...), porque fazem parte da cena.
- Sons de cozinha no estilo ASMR (aprovado no omurice, v3 de outros/anime-omurice/sons_cozinha.py): gravações reais,
  próximas, secas e nítidas, um som para cada ação e no momento dela. Fonte: FSD50K só CC0 (busca pelas descrições do
  conjunto Atotti/fsd50k-cc0-Qwen3-Omni-captioned no Hugging Face) + Mixkit.
  NÃO usar: ambiente de cozinha de fundo nem chiado com ronco grave (soa como aspirador); cortar graves (highpass).
  Se a cena não tem contato (ex.: colher só levantando), não inventar som: só a fritura baixinha sumindo.
  Nada de efeito de falha; todo som com fade.
- Cortes em ritmo regular (~2 s) para casar com qualquer música do app.
- Sempre com a marca d'água 雨の台所 @amenodaidokoro.

## Músicas instrumentais por referência — NÍVEL OBRIGATÓRIO (aprovado 14/12)
"Esse é o nível que temos que manter." Referências aprovadas: `outros/musica-elegia/` e `outros/musica-lua-silenciosa/`.
- Sempre o processo de `outros/musica-elegia/LEIA.md`: analisar a referência (tom, BPM, instrumento líder,
  presença da melodia, graves, espectrograma); ACE-Step 1.5 turbo + LM 1.7B local e grátis; caption com o líder
  "upfront"; tags de estrutura na letra; 3–4 seeds; descartar as fracas; `master.sh` (−14 LUFS, dinâmica preservada).
- Nunca usar o áudio da referência no modelo (a música tem que ser original).
- Entregar sempre principal + alternativa (MP3 320k + WAV 24-bit em previas/), explicando a diferença.
- Nada abaixo desse nível vai para o usuário: se uma geração sair fraca, gerar outra seed antes de entregar.

## Hashtags — REGRA GERAL (14/12)
- **Sempre somente 5 hashtags** em toda legenda/descrição (Instagram, Shorts, carrossel, qualquer canal).
- Escolher as 5 mais certeiras: 1–2 amplas (#anime, #shorts) + 3 específicas do tema.

## Chiado no fim da narração (causa encontrada em 22/12)

- O áudio do Gemini 3.8 é um WAV com selo C2PA depois do som. Gravado como PCM cru, o selo toca como chiado de rádio no fim.
- Sempre ler com `outros/voz_wav.py` (`pcm_limpo`). Antes de entregar, conferir o nível nos 0,3 s depois da última palavra: tem que cair direto para a música.
- Vídeos antigos não precisam ser refeitos (decisão do usuário).
