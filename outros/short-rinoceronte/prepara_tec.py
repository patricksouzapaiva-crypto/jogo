"""Uma vez só: junta e alivia os crânios, separa os chifres do rinoceronte em peça própria. uso: python -I prepara_tec.py -> /dev/shm/ob/tec/pecas.blend"""
import bpy,numpy as np,bmesh
from mathutils import Vector as V
D='/dev/shm/ob/tec/';sai=set()
def junta(arq,alvo,nome):
    bpy.ops.object.select_all(action='DESELECT');an=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=arq);ms=[o for o in bpy.data.objects if o not in an and o.type=='MESH']
    bpy.ops.object.select_all(action='DESELECT')
    for o in ms:o.select_set(True)
    bpy.context.view_layer.objects.active=ms[0]
    if len(ms)>1:bpy.ops.object.join()
    o=ms[0];M=o.matrix_world.copy();o.parent=None;o.data.transform(M);o.matrix_world.identity()
    for a in('custom_normal','sharp_face'):
        if o.data.attributes.get(a):o.data.attributes.remove(o.data.attributes[a])
    w=o.modifiers.new('w','WELD');w.merge_threshold=1e-4*max(o.dimensions);bpy.ops.object.modifier_apply(modifier='w')
    if len(o.data.polygons)>alvo:d=o.modifiers.new('d','DECIMATE');d.ratio=alvo/len(o.data.polygons);bpy.ops.object.modifier_apply(modifier='d')
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));o.data.name=nome;P=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',P);P=P.reshape(-1,3);c=(P.min(0)+P.max(0))/2;e=1/np.ptp(P,axis=0).max();o.data.transform(__import__('mathutils').Matrix.Scale(e,4)@__import__('mathutils').Matrix.Translation(-V(c)));print(nome,len(o.data.vertices),len(o.data.polygons),flush=True);sai.add(o.data);return o
bpy.ops.wm.read_factory_settings(use_empty=True)
junta(D+'cranio-rino.glb',260000,'cranio_rino');junta(D+'cranio-boi.glb',260000,'cranio_boi');junta(D+'mao.glb',90000,'mao')
for im in bpy.data.images:im.pack()
bpy.data.libraries.write(D+'pecas.blend',sai)
