"""gera2.py PASTA -> pedidos refeitos (reprovados na conferência) e a base da capa."""
import sys,os
P=sys.argv[1]+'/';os.makedirs(P,exist_ok=True)
E="A finished comic book illustration drawn with crisp black ink outlines, fine ink hatching, dramatic cel shading and vivid saturated colors. ";N=" There is no writing anywhere."
CH="a slim young man of twenty-seven with short dark hair in a white 1930s short-sleeved shirt and beige trousers with suspenders"
CONE="one smooth glossy cone snail shell, shaped like a plump ice cream cone with a flat low spiral on the wide end and a long narrow slit along its side, white with a brown marbled net pattern"
LOR="a small fluffy brown slow loris with a round face, dark brown rings around its two huge round shining eyes, tiny round ears and a small pink nose"
D=dict(
balde2=E+"Close view at ground level at dusk in a backyard. One metal bucket lies tipped over on the grass, red and orange fruits roll out of it toward the viewer, and one empty brown work boot lies beside it. In the background a wire mesh gate stands open and beyond it there is only darkness. Nobody is there. Ominous, quiet."+N,
comida2=E+"Side view of a rainforest road in Australia. A large cassowary bird stands on the left: glossy black feathers, bright blue neck, two red wattles, one rounded brown helmet crest on top of its head. On the right a parked blue car, seen from the side, with its window open. One human arm reaches out of the window and offers one red slice of watermelon on the open palm. The bird stretches its neck toward the fruit. Bright daylight."+N,
raspa2=E+"Close-up over the wooden deck of a boat. One bare human left hand lies open with the palm up, five fingers, and on the palm lies "+CONE+". From the upper right corner comes the tip of a small knife blade that touches the shell. Sunlight, small sea sparkle on the wood."+N,
remedio2=E+"A modern laboratory table. On the left stands one small glass vial filled with glowing light blue liquid. On the right beside it lies "+CONE+". Behind them, far away and drawn simply, the back of one scientist in a white lab coat. Hopeful clean light, teal and white colors."+N,
pernas2=E+"The deck of a 1930s wooden boat in the late afternoon, seen from the side. "+CH.capitalize()+" sits collapsed on the deck planks with his back against the cabin wall and his legs stretched out in front of him, both hands resting on his thighs, his head hanging down so that his face is hidden. One worried friend in a white shirt kneels beside him with one hand on his shoulder, seen from behind. Long shadows, orange light, dark clouds over the sea."+N,
capa_a=E+"Movie poster composition. In the center sits "+LOR+". It raises both of its short arms straight up above its head with open little hands, looking straight at the viewer, irresistibly cute. From the lower right corner one large human hand with five fingers reaches toward its belly, the fingertips almost touching the fur. The background is a dark night jungle with a strong yellow glow behind the animal and purple shadows."+N,
capa_b=E+"Close portrait, movie poster composition. "+LOR.capitalize()+" sits on a thick branch and raises both of its short arms straight up above its head with open little hands, looking straight at the viewer with an innocent face. The empty right side of the picture shows a dark purple night jungle with a strong yellow glow behind the animal."+N,
)
for n,t in D.items():open(P+n+'.txt','w').write(t)
print(' '.join(P+n+'.txt' for n in D))
