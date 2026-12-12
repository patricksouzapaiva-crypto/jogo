"""Gera um personagem humano automaticamente (MPFB/MakeHuman dentro do Blender) e renderiza um retrato de teste.

Requisitos (fora do repositório):
- bpy (pip install bpy==5.3.1) e libegl1
- extensão MPFB 2 (extensions.blender.org, GPL) instalada no repositório user_default
- pacote "makehuman_system_assets" CC0 descompactado em ~/.config/blender/5.3/extensions/.user/user_default/mpfb/data

uso: python3 criar_personagem.py saida.png [--genero=0.0] [--idade=0.45] [--cabelo=long01] [--pele=young_asian_female]
        [--estilo=pintura|toon] [--escala=50] [--amostras=48] [--salvar=personagem.blend]
"""
import math, sys
import bpy
from mathutils import Vector

def arg(n, p):
    return next((type(p)(a.split("=", 1)[1]) for a in sys.argv if a.startswith(f"--{n}=")), p)

SAIDA = sys.argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
import addon_utils
addon_utils.enable("bl_ext.user_default.mpfb", default_set=True)
from bl_ext.user_default.mpfb.services.humanservice import HumanService
sc = bpy.context.scene

info = HumanService._create_default_human_info_dict()
info["phenotype"].update({"gender": arg("genero", 0.0), "age": arg("idade", 0.45), "muscle": 0.4, "weight": 0.38,
                          "proportions": 0.75, "height": 0.6, "cupsize": 0.45, "firmness": 0.6,
                          "race": {"asian": 1.0, "caucasian": 0.0, "african": 0.0}})
info.update({"eyes": "high-poly/high-poly.mhclo", "eyebrows": "eyebrow010/eyebrow010.mhclo",
             "eyelashes": "eyelashes02/eyelashes02.mhclo", "hair": f"{arg('cabelo', 'long01')}/{arg('cabelo', 'long01')}.mhclo",
             "teeth": "", "tongue": "", "rig": "default",
             "skin_mhmat": f"{arg('pele', 'young_asian_female')}/{arg('pele', 'young_asian_female')}.mhmat",
             "skin_material_type": "ENHANCED_SSS", "eyes_material_type": "MAKESKIN", "alternative_materials": {}})
cfg = HumanService.get_default_deserialization_settings()
corpo = HumanService.deserialize_from_dict(info, cfg)
print("personagem:", corpo.name, [o.name for o in bpy.data.objects])
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
import figurino
rig = corpo.parent
figurino.posar(rig)
figurino.cabelo_preto(corpo)
figurino.hanfu(corpo, rig)
figurino.coque(rig)

# ------------------------------------------------------------------ luz de estúdio (retrato)
def luz(nome, tipo, energia, cor, pos, tam=1.0):
    l = bpy.data.lights.new(nome, tipo); l.energy = energia; l.color = cor
    if tipo == "AREA":
        l.size = tam
    o = bpy.data.objects.new(nome, l); sc.collection.objects.link(o); o.location = pos
    o.rotation_euler = (Vector((0, 0, 1.45)) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
luz("chave", "AREA", 350, (1, .85, .7), (1.6, -2.0, 2.4), 1.5)
luz("preench", "AREA", 90, (.7, .8, 1), (-2.0, -1.5, 1.6), 2.5)
luz("recorte", "AREA", 400, (1, .6, .4), (-.6, 1.8, 2.3), 1.0)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (.04, .03, .05, 1)

cam = bpy.data.cameras.new("cam"); cam.lens = arg("lente", 85.0)
co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co
ALVO = Vector((0, 0, arg("alvo_z", 1.40)))
co.location = (arg("cx", 0.35), arg("cy", -2.6), arg("cz", 1.50))
co.rotation_euler = (ALVO - co.location).to_track_quat("-Z", "Y").to_euler()

sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = arg("amostras", 48); sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = 1080, 1350; sc.render.resolution_percentage = arg("escala", 50)
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
if arg("salvar", ""):
    bpy.ops.wm.save_as_mainfile(filepath=arg("salvar", ""))
sc.render.filepath = SAIDA
bpy.ops.render.render(write_still=True)
print("ok", SAIDA)
