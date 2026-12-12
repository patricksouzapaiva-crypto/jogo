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
        _apontar(rig, f"upperarm01.{lado}", (s * 0.30, 0.04, -1))   # braço afastado: fica por fora da saia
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


def _manga_larga(nome, caminho, raios, queda, mat, n=40, m=36):
    """manga inteira (ombro -> pulso) como tubo varrido: abre em sino e a parte de baixo cai com o peso
    do tecido ("bolsa" da manga hanfu). Raio com pequenas pregas."""
    from rosto_cartoon import _catmull
    eixo = _catmull(caminho, n); rs = _catmull([(r, 0, 0) for r in raios], n)
    bm = bmesh.new(); aneis = []
    Z = Vector((0, 0, 1))
    for i, p in enumerate(eixo):
        t = i / (n - 1)
        T = (eixo[min(i + 1, n - 1)] - eixo[max(i - 1, 0)]).normalized()
        U = T.cross(Z); U = U.normalized() if U.length > 1e-4 else Vector((1, 0, 0))
        V = U.cross(T).normalized()
        r = rs[i].x; cai = queda * max(0.0, (t - 0.35) / 0.65) ** 1.6
        anel = []
        for j in range(m):
            a = 2 * math.pi * j / m
            rr = r * (1 + 0.05 * t * math.sin(a * 9))
            off = U * math.cos(a) * rr + V * math.sin(a) * rr
            if off.z < 0:
                off += Vector((0, 0, -cai * (-off.z / max(rr, 1e-4)) ** 1.5))
            anel.append(bm.verts.new(p + off))
        aneis.append(anel)
    for a0, a1 in zip(aneis, aneis[1:]):
        for j in range(m):
            bm.faces.new((a0[j], a0[(j + 1) % m], a1[(j + 1) % m], a1[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o)
    for f in me.polygons:
        f.use_smooth = True
    o.data.materials.append(mat)
    o.modifiers.new("espessura", "SOLIDIFY").thickness = 0.004
    o.modifiers.new("suave", "SUBSURF").levels = 1
    return o


def hanfu(corpo, rig, cor=(0.62, 0.05, 0.05), cor2=(0.95, 0.72, 0.35), simular=True):
    """simular=True: saia e mangas por molde + simulação de tecido (costura.py); False: formas por código (rápido)."""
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
        if simular and zi < cint - 0.03:                    # abaixo da amarração a saia cobre: sem blusa
            continue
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
    from rosto_cartoon import faixa
    barra_m = _mat("hanfu_barra", (0.98, 0.92, 0.82))
    # mangas: dobras modeladas (controle total, como recomenda o Blender Studio para peças sempre visíveis)
    for l, sg in (("L", 1), ("R", -1)):
        omb = _osso(rig, f"upperarm01.{l}"); cot = _osso(rig, f"lowerarm01.{l}"); pul = _osso(rig, f"wrist.{l}")
        omb = omb + (Vector((cx, cy, omb.z)) - omb) * 0.2
        fim = pul + (pul - cot).normalized() * 0.03
        pecas.append(_manga_larga(f"hanfu_manga_{l}", [omb, (omb + cot) / 2, cot, (cot + fim) / 2, fim],
                                  [0.066, 0.064, 0.072, 0.11, 0.15], 0.20, jade))
    for o in pecas:
        if o.name.startswith(("hanfu_manga", "hanfu_blusa")):
            import costura
            costura.normais_lisas(o, mistura=1.0, repeticoes=60 if "blusa" in o.name else 25)

    mangas = []
    if simular:
        import costura
        saia = costura.saia_franzida("hanfu_saia", (cx, cy), raio_cint, raio_cint * ach, cint + 0.005, 0.03)
        saia.data.materials.append(seda); saia.data.materials.append(barra_m)
        nz_s = len(saia.data.polygons) // 72
        for p in saia.data.polygons:                         # barra clara nas 2 últimas fileiras
            if p.index // 72 >= nz_s - 2:
                p.material_index = 1
        costura.colisor(corpo); costura.chao(0.0)
        costura.tecido(saia, massa=0.25, tensao=40, dobra=25.0)
        costura.simular([saia], quadros=70)
        costura.tirar_de_dentro(saia, [o for o in pecas if o.name.startswith("hanfu_manga")], (cx, cy))
        for o in [saia]:
            costura.anime_ficar(o)
            o.modifiers.new("espessura", "SOLIDIFY").thickness = 0.004
            o.modifiers.new("suave", "SUBSURF").levels = 1
        pecas.append(saia)
    else:
        saia = _lathe("hanfu_saia", perfil, pregas=0.035, n_pregas=40, achatar=ach, centro=(cx, cy))
        saia.data.materials.append(seda)
        s = saia.modifiers.new("espessura", "SOLIDIFY"); s.thickness = 0.005
        saia.modifiers.new("suave", "SUBSURF").levels = 1
        pecas.append(saia)
        barra = _lathe("hanfu_gola_barra", [(raio_cint * 1.78 * 1.04, 0.075), (raio_cint * 1.95 * 1.04, 0.0)], achatar=ach, centro=(cx, cy))
        barra.data.materials.append(barra_m)
        barra.modifiers.new("suave", "SUBSURF").levels = 1
        pecas.append(barra)


    # --- faixa fina na cintura + laço com duas alças e fitas longas caindo
    f = _lathe("hanfu_faixa", [(raio_cint * 1.09, cint - 0.022), (raio_cint * 1.09, cint + 0.012)], segs=72, achatar=ach, centro=(cx, cy))
    f.data.materials.append(faixa_m); pecas.append(f)
    fita = _mat("hanfu_fita", (0.85, 0.3, 0.35), rug=.35, sheen=.5)
    K = Vector((cx + 0.012, cy - raio_cint * ach * 1.09 - 0.012, cint - 0.008))
    eixoK = Vector((cx, cy + 0.2, cint))
    for sg in (1, -1):
        laco = [K, K + Vector((sg * 0.035, -0.012, 0.03)), K + Vector((sg * 0.075, -0.008, 0.012)),
                K + Vector((sg * 0.07, -0.006, -0.018)), K + Vector((sg * 0.03, -0.01, -0.012)), K]
        pecas.append(faixa(f"hanfu_laco_{sg}", laco, [0.008, 0.016, 0.02, 0.016, 0.01, 0.008], 0.003, fita, eixoK,
                           horizontal=True, contorno=0.5))
        cauda = [K, K + Vector((sg * 0.02, -0.02, -0.12)), K + Vector((sg * 0.012, -0.045, -0.3)),
                 K + Vector((sg * 0.04, -0.07, -0.5)), K + Vector((sg * 0.03, -0.09, -0.66))]
        pecas.append(faixa(f"hanfu_fita_{sg}", cauda, [0.01, 0.016, 0.018, 0.017, 0.004], 0.003, fita, eixoK,
                           horizontal=True, contorno=0.5))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.012, location=K, segments=16, ring_count=8)
    no = bpy.context.object; no.name = "hanfu_no"; no.scale = (1, 0.6, 1); no.data.materials.append(fita); pecas.append(no)

    # --- gola cruzada (jiaoling): duas faixas claras do pescoço até a faixa da cintura, lado esquerdo por cima
    gola = _mat("hanfu_gola", (0.98, 0.92, 0.82), rug=.4, sheen=.4)
    def sup(a, z, folga):
        i = min(range(NZ), key=lambda i: abs(zs[i] - z)); k = int((a + math.pi) / (2 * math.pi) * NA) % NA
        r = aneis[i][k] + folga
        return Vector((cx + math.cos(a) * r, cy + math.sin(a) * r, z))
    meio = math.pi / 2
    for sg, folga in ((-1, 0.006), (1, 0.011)):                 # o lado +x passa por cima
        angs = [(1.25, pesc + 0.012), (0.55, pesc + 0.004), (-0.55, pesc - 0.035), (-1.2, (pesc + cint) / 2 + 0.03),
                (-1.57 - 0.35, cint + 0.03), (-1.57 - 0.6, cint + 0.005)]
        pts = [sup(a if sg == 1 else math.pi - a, z, folga) for a, z in angs]
        pecas.append(faixa(f"hanfu_gola_{sg}", pts, [0.016, 0.02, 0.022, 0.022, 0.02, 0.016], 0.004, gola,
                           Vector((cx, cy, cint)), horizontal=True, contorno=0.5))

    # --- pibo: xale de seda leve, apoiado nos cotovelos e passando pelas costas, pontas caindo
    pibo = _mat("hanfu_pibo", (0.6, 0.5, 0.85), rug=.3, sheen=.7)
    lados = []
    for l, sg in (("L", 1), ("R", -1)):
        cot = _osso(rig, f"lowerarm01.{l}"); omb = _osso(rig, f"upperarm01.{l}")
        lados.append([Vector((cot.x + sg * 0.13, cot.y - 0.03, 0.32)), Vector((cot.x + sg * 0.12, cot.y - 0.06, cot.z - 0.28)),
                      Vector((cot.x + sg * 0.095, cot.y - 0.02, cot.z + 0.01)), Vector((omb.x + sg * 0.07, cy + 0.08, omb.z - 0.13)),
                      Vector((cx + sg * 0.1, cy + 0.17, omb.z - 0.2))])
    caminho = lados[0] + [Vector((cx, cy + 0.19, lados[0][-1].z - 0.02))] + lados[1][::-1]
    larg = [0.008, 0.05, 0.06, 0.065, 0.07, 0.07, 0.07, 0.065, 0.06, 0.05, 0.008]
    pecas.append(faixa("hanfu_pibo", caminho, larg, 0.003, pibo, Vector((cx, cy, cint)), n=90, horizontal=True, contorno=0.5))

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
