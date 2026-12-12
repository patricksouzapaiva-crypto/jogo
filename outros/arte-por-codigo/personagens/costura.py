"""Motor de costura: roupas feitas como na alfaiataria (molde 2D -> costura -> caimento por simulação).

Como os estúdios fazem roupa estilizada (pesquisa em GUIA_ANIME_BLENDER.md):
1. molde: peças planas com a medida do corpo (aqui geradas por código a partir do esqueleto);
2. costura e caimento: simulação de tecido do Blender (pino na costura de cima, gravidade,
   colisão com uma cópia do corpo posado) -> dobras de verdade, no lugar certo;
3. "anime-ficar": o desenho de anime quer POUCAS dobras grandes e gráficas. Depois da simulação as
   rugas pequenas são alisadas (Smooth) e as normais vêm de uma cópia ainda mais lisa
   (sombra de cel-shading limpa, sem manchinhas), como no making-of de "Wing It!" (Blender Studio).
"""
import math
import random
import bmesh
import bpy
from mathutils import Vector


# ------------------------------------------------------------------ colisor
def colisor(corpo, nome="colisor_corpo"):
    """cópia do corpo POSADO, sem máscaras (a pele escondida sob a roupa precisa colidir)."""
    if nome in bpy.data.objects:
        return bpy.data.objects[nome]
    desl = [m for m in corpo.modifiers if m.type in ("MASK", "SUBSURF") and m.show_viewport]
    for m in desl:
        m.show_viewport = False
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    me = bpy.data.meshes.new_from_object(corpo.evaluated_get(dg))
    for m in desl:
        m.show_viewport = True
    o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o)
    o.matrix_world = corpo.matrix_world.copy()
    o.data.materials.clear()
    c = o.modifiers.new("colisao", "COLLISION")
    o.collision.thickness_outer = 0.008; o.collision.cloth_friction = 8
    o.hide_render = True; o["sem_contorno"] = True
    return o


def chao(z=0.0):
    if "colisor_chao" in bpy.data.objects:
        return bpy.data.objects["colisor_chao"]
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, z))
    p = bpy.context.object; p.name = "colisor_chao"; p.modifiers.new("colisao", "COLLISION")
    p.hide_render = True; p["sem_contorno"] = True
    return p


# ------------------------------------------------------------------ simulação
def tecido(o, pino="pino", massa=0.15, tensao=15.0, dobra=1.0, amortecer=1.0, qualidade=6, encolher=0.0):
    m = o.modifiers.new("tecido", "CLOTH"); s = m.settings
    s.quality = qualidade; s.mass = massa
    s.tension_stiffness = tensao; s.compression_stiffness = tensao; s.shear_stiffness = tensao * 0.5
    s.bending_stiffness = dobra; s.air_damping = amortecer
    s.vertex_group_mass = pino; s.pin_stiffness = 5.0
    s.shrink_min = encolher
    m.collision_settings.distance_min = 0.006
    m.collision_settings.use_self_collision = False
    m.collision_settings.collision_quality = 3
    return m


def simular(objs, quadros=45):
    """roda a física quadro a quadro e congela o resultado (aplica o modificador)."""
    sc = bpy.context.scene
    for o in objs:
        pc = o.modifiers["tecido"].point_cache; pc.frame_start = 1; pc.frame_end = quadros
    sc.frame_start = 1
    for f in range(1, quadros + 1):
        sc.frame_set(f)
    for o in objs:
        bpy.ops.object.select_all(action="DESELECT")
        o.select_set(True); bpy.context.view_layer.objects.active = o
        idx = o.modifiers.find("tecido")
        while idx > 0:                                       # tecido primeiro na pilha antes de aplicar
            bpy.ops.object.modifier_move_up(modifier="tecido"); idx -= 1
        bpy.ops.object.modifier_apply(modifier="tecido")
    sc.frame_set(1)


def anime_ficar(o, alisar=0.6, repeticoes=6, normais=True):
    """poucas dobras grandes: alisa rugas miúdas e copia normais de uma versão bem lisa."""
    sm = o.modifiers.new("alisar", "SMOOTH"); sm.factor = alisar; sm.iterations = repeticoes
    if "pino" in o.vertex_groups:                            # a costura de cima não se mexe
        sm.vertex_group = "pino"; sm.invert_vertex_group = True
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.modifier_apply(modifier="alisar")
    for p in o.data.polygons:
        p.use_smooth = True
    if normais:
        normais_lisas(o)
    return o


def normais_lisas(o, mistura=0.7, repeticoes=25):
    """sombra de cel-shading limpa: normais copiadas de uma cópia muito alisada da própria peça."""
    if True:
        liso = o.copy(); liso.data = o.data.copy(); liso.name = o.name + "_normais"
        bpy.context.scene.collection.objects.link(liso)
        for md in list(liso.modifiers):
            liso.modifiers.remove(md)
        sm = liso.modifiers.new("alisar", "SMOOTH"); sm.factor = 1.0; sm.iterations = repeticoes
        liso.hide_render = True; liso.display_type = "WIRE"
        dt = o.modifiers.new("normais_lisas", "DATA_TRANSFER"); dt.object = liso
        dt.use_loop_data = True; dt.data_types_loops = {"CUSTOM_NORMAL"}; dt.loop_mapping = "POLYINTERP_NEAREST"
        dt.mix_factor = mistura
        liso.parent = o; liso.matrix_parent_inverse = o.matrix_world.inverted()
        o.modifiers.move(o.modifiers.find("normais_lisas"), 0)
    return o


# ------------------------------------------------------------------ moldes
def _grade_tubo(nome, aneis, fechado=True):
    """malha a partir de anéis de pontos (lista de listas de Vector). Primeiro anel = costura de cima."""
    bm = bmesh.new(); vs = [[bm.verts.new(p) for p in a] for a in aneis]
    n = len(aneis[0])
    for a0, a1 in zip(vs, vs[1:]):
        for k in range(n if fechado else n - 1):
            bm.faces.new((a0[k], a0[(k + 1) % n], a1[(k + 1) % n], a1[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o)
    return o


def _grupo(o, nome, indices, peso=1.0):
    g = o.vertex_groups.get(nome) or o.vertex_groups.new(name=nome)
    g.add(list(indices), peso, "REPLACE")
    return g


def saia_franzida(nome, centro, rx, ry, z_topo, z_barra, franzido=0.05, n_pregas=12, roda=1.9, n=72, nz=36):
    """saia ruqun: retângulo largo franzido (preso) no peito, cai até o chão.
    rx, ry = meia-largura e meia-profundidade do tronco na altura da amarração."""
    random.seed(7)
    aneis = []
    for i in range(nz):
        t = i / (nz - 1); z = z_topo + (z_barra - z_topo) * t
        esp = 1.0 + (roda - 1.0) * t ** 1.3                 # começa justa e abre (evasê inicial; a física ajusta)
        anel = []
        for k in range(n):
            a = 2 * math.pi * k / n
            fr = 1.0 + franzido * math.sin(a * n_pregas) * (1.0 if i == 0 else 0.6 + 0.4 * t)
            ruido = 1.0 + (random.random() - 0.5) * 0.01 * t
            anel.append(Vector((centro[0] + math.cos(a) * rx * esp * fr * ruido,
                                centro[1] + math.sin(a) * ry * esp * fr * ruido, z)))
        aneis.append(anel)
    o = _grade_tubo(nome, aneis)
    _grupo(o, "pino", range(n))                              # costura de cima presa na faixa do peito
    _grupo(o, "pino", range(n, 2 * n), 0.8)
    return o


def manga_caida(nome, caminho, raios, n=34, m=40):
    """manga larga: tubo ao longo do braço; pino na costura de cima (ombro->pulso) e no punho.
    A parte de baixo fica solta: a gravidade forma a 'bolsa' da manga hanfu sozinha."""
    from rosto_cartoon import _catmull
    eixo = _catmull(caminho, n); rs = _catmull([(r, 0, 0) for r in raios], n)
    Z = Vector((0, 0, 1)); aneis = []; pinos = []; idx = 0
    for i, p in enumerate(eixo):
        t = i / (n - 1)
        T = (eixo[min(i + 1, n - 1)] - eixo[max(i - 1, 0)]).normalized()
        U = T.cross(Z); U = U.normalized() if U.length > 1e-4 else Vector((1, 0, 0))
        V = U.cross(T).normalized()                          # V ~ para cima
        anel = []
        for j in range(m):
            a = 2 * math.pi * j / m
            off = U * math.cos(a) * rs[i].x + V * math.sin(a) * rs[i].x
            anel.append(p + off)
            # pino: faixa de cima do braço (costura do ombro) e o começo da manga
            if (math.sin(a) > 0.55 and t < 0.75) or i == 0:
                pinos.append((idx, 1.0 if i == 0 or math.sin(a) > 0.8 else 0.5))
            idx += 1
        aneis.append(anel)
    o = _grade_tubo(nome, aneis)
    for k, w in pinos:
        _grupo(o, "pino", [k], w)
    return o


def tirar_de_dentro(o, obstaculos, eixo, folga=0.012, passo=0.004, max_passos=40):
    """acabamento: tecido que ficou DENTRO de outra peça (ex.: saia dentro da manga) é empurrado
    para dentro, na direção do eixo do corpo, até sair. Evita peças atravessadas."""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    arvores = []
    for ob in obstaculos:
        e = ob.evaluated_get(dg); me = e.to_mesh()
        bm = bmesh.new(); bm.from_mesh(me); bm.transform(ob.matrix_world)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        arvores.append(BVHTree.FromBMesh(bm)); e.to_mesh_clear()
    mw = o.matrix_world; mi = mw.inverted(); movidos = 0
    def dentro(p):
        for t in arvores:
            loc, nor, _, dist = t.find_nearest(p)
            if loc is not None and (dist < folga or (p - loc).dot(nor) < 0) and dist < 0.25:
                return True
        return False
    for v in o.data.vertices:
        p = mw @ v.co
        if not dentro(p):
            continue
        d = Vector((eixo[0] - p.x, eixo[1] - p.y, 0)).normalized()
        for _ in range(max_passos):
            p = p + d * passo
            if not dentro(p):
                break
        v.co = mi @ p; movidos += 1
    print("tirar_de_dentro:", o.name, movidos, "vértices")
