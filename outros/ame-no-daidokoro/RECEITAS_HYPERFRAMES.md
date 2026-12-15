# Receitas do Ame no Daidokoro com HyperFrames (padrão aprovado)

Aprovado no teste do Omurice: título de abertura (japonês + nome) e legendas curtas dos passos
("玉ねぎ · cebola") numa faixa escura, sobre os cortes de ~2 s com dissolve curto.

Regras que continuam valendo: sem música (o usuário põe o áudio em alta), sons ASMR de cozinha,
marca 雨の台所 @amenodaidokoro sempre, sem glitch, sem corte seco, sem som de falha, <= 45 s.

## Como montar uma receita nova
1. Projeto: `npx hyperframes init receita --example blank --non-interactive --skip-transcribe`
   (CLI instalada em /tmp/claude-0/outros/teste-hyperframes, hyperframes 0.10.46).
2. Copiar para `receita/assets/`: clipes, `cozinha.wav` (sons), `marca_dagua.png`
   (/tmp/claude-0/outros/ame-no-daidokoro) e as fontes ShipporiMincho-800 e IMFellEnglish-400-italic
   (de video/painel/fontes, só cópia).
3. Editar a lista PLANOS e o título em `hyperframes_receita.py` e rodar `python3 hyperframes_receita.py receita`.
4. Variáveis de ambiente (sem telemetria, usa o Chromium do contêiner):
   `DO_NOT_TRACK=1 HYPERFRAMES_NO_TELEMETRY=1 HYPERFRAMES_NO_UPDATE_CHECK=1 HYPERFRAMES_NO_AUTO_INSTALL=1
   PRODUCER_HEADLESS_SHELL_PATH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell`
5. `npx hyperframes check` e `npx hyperframes snapshot --at ...` para conferir os quadros.
6. Render: `npx hyperframes render -f 30 -q delivery -w 2 -o SAIDA.mp4`.
   Ele exige 1 GB livre; com o disco cheio, copiar o projeto para /dev/shm e renderizar lá (TMPDIR=/dev/shm/...).

## Som (padrão aprovado em 15/12/2026: "muito melhor")
O som dos objetos é gerado pela IA assistindo o vídeo (HunyuanVideo-Foley XL, rodando em CPU aqui):
nada de bibliotecas de amostras como base. Passo a passo em ../estudo-sons/ESTUDO_SONS_DE_OBJETOS.md:
1. Renderizar o short (sem som) e cortar em trechos de 5–8 s nas trocas de cena.
2. `foley_cpu.py feat jobs.json` e depois `foley_cpu.py gen jobs.json 50 1,2` (2 versões por trecho).
3. Escolher a versão de cada trecho (descartar as quase mudas) e `montar_foley.py` para pôr no vídeo.
