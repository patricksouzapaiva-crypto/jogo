# Ultimo Abrigo — Narração do Short-piloto (Hasshaku-sama)

Arquivo para colar no Claude que gera a narração. Tudo abaixo vale para a voz: idioma, tom, ritmo, texto e formato de entrega.

**Pedido:** gere a narração do texto da seção 6.2 em português do Brasil (nunca de Portugal), seguindo a direção de voz da seção 6.1. Duração alvo: 32 a 38 segundos. Gere também, em arquivo separado, a fala da seção 6.3.

## 6. Narração no Google AI Studio

Abra o AI Studio, entre na área de geração de fala (texto para fala com Gemini) e escolha **uma voz só**, no modo de um narrador.

**Voz:** eu testaria nesta ordem: **Charon** (grave e firme), **Algenib** (rouca) e **Enceladus** (sussurrada, íntima). Gere a primeira frase com cada uma e fique com a que soar mais brasileira e mais sombria.

**Ajuste de velocidade/temperatura:** se houver, deixe a temperatura baixa a média, para a voz não variar de uma frase para outra.

### 6.1 Direção de voz (cole no campo de instruções de estilo)

```
Leia em português do Brasil, com sotaque brasileiro neutro (nunca português de Portugal).
Você é um narrador de terror contando uma lenda em voz baixa, perto do ouvinte, como quem conta um segredo à noite.
Tom grave, calmo e tenso. Nada de animação, nada de tom de locutor de rádio.
Ritmo um pouco mais lento que o normal. Respeite as pausas marcadas com reticências e as quebras de linha: cada linha é uma respiração.
A primeira frase é uma ordem dita quase sussurrando, firme.
Em "po… po… po…", fale o som devagar, seco, como se imitasse algo do lado de fora.
Na frase "O sal ficou preto." faça uma pausa antes e fale mais baixo.
A última frase sai mais lenta, quase parando, e termina sem subir o tom.
```

### 6.2 Texto da narração (cole no campo de texto)

```
Se ouvir "po… po… po…" do outro lado da cerca… não olhe por cima.

Contam que um garoto, no interior do Japão… olhou.

A cerca viva tinha dois metros. O chapéu branco passava por cima dela.

O avô ficou sem cor.

Trancaram o garoto num quarto com sal nos quatro cantos.

A ordem era uma só: não abra antes das sete.

Depois da uma da manhã… bateram na janela.
Uma voz igual à do avô: Pode sair.

… O sal ficou preto.

De manhã, o avô jurou que não tinha chamado ninguém.

Dez anos depois, a estátua de pedra que prendia ela na vila apareceu quebrada.

Justo a da estrada… que levava até a casa dele.
```

Meta: entre 32 e 38 segundos. Se passar de 40 s, peça "um pouco mais rápido, mantendo as pausas".

### 6.3 A fala "Pode sair" (arquivo separado, opcional)

Gere à parte, com a mesma voz, para eu deformar só esse trecho (voz parecida com a do avô, mas errada):

- Instrução: `Português do Brasil. Voz de um homem idoso, calma e carinhosa demais, chamando alguém de trás de uma porta. Fale devagar.`
- Texto: `Pode sair.`

### 6.4 Como me mandar

Baixe em WAV (ou MP3, se não houver WAV) e salve como `narracao.wav` e, se fizer a 6.3, `pode-sair.wav`. Mande aqui junto com as 12 imagens, ou na mesma pasta do Drive.
