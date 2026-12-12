"""Cena-teste "arte por código" no nível máximo: Xi Shi à beira do lago ao entardecer.

Tudo é construído por código dentro do Blender (bpy): nenhuma imagem pronta, nenhuma IA.
O salto de qualidade vem de usar um renderizador de luz de verdade (Cycles):
- céu físico com sol baixo, névoa volumétrica (perspectiva atmosférica) e raios de luz
- água com reflexo e ondas, bambuzal procedural, montanhas em camadas
- lanternas que realmente iluminam, vagalumes, profundidade de campo
- acabamento de pintura: filtro Kuwahara (pinceladas), linhas de contorno (Freestyle), grão

uso: python3 xishi_lago.py saida.png [--escala=50] [--amostras=64]
"""
import math, random, sys
import bpy
from mathutils import Vector

def arg(n, p):
    return next((type(p)(a.split("=", 1)[1]) for a in sys.argv if a.startswith(f"--{n}=")), p)

SAIDA = sys.argv[1]
rng = random.Random(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ------------------------------------------------------------------ materiais
def mat(nome, cor, rug=0.6, emis=None, forca=0.0, metal=0.0, transm=0.0, sss=0.0):
    m = bpy.data.materials.new(nome); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*cor, 1)
    b.inputs["Roughness"].default_value = rug
    b.inputs["Metallic"].default_value = metal
    b.inputs["Transmission Weight"].default_value = transm
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
    if emis:
        b.inputs["Emission Color"].default_value = (*emis, 1)
        b.inputs["Emission Strength"].default_value = forca
    return m

def com_ruido(m, escala=8.0, var=0.25):
    """quebra a cor chapada com variação de pincel."""
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    base = b.inputs["Base Color"].default_value[:]
    tx = nt.nodes.new("ShaderNodeTexNoise"); tx.inputs["Scale"].default_value = escala
    tx.inputs["Detail"].default_value = 6
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"
    mix.inputs[6].default_value = [c * (1 - var) for c in base[:3]] + [1]
    mix.inputs[7].default_value = [min(1, c * (1 + var)) for c in base[:3]] + [1]
    nt.links.new(tx.outputs["Fac"], mix.inputs["Factor"])
    nt.links.new(mix.outputs[2], b.inputs["Base Color"])
    return m

def obj(o, m):
    o.data.materials.append(m); return o

def suave(o):
    for p in o.data.polygons:
        p.use_smooth = True
    return o

# ------------------------------------------------------------------ céu e névoa
ROT_SOL = arg("sol", 0.0)
w = bpy.data.worlds.new("mundo"); sc.world = w; w.use_nodes = True
nt = w.node_tree
ceu = nt.nodes.new("ShaderNodeTexSky")
ceu.sky_type = "MULTIPLE_SCATTERING"
ceu.sun_elevation = math.radians(3.0); ceu.sun_rotation = math.radians(ROT_SOL)
ceu.altitude = 400; ceu.air_density = 2.2; ceu.aerosol_density = 4.0
bg = nt.nodes["Background"]; bg.inputs["Strength"].default_value = 0.7
nt.links.new(ceu.outputs["Color"], bg.inputs["Color"])
# névoa volumétrica numa caixa grande: perspectiva atmosférica e raios de sol
bpy.ops.mesh.primitive_cube_add(location=(0, 80, 20)); nev = bpy.context.object
nev.scale = (260, 100, 22)
mn = bpy.data.materials.new("nevoa"); mn.use_nodes = True
mn.node_tree.nodes.remove(mn.node_tree.nodes["Principled BSDF"])
vol = mn.node_tree.nodes.new("ShaderNodeVolumePrincipled")
vol.inputs["Density"].default_value = 0.0028
vol.inputs["Color"].default_value = (1.0, 0.80, 0.66, 1)
vol.inputs["Anisotropy"].default_value = 0.6
mn.node_tree.links.new(vol.outputs[0], mn.node_tree.nodes["Material Output"].inputs["Volume"])
nev.data.materials.append(mn)

sol = bpy.data.lights.new("sol", "SUN"); sol.energy = 5.5; sol.color = (1.0, 0.62, 0.38)
sol.angle = math.radians(1.2)
so = bpy.data.objects.new("sol", sol); sc.collection.objects.link(so)
so.rotation_euler = (math.radians(87), 0, math.radians(ROT_SOL - 90))

# ------------------------------------------------------------------ água
bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 60, 0))
agua = bpy.context.object
ma = mat("agua", (0.05, 0.09, 0.12), rug=0.04)
nta = ma.node_tree; b = nta.nodes["Principled BSDF"]
ond = nta.nodes.new("ShaderNodeTexWave"); ond.inputs["Scale"].default_value = 0.6
ond.inputs["Distortion"].default_value = 6; ond.wave_profile = "SIN"
ond.bands_direction = "X"
rui = nta.nodes.new("ShaderNodeTexNoise"); rui.inputs["Scale"].default_value = 3
bm = nta.nodes.new("ShaderNodeBump"); bm.inputs["Strength"].default_value = 0.12
mx = nta.nodes.new("ShaderNodeMath"); mx.operation = "ADD"
nta.links.new(ond.outputs["Fac"], mx.inputs[0]); nta.links.new(rui.outputs["Fac"], mx.inputs[1])
nta.links.new(mx.outputs[0], bm.inputs["Height"]); nta.links.new(bm.outputs[0], b.inputs["Normal"])
obj(agua, ma)

# ------------------------------------------------------------------ montanhas em camadas
def montanha(dist, alt, largura, cor, semente):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=160, y_subdivisions=30, size=1, location=(0, dist, 0))
    o = bpy.context.object
    o.scale = (largura, largura * 0.25, 1)
    bpy.ops.object.transform_apply(scale=True)
    r = random.Random(semente)
    fases = [r.uniform(0, 6.28) for _ in range(5)]
    for v in o.data.vertices:
        x, y = v.co.x / largura, v.co.y / (largura * .25)
        h = sum(math.sin(x * (k + 1) * 9 + fases[k]) / (k + 1) ** 1.3 for k in range(5))
        h = (h * .35 + .75) * max(0, 1 - abs(y) * 1.6) * (1 - abs(x) * .4)
        v.co.z = max(0, h) * alt
    suave(o)
    obj(o, com_ruido(mat(f"mont{semente}", cor, rug=.9), 0.05, .18))


def pico(x, y, alt, larg, cor):
    """morro cárstico: torre arredondada com encosta irregular."""
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, radius=1, location=(x, y, 0))
    o = bpy.context.object
    r = random.Random(int(x * 13 + y))
    f = [r.uniform(0, 6.28) for _ in range(3)]
    for v in o.data.vertices:
        a = math.atan2(v.co.y, v.co.x)
        k = 1 + .12 * math.sin(a * 3 + f[0]) + .07 * math.sin(a * 7 + f[1]) + .05 * math.sin(v.co.z * 9 + f[2])
        v.co.x *= k; v.co.y *= k
        if v.co.z < 0:
            v.co.z *= .1
        else:
            v.co.z = v.co.z ** 0.8
            v.co.x *= (1 - v.co.z * .35); v.co.y *= (1 - v.co.z * .35)
    o.scale = (larg, larg, alt)
    bpy.ops.object.modifier_add(type="SUBSURF"); o.modifiers[-1].levels = 1
    tx = bpy.data.textures.new("rocha", "CLOUDS"); tx.noise_scale = .35; tx.noise_depth = 4
    d = o.modifiers.new("rocha", "DISPLACE"); d.texture = tx; d.strength = .22; d.mid_level = .5
    obj(suave(o), com_ruido(mat("pico", cor, rug=.9), .3, .2))

for (x, y, a, l) in ((-70, 230, 60, 20), (-30, 250, 85, 22), (10, 240, 70, 18), (55, 260, 95, 24), (95, 235, 65, 19),
                     (-48, 170, 48, 15), (-12, 185, 58, 14), (30, 175, 44, 13), (68, 160, 52, 16),
                     (-34, 120, 30, 10), (40, 115, 26, 9), (-75, 130, 36, 12)):
    pico(x, y, a, l, (0.10, 0.12, 0.09) if y < 140 else (0.17, 0.15, 0.18))

# ------------------------------------------------------------------ bambuzal
m_bambu = com_ruido(mat("bambu", (0.07, 0.17, 0.05), rug=.45), 2, .3)
m_no = mat("no", (0.10, 0.18, 0.06), rug=.5)
m_folha = mat("folha", (0.10, 0.26, 0.06), rug=.5, sss=0.25)
m_folha.node_tree.nodes["Principled BSDF"].inputs["Subsurface Radius"].default_value = (0.4, 0.8, 0.2)
bpy.ops.mesh.primitive_plane_add(size=1)
folha = bpy.context.object; folha.name = "folha_base"
folha.scale = (0.06, 0.45, 1); bpy.ops.object.transform_apply(scale=True)
for v in folha.data.vertices:
    if v.co.y > 0:
        v.co.x *= 0.15                                       # ponta afinada
obj(folha, m_folha); folha.hide_render = True; folha.hide_viewport = True

def bambu(x, y, alt, raio, incl):
    seg = rng.uniform(1.0, 1.5); z = 0.0; pai = []
    while z < alt:
        bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=raio, depth=seg * .97, location=(0, 0, z + seg / 2))
        c = bpy.context.object; obj(suave(c), m_bambu); pai.append(c)
        bpy.ops.mesh.primitive_torus_add(major_radius=raio * 1.02, minor_radius=raio * .12, location=(0, 0, z + seg))
        n = bpy.context.object; obj(n, m_no); pai.append(n)
        if z > alt * .45:                                  # folhas no alto
            for _ in range(rng.randint(3, 7)):
                f = folha.copy(); sc.collection.objects.link(f)
                f.hide_render = False
                a = rng.uniform(0, 6.28)
                f.location = (math.cos(a) * raio, math.sin(a) * raio, z + seg * rng.uniform(.6, 1))
                f.rotation_euler = (rng.uniform(.6, 1.3), rng.uniform(-.4, .4), a - 1.57)
                s = rng.uniform(.7, 1.4); f.scale = (s, s, s)
                pai.append(f)
        z += seg
    vazio = bpy.data.objects.new("bambu", None); sc.collection.objects.link(vazio)
    for o in pai:
        o.parent = vazio
    vazio.location = (x, y, -0.2)
    vazio.rotation_euler = (incl[0], incl[1], 0)

for _ in range(34):                                         # moita à direita, em profundidade
    x = rng.uniform(3.2, 9.5); y = rng.uniform(2, 14)
    bambu(x, y, rng.uniform(9, 15), rng.uniform(.07, .11), (rng.uniform(-.08, .05), rng.uniform(-.12, .02)))
for _ in range(10):                                         # algumas à esquerda, mais longe
    x = rng.uniform(-9, -5.5); y = rng.uniform(8, 18)
    bambu(x, y, rng.uniform(10, 14), rng.uniform(.07, .1), (rng.uniform(-.05, .05), rng.uniform(0, .1)))

# ------------------------------------------------------------------ deque de madeira e lanternas
m_mad = com_ruido(mat("madeira", (0.22, 0.11, 0.05), rug=.7), 30, .35)
for i in range(16):
    bpy.ops.mesh.primitive_cube_add(location=(-0.2, -0.6 + i * 0.42, 0.18))
    t = bpy.context.object; t.scale = (1.1, 0.19, 0.05); obj(t, m_mad)
for x in (-1.25, 0.85):
    for y in (-0.5, 2.6, 5.6):
        bpy.ops.mesh.primitive_cylinder_add(radius=.07, depth=1.2, location=(x, y, -0.3)); obj(bpy.context.object, m_mad)

m_lant = mat("lanterna", (0.7, 0.06, 0.03), rug=.6, emis=(0.9, 0.12, 0.03), forca=2.2)
m_poste = mat("poste", (0.06, 0.03, 0.02), rug=.6)
m_ouro = mat("ouro", (0.95, 0.62, 0.18), rug=.25, metal=.9)
for (x, y) in ((0.95, 2.6), (-1.35, 5.6), (2.4, 9.5)):
    bpy.ops.mesh.primitive_cylinder_add(radius=.035, depth=1.9, location=(x, y, 0.95)); obj(bpy.context.object, m_poste)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.15, location=(x, y, 1.72)); l = bpy.context.object
    l.scale = (1, 1, 1.2); obj(suave(l), m_lant)
    for v in l.data.vertices:                              # gomos da lanterna
        a = math.atan2(v.co.y, v.co.x); k = 1 + .05 * abs(math.sin(a * 6))
        v.co.x *= k; v.co.y *= k
    for dz in (.17, -.17):
        bpy.ops.mesh.primitive_cylinder_add(radius=.07, depth=.04, location=(x, y, 1.72 + dz)); obj(bpy.context.object, m_ouro)
    bpy.ops.mesh.primitive_cylinder_add(radius=.006, depth=.25, location=(x, y, 1.42)); obj(bpy.context.object, m_lant)  # franja
    luz = bpy.data.lights.new("lant", "POINT"); luz.energy = 25; luz.color = (1, .45, .15); luz.shadow_soft_size = .2
    lo = bpy.data.objects.new("lant", luz); lo.location = (x, y, 1.75); sc.collection.objects.link(lo)

# ------------------------------------------------------------------ Xi Shi (de costas, olhando o lago)
m_seda = com_ruido(mat("seda", (0.70, 0.07, 0.06), rug=.35, sss=.1), 14, .25)
m_ouro = mat("ouro", (0.95, 0.62, 0.18), rug=.25, metal=.9)
m_cab = mat("cabelo", (0.012, 0.010, 0.012), rug=.28)
m_pele = mat("pele", (0.85, 0.60, 0.48), rug=.5, sss=.3)
X, Y = -0.25, 4.9
bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=.46, radius2=.13, depth=1.25, location=(X, Y, .85))
v = suave(bpy.context.object); obj(v, m_seda)
for p in v.data.vertices:                                   # dobras do tecido
    a = math.atan2(p.co.y, p.co.x); f = .5 - p.co.z / 1.25
    p.co.x *= 1 + .06 * math.sin(a * 7) * f; p.co.y *= 1 + .06 * math.sin(a * 7) * f
bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=.145, depth=.38, location=(X, Y, 1.62)); obj(suave(bpy.context.object), m_seda)
bpy.ops.mesh.primitive_torus_add(major_radius=.17, minor_radius=.045, location=(X, Y, 1.42)); obj(bpy.context.object, m_ouro)
for s in (-1, 1):                                           # mangas largas caindo
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=.13, radius2=.06, depth=.7, location=(X + s * .17, Y + .02, 1.3))
    o = suave(bpy.context.object); o.rotation_euler = (0, s * .12, 0); obj(o, m_seda)
bpy.ops.mesh.primitive_cylinder_add(radius=.05, depth=.12, location=(X, Y, 1.86)); obj(bpy.context.object, m_pele)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.13, location=(X, Y, 2.02)); h = suave(bpy.context.object); h.scale = (.92, .95, 1.1); obj(h, m_cab)
bpy.ops.mesh.primitive_uv_sphere_add(radius=.09, location=(X, Y + .03, 2.18)); obj(suave(bpy.context.object), m_cab)   # coque
bpy.ops.mesh.primitive_cylinder_add(radius=.008, depth=.32, location=(X + .02, Y + .05, 2.2))
g = bpy.context.object; g.rotation_euler = (0, 1.25, .2); obj(g, m_ouro)                                               # grampo
bpy.ops.mesh.primitive_cube_add(location=(X, Y - .05, 1.42))                                                        # cabelo longo nas costas
c = bpy.context.object; c.scale = (.12, .03, .6); obj(c, m_cab)
bpy.ops.object.modifier_add(type="SUBSURF"); c.modifiers[-1].levels = 2; suave(c)

# ------------------------------------------------------------------ vagalumes e pétalas
m_vag = mat("vaga", (1, .9, .5), emis=(1, .85, .4), forca=25)
for _ in range(45):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=rng.uniform(.012, .025), location=(rng.uniform(-4, 6), rng.uniform(1.5, 12), rng.uniform(.3, 3)))
    obj(bpy.context.object, m_vag)

# faixa de seda (pibo) passando pelos braços e voando ao vento
cv = bpy.data.curves.new("faixa", "CURVE"); cv.dimensions = "3D"
sp = cv.splines.new("BEZIER"); pts = [(X - .5, Y + .25, 1.05), (X - .24, Y - .02, 1.32), (X, Y - .12, 1.5),
                                      (X + .24, Y - .02, 1.32), (X + .55, Y + .15, 1.2), (X + 1.05, Y + .4, 1.45)]
sp.bezier_points.add(len(pts) - 1)
for bp, c in zip(sp.bezier_points, pts):
    bp.co = c; bp.handle_left_type = bp.handle_right_type = "AUTO"
cv.extrude = .045; cv.twist_mode = "MINIMUM"
fo = bpy.data.objects.new("faixa", cv); sc.collection.objects.link(fo)
obj(fo, mat("faixa_m", (0.95, 0.55, 0.35), rug=.3, sss=.4, transm=.2))

# folhas de lótus e flores na água
m_lotus = com_ruido(mat("lotus", (0.06, 0.16, 0.05), rug=.35), 6, .3)
m_flor = mat("flor", (0.95, 0.55, 0.6), rug=.4, sss=.5)
for _ in range(40):
    lx, ly = rng.uniform(-6, 7), rng.uniform(1, 16)
    if -1.6 < lx < 1.2:
        continue
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=rng.uniform(.18, .4), depth=.01, location=(lx, ly, .02))
    obj(bpy.context.object, m_lotus)
    if rng.random() < .22:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.09, location=(lx + .1, ly, .1)); f = bpy.context.object
        f.scale = (1, 1, 1.4); obj(suave(f), m_flor)

# ------------------------------------------------------------------ câmera
cam = bpy.data.cameras.new("cam"); cam.lens = 32
cam.dof.use_dof = True; cam.dof.aperture_fstop = 4.0; cam.dof.focus_distance = 7.2
co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co
co.location = (0.9, -2.2, 1.35)
alvo = Vector((-0.4, 14, 3.2)); co.rotation_euler = (alvo - co.location).to_track_quat("-Z", "Y").to_euler()

# ------------------------------------------------------------------ render e acabamento de pintura
sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
sc.cycles.samples = arg("amostras", 64); sc.cycles.use_denoising = True
sc.cycles.volume_step_rate = 4; sc.cycles.max_bounces = 6
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = arg("escala", 50)
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"; sc.view_settings.exposure = -0.6
sc.render.film_transparent = False
# linhas de contorno (desenho animado)
sc.render.use_freestyle = True; sc.render.line_thickness_mode = "RELATIVE"
fs = bpy.context.view_layer.freestyle_settings
ls = fs.linesets[0] if len(fs.linesets) else fs.linesets.new("linhas")
if ls.linestyle is None:
    ls.linestyle = bpy.data.linestyles.new("tinta")
ls.linestyle.color = (0.06, 0.03, 0.04); ls.linestyle.thickness = 1.6; ls.linestyle.alpha = .75
ls.select_by_visibility = True; ls.select_silhouette = True; ls.select_border = True; ls.select_crease = False
# compositor: Kuwahara = pinceladas de pintura; brilho nas luzes
sc.use_nodes = True
cn = sc.compositing_node_group if hasattr(sc, "compositing_node_group") else None
if cn is None and hasattr(sc, "node_tree") and sc.node_tree is not None:
    cn = sc.node_tree
if cn is None:
    cn = bpy.data.node_groups.new("comp", "CompositorNodeTree"); sc.compositing_node_group = cn
for n in list(cn.nodes):
    cn.nodes.remove(n)
rl = cn.nodes.new("CompositorNodeRLayers")
kw = cn.nodes.new("CompositorNodeKuwahara")
kw.inputs["Size"].default_value = 5
gl = cn.nodes.new("CompositorNodeGlare")
gl.inputs["Type"].default_value = "Bloom"; gl.inputs["Quality"].default_value = "High"
gl.inputs["Threshold"].default_value = 0.9; gl.inputs["Strength"].default_value = 0.6; gl.inputs["Size"].default_value = 0.7
saida_n = None
for t in ("NodeGroupOutput", "CompositorNodeComposite"):
    try:
        saida_n = cn.nodes.new(t); break
    except Exception:
        pass
if saida_n.bl_idname == "NodeGroupOutput":
    cn.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
cn.links.new(rl.outputs["Image"], kw.inputs[0])
cn.links.new(kw.outputs[0], gl.inputs[0])
cn.links.new(gl.outputs[0], saida_n.inputs[0])

sc.render.filepath = SAIDA
bpy.ops.render.render(write_still=True)
print("ok", SAIDA)
