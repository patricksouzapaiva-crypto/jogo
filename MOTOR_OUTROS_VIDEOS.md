# Usar o motor de vídeo para OUTROS projetos (fora do canal Último Abrigo)

Este arquivo é para uma conversa nova que vai usar o motor de vídeo deste repositório para um tipo de vídeo diferente.
**O canal Último Abrigo continua sendo produzido em outra conversa. Esta aqui NÃO mexe nele.**

## Regras desta conversa
1. **Não alterar, apagar nem renomear nada** em `ultimo-abrigo/`, `video/` (motores, episódios, guias, sons), `previas/`,
   `COMECE_AQUI.md`, nem em `/tmp/claude-0/` fora da pasta deste projeto. O motor é usado **só para leitura**.
2. Todo o trabalho novo fica em **`outros/<nome-do-projeto>/`** (código, roteiros, notas) e, para mídia,
   em `/tmp/claude-0/outros/<nome-do-projeto>/` e `previas/outros/<nome-do-projeto>/` (a mídia nunca vai para o git:
   o repositório é público).
3. **Branch própria:** comece com `git checkout ccr-7735dc2a-mbp99q && git checkout -b outros/<nome-do-projeto>` e faça commit
   e push só nela. Nunca faça push na `ccr-7735dc2a-mbp99q` nem na `main`.
4. Se precisar mudar algo de um motor, **copie** o arquivo para `outros/<nome-do-projeto>/` e mude a cópia. Para usar sem
   copiar, importe: `sys.path.insert(0, "video/painel/ferramentas")`.
5. Regras gerais do dono do repositório que continuam valendo: escrever para ele em português; nunca pedir chave no chat;
   pedir o "pode" antes de publicar; não usar a conta do YouTube dele; dizer o custo antes de gerar algo pago; vídeo
   de 10+ min vai primeiro em versão baixa e depois em partes < 400 MiB (`video/painel/ferramentas/partes.py`).

## O que o motor oferece (só usar)
| Peça | Arquivo | Para quê |
|---|---|---|
| Vídeo com avatar + painel animado (9:16 e 16:9) | `video/painel/gerar.py`, `pagina/motor.js`, `render.js`, `README.md` | roteiro em JSON → vídeo com título cinético, painéis, avatar e áudio mixado |
| Narração (Gemini TTS) | `video/painel/ferramentas/narrar_fluxo.py`, `melhor_tomada.py` | voz natural; o host do Gemini já é autenticado pelo proxy do ambiente |
| Tempo das palavras / legenda | `faster-whisper`; `video/painel/ferramentas/gerar_srt.py`, `traduzir_srt.py` | sincronia e SRT |
| Câmera 2.5D em ilustrações (camadas com SAM + LaMa) | `ultimo-abrigo/contos-02/multiplano.py` (ler e importar, não editar) | dar profundidade e movimento a imagens paradas |
| Animação de imagem / câmera 3D | `video/painel/ferramentas/animar.py`, `camera3d.py`, `interpolar.py` | movimento em fotos |
| Trilhas sintetizadas | `video/painel/ferramentas/orquestra.py`, `japao.py`, `sintetizar_trilha.py` | música sem direitos autorais |
| Sons e ambiências | `video/painel/sons/` (usar) e `video/painel/ferramentas/sonniss.py` (biblioteca royalty-free; baixar para `/tmp`) | efeitos |
| Capas | `ultimo-abrigo/contos-02/publicacao/gerar_capas.py` e `video/episodios/*/publicacao/gerar_capas*.py` como exemplo; fontes em `video/painel/fontes/` | miniaturas |
| Busca de imagens livres | `video/painel/ferramentas/buscar_imagens.py` | fotos de banco gratuitas |
| Partes + zip de juntar | `video/painel/ferramentas/partes.py` | entrega de vídeos grandes |

Exemplos completos de ponta a ponta: `video/episodios/ep03-conceito/` (painel), `ultimo-abrigo/contos-02/` (2.5D + trilha + montagem).

## Contêiner novo
`pip install -r requirements.txt faster-whisper opencv-python-headless numpy requests soundfile scipy`; ffmpeg;
Chromium/Playwright já vêm no ambiente da nuvem. As mídias de outras conversas não existem aqui.
