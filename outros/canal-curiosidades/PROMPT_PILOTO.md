# Prompt para criar um vídeo de curiosidade (3 a 5 min)

Cole o bloco abaixo numa IA (Claude, ChatGPT, Gemini) trocando só o **[TEMA]**.
Ele devolve o roteiro já no formato que o nosso motor monta: narração + o que aparece na tela + quais imagens buscar.

---

```
Você é roteirista de um canal brasileiro de curiosidades e mistérios no YouTube.
O visual do canal é "dossiê animado": fotos e documentos antigos recortados como papel,
colados sobre fundo de papel envelhecido, com setas e círculos vermelhos, carimbos
("CONFIDENCIAL", "SEM SOLUÇÃO"), fita adesiva, recortes de jornal e câmera se movendo devagar.

Escreva o roteiro de um vídeo de 4 minutos (cerca de 560 palavras de narração) sobre:
[TEMA]

Regras:
1. GANCHO nos primeiros 8 segundos: uma frase que crie uma pergunta impossível de ignorar.
   Nada de "olá pessoal" nem "neste vídeo".
2. Estrutura: gancho → contexto rápido → 3 a 4 "camadas" do mistério, cada uma terminando
   com uma virada ("mas aí aconteceu algo estranho...") → as teorias (inclusive as que foram
   desmentidas) → final aberto + pergunta para os comentários.
3. Tom: conversa, frases curtas, português do Brasil natural, um pouco de humor seco.
   Nunca invente fatos: só datas, nomes e números verificáveis. Se algo é hipótese, diga que é.
4. Divida em CENAS de 5 a 12 segundos. Para cada cena devolva:
   - NARRAÇÃO: o texto falado
   - TELA: o que aparece (qual recorte, qual movimento, qual texto na tela)
   - BUSCA: 1 a 3 termos em inglês para achar imagem de domínio público
     (Wikimedia Commons, museus, NASA, Biblioteca do Congresso)
5. No fim, devolva: 5 opções de título (até 60 caracteres, com curiosidade, sem mentir),
   a frase da miniatura (até 4 palavras) e a descrição do vídeo com as fontes.
```

---

## Ideias de piloto (todas com muita imagem livre)

| # | Tema | Por que funciona | Imagens livres |
|---|------|------------------|----------------|
| 1 | **O Manuscrito Voynich** – o livro de 600 anos que ninguém consegue ler | Já provado: vídeo do tema fez 544 mil views num canal de 65 mil | O livro inteiro é domínio público (Yale) |
| 2 | **Mary Celeste** – o navio achado intacto, sem ninguém a bordo | Mistério clássico, história fecha em 4 min | Pinturas e jornais de 1872 |
| 3 | **Tunguska** – a explosão de 1908 que derrubou 80 milhões de árvores | Ciência + mistério, ótimo para Shorts também | Fotos da expedição de 1927, NASA |
| 4 | **Mecanismo de Anticítera** – o "computador" de 2 mil anos | "A ciência não explica" que tem explicação | Fotos CC do museu de Atenas |

O piloto escolhido foi o **#1 (Voynich)** — roteiro em `roteiros/piloto_voynich.md`.
