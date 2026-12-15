# COMECE AQUI — motor de vídeo do canal Último Abrigo (atualizado em 09/12/2026)

Arquivo de entrada para uma conversa nova do Claude Code continuar a produção de vídeos sem perder nada.

## 0. Antes de tudo
- **Branch de trabalho: `ccr-7735dc2a-mbp99q`** (a `main` está ~1000 commits atrás). Faça `git checkout ccr-7735dc2a-mbp99q`
  logo no começo, e confira se o histórico mais recente (Contos #2, Registros #3) aparece em `git log --oneline -5`.
- Leia, nesta ordem: este arquivo → `video/GUIA_DO_EDITOR.md` (regras da casa) → `video/CONTINUAR.md` (histórico
  até 03/12) → `video/REGRAS_SHORTS.md` (se for Short).
- Dependências de um contêiner novo: `pip install -r requirements.txt faster-whisper opencv-python-headless numpy requests
  soundfile scipy`; ffmpeg; Chromium/Playwright já vêm no ambiente da nuvem.
- **Mídia nunca vai para o git** (o repositório é público). Trabalho em `/tmp/claude-0/...`; entregas em `previas/` (ignorado).
  Uma conversa nova NÃO tem as mídias da anterior: o que estava em `/tmp` precisa ser refeito ou reenviado pelo usuário.

## 1. Regras fixas do usuário
- Escrever tudo para o usuário em português. Só legenda PT.
- Nunca pedir chave/senha no chat (usar o pedido seguro de credencial do ambiente).
- Pedir o "pode" do usuário antes de publicar ou agendar qualquer post.
- Nunca usar a conta do YouTube nem cookies do usuário (só postar pelo conector do vidIQ).
- Nada de dados pessoais em pedidos externos; o contato do canal é ultimoabrigoofc@gmail.com.
- Não apagar arquivos do usuário sem confirmar.
- Áudio: nunca silêncio digital; trilha sem sustos; nunca alterar o tom da voz do narrador.
- Trilha: SEMPRE composição original com instrumentos REAIS gravados (bancos livres), nunca instrumento sintetizado (regra de 15/12, ver `video/QUALIDADE.md` › Som).
- Vídeo de 10+ min: mandar primeiro a versão baixa (960×540); o final vai em partes < 400 MiB + zip de juntar
  (`video/painel/ferramentas/partes.py`).
- Ferramentas grátis ou crédito que já existe; dizer o custo antes de gerar algo pago.
- Registros (casos reais): só quadros reais. Commit e push de tudo, com as linhas de coautoria.

## 2. Mapa dos motores
| Formato | Onde | Como roda |
|---|---|---|
| O Vigia (longo/Short, avatar + painel animado) | `video/painel/` (`gerar.py`, `pagina/motor.js`, `render.js`) | `python3 video/painel/gerar.py roteiro.json saida.mp4` — ver `video/painel/README.md` |
| Episódios antigos (exemplos completos) | `video/episodios/<ep>/` | cada pasta tem `montar_roteiro.py`/`ROTEIRO.md`/`publicacao/YOUTUBE.md` |
| **Contos do Abrigo** (domingos, histórias para dormir, gravuras ukiyo-e com câmera 2.5D) | `ultimo-abrigo/contos-02/` | `narrar.py` → `voz.py` → `trilha.py` → `montar.py cenas -j 3` → `montar.py juntar` (ou `montar.py audio` para só refazer o som) |
| Câmera 2.5D multiplano (SAM + LaMa, camadas rígidas) | `ultimo-abrigo/contos-02/multiplano.py`, cenas em `cenas_ep.py` | `fundo="plano"` em interiores; `MP_CRF` controla a qualidade |
| Peças do Contos (abertura do livro, 100 velas, fecho) | `ultimo-abrigo/contos-02/abertura/`, `fecho/` | aprovadas em 06–08/12 |
| **Registros do Abrigo** (compilado de casos reais) | `ultimo-abrigo/registros-01/`, `registros-02/`, `registros-03/` | pauta + roteiro + montagem; capas em `registros-02/publicacao/capas_ab.py` |
| Narração | Gemini TTS, voz **Algenib** (`gemini-3.8-flash-tts`), `video/painel/ferramentas/narrar_fluxo.py`, `melhor_tomada.py` | o host do Gemini já é autenticado pelo proxy do ambiente |
| Trilhas sintetizadas (japonesa, orquestra) | `video/painel/ferramentas/japao.py`, `orquestra.py`; Contos: `ultimo-abrigo/contos-02/trilha.py` | — |
| Efeitos e ambiências | `video/painel/sons/` + biblioteca Sonniss (`video/painel/ferramentas/sonniss.py`, royalty-free) | baixar para `/tmp`, não para o repo |
| Capas | `ultimo-abrigo/contos-02/publicacao/gerar_capas.py`, `video/episodios/*/publicacao/gerar_capas*.py` | fontes em `video/painel/fontes/` |
| Partes + zip de juntar | `video/painel/ferramentas/partes.py` | `python3 partes.py VIDEO.mp4 PASTA` |

## Calendário (usuário, 10/12)
- Vigia: **terças e sextas, 18h**. Dezembro: 15 Junji Ito · 18 Sorria · 25 Krampus (prontos) · **22 Analog Horror** e **29 Palhaços** (faltam fazer).
- **Registros do Abrigo: sempre aos domingos.** O #3 está pronto (`previas/registros03_final/`, descrição em `ultimo-abrigo/registros-03/DESCRICAO.md`).
- Contos do Abrigo também é de domingo (#2 em 13/12): combinar com o usuário como os dois dividem os domingos.

## 3. Estado em 09/12/2026
- **Contos do Abrigo #2 "Os Que Voltaram"** (31:57): PRONTO e entregue em 5 partes, com a trilha v2 aprovada (chuva gravada
  bem baixa, cordas por baixo da voz, mais koto/shakuhachi). Pacote de publicação completo em
  `ultimo-abrigo/contos-02/publicacao/YOUTUBE.md`. Sai DOM 13/12, 21h. Publicar só com o "pode" do usuário.
- **Registros do Abrigo #3**: EM PRODUÇÃO no formato novo (7 casos em contagem regressiva, ~22 min, título
  "7 Vídeos SOBRENATURAIS Reais Registrados por Câmeras | Registros do Abrigo #3"). Pauta e fontes:
  `ultimo-abrigo/registros-03/PAUTA.md`. Falta o 7º caso (brasileiro, Outeiro ou Matinta-Pereira, só no Instagram).
  O YouTube pede login para baixar deste servidor: usar Dailymotion, sites de notícia, TikTok, archive.org.
- **Pendentes:** Analog Horror (vigia16, 22/12) e Palhaços (vigia17, 29/12); retrospectiva "Gravações mais
  assustadoras de 2026" para 31/12; série de folclore japonês moderno (ideia aprovada como opção 3).
- Tendências estudadas em 09/12: `ultimo-abrigo/CAPAS_COMPILADOS.md` (capas) e a análise do chat (fórmula
  "N Vídeos SOBRENATURAIS Reais…", 25–35 min, série numerada).
- vidIQ: créditos zerados em 09/12 (renovam no plano do usuário).
