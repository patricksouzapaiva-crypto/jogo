"""Pose e figurino gerados por código para personagens MPFB (Blender).

- posar(): baixa os braços da pose de molde e junta as mãos à frente da cintura (pose elegante)
- cabelo_preto(): escurece o cabelo e cria um coque com grampo dourado
- hanfu(): veste um hanfu (roupa tradicional chinesa) moldado no próprio corpo:
  blusa = cópia do corpo posado, recortada e inflada; saia longa e evasê com pregas;
  mangas largas caindo; gola cruzada e faixa na cintura.
"""
import math
import bmesh
import bpy
from mathutils import Vector


def _apontar(rig, nome, direcao):
    """gira o osso para apontar na direção dada (espaço do mundo)."""
    pb = rig.pose.bones[nome]
    bpy.context.view_layer.update()
    atual = (rig.matrix_world.to_3x3() @ (pb.tail - pb.head)).normalized()
    rot_mundo = atual.rotation_difference(Vector(direcao).normalized())
    m = (rig.matrix_world @ pb.matrix).to_quaternion()
    local = m.inverted() @ rot_mundo @ m
    pb.rotation_mode = "QUATERNION"
    pb.rotation_quaternion = local @ pb.rotation_quaternion
    bpy.context.view_layer.update()


def posar(rig, maos_juntas=True):
    for lado, s in (("L", 1), ("R", -1)):
        _apontar(rig, f"upperarm01.{lado}", (s * 0.18, 0.02, -1))
        if maos_juntas:
            _apontar(rig, f"lowerarm01.{lado}", (-s * 0.55, -0.85, -0.25))
        else:
            _apontar(rig, f"lowerarm01.{lado}", (s * 0.05, -0.15, -1))


def cabelo_preto(corpo, cor=(0.012, 0.01, 0.012)):
    for o in corpo.children if corpo.parent is None else corpo.parent.children:
        if "long" in o.name or "bob" in o.name or "braid" in o.name or "ponytail" in o.name or "short" in o.name or "eyebrow" in o.name:
            for s in o.material_slots:
                nt = s.material.node_tree
                b = next(n for n in nt.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled")
                for l in list(b.inputs["Base Color"].links):
                    nt.links.remove(l)
                b.inputs["Base Color"].default_value = (*cor, 1)
                b.inputs["Roughness"].default_value = 0.32
                b.inputs["Coat Weight"].default_value = 0.25


def _mat(nome, cor, rug=0.45, sheen=0.4, padrao=None):
    m = bpy.data.materials.new(nome); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*cor, 1)
    b.inputs["Roughness"].default_value = rug
    b.inputs["Sheen Weight"].default_value = sheen
    b.inputs["Sheen Tint"].default_value = (1, .8, .7, 1)
    if padrao:                                              # bordado dourado procedural
        vor = nt.nodes.new("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = padrao
        vor.feature = "DISTANCE_TO_EDGE"
        rampa = nt.nodes.new("ShaderNodeValToRGB")
        rampa.color_ramp.elements[0].position = 0.0; rampa.color_ramp.elements[0].color = (1, 1, 1, 1)
        rampa.color_ramp.elements[1].position = 0.025; rampa.color_ramp.elements[1].color = (0, 0, 0, 1)
        mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
        mix.inputs[6].default_value = (*cor, 1); mix.inputs[7].default_value = (0.75, 0.42, 0.12, 1)
        nt.links.new(vor.outputs["Distance"], rampa.inputs[0])
        nt.links.new(rampa.outputs[0], mix.inputs["Factor"])
        nt.links.new(mix.outputs[2], b.inputs["Base Color"])
        met = nt.nodes.new("ShaderNodeMath"); met.operation = "MULTIPLY"; met.inputs[1].default_value = 0.8
        nt.links.new(rampa.outputs[0], met.inputs[0]); nt.links.new(met.outputs[0], b.inputs["Metallic"])
    return m


def _osso(rig, nome, ponta=False):
    b = rig.pose.bones[nome]
    return rig.matrix_world @ (b.tail if ponta else b.head)


def _lathe(nome, perfil, segs=72, pregas=0.0, n_pregas=18, centro=(0, 0), achatar=1.0, frente=0.0):
    """superfície de revolução: perfil = [(raio, z)]; pregas = ondulação do tecido."""
    bm = bmesh.new(); aneis = []
    for i, (r, z) in enumerate(perfil):
        f = i / max(1, len(perfil) - 1)
        anel = []
        for k in range(segs):
            a = 2 * math.pi * k / segs
            rr = r * (1 + pregas * f * math.sin(a * n_pregas))
            anel.append(bm.verts.new((centro[0] + math.cos(a) * rr, centro[1] + math.sin(a) * rr * achatar - frente * f, z)))
        aneis.append(anel)
    for a1, a2 in zip(aneis, aneis[1:]):
        for k in range(segs):
            bm.faces.new((a1[k], a1[(k + 1) % segs], a2[(k + 1) % segs], a2[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def hanfu(corpo, rig, cor=(0.62, 0.05, 0.05), cor2=(0.95, 0.72, 0.35)):
    sc = bpy.context.scene
    seda = _mat("hanfu_seda", cor, padrao=38)
    forro = _mat("hanfu_forro", cor2, rug=.35, sheen=.6)
    jade = _mat("hanfu_jade", (0.10, 0.30, 0.27), rug=.4, sheen=.5, padrao=55)
    faixa_m = _mat("hanfu_faixa", (0.85, 0.55, 0.15), rug=.3, sheen=.3)
    pecas = []

    # --- blusa: medida do tronco fatia por fatia (como o tecido cai sobre o corpo), solta e lisa
    # posição posada de cada vértice (só o esqueleto, sem máscara/subdivisão, para manter os índices)
    desl = [m for m in corpo.modifiers if m.type != "ARMATURE" and m.show_viewport]
    for m in desl:
        m.show_viewport = False
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    ev = corpo.evaluated_get(dg); me_ev = ev.to_mesh()
    pts = [corpo.matrix_world @ v.co for v in me_ev.vertices]
    ev.to_mesh_clear()
    for m in desl:
        m.show_viewport = True
    pesc = _osso(rig, "neck01").z - 0.01
    cint = _osso(rig, "spine01").z + 0.02
    grupos_braco = {g.index for g in corpo.vertex_groups if any(g.name.startswith(k) for k in
                    ("upperarm", "lowerarm", "wrist", "finger", "metacarpal"))}
    braco = set()
    for v in corpo.data.vertices:
        if sum(e.weight for e in v.groups if e.group in grupos_braco) > 0.35:
            braco.add(v.index)
    def eh_braco(i):
        return i in braco
    tronco = [p for i, p in enumerate(pts) if cint - 0.16 < p.z < pesc + 0.01 and not eh_braco(i)]
    NA, NZ = 128, 36
    zs = [cint - 0.12 + (pesc + 0.02 - cint + 0.12) * i / (NZ - 1) for i in range(NZ)]
    cx = sum(p.x for p in tronco) / len(tronco); cy = sum(p.y for p in tronco) / len(tronco)
    aneis = []
    for zi in zs:
        r = [0.0] * NA
        for p in tronco:
            if abs(p.z - zi) < 0.025 or (zi > pesc - 0.01 and abs(p.z - (pesc - 0.01)) < 0.025):
                a_ = math.atan2(p.y - cy, p.x - cx); k = int((a_ + math.pi) / (2 * math.pi) * NA) % NA
                r[k] = max(r[k], math.hypot(p.x - cx, p.y - cy))
        for _ in range(3):                                   # preenche e alisa (tecido "ponte" sobre vãos)
            r = [max(r[k], .5 * (r[k - 1] + r[(k + 1) % NA])) for k in range(NA)]
        r = [(r[k - 1] + 2 * r[k] + r[(k + 1) % NA]) / 4 for k in range(NA)]
        aneis.append([x + 0.016 for x in r])
    # ombros caídos até o pescoço: o raio não passa de uma rampa que sai do pescoço
    r_pesc = 0.062
    for i, zi in enumerate(zs):
        lim = r_pesc + max(0.0, pesc - zi) * 3.6
        aneis[i] = [min(x, lim) for x in aneis[i]]
    for _ in range(2):                                       # alisa na vertical também
        aneis = [aneis[0]] + [[(aneis[i - 1][k] + 2 * aneis[i][k] + aneis[i + 1][k]) / 4 for k in range(NA)]
                              for i in range(1, NZ - 1)] + [aneis[-1]]
    bm = bmesh.new(); vs = []
    for zi, r in zip(zs, aneis):
        vs.append([bm.verts.new((cx + math.cos(-math.pi + 2 * math.pi * (k + .5) / NA) * r[k],
                                 cy + math.sin(-math.pi + 2 * math.pi * (k + .5) / NA) * r[k], zi)) for k in range(NA)])
    for a1, a2 in zip(vs, vs[1:]):
        for k in range(NA):
            bm.faces.new((a1[k], a1[(k + 1) % NA], a2[(k + 1) % NA], a2[k]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("hanfu_blusa"); bm.to_mesh(me); bm.free()
    blusa = bpy.data.objects.new("hanfu_blusa", me); sc.collection.objects.link(blusa)
    for p in me.polygons:
        p.use_smooth = True
    blusa.data.materials.append(jade)
    mw = blusa.matrix_world
    s = blusa.modifiers.new("espessura", "SOLIDIFY"); s.thickness = 0.004
    blusa.modifiers.new("suave", "SUBSURF").levels = 2
    # mangas superiores: tubo do ombro ao cotovelo, unindo à manga larga
    for l in "LR":
        omb = _osso(rig, f"upperarm01.{l}"); cot = _osso(rig, f"lowerarm01.{l}")
        omb = omb + (Vector((cx, cy, omb.z)) - omb) * 0.25
        eixo = cot - omb
        m = _lathe(f"hanfu_ombro_{l}", [(0.068, 0), (0.06, eixo.length * .5), (0.055, eixo.length + 0.02)], segs=40)
        m.location = omb; m.rotation_mode = "QUATERNION"
        m.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(eixo.normalized())
        m.data.materials.append(jade); m.modifiers.new("suave", "SUBSURF").levels = 1
        pecas.append(m)
    pecas.append(blusa)

    # --- saia longa, evasê, com pregas, da cintura ao chão
    # a saia (amarrada alto, no peito, como no estilo ruqun) tem a medida do tronco nessa altura
    i_c = min(range(NZ), key=lambda i: abs(zs[i] - cint))
    ang = [-math.pi + 2 * math.pi * (k + .5) / NA for k in range(NA)]
    faixa_z = [i for i in range(NZ) if cint - 0.16 <= zs[i] <= cint + 0.04]
    rx = max(abs(math.cos(a_) * r_) for i in faixa_z for a_, r_ in zip(ang, aneis[i]))
    ry = max(abs(math.sin(a_) * r_) for i in faixa_z for a_, r_ in zip(ang, aneis[i]))
    raio_cint = rx + 0.03; ach = (ry + 0.02) / raio_cint
    perfil = [(raio_cint, cint + 0.01), (raio_cint * 1.08, cint - 0.15), (raio_cint * 1.25, cint - 0.4),
              (raio_cint * 1.5, cint - 0.75), (raio_cint * 1.85, 0.02), (raio_cint * 1.95, 0.0)]
    saia = _lathe("hanfu_saia", perfil, pregas=0.06, n_pregas=22, achatar=ach, centro=(cx, cy))
    saia.data.materials.append(seda)
    s = saia.modifiers.new("espessura", "SOLIDIFY"); s.thickness = 0.005
    saia.modifiers.new("suave", "SUBSURF").levels = 1
    pecas.append(saia)

    # --- mangas largas: do cotovelo, caindo abaixo do pulso
    for l in "LR":
        cot = _osso(rig, f"lowerarm01.{l}"); pul = _osso(rig, f"wrist.{l}")
        eixo = (pul - cot); comp = eixo.length
        perfil = [(0.045, 0), (0.07, comp * .45), (0.11, comp * .85), (0.13, comp * 1.02)]
        m = _lathe(f"hanfu_manga_{l}", perfil, segs=40, pregas=.05, n_pregas=9)
        m.data.materials.append(jade)
        m.location = cot
        m.rotation_mode = "QUATERNION"; m.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(eixo.normalized())
        so = m.modifiers.new("espessura", "SOLIDIFY"); so.thickness = 0.004
        m.modifiers.new("suave", "SUBSURF").levels = 1
        pecas.append(m)

    # --- faixa larga na cintura e laço com pontas caindo
    f = _lathe("hanfu_faixa", [(raio_cint * 1.03, cint - 0.035), (raio_cint * 1.03, cint + 0.015)], segs=72, achatar=ach, centro=(cx, cy))
    f.data.materials.append(faixa_m); pecas.append(f)
    for dx, inc in ((-0.03, .08), (0.03, -.06)):
        bpy.ops.mesh.primitive_plane_add(size=1, location=(cx + dx, cy - raio_cint * ach * 1.1, cint - 0.22))
        p = bpy.context.object; p.scale = (0.03, 0.26, 1); p.rotation_euler = (math.radians(90), inc, 0)
        p.data.materials.append(faixa_m); pecas.append(p)

    # --- gola cruzada (jiaoling): faixa clara pintada na blusa, do pescoço até a cintura, cruzando à frente
    blusa.data.materials.append(forro)
    pp = _osso(rig, "neck01")
    def dist_seg(p, a, b):
        ab = b - a; t = max(0, min(1, (p - a).dot(ab) / ab.length_squared)); return (p - (a + ab * t)).length
    for s_, larg in ((1, .022), (-1, .022)):
        a = Vector((s_ * 0.06, pesc - 0.005)); b = Vector((-s_ * 0.085, cint + 0.07))
        for p in blusa.data.polygons:
            c = mw @ p.center
            if False and c.y < pp.y + 0.01 and dist_seg(Vector((c.x, c.z)), a, b) < larg:
                if s_ == -1 or c.x * s_ > -0.02 or True:
                    p.material_index = 1
    for p in blusa.data.polygons:                           # barra do pescoço
        c = mw @ p.center
        if False:
            p.material_index = 1

    esconder_pele(corpo, rig, pesc + 0.005)
    for p in pecas:                                         # roupa acompanha o esqueleto ao animar
        p.parent = rig; p.matrix_parent_inverse = rig.matrix_world.inverted()
    # o corpo por baixo não precisa aparecer (evita pele atravessando o tecido)
    return pecas


def coque(rig, cabelo_cor=(0.012, 0.01, 0.012)):
    sc = bpy.context.scene
    cab = rig.pose.bones["head"]
    topo = rig.matrix_world @ cab.tail
    m = bpy.data.materials.new("coque"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*cabelo_cor, 1)
    b.inputs["Roughness"].default_value = .3; b.inputs["Coat Weight"].default_value = .3
    ouro = bpy.data.materials.new("grampo"); ouro.use_nodes = True
    g = ouro.node_tree.nodes["Principled BSDF"]; g.inputs["Base Color"].default_value = (1, .7, .25, 1)
    g.inputs["Metallic"].default_value = 1; g.inputs["Roughness"].default_value = .2
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.055, location=(topo.x, topo.y + 0.045, topo.z - 0.005))
    c = bpy.context.object; c.scale = (1.15, 0.9, 0.85); c.data.materials.append(m)
    for p in c.data.polygons:
        p.use_smooth = True
    bpy.ops.mesh.primitive_cylinder_add(radius=0.003, depth=0.2, location=(topo.x + 0.02, topo.y + 0.05, topo.z + 0.01))
    gr = bpy.context.object; gr.rotation_euler = (0, math.radians(75), math.radians(15)); gr.data.materials.append(ouro)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.012, location=(topo.x + 0.115, topo.y + 0.075, topo.z + 0.035))
    pe = bpy.context.object; pe.data.materials.append(ouro)
    return [c, gr, pe]



def esconder_pele(corpo, rig, z_pescoco):
    """esconde a pele que fica sob a roupa (pescoço para baixo, menos mãos): nada atravessa o tecido."""
    ossos = rig.data.bones
    mw = rig.matrix_world
    z_pesc_rest = (mw @ ossos["neck01"].head_local).z - 0.0
    maos = [((mw @ ossos[f"wrist.{l}"].head_local), ((mw @ ossos[f"wrist.{l}"].head_local) - (mw @ ossos[f"lowerarm01.{l}"].head_local)).normalized()) for l in "LR"]
    g = corpo.vertex_groups.new(name="sob_roupa")
    cobertos = {gr.index for gr in corpo.vertex_groups if any(gr.name.startswith(k) for k in
                ("spine", "clavicle", "shoulder", "upperarm", "lowerarm", "breast", "pelvis", "upperleg",
                 "lowerleg", "foot", "toe", "root"))}
    idx = []
    for v in corpo.data.vertices:
        p = corpo.matrix_world @ v.co
        if any((p - c).dot(d) > -0.02 and (p - c).length < 0.25 for c, d in maos):
            continue
        if sum(e.weight for e in v.groups if e.group in cobertos) > 0.5 or p.z < z_pesc_rest - 0.06:
            idx.append(v.index)
    g.add(idx, 1.0, "REPLACE")
    m = corpo.modifiers.new("sob_roupa", "MASK"); m.vertex_group = "sob_roupa"; m.invert_vertex_group = True
    while corpo.modifiers.find("sob_roupa") > 1:
        corpo.modifiers.move(corpo.modifiers.find("sob_roupa"), corpo.modifiers.find("sob_roupa") - 1)
