"""Teste rápido: só a personagem cartoon (EEVEE), fundo liso. Uso:
python teste_cartoon.py --saida=/tmp/x.png --plano=rosto|medio|corpo --giro=20
"""
import math, os, sys
import bpy
from mathutils import Vector
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI); sys.path.insert(0, os.path.join(AQUI, "..", "cenas"))
import personagem, cartoon


def arg(n, p):
    for a in sys.argv:
        if a.startswith(f"--{n}="):
            return type(p)(a.split("=", 1)[1])
    return p


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
rig, corpo = personagem.criar(pos=(0, 0, 0), rot_z=math.radians(arg("giro", 15.0)), cartoon=True)
bpy.context.view_layer.update()
cab = rig.matrix_world @ rig.pose.bones["head"].head
planos = {"rosto": (0.9, 85, 0.02), "medio": (1.6, 60, -0.25), "corpo": (3.6, 50, -0.7)}
dist, lente, dz = planos[arg("plano", "medio")]
alvo = cab + Vector((0, 0, dz))
cd = bpy.data.cameras.new("cam"); cd.lens = lente
cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cam.location = alvo + Vector((0.15 * dist, -dist, 0.05 * dist))
cam.rotation_euler = (alvo - cam.location).to_track_quat("-Z", "Y").to_euler()
sd = bpy.data.lights.new("sol", "SUN"); sol = bpy.data.objects.new("sol", sd); sc.collection.objects.link(sol)
cartoon.cartoonizar(sc, cam, personagens=[(corpo, rig)])
for nome in [n for n in arg("esconder", "").split(",") if n]:
    for o in sc.objects:
        if o.name.startswith(nome):
            o.hide_render = True
sc.render.resolution_x, sc.render.resolution_y = arg("lx", 720), arg("ly", 960)
sc.render.filepath = arg("saida", "/tmp/teste.png")
bpy.ops.render.render(write_still=True)
