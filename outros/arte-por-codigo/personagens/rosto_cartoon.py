"""Cabeça CARTOON v2 por código, presa ao osso "head" do esqueleto MPFB (acompanha qualquer movimento).

Como os profissionais fazem rosto cartoon em 3D:
- o crânio é uma forma simples e lisa; os traços do rosto NÃO são esculpidos: são formas 2D
  ("decalques") desenhadas com curvas e coladas na superfície (Shrinkwrap), em camadas:
  branco do olho -> íris em degradê -> pupila -> brilhos -> cílio grosso com ponta -> cílio de baixo.
- materiais dos traços são chapados (sem luz), como tinta.
- cabelo em mechas com ponta fina (raio da curva diminuindo), divididas em franja, laterais e costas.
A frente do personagem é -Y.
"""
import math
import bmesh
import bpy
from mathutils import Vector

GRUPOS_CABECA = ("head", "jaw", "eye", "oris", "levator", "orbicularis", "oculi", "risorius", "special",
                 "tongue", "temporalis", "neck")


# ------------------------------------------------------------------ materiais
def mat_luz(nome, cor):
    """material que recebe o sombreamento cartoon (convertido depois por cartoon.py)."""
    m = bpy.data.materials.get(nome)
    if m:
        return m
    m = bpy.data.materials.new(nome); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]; b.inputs["Base Color"].default_value = (*cor, 1)
    return m


def mat_tinta(nome, cor, cor2=None):
    """traço chapado (sem luz). Com cor2: degradê vertical (cor em cima -> cor2 embaixo), como íris de anime."""
    nome = "plano_" + nome
    m = bpy.data.materials.get(nome)
    if m:
        return m
    m = bpy.data.materials.new(nome); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    em = nt.nodes.new("ShaderNodeEmission"); out = nt.nodes.new("ShaderNodeOutputMaterial")
    if cor2 is None:
        em.inputs["Color"].default_value = (*cor, 1)
    else:
        tc = nt.nodes.new("ShaderNodeTexCoord"); sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        rp = nt.nodes.new("ShaderNodeValToRGB"); rp.color_ramp.interpolation = "EASE"
        rp.color_ramp.elements[0].position = 0.25; rp.color_ramp.elements[0].color = (*cor2, 1)
        rp.color_ramp.elements[1].position = 0.85; rp.color_ramp.elements[1].color = (*cor, 1)
        nt.links.new(tc.outputs["Generated"], sep.inputs[0]); nt.links.new(sep.outputs["Z"], rp.inputs[0])
        nt.links.new(rp.outputs[0], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs[0])
    return m


def _liso(o):
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def _esfera(nome, pos, raio, escala, mat, seg=48, aneis=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=aneis, radius=raio, location=pos)
    o = bpy.context.object; o.name = nome; o.scale = escala
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    return _liso(o)


def _para_malha(o):
    """curva -> malha (assim ganha contorno de tinta e aceita Shrinkwrap)."""
    bpy.ops.object.select_all(action="DESELECT")
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.convert(target="MESH")
    return bpy.context.view_layer.objects.active


def mecha(nome, pts, raios, espessura, mat):
    """mecha de cabelo (ou fita): curva com raio variando ponto a ponto -> ponta fina."""
    cv = bpy.data.curves.new(nome, "CURVE"); cv.dimensions = "3D"
    sp = cv.splines.new("BEZIER"); sp.bezier_points.add(len(pts) - 1)
    for bp, c, r in zip(sp.bezier_points, pts, raios):
        bp.co = c; bp.radius = r; bp.handle_left_type = bp.handle_right_type = "AUTO"
    cv.bevel_depth = espessura; cv.bevel_resolution = 4; cv.use_fill_caps = True; cv.resolution_u = 16
    o = bpy.data.objects.new(nome, cv); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat)
    return _liso(_para_malha(o))


def _catmull(pts, n):
    """curva suave passando pelos pontos (Catmull-Rom), n amostras."""
    P = [Vector(p) for p in pts]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    out = []
    for i in range(n):
        u = i / (n - 1) * (len(P) - 3); k = min(int(u), len(P) - 4); t = u - k
        p0, p1, p2, p3 = P[k:k + 4]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return out


def faixa(nome, pts, larguras, espessura, mat, centro, n=40, m=10, horizontal=False, contorno=0.45):
    """mecha/fita achatada: seção elíptica com o lado largo tangente à cabeça (centro), como no desenho.
    larguras: uma por ponto de controle (a última pequena = ponta fina)."""
    C = Vector(centro)
    eixo = _catmull(pts, n)
    lg = _catmull([(w, 0, 0) for w in larguras], n)
    bm = bmesh.new(); aneis = []
    for i, p in enumerate(eixo):
        T = (eixo[min(i + 1, n - 1)] - eixo[max(i - 1, 0)]).normalized()
        Nr = p - (Vector((C.x, C.y, p.z)) if horizontal else C); Nr = (Nr - T * Nr.dot(T)).normalized()
        W = T.cross(Nr).normalized()
        w = max(lg[i].x, 0.0005); t = min(espessura, w * 0.6)
        aneis.append([bm.verts.new(p + W * math.cos(a) * w + Nr * math.sin(a) * t)
                      for a in (j * 2 * math.pi / m for j in range(m))])
    for a0, a1 in zip(aneis, aneis[1:]):
        for j in range(m):
            bm.faces.new((a0[j], a0[(j + 1) % m], a1[(j + 1) % m], a1[j]))
    bm.faces.new(aneis[0][::-1]); bm.faces.new(aneis[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(nome); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(nome, me); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat)
    o.modifiers.new("sub", "SUBSURF").levels = 1
    o["contorno_escala"] = contorno                  # linha mais fina nas mechas/fitas (sem "bolinha" na ponta)
    return _liso(o)


def decalque(nome, pts2d, centro, mat, cabeca, camada, escala=1.0, quina=False):
    """forma 2D fechada (no plano XZ, de frente para -Y), colada na superfície do rosto."""
    cv = bpy.data.curves.new(nome, "CURVE"); cv.dimensions = "2D"; cv.fill_mode = "BOTH"; cv.resolution_u = 12
    sp = cv.splines.new("BEZIER"); sp.bezier_points.add(len(pts2d) - 1); sp.use_cyclic_u = True
    for bp, (x, z) in zip(sp.bezier_points, pts2d):
        bp.co = (x * escala, z * escala, 0)
        bp.handle_left_type = bp.handle_right_type = "VECTOR" if quina else "AUTO"
    o = bpy.data.objects.new(nome, cv); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat)
    o.rotation_euler = (math.radians(90), 0, 0)          # plano XY da curva -> plano XZ (de frente)
    o.location = (centro.x, centro.y - 0.5, centro.z)      # bem à frente do rosto; projeta para trás (+Y)
    o = _para_malha(o)
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=False)
    # subdivide para acompanhar a curvatura do rosto
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    for _ in range(2):
        bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=1, use_grid_fill=True)
    bm.to_mesh(o.data); bm.free()
    sw = o.modifiers.new("colar", "SHRINKWRAP"); sw.target = cabeca
    sw.wrap_method = "PROJECT"; sw.use_project_y = True; sw.use_negative_direction = False
    sw.use_positive_direction = True; sw.offset = 0.0011 * camada
    o["sem_contorno"] = True
    return o


# ------------------------------------------------------------------ cabeça
def esconder_cabeca_real(corpo):
    ids = {g.index for g in corpo.vertex_groups if any(g.name.startswith(k) for k in GRUPOS_CABECA)}
    g = corpo.vertex_groups.new(name="cabeca_real")
    rig = corpo.parent
    z_pesc = (rig.matrix_world @ rig.data.bones["neck01"].head_local).z if rig else 9e9
    mw = corpo.matrix_world                   # tudo acima do pescoço sai (nariz/boca do rosto realista não furam)
    g.add([v.index for v in corpo.data.vertices
           if (mw @ v.co).z > z_pesc - 0.045 or sum(e.weight for e in v.groups if e.group in ids) > 0.25], 1.0, "REPLACE")
    m = corpo.modifiers.new("cabeca_real", "MASK"); m.vertex_group = "cabeca_real"; m.invert_vertex_group = True
    corpo.modifiers.move(corpo.modifiers.find("cabeca_real"), 1)
    for o in (corpo.parent.children if corpo.parent else []):
        if any(k in o.name for k in ("high-poly", "eyebrow", "eyelash", "long0", "bob0", "short0", "ponytail", "braid")):
            o.hide_render = True; o.hide_viewport = True


def criar(rig, corpo, cor_cabelo=(0.16, 0.13, 0.24), iris_alto=(0.22, 0.14, 0.30), iris_baixo=(0.62, 0.42, 0.66)):
    esconder_cabeca_real(corpo)
    pb = rig.pose.bones["head"]
    base = rig.matrix_world @ pb.head
    topo = rig.matrix_world @ pb.tail
    alt = (topo - base).length
    R = alt * 0.86
    C = base + (topo - base) * 0.42 + Vector((0, -0.012, -R * 0.12))

    pele = mat_luz("cartoon_pele", (0.99, 0.86, 0.78))
    cab = mat_luz("cartoon_cabelo", cor_cabelo)
    pecas = []

    # --- crânio liso: testa larga, bochecha cheia, queixo pequeno
    h = _esfera("cartoon_cabeca", Vector((0, 0, 0)), R, (0.86, 0.90, 1.0), pele, 96, 48)
    for v in h.data.vertices:
        z = v.co.z / R
        if z < 0.1:
            t = (0.1 - z) / 1.1
            v.co.x *= 1 - 0.42 * t ** 1.5                      # afina para o queixo
            if v.co.y < 0:
                v.co.y *= 1 - 0.18 * t                         # rosto mais plano embaixo
        if -0.45 < z < 0.05 and v.co.y < 0:                    # bochechas cheias
            v.co.x *= 1 + 0.05 * math.cos((z + 0.2) * 6)
    h.location = C; pecas.append(h)
    h["contorno_escala"] = 0.7
    bpy.context.view_layer.update()

    # --- traços do rosto (decalques em camadas); coordenadas em unidades de R
    branco = mat_tinta("olho_branco", (1.0, 0.98, 0.97))
    iris = mat_tinta("olho_iris", iris_alto, iris_baixo)
    pupila = mat_tinta("olho_pupila", (0.10, 0.06, 0.14))
    brilho = mat_tinta("olho_brilho", (1, 1, 1))
    tinta = mat_tinta("tinta_rosto", (0.18, 0.12, 0.20))
    boca_m = mat_tinta("boca", (0.80, 0.38, 0.45))
    blush = mat_tinta("blush", (1.0, 0.70, 0.72))
    risco = mat_tinta("blush_risco", (0.95, 0.52, 0.58))
    nariz_m = mat_tinta("nariz", (0.90, 0.62, 0.60))

    def D(nome, pts, cx, cz, mat, camada, s=1, k=1.0):
        pts = [(s * x * k, z * k) for x, z in pts]
        pecas.append(decalque(nome, [(x * R, z * R) for x, z in pts], Vector((C.x + cx * R, C.y, C.z + cz * R)),
                              mat, h, camada))

    for s in (1, -1):                                          # s=1: olho à esquerda da imagem? (+X)
        ex, ez = s * 0.37, -0.07
        # olho amendoado: canto de dentro mais baixo, topo achatado, canto de fora levemente caído (olhar doce)
        olho = [(-0.20, -0.03), (-0.12, 0.09), (0.03, 0.135), (0.18, 0.10), (0.25, 0.0), (0.17, -0.09), (-0.01, -0.115), (-0.14, -0.09)]
        D(f"olho_branco_{s}", olho, ex, ez, branco, 1, s, k=1.2)
        iris_pts = [(0.0, 0.13), (0.10, 0.075), (0.11, -0.03), (0.0, -0.11), (-0.11, -0.03), (-0.10, 0.075)]
        D(f"olho_iris_{s}", iris_pts, ex + s * 0.01, ez + 0.0, iris, 2, s, k=1.2)
        pup = [(0.0, 0.07), (0.05, 0.02), (0.045, -0.04), (0.0, -0.06), (-0.045, -0.04), (-0.05, 0.02)]
        D(f"olho_pupila_{s}", pup, ex + s * 0.01, ez + 0.005, pupila, 3, s, k=1.2)
        b1 = [(0.0, 0.05), (0.04, 0.0), (0.0, -0.05), (-0.04, 0.0)]
        D(f"olho_brilho_{s}", b1, ex + s * 0.05, ez + 0.06, brilho, 4, 1, k=1.2)
        b2 = [(0.0, 0.022), (0.02, 0.0), (0.0, -0.022), (-0.02, 0.0)]
        D(f"olho_brilho2_{s}", b2, ex - s * 0.05, ez - 0.06, brilho, 4, 1, k=1.2)
        # cílio superior: grosso no meio, ponta "de gatinho" no canto de fora
        # cílio superior grosso cobrindo o topo da íris (pálpebra), com ponta para fora
        cilio = [(-0.22, -0.02), (-0.14, 0.11), (0.03, 0.175), (0.20, 0.14), (0.34, 0.10), (0.27, 0.055),
                 (0.17, 0.075), (0.03, 0.105), (-0.12, 0.075)]
        D(f"cilio_{s}", cilio, ex, ez, tinta, 5, s, k=1.2)
        # cílio de baixo: risquinho no canto de fora
        baixo = [(0.05, -0.118), (0.17, -0.085), (0.235, -0.02), (0.165, -0.07), (0.05, -0.105)]
        D(f"cilio_baixo_{s}", baixo, ex, ez, tinta, 5, s, k=1.2)
        # sobrancelha fina, arqueada, mais grossa no começo
        sob = [(-0.15, 0.375), (0.0, 0.425), (0.20, 0.405), (0.0, 0.412), (-0.145, 0.36)]
        D(f"sobrancelha_{s}", sob, ex, ez, mat_tinta("sobrancelha", (0.27, 0.19, 0.31)), 2, s)
        # blush oval com três risquinhos (toque de anime)
        bl = [(0.0, 0.06), (0.11, 0.0), (0.0, -0.06), (-0.11, 0.0)]
        D(f"blush_{s}", bl, s * 0.50, -0.36, blush, 1, 1)
        for k in range(3):
            r_ = [(0.006, 0.035), (0.014, 0.033), (-0.006, -0.035), (-0.014, -0.033)]   # risco inclinado /
            pecas.append(decalque(f"blush_risco_{s}_{k}", [(x * R, z * R) for x, z in r_],
                                  Vector((C.x + (s * 0.50 + (k - 1) * 0.05) * R, C.y, C.z - 0.36 * R)), risco, h, 2, quina=True))
    # nariz: só uma sombrinha; boca: sorriso pequeno com lábio de baixo rosado
    D("nariz", [(-0.02, -0.30), (0.03, -0.33), (0.01, -0.36), (-0.03, -0.345)], 0.0, 0.0, nariz_m, 1)
    # boca: sorriso fino e pequeno (linha que afina nas pontas) + um toque rosado embaixo
    D("boca", [(-0.075, -0.515), (0.0, -0.545), (0.075, -0.515), (0.0, -0.533)], 0.0, 0.0, tinta, 3)
    D("labio", [(-0.035, -0.548), (0.0, -0.568), (0.035, -0.548), (0.0, -0.553)], 0.0, 0.0, boca_m, 2)

    # --- cabelo: capa, franja em mechas pontudas, laterais longas, massa de trás com pontas
    capa = _esfera("cartoon_cabelo_capa", Vector((0, 0, 0)), R * 1.08, (0.94, 1.0, 1.04), cab, 64, 32)
    bm = bmesh.new(); bm.from_mesh(capa.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < -R * 0.2 and v.co.z < R * 0.5], context="VERTS")
    bm.to_mesh(capa.data); bm.free()
    capa.location = C + Vector((0, R * 0.06, R * 0.05))
    capa.modifiers.new("esp", "SOLIDIFY").thickness = R * 0.05
    pecas.append(capa)
    fr = C.y - R * 0.95
    franja = [  # (x topo, x ponta, z ponta, curvatura): comprimentos e curvas variados, como desenhado à mão
        (0.02, 0.10, 0.26, 1), (0.12, 0.34, 0.30, 1), (0.22, 0.58, 0.10, 1), (0.30, 0.80, -0.22, 1),
        (-0.08, -0.22, 0.36, -1), (-0.18, -0.46, 0.20, -1), (-0.28, -0.76, -0.12, -1)]
    for i, (xt, xp, zp, sg) in enumerate(franja):
        pts = [(C.x + xt * R, fr + R * 0.35, C.z + R * 1.0), (C.x + (xt + xp) / 2 * R + sg * R * 0.08, fr + R * 0.02, C.z + R * 0.68),
               (C.x + xp * R, fr + R * 0.14, C.z + zp * R)]
        lw = R * (0.22 if i in (0, 4) else 0.18)
        pecas.append(faixa(f"franja_{i}", pts, [lw, lw * 0.85, R * 0.01], R * 0.045, cab, C))
    for s in (1, -1):                                          # laterais longas até o peito
        pts = [(C.x + s * R * 0.80, C.y - R * 0.25, C.z + R * 0.45), (C.x + s * R * 0.92, C.y - R * 0.32, C.z - R * 0.4),
               (C.x + s * R * 0.86, C.y - R * 0.30, C.z - R * 1.4), (C.x + s * R * 0.78, C.y - R * 0.2, C.z - R * 2.1)]
        pecas.append(faixa(f"lateral_{s}", pts, [R * 0.20, R * 0.19, R * 0.13, R * 0.01], R * 0.06, cab, C))
    for i, dx in enumerate((-0.45, 0.0, 0.45)):                # costas: três mechas grossas com ponta
        pts = [(C.x + dx * R, C.y + R * 0.7, C.z + R * 0.3), (C.x + dx * 1.3 * R, C.y + R * 0.95, C.z - R * 1.3),
               (C.x + dx * 1.2 * R, C.y + R * 1.0, C.z - R * 3.0), (C.x + dx * 0.9 * R, C.y + R * 0.9, C.z - R * 4.1)]
        pecas.append(faixa(f"costas_{i}", pts, [R * 0.42, R * 0.48, R * 0.34, R * 0.02], R * 0.12, cab,
                           C + Vector((0, -R * 0.6, 0))))
    # coque com grampo dourado, flor e pingente
    pecas.append(_esfera("cartoon_coque", C + Vector((0, R * 0.25, R * 1.12)), R * 0.46, (1.15, 0.95, 0.85), cab, 32, 16))
    ouro = mat_luz("ouro_grampo", (0.98, 0.82, 0.52))
    pecas.append(mecha("grampo", [(C.x - R * 0.7, C.y + R * 0.3, C.z + R * 1.05), (C.x + R * 0.95, C.y + R * 0.2, C.z + R * 1.38)],
                       [1, 1], R * 0.028, ouro))
    flor = mat_luz("flor_cabelo", (0.99, 0.72, 0.78))
    for k in range(5):                                         # flor de 5 pétalas
        a = k * 2 * math.pi / 5
        pecas.append(_esfera(f"petala_{k}", Vector((C.x + R * 0.98 + math.cos(a) * R * 0.09, C.y + R * 0.12,
                                                    C.z + R * 1.38 + math.sin(a) * R * 0.09)), R * 0.075, (1, .5, 1), flor, 16, 8))
    pecas.append(_esfera("miolo", Vector((C.x + R * 0.98, C.y + R * 0.08, C.z + R * 1.38)), R * 0.04, (1, 1, 1), ouro, 12, 6))
    pecas.append(mecha("pingente", [(C.x + R * 0.95, C.y + R * 0.15, C.z + R * 1.3), (C.x + R * 1.0, C.y + R * 0.1, C.z + R * 0.75)],
                       [1, 0.6], R * 0.011, ouro))

    # pescoço de desenho: cilindro liso que entra na cabeça e na gola
    pb_n = rig.matrix_world @ rig.pose.bones["neck01"].head
    topo_n = C + Vector((0, R * 0.12, -R * 0.45))
    eixo = topo_n - pb_n
    bpy.ops.mesh.primitive_cone_add(vertices=32, end_fill_type="NOTHING", radius1=0.062, radius2=R * 0.37,
                                    depth=eixo.length + R * 0.2,
                                        location=(pb_n + topo_n) / 2)
    pes = bpy.context.object; pes.name = "cartoon_pescoco"
    pes.rotation_mode = "QUATERNION"; pes.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(eixo.normalized())
    pes.data.materials.append(mat_luz("cartoon_pescoco", (0.96, 0.80, 0.74))); _liso(pes)
    pes["sem_contorno"] = True                 # a linha de fora (Freestyle) já desenha o pescoço
    pecas.append(pes)

    for o in pecas:                                            # tudo preso ao osso da cabeça
        mw = o.matrix_world.copy()
        o.parent = rig; o.parent_type = "BONE"; o.parent_bone = "head"
        o.matrix_world = mw
    return pecas
