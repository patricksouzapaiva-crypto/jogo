# Estúdio de animação (anime pintado, sobre corpo 3D)

Personagem com corpo e esqueleto 3D de verdade, "desenhado" por cima: traço de tinta, sombra em duas cores, luz da água e cenário pintado. Tudo gratuito, no processador (sem placa de vídeo).

| Arquivo | Para que serve |
|---|---|
| `instalar.sh` | Blender como biblioteca, em `/dev/shm/bl/py` (some quando a máquina reinicia; ~30 s) |
| `baixar.py` | Concha e rochas escaneadas, Poly Haven, CC0 |
| `nucleo.py` | Malhas por fórmula, material `anime` (cel), `contorno`, `sombras` no chão, câmera, render |
| `tamarutaca.py` | O personagem (peças) |
| `esqueleto.py` | Pose → posição de cada peça; olhos que miram; patas plantadas; molas de segunda ordem; antenas |
| `recife.py`, `fundo_mar.py` | Corais, algas, esponjas, rochas; fundo em aquarela |
| `cena_soco.py` + `cena_soco_efeitos.py` | A cena: poses-chave, física dos cacos, bolhas, poeira, clarão, planos de câmera |
| `sons_soco.py`, `som_soco.py` | Sons gravados (Sonniss) e mixagem |
| `acabamento.py` | Cor, luz que vaza, raios de sol, papel; gera o MP4 |
| `prova.py` | Foto rápida só do personagem |

## Fazer a cena
`sh instalar.sh; python3 baixar.py; python3 fundo_mar.py` e, em três processos (k = 1, 2, 3): `python3 -B cena_soco.py k 999 3 1080 5`.
Depois `sons_soco.py`, `som_soco.py SAIDA.wav`, `acabamento.py /dev/shm/bl/q SAIDA.mp4 24 1080 145:.45,146:.18` e juntar com ffmpeg.

## O que aprendemos
- **Rapidez:** o realista levava 102 s por quadro; o cel só com emissão, 3 s. O que pesa: Voronoi 4D suave (trocado por F1 3D: 22 s → 3 s), malha exagerada (`enxugar`) e a sombra com malha cheia.
- **Animação:** poses-chave → mola (f, z, r) em cada canal, com atraso crescente até o rabo. No golpe a mola é desligada: pose exata, 3 quadros de disparo, 4 de congelamento, depois a mola assenta.
- **Olho e pintas:** o que precisa de borda perfeita vai no material (fórmula), não na cor dos pontos.
- **Pincel automático (IA local) para cenário não serviu:** errava o assunto. O recife feito no mesmo traço combina e se mexe.
- **Conferir pulos:** medir a segunda diferença da posição de cada peça quadro a quadro; fora do golpe tem de ficar abaixo de ~0,15.
- **`nao_afundar`** levanta o cotovelo até a luva sair do chão; as poses-chave já devem estar perto disso, senão a peça pula.
- **Sombra no chão** é a cópia achatada de cada peça: o chão precisa ser plano onde houver objeto.
- Nada de whoosh, chiado ou glitch.
