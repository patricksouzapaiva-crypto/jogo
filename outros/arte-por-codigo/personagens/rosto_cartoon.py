"""Cabeça CARTOON por código, presa ao osso "head" do esqueleto MPFB (acompanha qualquer movimento).

Esconde a cabeça realista (malha, olhos, sobrancelhas, cílios, cabelo do MakeHuman) e põe no lugar:
rosto oval com queixo fino, olhos grandes com brilho, cílios, sobrancelhas finas, boca pequena,
bochechas rosadas e cabelo em blocos (franja, massa de trás, mechas laterais, coque com grampo).
A frente do personagem é -Y.
"""
import math
import bmesh
import bpy
from mathutils import Vector, Matrix

GRUPOS_CABECA = ("head", "jaw", "eye", "oris", "levator", "orbicularis", "oculi", "risorius", "special",
                 "tongue", "temporalis")


def _mat(nome, cor, emis=False):
    m = bpy.data.materials.get(nome)
    if m:
        return m
    m = bpy.data.materials.new(nome); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*cor, 1); b.inputs["Roughness"].default_value = .6
    if emis:
        b.inputs["Emission Color"].default_value = (*cor, 1); b.inputs["Emission Strength"].default_value = 1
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


def _curva(nome, pts, espessura, mat, perfil=0.0):
    cv = bpy.data.curves.new(nome, "CURVE"); cv.dimensions = "3D"
    sp = cv.splines.new("BEZIER"); sp.bezier_points.add(len(pts) - 1)
    for bp, c in zip(sp.bezier_points, pts):
        bp.co = c; bp.handle_left_type = bp.handle_right_type = "AUTO"
    cv.bevel_depth = espessura; cv.bevel_resolution = 3; cv.use_fill_caps = True
    o = bpy.data.objects.new(nome, cv); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(mat)
    return o


def esconder_cabeca_real(corpo):
    """máscara na cabeça realista e esconde os acessórios do MakeHuman (o pescoço continua)."""
    ids = {g.index for g in corpo.vertex_groups if any(g.name.startswith(k) for k in GRUPOS_CABECA)}
    g = corpo.vertex_groups.new(name="cabeca_real")
    g.add([v.index for v in corpo.data.vertices
           if sum(e.weight for e in v.groups if e.group in ids) > 0.25], 1.0, "REPLACE")
    m = corpo.modifiers.new("cabeca_real", "MASK"); m.vertex_group = "cabeca_real"; m.invert_vertex_group = True
    corpo.modifiers.move(corpo.modifiers.find("cabeca_real"), 1)
    for o in (corpo.parent.children if corpo.parent else []):
        if any(k in o.name for k in ("high-poly", "eyebrow", "eyelash", "long0", "bob0", "short0", "ponytail", "braid")):
            o.hide_render = True; o.hide_viewport = True


def criar(rig, corpo, cor_cabelo=(0.07, 0.05, 0.10), cor_olho=(0.18, 0.12, 0.22)):
    esconder_cabeca_real(corpo)
    pb = rig.pose.bones["head"]
    base = rig.matrix_world @ pb.head
    topo = rig.matrix_world @ pb.tail
    alt = (topo - base).length                      # ~0.13 m
    C = base + (topo - base) * 0.42 + Vector((0, -0.012, 0))   # centro da cabeça
    R = alt * 0.78                                  # raio base da cabeça

    pele = _mat("cartoon_pele", (0.99, 0.84, 0.75))
    cab = _mat("cartoon_cabelo", cor_cabelo)
    olho = _mat("cartoon_olho", cor_olho)
    branco = _mat("cartoon_brilho", (1, 1, 1), emis=True)
    boca = _mat("cartoon_boca", (0.86, 0.42, 0.48))
    rosa = _mat("cartoon_bochecha", (1.0, 0.62, 0.64))
    pecas = []

    # --- rosto: oval, testa larga, queixo fino e um pouco para a frente
    h = _esfera("cartoon_cabeca", C, R, (0.88, 0.92, 1.05), pele, 64, 32)
    for v in h.data.vertices:
        z = v.co.z / R
        if z < 0:                                    # afina para o queixo
            k = 1 - 0.45 * (-z) ** 1.6
            v.co.x *= k
            v.co.y = v.co.y * (1 - 0.25 * (-z)) - 0.15 * R * (-z) ** 2 * (1 if v.co.y < 0 else 0)
    h.location = C; pecas.append(h)
    frente = C.y - R * 0.92 * 0.97                   # superfície da frente do rosto

    # --- olhos grandes, levemente separados, com brilho; cílios por cima
    for s in (1, -1):
        ex, ez = C.x + s * R * 0.36, C.z - R * 0.08
        e = _esfera(f"cartoon_olho_{s}", (ex, frente + R * 0.05, ez), R * 0.17, (0.85, 0.35, 1.15), olho, 32, 16)
        pecas.append(e)
        b1 = _esfera(f"cartoon_brilho_{s}", (ex + s * R * 0.04, frente - R * 0.01, ez + R * 0.07), R * 0.05,
                     (1, .5, 1), branco, 16, 8)
        b2 = _esfera(f"cartoon_brilho2_{s}", (ex - s * R * 0.05, frente - R * 0.005, ez - R * 0.07), R * 0.025,
                     (1, .5, 1), branco, 12, 6)
        pecas += [b1, b2]
        # cílio superior: arco grosso que sai um pouco para fora no canto
        pts = [(ex - s * R * 0.17, frente + R * 0.04, ez + R * 0.12), (ex, frente - R * 0.005, ez + R * 0.21),
               (ex + s * R * 0.19, frente + R * 0.05, ez + R * 0.15), (ex + s * R * 0.25, frente + R * 0.09, ez + R * 0.2)]
        pecas.append(_curva(f"cartoon_cilio_{s}", pts, R * 0.022, olho))
        # sobrancelha fina e alta
        pts = [(ex - s * R * 0.14, frente + R * 0.06, ez + R * 0.38), (ex + s * R * 0.02, frente + R * 0.04, ez + R * 0.43),
               (ex + s * R * 0.18, frente + R * 0.09, ez + R * 0.40)]
        pecas.append(_curva(f"cartoon_sobr_{s}", pts, R * 0.014, cab))
        # bochecha rosada
        bo = _esfera(f"cartoon_bochecha_{s}", (C.x + s * R * 0.52, frente + R * 0.2, C.z - R * 0.38), R * 0.12,
                     (1, .25, .6), rosa, 24, 12)
        pecas.append(bo)

    # --- nariz mínimo (um traço curto) e boca pequena sorrindo de leve
    pecas.append(_curva("cartoon_nariz", [(C.x + R * 0.02, frente - R * 0.01, C.z - R * 0.30),
                                          (C.x - R * 0.03, frente - R * 0.02, C.z - R * 0.36)], R * 0.012, rosa))
    pecas.append(_curva("cartoon_boca", [(C.x - R * 0.13, frente + R * 0.06, C.z - R * 0.52),
                                         (C.x, frente + R * 0.03, C.z - R * 0.565),
                                         (C.x + R * 0.13, frente + R * 0.06, C.z - R * 0.52)], R * 0.02, boca))

    # --- cabelo em blocos: capa (topo e trás), franja dividida, mechas laterais e cabelo longo nas costas
    capa = _esfera("cartoon_cabelo_capa", C + Vector((0, R * 0.06, R * 0.06)), R * 1.07, (0.95, 1.0, 1.05), cab, 64, 32)
    bm = bmesh.new(); bm.from_mesh(capa.data)
    apagar = [v for v in bm.verts if v.co.y < -R * 0.25 and v.co.z < R * 0.45]   # abre a frente (rosto)
    bmesh.ops.delete(bm, geom=apagar, context="VERTS"); bm.to_mesh(capa.data); bm.free()
    capa.location = C + Vector((0, R * 0.06, R * 0.06))
    sol = capa.modifiers.new("esp", "SOLIDIFY"); sol.thickness = R * 0.06
    pecas.append(capa)
    for s in (1, -1):                                 # franja em duas mechas curvas, partida ao meio
        pts = [(C.x + s * R * 0.03, frente + R * 0.18, C.z + R * 0.88), (C.x + s * R * 0.35, frente + R * 0.02, C.z + R * 0.62),
               (C.x + s * R * 0.68, frente + R * 0.18, C.z + R * 0.22)]
        o = _curva(f"cartoon_franja_{s}", pts, R * 0.14, cab); o.data.bevel_resolution = 4
        pecas.append(o)
        pts = [(C.x + s * R * 0.86, C.y - R * 0.15, C.z + R * 0.2), (C.x + s * R * 0.95, C.y - R * 0.25, C.z - R * 0.5),
               (C.x + s * R * 0.80, C.y - R * 0.18, C.z - R * 1.25)]
        o = _curva(f"cartoon_mecha_{s}", pts, R * 0.11, cab); pecas.append(o)
    # cabelo longo nas costas: painel grosso, largo em cima e afinando
    pts = [(C.x, C.y + R * 0.75, C.z + R * 0.2), (C.x, C.y + R * 0.95, C.z - R * 1.2),
           (C.x, C.y + R * 1.05, C.z - R * 3.0), (C.x, C.y + R * 1.0, C.z - R * 4.2)]
    o = _curva("cartoon_cabelo_longo", pts, R * 0.55, cab)
    o.data.bevel_mode = "ROUND"
    # afina para a ponta
    for i, bp in enumerate(o.data.splines[0].bezier_points):
        bp.radius = [1.0, 0.95, 0.75, 0.35][i]
    pecas.append(o)
    # coque alto com grampo dourado
    pecas.append(_esfera("cartoon_coque", C + Vector((0, R * 0.25, R * 1.12)), R * 0.48, (1.1, 0.95, 0.85), cab, 32, 16))
    ouro = _mat("ouro_grampo", (0.98, 0.80, 0.48))
    pecas.append(_curva("cartoon_grampo", [(C.x - R * 0.7, C.y + R * 0.3, C.z + R * 1.05),
                                           (C.x + R * 0.9, C.y + R * 0.2, C.z + R * 1.35)], R * 0.03, ouro))
    pecas.append(_esfera("cartoon_flor", (C.x + R * 0.95, C.y + R * 0.18, C.z + R * 1.38), R * 0.13, (1, 1, 1),
                         _mat("flor_cabelo", (0.98, 0.70, 0.76)), 16, 8))

    # tudo preso ao osso da cabeça
    for o in pecas:
        mw = o.matrix_world.copy()
        o.parent = rig; o.parent_type = "BONE"; o.parent_bone = "head"
        o.matrix_world = mw
    return pecas
