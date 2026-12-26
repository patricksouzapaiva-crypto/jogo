#!/bin/sh
# Contos do Abrigo #5 — render do episódio inteiro (26/12), depois que as imagens forem ampliadas (k/).
# Peças (livro com a K01 real, 4 transições, encerramento, sala das velas 80 → 75) → falas (cenas 2.5D) → mix → juntar.
set -e
AB=/home/user/jogo/ultimo-abrigo/contos-02/abertura; O=/tmp/claude-0/contos5/pecas; AQUI=$(cd "$(dirname "$0")" && pwd)
export CONTOS_K=/tmp/claude-0/contos5/k CONTOS_EP=5 CONTOS_CONTO1="K01|Os Tsukumogami"
cd $AB
[ -e $O/Contos05_abertura.mp4.ok ] || { python3 abertura.py $O/Contos05_abertura.mp4; touch $O/Contos05_abertura.mp4.ok; }
p() { [ -s $O/$5 ] || python3 transicao.py $1 $2 $3 "$4" $O/$5; }
p K07 K08 1 "O Espelho e o Sino" Contos05_transicao_conto1_2.mp4
p K15 K16 2 "O Quimono das Mangas Longas" Contos05_transicao_conto2_3.mp4
p K24 K25 3 "A Pintura de Kwashin Koji" Contos05_transicao_conto3_4.mp4
p K32 K33 4 "As Sandálias que Cantavam" Contos05_transicao_conto4_5.mp4
[ -s $O/Contos05_encerramento_conto5.mp4 ] || python3 encerramento.py K39 $O/Contos05_encerramento_conto5.mp4
[ -s $O/sala_parada_120s.mp4 ] || VELAS_PARADA=1 python3 velas.py 5 $O/sala_parada_120s.mp4 120
[ -s $O/Contos05_fecho.mp4 ] || python3 velas.py 5 $O/Contos05_fecho.mp4 125.5 51.4
echo PECAS_OK
cd $AQUI && python3 voz.py && rm -f /tmp/claude-0/contos5/ep/mix.wav && python3 trilha_ep.py 3
CRF_FALA=20 python3 montar.py secoes 2
python3 montar.py audio && python3 montar.py juntar && echo EPISODIO_OK
