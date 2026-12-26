"""gera.py PASTA [nomes...] -> pedidos das ilustrações do ep. 5 (só o que a câmera não alcançou; o resto é filme e foto real)."""
import sys,os
P=sys.argv[1];os.makedirs(P,exist_ok=True);IMG='/tmp/claude-0/outros/ep5-proibidos/imagens/';os.makedirs(IMG,exist_ok=True)
E="A finished comic book illustration drawn with crisp black ink outlines, fine ink hatching, dramatic cel shading and vivid saturated colors. "
N=" There is no writing anywhere."
ILHA="a small steep black volcanic island without any plants"
BOT="a botanist of about thirty with short brown hair in a dark green parka, grey trousers and brown hiking boots"
D=dict(
# ---- gancho
cobra=(E+"One golden yellow pit viper snake lies coiled on a mossy rock on a jungle island and looks at the viewer with its mouth closed. Behind it dense palm leaves and the blue sea."+N,11),
disco=(E+"Night in a desert. One silver flying saucer with a row of lights hovers above a tall chain-link fence and shines one cone of green light down on the sand. Dark mountains and stars behind."+N,12),
maloca=(E+"A tiny clearing in the middle of a dense Amazon rainforest at dusk. In the center stands one small simple hut made only of dry palm leaves with one narrow dark doorway. Papaya trees beside it. Thin mist, last golden light between the tall trees, silent and respectful mood. Nobody is there."+N,13),
# ---- caso 6
cozinheiro=(E+"Early grey morning in November on the open North Atlantic. On the wooden deck of a small Icelandic fishing boat stands a ship's cook in a white apron over a dark blue wool sweater and a white cap, seen from behind. He holds one steaming metal cooking pot by its two handles in front of his belly and stares over the railing at the horizon, where one single tall column of black smoke rises from the sea."+N,21),
navio=(E+"One old black cargo ship with one red funnel burns on a dark rough sea, seen from the side in the distance. Big orange flames and thick black smoke rise from the middle of its deck. Nobody is visible."+N,22),
reporteres=(E+"Three men in long 1960s raincoats and hats stand side by side on a black volcanic sand beach, seen from behind, a camera hangs from the shoulder of the man on the right. In front of them rises a bare black volcanic cone with white steam under a grey sky. The black sand in the foreground is empty and flat."+N,23),
foge=(E+"Wide shot from the side of a flat black sand beach beside a calm sea. Three men in long 1960s raincoats and hats run from the right to the left with big steps, one behind the other with wide gaps between them, each man with two arms and two legs clearly visible, coats flying. On the left at the edge of the water lies one plain grey rubber dinghy, behind it only open sea and an empty horizon. The whole right side of the picture is filled with one enormous dark explosion of ash with jagged black plumes and flying stones that rises out of the beach behind the men. Comic panic."+N,44),
escova=(E+"Close view inside a ship cabin. One brown leather hiking boot stands upside down on a white cloth on a table with its muddy treaded sole up. One human hand holds the boot at the heel, the other hand scrubs the sole with one wooden brush. Three tiny seeds fall from the sole onto the white cloth. Clean cold light."+N,25),
broto=(E+"Close view at ground level of a black volcanic sand beach. One single small bright green seaside seedling with a few thick little leaves grows out of the bare black sand. Behind it blurred white surf and a pale morning sky. One sunbeam falls on the little plant. Hopeful, magical."+N,26),
especialista=(E+"Side view on black volcanic rocks by the grey sea. A scientist in a green field jacket is on hands and knees, head bent far down, face pointing down at the ground, one hand on the rock for support and the other hand holding a round magnifying glass right above a small young green plant growing between the black rocks, the glass is between the eyes and the plant, very focused and puzzled. Behind, two colleagues in orange jackets stand and look down at the plant with worried faces, arms hanging."+N,58),
tomateiro=(E+"Close view of one small young tomato plant with typical jagged tomato leaves, one yellow flower and two small unripe green tomatoes. It grows straight up in the center of the picture from bare black lava gravel. Blurred black lava field and grey sky behind. Dramatic heroic light from above."+N,28),
rocha=(E+"A lonely black lava landscape beside the sea. In the center one big rounded black lava boulder as tall as a man stands on flat black sand. Behind it grey sea and cloudy sky. Nobody is there."+N,29),
saco=(E+"Close-up of two human hands in grey wool gloves that hold up one transparent sealed plastic bag. Inside the bag lies one small green tomato plant with roots and dark soil. Blurred black volcanic beach behind."+N,30),
segredo=(E+"A grey calm sea. "+BOT.capitalize()+" sits in a small orange motor boat, seen from behind, and hugs one tied dark plastic bag to his chest with both arms. The boat leaves "+ILHA+" that lies behind on the left. A quiet, secretive, funny mood."+N,31),
batata=(E+"A sunny day at sea near Iceland. Two boys in knitted wool sweaters and wool caps sit in one small wooden rowing boat, seen from behind. The boy on the left and the boy on the right each hold one oar. Between them stands one open brown sack full of potatoes. In front of them in the distance lies "+ILHA+"."+N,32),
horta=(E+"A funny scene. A black volcanic island in the middle of the blue sea is covered with neat rows of vegetable beds, big red tomatoes on wooden stakes, green potato plants and cabbages. One scarecrow with a straw hat stands in the middle. Thin steam rises from the crater behind. Bright sunny day. Nobody is there."+N,33))
so=sys.argv[2:] or list(D);L=[]
for n in so:
    t,s=D[n];open(f'{P}/{n}.txt','w').write(t);L.append(f'{P}/{n}.pt {IMG}{n}.png {s} 1024 576')
open(P+'/lote.txt','w').write('\n'.join(L)+'\n');print(len(L),'pedidos')
