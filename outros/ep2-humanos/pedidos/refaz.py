"""refaz.py PASTA nome... — segunda rodada: pedidos reescritos das ilustrações reprovadas na conferência."""
import sys,os
P=sys.argv[1];os.makedirs(P,exist_ok=True);IMG='/tmp/claude-0/outros/ep2-humanos/imagens/'
E="A finished full-bleed comic book illustration drawn with crisp black ink outlines, fine ink hatching, dramatic cel shading and vivid saturated colors, filling the whole picture edge to edge with no border. ";N=" There is no writing anywhere."
D=dict(
batida=E+"Night on a lonely country road. In the middle of the picture stands one thick oak tree trunk. To the right of the tree, an old blue sedan seen exactly from the side, facing left, has hit the tree with its front: the front hood is crumpled and bent upward against the trunk and white steam rises from the front hood. The car has two wheels visible. To the left of the tree a tall solid man of about forty with a very square chin stands upright on the grass, completely unharmed, in a brown jacket and blue jeans, brushing his own shoulder with his right hand, bored face. Deep blue sky with stars, soft moonlight."+N,
montanha=E+"View from the front of a roller coaster car at the very top of a steep drop, clear blue sky, clouds and speed lines. Two people sit side by side in two separate blue seats and hold the safety bar with both hands. On the left a serene woman of about sixty-six with short white hair and a blue cardigan sits totally relaxed, eyes gently closed, smooth forehead, soft peaceful happy smile, as if enjoying a nap. On the right a man of about thirty with messy brown hair flying up and a beard screams in terror with his mouth wide open and huge eyes. The steel rails of the track rise behind them."+N,
anestesista=E+"Waist up front view of a skeptical anesthesiologist of about fifty in green scrubs and a round green cloth surgical cap tied behind his head, arms crossed over his chest, one eyebrow raised high, lips pressed, looking sideways with total disbelief. Behind him a teal hospital corridor with doors, softly lit."+N)
L=[]
for k in sys.argv[2:]:open(f'{P}/{k}.txt','w').write(D[k]);L.append(f"{P}/{k}.pt {IMG}{k}.png 23 1024 576")
open(P+'/lote.txt','w').write('\n'.join(L)+'\n')
