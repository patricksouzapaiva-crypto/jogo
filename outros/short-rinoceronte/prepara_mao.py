"""Uma vez só: junta a mão esculpida (Sketchfab, CC BY, Diana123456), alivia e normaliza (altura 1, dedos para cima, dorso para -y) -> tec/mao2.blend"""
import bpy,numpy as np,bmesh
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;bpy.ops.import_scene.gltf(filepath='/dev/shm/ob/tec/mao2.glb')
o=[q for q in s.objects if q.type=='MESH'];bpy.ops.object.select_all(action='DESELECT')
for q in o:q.select_set(True)
bpy.context.view_layer.objects.active=o[0];bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM');bpy.ops.object.join();o=bpy.context.view_layer.objects.active;bpy.ops.object.transform_apply()
me=o.data;P=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',P);P=P.reshape(-1,3);mn,mx=P.min(0),P.max(0);P=(P-[(mn[0]+mx[0])/2,(mn[1]+mx[1])/2,mn[2]])/(mx[2]-mn[2]);me.vertices.foreach_set('co',P.astype('f').ravel());me.update()
bm=bmesh.new();bm.from_mesh(me);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=2e-5);bm.to_mesh(me);bm.free();print('mao2 junta',len(me.vertices),len(me.polygons))
d=o.modifiers.new('d','DECIMATE');d.ratio=.45;bpy.ops.object.modifier_apply(modifier='d');me=o.data;me.name='mao2';me.materials.clear();me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
for l in list(me.uv_layers):me.uv_layers.remove(l)
P=np.empty(len(me.vertices)*3,'f');me.vertices.foreach_get('co',P);P=P.reshape(-1,3);print('mao2 leve',len(me.polygons),P.min(0).round(3),P.max(0).round(3))
bpy.data.libraries.write('/dev/shm/ob/tec/mao2.blend',{me})
