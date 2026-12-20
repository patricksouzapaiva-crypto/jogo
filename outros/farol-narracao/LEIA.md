# Farol — Vista do Convés (narração por cima)

Vídeo do usuário (30 s, 1080×1920, explicativo com textos na tela e som de fundo, sem voz). Cenas: 0 | 3,47 | 8,57 | 13,10 | 17,47 | 24,97 | 30.

- `gerar_narracao.py`: roteiro (uma frase por cena, seguindo o texto da tela) e voz do Gemini TTS (gratuito, pelo proxy).
  Com qualquer instrução junto do texto o modelo lê a instrução em voz alta, então vai **só o texto**, numa chamada.
- `montar.py VIDEO NARRACAO SAIDA`: separa a fala em frases pelo Whisper, põe cada frase no começo da cena, abaixa ~9 dB
  o som original sob a voz e normaliza para −14 LUFS. Voz escolhida: Charon (Enceladus também gerada).
- Saída: `previas/outros/farol-narracao/Farol_Vista_do_Conves_narrado.mp4` (fora do git).
