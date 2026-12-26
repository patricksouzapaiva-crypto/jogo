"""Pedidos da capa do ep. 6 (texto é feito depois, por cima). Uso: python3 capa.py PASTA"""
import sys
E="Comic book cover illustration, thick black ink outlines, flat vivid colors with halftone dots, dramatic light, very detailed finish. "
N=" No text, no letters, no numbers, no watermark, no signature."
LO="one huge bright green parrot with yellow cheeks and a pale blue forehead"
D=dict(
capa1=E+"Very funny police mugshot scene. "+LO.capitalize()+" stands in the middle in front of a police wall with horizontal lines, seen from the front, with huge shocked eyes and wide open beak, and holds one big blank black board with a white frame in front of its belly with both wings. Behind it on the left stands a white cat with grey patches wrapped in beige packing tape and on the right a big sad brown bear and a brown cow with horns, all look worried at the viewer. Strong red light from the left, strong blue light from the right. Empty dark wall at the top."+N,
capa2=E+"Very funny scene. Close view of a prison cell with thick steel bars. "+LO.capitalize()+" grabs two bars with its wings and screams with wide open beak and huge shocked eyes. Behind it in the dark cell stand a big sad brown bear, a brown cow with horns, a white cat with grey patches and a grey pigeon and look at the viewer. Strong red light from the left, strong blue light from the right."+N,
capa3=E+"Very funny scene at night. Two big policemen in dark blue uniforms and caps, seen from behind at the left and right edge, point their flashlights at "+LO+" that stands in the middle on the street with both wings raised in surrender, huge shocked eyes, wide open beak. A police car with red and blue lights behind. Dramatic long shadow."+N)
if __name__=='__main__':
    for k,v in D.items():open(f'{sys.argv[1]}/{k}.txt','w').write(v)
