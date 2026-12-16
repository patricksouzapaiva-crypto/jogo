# Biblioteca de efeitos sonoros (16/12)

Os arquivos de som ficam **fora do git**, porque o repositório é público: `/home/user/jogo/previas/biblioteca_sons/`.
Os efeitos são reutilizáveis e servem para vários vídeos. A trilha continua sendo sempre composição com instrumentos reais. Os efeitos são outra coisa.

## 1. ElevenLabs (gerados para o canal), em `elevenlabs/` (mp3 original) e `prontos_elevenlabs/` (wav 48 kHz/24 bits)
Para gerar de novo ou acrescentar: `python3 video/painel/ferramentas/sfx_elevenlabs.py [nome ...]` (a lista `SONS` está no script).
REGRA: o ElevenLabs é usado **somente para efeitos sonoros, nunca para música nem narração**. O lote de 16/12 gastou cerca de 1.000 dos 10.000 créditos do mês, que renovam em 16/01.
Nos `prontos_elevenlabs/` todos os efeitos já estão no mesmo nível (−23 LUFS, pico ≤ −2 dB), com fade de 10 ms nas pontas. O volume final se acerta na mixagem.

| Pasta | Sons | Onde usar |
| --- | --- | --- |
| casa | porta_madeira_rangendo_lenta, porta_batendo_longe, passos_andar_de_cima, assoalho_rangido_unico, tres_batidas_porta, arranhado_dentro_parede, corrente_arrastando, porta_metal_pesada_eco, relogio_pendulo_tictac, gotas_porao | Vigia, Custódia, Registros (casas, porões) |
| presenca | respiracao_atras, sussurro_ininteligivel | Entram baixos, por baixo da voz. Nada de susto |
| fita | vhs_inserindo_fita, vhs_ejetando, projetor_filme_antigo, estatica_tv_corte, cassete_play_clique, telefone_disco_tocando, camera_foto_antiga | Registros (abrir e fechar fita), Vigia (filmes antigos) |
| exterior | trovao_distante, sino_igreja_uma_badalada, corvo_grasnando_longe, cachorro_uivando_longe, vento_uivando_fresta, carroca_cavalo_pedras | Cenas de noite, vilas, histórias antigas (sino só pontual) |
| objetos | fosforo_acendendo, vela_apagando_sopro, pagina_livro_antigo, livro_antigo_fechando, papel_amassado_carta | Contos (velas, livro), cartas e documentos |
| contos | passos_neve_lentos, porta_shoji_deslizando, gelo_estalando, pingente_gelo_caindo, pedra_arrastando_leve, chaleira_ferro_fogo | Contos #3 (inverno no Japão) e outros contos japoneses |

(O SFX Kit da Wyzowl foi avaliado em 16/12 e descartado pelo usuário: é sintetizado e feito para motion graphics.)
