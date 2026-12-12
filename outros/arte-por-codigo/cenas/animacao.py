"""Animação estilo anime para a cena da Xi Shi (10 s).

Técnicas (ver GUIA_ANIME_BLENDER.md):
- "em 2s": só os quadros pares são desenhados; cada desenho fica 2 quadros na tela (12 desenhos/s)
- câmera de desenho: só zoom (lente), sem mover a câmera -> sem paralaxe que denuncie o 3D
- atuação mínima e clara: respirar, piscar (olho fecha numa linha de cílio), virar a cabeça com
  antecipação e assentamento
- movimento secundário: vento passando pelas pontas (mechas, fitas, xale) com peso crescente até a ponta
- ambiente vivo: pétalas caindo, vagalumes subindo
"""
import math
import random
import bpy
from mathutils import Euler, Vector

FPS = 24


def _chave(alvo, prop, f, valor, idx=-1):
    setattr(alvo, prop, valor) if idx < 0 else getattr(alvo, prop).__setitem__(idx, valor)
    alvo.keyframe_insert(prop, frame=f, index=idx)


def suavizar(obj):
    """curvas com início e fim suaves (ease in/out), como animação de pose-a-pose."""
    ad = getattr(obj, "animation_data", None)
    if not ad or not ad.action:
        return
    for fc in _fcurves(ad.action):
        for k in fc.keyframe_points:
            k.interpolation = "BEZIER"; k.easing = "AUTO"
            k.handle_left_type = k.handle_right_type = "AUTO_CLAMPED"


def _fcurves(action):
    if hasattr(action, "fcurves") and len(getattr(action, "fcurves", [])):
        return list(action.fcurves)
    out = []                                 # Blender 5: ações em camadas
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for bag in getattr(strip, "channelbags", []):
                out += list(bag.fcurves)
    return out


# ------------------------------------------------------------------ personagem
def cabeca(rig, chaves):
    """chaves: [(quadro, (aceno, giro, inclinação) em graus)] para o osso da cabeça (e um pouco no pescoço)."""
    for nome, peso in (("head", 0.65), ("neck01", 0.35)):
        pb = rig.pose.bones[nome]; pb.rotation_mode = "XYZ"
        base = pb.rotation_euler.copy()
        for f, (x, y, z) in chaves:
            pb.rotation_euler = (base.x + math.radians(x) * peso, base.y + math.radians(y) * peso,
                                 base.z + math.radians(z) * peso)
            pb.keyframe_insert("rotation_euler", frame=f)
    suavizar(rig)


def respirar(rig, fim, periodo=4.0):
    pb = rig.pose.bones.get("spine03") or rig.pose.bones["spine02"]
    pb.rotation_mode = "XYZ"; base = pb.rotation_euler.copy()
    passo = int(periodo * FPS / 4)
    for i, f in enumerate(range(1, fim + passo, passo)):
        pb.rotation_euler = (base.x + math.radians(1.6) * math.sin(i * math.pi / 2), base.y, base.z)
        pb.keyframe_insert("rotation_euler", frame=f)
    suavizar(rig)


def piscar(cena, quadros):
    """olho fecha "achatando" as camadas no centro; o cílio de cima vira a linha do olho fechado."""
    camadas = [o for o in cena.objects if o.name.startswith(("olho_", "cilio_"))]
    for o in camadas:
        fechado = 0.32 if o.name.startswith("cilio_") and not o.name.startswith("cilio_baixo") else 0.02
        for f in quadros:
            for df, s in ((-2, 1.0), (0, fechado), (2, fechado), (5, 1.0)):
                o.scale[2] = s; o.keyframe_insert("scale", frame=f + df, index=2)


# ------------------------------------------------------------------ vento (movimento secundário)
def _peso_por_altura(o, z_topo, comprimento, nome="balanco"):
    g = o.vertex_groups.get(nome) or o.vertex_groups.new(name=nome)
    mw = o.matrix_world
    for v in o.data.vertices:
        z = (mw @ v.co).z
        w = max(0.0, min(1.0, (z_topo - z) / comprimento)) ** 1.4
        if w > 0:
            g.add([v.index], w, "REPLACE")
    return nome


def vento(cena, fim, forca=0.05, prefixos=None):
    prefixos = prefixos or {"hanfu_fita": 0.7, "hanfu_pibo": 0.9, "lateral_": 0.5, "costas_": 0.6,
                            "franja_": 0.12, "hanfu_laco": 0.25, "pingente": 0.3}
    emp = bpy.data.objects.new("vento", None); cena.collection.objects.link(emp)
    emp.location = (0, 0, 0); emp.keyframe_insert("location", frame=1)
    emp.location = (-1.6, 0.5, 0.9); emp.keyframe_insert("location", frame=fim)
    for fc in _fcurves(emp.animation_data.action):
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"
    tx = bpy.data.textures.new("rajada", "CLOUDS"); tx.noise_scale = 0.35; tx.noise_depth = 1
    for o in list(cena.objects):
        if o.type != "MESH":
            continue
        k = next((v for p, v in prefixos.items() if o.name.startswith(p)), None)
        if k is None:
            continue
        zs = [(o.matrix_world @ v.co).z for v in o.data.vertices]
        if not zs:
            continue
        topo, base = max(zs), min(zs)
        g = _peso_por_altura(o, topo, max(0.05, topo - base))
        for eixo, f in (("X", 1.0), ("Y", 0.5)):
            d = o.modifiers.new(f"vento_{eixo}", "DISPLACE"); d.texture = tx
            d.texture_coords = "OBJECT"; d.texture_coords_object = emp
            d.direction = eixo; d.space = "GLOBAL"; d.strength = forca * k * f / 0.5
            d.vertex_group = g; d.mid_level = 0.5
        # o vento entra antes da espessura/contorno para o casco acompanhar
        for nome in ("vento_Y", "vento_X"):
            while o.modifiers.find(nome) > 0:
                bpy.ops.object.select_all(action="DESELECT")
                o.select_set(True); bpy.context.view_layer.objects.active = o
                bpy.ops.object.modifier_move_up(modifier=nome)
    return emp


# ------------------------------------------------------------------ ambiente
def petalas(cena, cam, fim, n=34, semente=3):
    rng = random.Random(semente)
    m = bpy.data.materials.new("plano_petala"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (1.0, 0.78, 0.84, 1)
    o_ = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o_.inputs[0])
    frente = cam.matrix_world.to_3x3() @ Vector((0, 0, -1))
    dir_x = cam.matrix_world.to_3x3() @ Vector((1, 0, 0))
    for i in range(n):
        dist = rng.uniform(1.2, 4.5)
        p0 = cam.location + frente * dist + dir_x * rng.uniform(-1.2, 1.6) * dist * 0.5 + Vector((0, 0, rng.uniform(0.2, 2.2)))
        bpy.ops.mesh.primitive_uv_sphere_add(segments=8, ring_count=4, radius=0.018, location=p0)
        p = bpy.context.object; p.name = f"petala_vento_{i}"; p.scale = (1, 0.25, 0.7)
        p.data.materials.append(m); p["sem_contorno"] = True
        ini = rng.randint(-120, 1); vel = rng.uniform(0.6, 1.1)            # m/s caindo
        deriva = Vector((-rng.uniform(0.25, 0.6), rng.uniform(-0.1, 0.1), 0))
        for f in range(1, fim + 1, 12):
            t = (f - ini) / FPS
            p.location = p0 + deriva * t + Vector((math.sin(t * 2.3 + i) * 0.08, 0, -vel * t * 0.5))
            p.rotation_euler = (t * 2.0 + i, t * 1.3, t * 2.7)
            p.keyframe_insert("location", frame=f); p.keyframe_insert("rotation_euler", frame=f)


def vagalumes(cena, fim, semente=5):
    rng = random.Random(semente)
    for o in cena.objects:
        if not o.name.startswith("Ico"):
            continue
        b = o.location.copy(); fase = rng.uniform(0, 6.28)
        for f in range(1, fim + 1, 24):
            t = f / FPS
            o.location = b + Vector((math.sin(t * 0.7 + fase) * 0.15, 0, t * 0.04 + math.sin(t * 1.1 + fase) * 0.05))
            o.keyframe_insert("location", frame=f)
        suavizar(o)


def zoom(cam, fim, de=46.0, ate=58.0):
    cam.data.lens = de; cam.data.keyframe_insert("lens", frame=1)
    cam.data.lens = ate; cam.data.keyframe_insert("lens", frame=fim)
    suavizar(cam.data)


def animar(cena, cam, rig, segundos=10):
    fim = segundos * FPS
    cena.render.fps = FPS; cena.frame_start = 1; cena.frame_end = fim
    respirar(rig, fim)
    # atuação: olha para baixo/esquerda, antecipa, vira para a câmera e assenta; no fim inclina de leve
    # (aceno, giro, inclinação) em graus; no osso, Y é o eixo do pescoço (girar)
    cabeca(rig, [(1, (7, -14, 3)), (70, (7, -14, 3)), (88, (9, -17, 4)), (112, (-2, 6, -1)), (126, (0, 3, 0)),
                 (196, (0, 3, 0)), (fim, (2, 1, 6))])
    piscar(cena, [52, 150, 214])
    vento(cena, fim)
    petalas(cena, cam, fim)
    vagalumes(cena, fim)
    zoom(cam, fim)
    cena.frame_step = 2                       # "em 2s": um desenho a cada 2 quadros
    return fim
