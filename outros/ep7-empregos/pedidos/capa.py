"""Pedidos da capa do ep. 7 (o letreiro entra depois, por cima). Uso: python3 capa.py PASTA"""
import sys
E="Comic book cover illustration, thick black ink outlines, flat vivid colors with halftone dots, dramatic light, very detailed finish. "
N=" No text, no letters, no numbers, no watermark, no signature."
B="one big chacma baboon monkey with olive brown fur, a very long dark dog-like muzzle, small close-set orange eyes and a dark blue old railway cap"
F="Behind it on the left stands one brown giant rat with big round ears and a yellow construction helmet, and on the right stands one chubby brown beaver with two big orange front teeth, a flat scaly tail and a clipboard, and one slim cream colored ferret with a dark mask around its eyes. They all look at the viewer. "
D=dict(
capa1=E+"Very funny job interview scene in an office. "+B.capitalize()+" sits in the middle front behind a wooden desk, wears a red necktie, and proudly holds up one small open blank blue booklet in its hand, with a huge happy grin with teeth. "+F+"Bright yellow wall with strong purple shadows, light rays, empty wall at the top."+N,
capa2=E+"Very funny scene. "+B.capitalize()+" stands in the middle front, seen from the front, wears a red necktie, and pulls one tall black iron railway lever with both hands with a very serious working face and wide open eyes. "+F+"Bright yellow background with strong purple rays, empty space at the top."+N,
capa3=E+"Very funny job interview waiting room. Four animals sit side by side on four office chairs and look at the viewer, all with a red necktie: from left to right one brown giant rat with big round ears and a yellow construction helmet, then "+B+", then one chubby brown beaver with two big orange front teeth and a clipboard, then one slim cream colored ferret with a dark mask around its eyes. The baboon is the biggest and holds one small open blank blue booklet. Bright yellow wall with strong purple shadows, empty wall at the top."+N)
if __name__=='__main__':
    for k,v in D.items():open(f'{sys.argv[1]}/{k}.txt','w').write(v)
