"""Converte uma cena Blender pronta para o estilo CARTOON pastel (o esqueleto, as poses e os movimentos não mudam).

Técnicas usadas por quem faz animação "2D em 3D" no Blender (Blender Studio, Pierrick Picaut e outros):
1. Cel shading: a luz real (Shader to RGB, só no EEVEE) vira 2 a 3 faixas de cor chapada (ColorRamp constante).
2. Sombra colorida, nunca preta: a sombra puxa para lilás/azulado; a luz puxa para pêssego.
3. Contorno de tinta pelo "casco invertido": cópia levemente maior, com normais viradas e só o lado de trás visível.
4. Brilho de borda (rim light) chapado, para destacar o personagem do fundo.
5. Rosto com sombras limpas: as normais do rosto são copiadas de uma esfera (sem as sombras "realistas" do nariz).
6. Paleta pastel: cores menos saturadas e mais claras; céu e fundo em degradê chapado.
7. Movimento "em 2s" (12 desenhos por segundo), como animação feita à mão.
"""
import colorsys
import bpy
from mathutils import Vector

CONTORNO = (0.20, 0.13, 0.22)          # tinta: berinjela escura, mais suave que preto
SOMBRA_TINTA = (0.74, 0.68, 0.90)      # para onde a sombra puxa
LUZ_TINTA = (1.0, 0.92, 0.82)          # para onde a luz puxa
LUZ_DIR = (0.4, 0.6, -0.7)             # direção da luz do desenho (definida em cartoonizar)


# paleta pastel da cena (nome do material -> cor). O que não estiver aqui é convertido automaticamente.
PALETA = {
    "bambu": (0.56, 0.74, 0.55), "no": (0.42, 0.58, 0.45), "folha": (0.47, 0.68, 0.50),
    "madeira": (0.80, 0.62, 0.50), "poste": (0.48, 0.34, 0.33), "agua": (0.58, 0.72, 0.84),
    "lotus": (0.46, 0.66, 0.52), "flor": (0.98, 0.70, 0.76), "ouro": (0.98, 0.80, 0.48),
    "grampo": (0.98, 0.80, 0.48), "hanfu_seda": (0.92, 0.48, 0.47), "hanfu_jade": (0.56, 0.78, 0.72),
    "hanfu_forro": (0.99, 0.93, 0.84), "hanfu_pibo": (0.74, 0.66, 0.93), "hanfu_fita": (0.96, 0.62, 0.68), "hanfu_barra": (0.99, 0.93, 0.84),
    "hanfu_gola": (0.40, 0.66, 0.63), "hanfu_faixa": (0.98, 0.80, 0.48), "coque": (0.22, 0.19, 0.32),
    "pico": (0.62, 0.58, 0.74), "mont": (0.70, 0.64, 0.80),
}
CABELO = (0.22, 0.19, 0.32)   # preto de desenho animado = índigo profundo
PELE = (0.99, 0.84, 0.75)


def cor_paleta(nome_mat, nome_obj):
    n = nome_mat.lower()
    if "long0" in n or "bob0" in n or "eyebrow" in n or "eyelash" in n or "ponytail" in n or "braid" in n:
        return CABELO, True
    if "high-poly" in n or "eye" in n and "brow" not in n and "lash" not in n:
        return (0.20, 0.16, 0.28), True
    if "skin" in n or "young" in n or n.startswith("human") and "high-poly" not in n:
        return PELE, True
    for k, c in PALETA.items():
        if n.startswith(k):
            return c, True
    return None, False


def pastel(c, sat=0.55, piso=0.45):
    h, s, v = colorsys.rgb_to_hsv(*c[:3])
    s = min(1, s * sat); v = piso + (1 - piso) * v ** 0.7
    return colorsys.hsv_to_rgb(h, s, v)


def _base_do_material(m):
    """cor (ou nó de cor ligado) e alfa da Principled original."""
    if not m or not m.use_nodes:
        return (0.8, 0.8, 0.8), None, None, 0.0
    nt = m.node_tree
    b = next((n for n in nt.nodes if n.bl_idname == "ShaderNodeBsdfPrincipled"), None)
    if not b:
        return (0.8, 0.8, 0.8), None, None, 0.0
    cor = tuple(b.inputs["Base Color"].default_value[:3])
    lig = b.inputs["Base Color"].links[0].from_socket if b.inputs["Base Color"].is_linked else None
    alfa = b.inputs["Alpha"].links[0].from_socket if b.inputs["Alpha"].is_linked else None
    emis = b.inputs["Emission Strength"].default_value
    if emis > 0:
        cor = tuple(b.inputs["Emission Color"].default_value[:3])
    return cor, lig, alfa, emis


def toon(nome, cor, ligado=None, alfa=None, emis=0.0, faixas=3, rim=True, de=None, anel=False):
    """material cel shading; reaproveita texturas ligadas (ex.: olhos, cabelo) copiando o material original."""
    m = de.copy() if de is not None else bpy.data.materials.new(nome)
    m.name = nome; m.use_nodes = True
    nt = m.node_tree
    if de is None:
        nt.nodes.clear()
    else:                                   # mantém só texturas/mistura de cor; tira os shaders
        for n in list(nt.nodes):
            if n.bl_idname in ("ShaderNodeBsdfPrincipled", "ShaderNodeOutputMaterial"):
                nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    base = cor if ligado is None else None
    if emis > 0:                            # luzes (lanternas, vagalumes) continuam brilhando, chapadas
        e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*pastel(cor, .8, .6), 1)
        e.inputs["Strength"].default_value = 1.6
        nt.links.new(e.outputs[0], out.inputs[0]); return m
    # luz do desenho calculada no próprio material: N·L com a direção do sol (sem luz rebatida, sem manchas)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    dot = nt.nodes.new("ShaderNodeVectorMath"); dot.operation = "DOT_PRODUCT"
    dot.inputs[1].default_value = tuple(-c for c in LUZ_DIR)
    bw = nt.nodes.new("ShaderNodeMapRange"); bw.inputs["From Min"].default_value = -1; bw.inputs["From Max"].default_value = 1
    nt.links.new(geo.outputs["Normal"], dot.inputs[0]); nt.links.new(dot.outputs["Value"], bw.inputs["Value"])
    rampa = nt.nodes.new("ShaderNodeValToRGB"); rampa.color_ramp.interpolation = "CONSTANT"
    el = rampa.color_ramp.elements
    el[0].position = 0.0; el[0].color = (*SOMBRA_TINTA, 1)
    el[1].position = 0.40; el[1].color = (1, 1, 1, 1)
    if faixas >= 3:
        e3 = el.new(0.78); e3.color = (*LUZ_TINTA, 1)
    nt.links.new(bw.outputs[0], rampa.inputs[0])
    # cor base pastel (de valor fixo ou da textura original, desbotada)
    if ligado is not None:
        hsv = nt.nodes.new("ShaderNodeHueSaturation")
        hsv.inputs["Saturation"].default_value = 0.6; hsv.inputs["Value"].default_value = 1.35
        nt.links.new(ligado, hsv.inputs["Color"]); fonte = hsv.outputs[0]
    else:
        rgb = nt.nodes.new("ShaderNodeRGB"); rgb.outputs[0].default_value = (*cor, 1); fonte = rgb.outputs[0]
    mul = nt.nodes.new("ShaderNodeMix"); mul.data_type = "RGBA"; mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(fonte, mul.inputs[6]); nt.links.new(rampa.outputs[0], mul.inputs[7])
    final = mul.outputs[2]
    if rim:                                 # brilho de borda chapado
        lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.25
        r2 = nt.nodes.new("ShaderNodeValToRGB"); r2.color_ramp.interpolation = "CONSTANT"
        r2.color_ramp.elements[1].position = 0.75
        add = nt.nodes.new("ShaderNodeMix"); add.data_type = "RGBA"; add.blend_type = "SCREEN"
        mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = 0.22
        nt.links.new(lw.outputs["Facing"], r2.inputs[0]); nt.links.new(r2.outputs[0], mm.inputs[0])
        nt.links.new(mm.outputs[0], add.inputs["Factor"])
        nt.links.new(final, add.inputs[6]); add.inputs[7].default_value = (1, .95, .88, 1)
        final = add.outputs[2]
    if anel:                                # "anel de anjo" (tenshi no wa): faixa de brilho do cabelo de anime,
        vt = nt.nodes.new("ShaderNodeVectorTransform")    # presa à câmera, recortada em pontas de mecha
        vt.vector_type = "NORMAL"; vt.convert_from = "WORLD"; vt.convert_to = "CAMERA"
        nt.links.new(geo.outputs["Normal"], vt.inputs[0])
        sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(vt.outputs[0], sep.inputs[0])
        fx = nt.nodes.new("ShaderNodeValToRGB"); fx.color_ramp.interpolation = "CONSTANT"
        e = fx.color_ramp.elements; e[0].color = (0, 0, 0, 1); e[1].position = 0.63; e[1].color = (1, 1, 1, 1)
        e2 = e.new(0.71); e2.color = (0, 0, 0, 1)
        mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -1
        nt.links.new(sep.outputs["Y"], mr.inputs["Value"])
        tc = nt.nodes.new("ShaderNodeTexCoord")
        onda = nt.nodes.new("ShaderNodeTexWave"); onda.inputs["Scale"].default_value = 14.0
        onda.wave_profile = "SAW"; onda.bands_direction = "X"
        nt.links.new(tc.outputs["Object"], onda.inputs["Vector"])
        zz = nt.nodes.new("ShaderNodeMath"); zz.operation = "MULTIPLY_ADD"        # borda em zigue-zague
        zz.inputs[1].default_value = 0.07; zz.inputs[2].default_value = -0.035
        nt.links.new(onda.outputs["Fac"], zz.inputs[0])
        soma = nt.nodes.new("ShaderNodeMath"); soma.operation = "ADD"
        nt.links.new(mr.outputs[0], soma.inputs[0]); nt.links.new(zz.outputs[0], soma.inputs[1])
        nt.links.new(soma.outputs[0], fx.inputs[0])
        mask = fx
        mk = nt.nodes.new("ShaderNodeMath"); mk.operation = "MULTIPLY"; mk.inputs[1].default_value = 0.85
        nt.links.new(mask.outputs[0], mk.inputs[0])
        brilho = nt.nodes.new("ShaderNodeMix"); brilho.data_type = "RGBA"
        nt.links.new(mk.outputs[0], brilho.inputs["Factor"]); nt.links.new(final, brilho.inputs[6])
        brilho.inputs[7].default_value = (0.66, 0.60, 0.82, 1)
        final = brilho.outputs[2]
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Strength"].default_value = 1.0
    nt.links.new(final, em.inputs["Color"])
    if alfa is not None:                    # cabelo em mechas: mantém a transparência da textura
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
        nt.links.new(alfa, mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs[0])
    else:
        nt.links.new(em.outputs[0], out.inputs[0])
    return m


def material_contorno():
    m = bpy.data.materials.get("contorno_tinta")
    if m:
        return m
    m = bpy.data.materials.new("contorno_tinta"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*CONTORNO, 1)
    o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0])
    m.use_backface_culling = True
    return m


def contorno(o, espessura):
    """casco invertido: Solidify com normais viradas + material de tinta que só aparece por trás."""
    if o.type != "MESH" or espessura <= 0:
        return
    mc = material_contorno()
    o.data.materials.append(mc)
    s = o.modifiers.new("contorno", "SOLIDIFY")
    s.thickness = -espessura; s.offset = 1.0; s.use_flip_normals = True; s.use_rim = False
    s.material_offset = len(o.data.materials) - 1; s.material_offset_rim = len(o.data.materials) - 1
    if "head" in o.vertex_groups:            # rosto e mãos sem casco (evita manchas na boca e riscos nos dedos)
        ids = {g.index for g in o.vertex_groups if g.name.startswith(("head", "jaw", "finger", "metacarpal", "wrist", "eye", "oris", "neck"))}
        g = o.vertex_groups.new(name="sem_casco")
        g.add([v.index for v in o.data.vertices if sum(e.weight for e in v.groups if e.group in ids) > 0.2], 1.0, "REPLACE")
        s.vertex_group = "sem_casco"; s.invert_vertex_group = True; s.thickness_vertex_group = 0.0


def rosto_limpo(corpo, rig):
    """normais do rosto copiadas de uma esfera: sombras do rosto ficam simples, como num desenho."""
    if "head" not in corpo.vertex_groups:
        return
    cab = rig.matrix_world @ rig.pose.bones["head"].head
    topo = rig.matrix_world @ rig.pose.bones["head"].tail
    c = cab + (topo - cab) * 0.45 + Vector((0, -0.01, 0))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=0.12, location=c)
    esf = bpy.context.object; esf.name = "esfera_normais"; esf.hide_render = True; esf.hide_viewport = True
    esf.scale = (0.85, 0.95, 1.1)
    esf.parent = rig; esf.matrix_parent_inverse = rig.matrix_world.inverted()
    dt = corpo.modifiers.new("rosto_limpo", "DATA_TRANSFER")
    dt.object = esf; dt.use_loop_data = True; dt.data_types_loops = {"CUSTOM_NORMAL"}
    dt.vertex_group = "head"; dt.mix_factor = 0.85


def ceu_degrade(baixo=(1.0, 0.84, 0.74), meio=(0.99, 0.74, 0.78), alto=(0.66, 0.70, 0.92), ambiente=0.35):
    w = bpy.data.worlds.new("ceu_pastel"); bpy.context.scene.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position = 0.35; rp.color_ramp.elements[0].color = (*baixo, 1)
    rp.color_ramp.elements[1].position = 1.0; rp.color_ramp.elements[1].color = (*alto, 1)
    rp.color_ramp.elements.new(0.6).color = (*meio, 1)
    bg_cam = nt.nodes.new("ShaderNodeBackground")
    bg_luz = nt.nodes.new("ShaderNodeBackground"); bg_luz.inputs["Color"].default_value = (0.75, 0.72, 0.92, 1)
    bg_luz.inputs["Strength"].default_value = ambiente
    lp = nt.nodes.new("ShaderNodeLightPath"); mx = nt.nodes.new("ShaderNodeMixShader")
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(tc.outputs["Window"], sep.inputs[0]); nt.links.new(sep.outputs["Y"], rp.inputs[0])
    nt.links.new(rp.outputs[0], bg_cam.inputs["Color"])
    nt.links.new(lp.outputs["Is Camera Ray"], mx.inputs[0])
    nt.links.new(bg_luz.outputs[0], mx.inputs[1]); nt.links.new(bg_cam.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs["Surface"])


def cor_por_distancia(o, cam_pos, cor):
    """perspectiva atmosférica "pintada": quanto mais longe, mais claro e mais lilás (substitui a névoa)."""
    d = (o.matrix_world.translation - cam_pos).length
    f = max(0.0, min(0.8, (d - 20) / 220))
    alvo = (0.96, 0.82, 0.84)
    return tuple(c * (1 - f) + a * f for c, a in zip(cor, alvo))


def cartoonizar(cena, cam, espessura=0.006, personagens=(), pular=("nevoa",), linhas=True):
    for o in list(cena.objects):
        if any(o.name.startswith(p) for p in pular) or any(sl.material and sl.material.name.startswith("nevoa") for sl in o.material_slots):
            bpy.data.objects.remove(o); continue
    global LUZ_DIR
    d = (Vector((0, 12, 2)) - cam.location).normalized()
    L = (Vector((-0.55, 0, 0)) + d + Vector((0, 0, -0.6))).normalized()
    LUZ_DIR = tuple(L)
    feitos = {}
    for o in cena.objects:
        if o.type not in ("MESH", "CURVE"):
            continue
        for i, slot in enumerate(o.material_slots):
            m = slot.material
            if m is None or m.name == "contorno_tinta" or m.name.startswith("plano_"):
                continue                     # traços "plano_*": tinta chapada, ficam como estão
            chave = (m.name, o.name if o.type == "MESH" and o.name.startswith("pico") else "")
            if chave not in feitos:
                cor, lig, alfa, emis = _base_do_material(m)
                fixa, achou = cor_paleta(m.name, o.name)
                if achou and emis == 0:
                    cor, lig = fixa, None            # cor da paleta, sem textura realista
                if o.name.startswith("pico") or o.name.startswith("Grid"):
                    cor = cor_por_distancia(o, cam.location, cor)
                if achou and fixa == CABELO:
                    alfa = None
                usa_copia = lig is not None or alfa is not None
                rosto = m.name.startswith(("cartoon_pele", "cartoon_pescoco"))
                feitos[chave] = toon(f"toon_{m.name}", cor, lig, alfa, emis, de=m if usa_copia else None,
                                     rim=not o.name.startswith("pico") and not rosto, faixas=2 if rosto else 3,
                                     anel="cabelo" in m.name or m.name.startswith("coque"))
            slot.material = feitos[chave]
    for o in cena.objects:                  # contorno: mais grosso perto, nenhum no que está muito longe
        if o.type != "MESH" or o.hide_render:
            continue
        d = (o.matrix_world.translation - cam.location).length
        if d > 60 or o.name.startswith(("Plane", "esfera")) or o.get("sem_contorno"):
            continue
        if any(o.name.startswith(k) for k in ("Ico",)) or any(k in o.name for k in ("eyebrow", "eyelash", "high-poly", "long0", "fundo", "brilho", "bochecha", "flor")):
            continue
        contorno(o, espessura * (1 + d / 12) * o.get("contorno_escala", 1.0))
    for corpo, rig in personagens:
        rosto_limpo(corpo, rig)
    if personagens and linhas:
        try:
            linhas_internas(cena)
        except Exception as e:                # sem Line Art: segue só com o casco
            print("linhas_internas falhou:", e)
    cam.data.dof.use_dof = False              # desenho animado: tudo nítido
    cena.render.engine = "BLENDER_EEVEE"
    cena.eevee.taa_render_samples = 16
    cena.eevee.use_fast_gi = False             # sem luz rebatida: nada de manchas coloridas borradas
    cena.eevee.fast_gi_method = "AMBIENT_OCCLUSION_ONLY" if False else cena.eevee.fast_gi_method
    cena.eevee.use_raytracing = False
    # linha externa fina (só o contorno de fora), complementa o casco no rosto e nas bordas
    cena.render.use_freestyle = True; cena.render.line_thickness_mode = "ABSOLUTE"; cena.render.line_thickness = 1.4
    fs = bpy.context.view_layer.freestyle_settings
    ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new("linhas")
    if ls.linestyle is None:
        ls.linestyle = bpy.data.linestyles.new("tinta")
    ls.select_by_collection = False
    ls.select_silhouette = False; ls.select_border = False; ls.select_crease = False
    ls.select_external_contour = True
    ls.linestyle.color = CONTORNO; ls.linestyle.alpha = 0.9; ls.linestyle.thickness = 1.4
    cena.view_settings.view_transform = "Standard"; cena.view_settings.look = "None"
    cena.view_settings.exposure = 0
    ceu_degrade()
    fundo_degrade(cam)
    # luz principal do lado da câmera (no desenho o rosto fica iluminado; o pôr do sol vira cor do céu)
    for o in cena.objects:
        if o.type == "LIGHT" and o.data.type == "POINT":
            o.data.energy = 0.0                   # lanternas: brilho próprio, sem manchas de luz no tecido
        if o.type == "LIGHT" and o.data.type == "SUN":
            d = (Vector((0, 12, 2)) - cam.location).normalized()
            dirc = Vector((-0.55, 0, 0)) + d * 1.0 + Vector((0, 0, -0.6))
            o.rotation_euler = dirc.to_track_quat("-Z", "Y").to_euler()
            o.data.color = (1.0, 0.93, 0.85); o.data.energy = 3.0


def linhas_internas(cena, prefixos=("hanfu_", "cartoon_cabelo", "franja_", "lateral_", "costas_", "cartoon_coque"),
                    angulo=115, raio=0.001):
    """Line Art (Grease Pencil): traço fino nas dobras (crease), onde uma peça entra na outra (intersection)
    e na troca de material (ex.: barra da saia) - as "linhas internas" do desenho de anime.
    O casco invertido continua fazendo o contorno de fora."""
    import math
    col = bpy.data.collections.get("linha_arte") or bpy.data.collections.new("linha_arte")
    if col.name not in cena.collection.children:
        cena.collection.children.link(col)
    for o in cena.objects:
        if o.type == "MESH" and not o.hide_render and o.name.startswith(prefixos) and o.name not in col.objects:
            col.objects.link(o)
    bpy.ops.object.grease_pencil_add(type="LINEART_COLLECTION", location=(0, 0, 0))
    gp = bpy.context.object; gp.name = "linhas_internas"
    md = next(m for m in gp.modifiers if m.type == "LINEART")
    md.source_type = "COLLECTION"; md.source_collection = col
    md.use_contour = False; md.use_crease = True; md.use_crease_on_smooth = True
    md.crease_threshold = math.radians(angulo)
    md.use_intersection = True; md.use_material = True; md.use_loose = False
    md.radius = raio; md.opacity = 0.85
    mat = bpy.data.materials.new("tinta_linha_arte")
    bpy.data.materials.create_gpencil_data(mat)
    mat.grease_pencil.color = (*CONTORNO, 1)
    gp.data.materials.clear(); gp.data.materials.append(mat)
    md.target_material = mat
    if gp.data.layers:
        md.target_layer = gp.data.layers[0].name
    return gp


def animar_em_2s(cena):
    """interpolação em degraus a cada 2 quadros (12 desenhos/s): movimento com cara de animação à mão."""
    for o in cena.objects:
        ad = o.animation_data
        if not ad or not ad.action:
            continue
        for fc in getattr(ad.action, "fcurves", []):
            st = fc.modifiers.new("STEPPED"); st.frame_step = 2


def fundo_degrade(cam, baixo=(1.0, 0.82, 0.72), meio=(0.99, 0.74, 0.80), alto=(0.64, 0.68, 0.93)):
    """céu pintado: um painel enorme preso à câmera, lá no fundo, com degradê pastel de baixo para cima."""
    bpy.ops.mesh.primitive_plane_add(size=1)
    f = bpy.context.object; f.name = "fundo_ceu"
    dist = 900.0
    altura = 2 * dist * (cam.data.sensor_width / 2) / cam.data.lens * 1.25
    f.scale = (altura * 0.75, altura, 1)
    f.parent = cam; f.location = (0, 0, -dist); f.rotation_euler = (0, 0, 0)
    cam.data.clip_end = 2000
    m = bpy.data.materials.new("fundo_ceu"); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    rp = nt.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position = 0.30; rp.color_ramp.elements[0].color = (*baixo, 1)
    rp.color_ramp.elements[1].position = 0.95; rp.color_ramp.elements[1].color = (*alto, 1)
    rp.color_ramp.elements.new(0.55).color = (*meio, 1)
    em = nt.nodes.new("ShaderNodeEmission"); out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(tc.outputs["UV"], sep.inputs[0]); nt.links.new(sep.outputs["Y"], rp.inputs[0])
    nt.links.new(rp.outputs[0], em.inputs["Color"]); nt.links.new(em.outputs[0], out.inputs[0])
    f.data.materials.append(m)
