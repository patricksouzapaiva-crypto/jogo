# Capas de compilados paranormais — o que os mais vistos fazem (pesquisa de 08/12/2026)

Busca pública do YouTube ordenada por visualizações (PT, ES, EN): "vídeos paranormais reais", "fantasmas captados em
câmera", "coisas estranhas captadas pela câmera", "scary videos caught on camera" etc. Miniaturas baixadas e comparadas
(as folhas de referência ficam em `previas/capas_08-12/`, fora do git).

## Quem está no topo
| Canal | Exemplo | Views | Fórmula |
|---|---|---|---|
| Doc Tops (ES) | Top 25 Videos De FANTASMAS… | 11,8 mi (1 ano) | quadro único de câmera + "No Lo Veas Solo" |
| Doc Tops (ES) | Top 10 Fantasmas ESCALOFRIANTES… | 11,2 mi (1 ano) | babá eletrônica P&B + aviso |
| FabriML (PT/ES) | Os 30 Casos Mais Aterradores de 2024 | 14,8 mi (1 ano) | tríptico + texto amarelo + círculo |
| FabriML (PT) | NÃO SÃO HUMANOS \| 30 Casos… | 14,4 mi (9 meses) | tríptico + texto amarelo + círculo |
| Nuke's Top 5 (PT) | Fantasmas flagrados na câmera? | 38,5 mi | quadro + círculo vermelho |
| Nuke's Top 5 (PT) | OS 20 Vídeos de Fantasmas MAIS ASSUSTADORES | 16,5 mi | rosto assustado + seta vermelha |
| BizarreBub / Mr Horror / Zona do MEDO | Compilação…, 10 SCARY Videos… | 1,8–12,5 mi | câmera de segurança clara + "don't watch alone" |
| Você Sabia? (PT) | 6 COISAS MISTERIOSAS… | 23,7 mi | círculo + seta + rostos reagindo |

## O que se repete
1. **A imagem é a capa.** Um quadro real, grande, ocupando a tela inteira (ou 3 painéis). Nada de metade da capa
   ocupada por texto.
2. **Clara, não escura.** Mesmo os vídeos noturnos aparecem clareados: corredor iluminado, P&B de babá eletrônica,
   rua de dia. A coisa precisa ser vista no tamanho de miniatura do celular.
3. **Pessoa desavisada + a coisa.** Criança, enfermeira, menina na rua: alguém que não percebe. É exatamente o nosso
   gancho ("quem filmou só viu depois").
4. **Texto curto, falando com quem vê, não descrevendo:** "Não Olhe Sozinho", "No Mires Atrás", "Não Assista
   Sozinho". 2 a 3 palavras, uma delas em vermelho. O título do vídeo faz a descrição; a capa faz o aviso.
5. **Marcação vermelha pequena** (círculo ou seta) apontando a coisa, sem esconder a coisa.
6. **Marca registrada repetida.** Doc Tops usa sempre o mesmo letreiro, e FabriML usa sempre o tríptico amarelo.
   O espectador reconhece o canal pela capa.

## Nossas regras (Registros do Abrigo)
- Só quadros reais do episódio, clareados e nítidos. Nada de rosto gerado, montagem, coisa colada ou logo de terceiros
  (Sky News, Inside Edition…).
- Uma fórmula por teste; usar o **Testar e comparar** do YouTube com 3 capas e manter a vencedora como padrão da série.
- Texto: no máximo 3 palavras na capa; o número de casos e a descrição vão no título.

## Registros #2 — as 3 do teste (`registros-02/publicacao/capas_ab.py`)
- **A · aviso** (Doc Tops): o vulto curvado sobre o berço (Nevada), P&B claro, "Não Olhe **Sozinho**".
- **B · tríptico** (FabriML): moça de branco | vulto do berço | "Dobby" de Fresno, divisórias vermelhas, círculos,
  "NINGUÉM VIU" em amarelo.
- **C · seta** (Nuke's): Fresno cheio, círculo + seta vermelha, "O QUE É ISSO?".
- A capa anterior (texto grande à esquerda e quadro escuro) fica como reserva.
