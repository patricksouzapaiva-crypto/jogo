"""gera.py PASTA [nomes...] -> pedidos das ilustrações do ep. 6 (só o que a câmera não alcançou)."""
import sys,os
P=sys.argv[1];os.makedirs(P,exist_ok=True);IMG='/tmp/claude-0/outros/ep6-presos/imagens/';os.makedirs(IMG,exist_ok=True)
E="A finished comic book illustration drawn with crisp black ink outlines, fine ink hatching, dramatic cel shading and vivid saturated colors. "
N=" There is no writing anywhere."
PAP="one green Amazon parrot with a light blue forehead, yellow cheeks and a dark hooked beak"
R="A finished comic book character illustration drawn with thick crisp black ink outlines, cel shading and vivid colors, isolated on a plain pure white background, nothing else in the picture. "
F=" Full body, facing the viewer, standing straight like in a police lineup photo, funny guilty face with worried eyes, no clothes, no signs, no text."
D=dict(
# ---- os seis fichados (recortes)
r_papagaio=(R+PAP[0].upper()+PAP[1:]+" stands on its two grey feet, two wings folded at its sides, beak firmly closed, eyes look to the side."+F,301),
r_gato=(R+"One slim white cat with grey patches sits upright on its hind legs with its two front paws together on the ground and its tail around its body, eyes look to the side."+F,302),
r_pombo=(R+"One grey homing pigeon with a shiny green and purple neck and pink legs stands on its two feet, one small metal ring on each leg, wings folded."+F,303),
r_formiga=(R+"One reddish brown leafcutter ant with a big round head, two antennae, big black eyes and six thin legs stands upright like a cartoon character."+F,304),
r_vaca=(R+"One dark brown cow with two short light horns, a big pink and grey nose, two yellow ear tags without writing stands on four legs, front view."+F,305),
r_ursa=(R+"One large brown bear sits upright on the ground with its two front paws resting on its belly, small round ears, sad gentle eyes, closed mouth."+F,306),
# ---- gancho
h_pombo=(E+"Funny spy movie scene at night. One grey pigeon in a tiny beige trench coat and a tiny grey hat stands on a wet harbor dock under a street lamp and looks over its shoulder suspiciously. Big cargo ships and orange cranes in the fog behind."+N,311),
h_ursa=(E+"Winter. A large snowy prison yard with high concrete walls, barbed wire and one watchtower. In the middle stands one big iron cage with thick vertical bars, inside the cage sits one big brown bear seen small and lonely from far away. Cold blue light, soft falling snow. No people."+N,312),
h_estatua=(E+"Low angle view of one golden painted statue of a standing brown bear on four legs on a grey concrete pedestal in the snow. Behind it a tall grey prison wall with barbed wire and a pale winter sun. Snow lies on the back of the statue."+N,313),
# ---- caso 6
p_rua=(E+"Night in a simple poor neighborhood street in a hot Brazilian city. In the foreground on the left the front half of one dark blue police car with its lights off rolls slowly toward one small simple house with a low wall, a closed door and one open window with warm light. Palm tree, power lines, one sleeping dog on the sidewalk. Tense silence."+N,321),
p_janela=(E+"Night. Close front view of one simple old house wall with one open wooden window. Inside the window it is completely dark and black, nobody is visible. Warm street light falls on the peeling yellow wall. Suspense."+N,322),
p_grita=(E+"Close view of "+PAP+" that sits on a wooden perch in a kitchen and screams with its beak wide open, wings half spread, eyes wide open in panic. Night window behind with faint red and blue light. Very funny and dramatic."+N,323),
p_viatura=(E+"Funny scene. View from the front seats into the back seat of a police car at night. In the middle of the empty back seat stands one round metal birdcage, held by the seat belt. Inside the cage sits "+PAP+" and stares straight ahead with a serious offended face, beak closed. Blue and red light through the rear window."+N,324),
p_interro=(E+"Funny dark police interrogation room. One metal table with one hanging lamp above it that makes a cone of light. On the table stands one wooden bird perch, on it sits "+PAP+" with its beak firmly closed. On the left and on the right of the table two Brazilian policemen in dark blue uniforms and caps lean on the table with both hands and stare at the parrot. Long shadows on the wall."+N,325),
p_calado=(E+"Very close front portrait of "+PAP+", it looks straight at the viewer with an absolutely serious cold face, half closed eyelids, beak firmly closed. Dark blue background with one lamp light from above."+N,326),
p_visitas=(E+"Funny scene in a bright animal clinic. On a white table stands one round metal birdcage with "+PAP+" inside, beak closed, it looks away to the side offended. Behind the table four Brazilian policemen in dark blue uniforms and caps stand in a row and bend forward curiously toward the cage with their hands on their knees."+N,327),
p_voo=(E+"Funny scene at a zoo. "+PAP[0].upper()+PAP[1:]+" stands on the end of a low wooden branch like on a diving board, wings spread wide, looks down nervously, its feet still hold the branch. Below on the green grass lies a thick blue gym mat. Sunny day, big tropical trees."+N,328),
p_gaiola=(E+"Quiet sad scene. Inside a dim simple kitchen hangs one small round birdcage next to an open window. "+PAP[0].upper()+PAP[1:]+" sits inside the cage on its perch, seen from behind, and looks out of the window at a huge bright blue sky where three free green parrots fly far away. Dust in the sunbeam."+N,329),
p_vigia=(E+"View from inside a dark house over the back of "+PAP+", which sits on the window sill as a big silhouette in the foreground and looks out into the night street. Outside one police car with headlights comes around the corner. Suspense like in an action movie."+N,330),
)
so=sys.argv[2:] or list(D);L=[]
for n in so:
    t,s=D[n];open(f'{P}/{n}.txt','w').write(t);L.append(f'{P}/{n}.pt {IMG}{n}.png {s} 1024 576')
open(P+'/lote.txt','w').write('\n'.join(L)+'\n');print(len(L),'pedidos')
# segunda leva: o papagaio tinha saído do lado de fora da gaiola
D2=dict(p_gaiola2=(E+"Quiet sad scene. Foreground: a big round metal birdcage hangs in a dim simple kitchen next to an open window. The closed cage is much bigger than the bird. "+PAP[0].upper()+PAP[1:]+" is locked inside the cage and sits small on a wooden swing perch in the middle of the cage. All the thin vertical cage bars run in front of the bird. The bird looks to the right, out of the window, at a huge bright blue sky where three free green parrots fly far away. Dust in the sunbeam."+N,341),
p_gaiola3=("Change only the birdcage: the parrot is now locked inside the closed birdcage, and thin vertical metal cage bars run in front of the whole parrot from the top of the cage to the bottom. The whole bird and its tail are inside the cage. Keep the comic style, the kitchen, the window and the flying parrots the same.",342))
if len(sys.argv)<3:
    L=[]
    for n,(t,s) in D2.items():open(f'{P}/{n}.txt','w').write(t);L.append(f'{P}/{n}.pt {IMG}{n}.png {s} 1024 576'+(f' {IMG}p_gaiola.png' if n=='p_gaiola3' else ''))
    open(P+'/lote2.txt','w').write('\n'.join(L)+'\n')
