#!/bin/bash
# Shorts do Smile Dog, do Juiz Holden e do Obsessão (30/11), cortados dos episódios finais com cortar_short.py.
# Saída em /tmp/claude-0/shorts (fora do git). Os tempos são do episódio final (o fim inclui ~2 s de respiro).
C="python3 $(dirname "$0")/cortar_short.py"; O=/tmp/claude-0/shorts; mkdir -p $O
SD=/tmp/claude-0/sd/final/SmileDog_final_1080p.mp4; SDL=/tmp/claude-0/sd/final/SmileDog_pt-BR.srt
JH=/tmp/claude-0/jh/final/JuizHolden_final_1080p.mp4; JHL=/tmp/claude-0/jh/JuizHolden.srt
OB=/home/user/jogo/video/episodios/cinema02-obsessao/previas/O_Que_E_A_Criatura_02_Obsessao_1080p.mp4
OBL=/home/user/jogo/video/episodios/cinema02-obsessao/publicacao/legendas_pt-BR.srt
$C $SD $SDL 4.0 63.5 $O/sd1_disquete.mp4 --titulo "ESSE DISQUETE|CHEGOU SEM|REMETENTE" --amarela 3
$C $SD $SDL 172.0 236.0 $O/sd2_quinze_anos.mp4 --titulo "ELE VOLTOU|TODA NOITE|POR 15 ANOS" --amarela 3
$C $SD $SDL 369.0 438.5 $O/sd3_regra.mp4 --titulo "SE NÃO|ESPALHAR…|ELE VEM" --amarela 3
$C $JH $JHL 0.5 66.0 $O/jh1_tenda.mp4 --titulo "ELE MENTIU,|A MULTIDÃO|MATOU" --amarela 3
$C $JH $JHL 120.3 171.0 $O/jh2_existiu.mp4 --titulo "O JUIZ HOLDEN|PODE TER|EXISTIDO" --amarela 3
$C $JH $JHL 319.2 375.0 $O/jh3_frase.mp4 --titulo "A FRASE MAIS|ASSUSTADORA DA|LITERATURA" --amarela 3
$C $JH $JHL 769.7 812.5 $O/jh4_nunca_dorme.mp4 --titulo "ELE NUNCA|DORME" --amarela 2
$C $OB $OBL 653.0 706.5 $O/ob1_mary_blandy.mp4 --titulo "ELA ACHOU QUE|ERA UM FEITIÇO|DE AMOR" --amarela 3 --sem-baixo 0.18
$C $OB $OBL 1057.5 1111.0 $O/ob2_boneca.mp4 --titulo "UMA BONECA|FURADA COM|AGULHAS" --amarela 3 --sem-baixo 0.18
$C $OB $OBL 386.5 448.5 $O/ob3_amarracao.mp4 --titulo "COMO OBRIGAR|ALGUÉM|A TE AMAR" --amarela 3 --sem-baixo 0.18
echo FIM
