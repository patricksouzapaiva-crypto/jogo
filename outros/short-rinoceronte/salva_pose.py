# CORTA=salva python -I cena.py 3 0 /tmp : guarda o bicho parado, com o chifre da frente já cortado em duas peças, para a cena técnica V
import bmesh,json
arm=next(o for o in bpy.data.objects if o.type=='ARMATURE' and any(m_.type=='ARMATURE' and m_.object==o for m_ in rin.modifiers))
def forma():
    dg=bpy.context.evaluated_depsgraph_get();e_=rin.evaluated_get(dg);x=e_.to_mesh();a=np.empty(len(x.vertices)*3,'f');x.vertices.foreach_get('co',a);e_.to_mesh_clear();a=a.reshape(-1,3);M=np.array(rin.matrix_world);return a@M[:3,:3].T+M[:3,3]
BF=28;pal=[b.name for b in arm.pose.bones if 'Lid' in b.name];Q0={};mx=(0,0);s.frame_set(BF)
for b in arm.pose.bones:Q0[b.name]=(b.location.copy(),b.rotation_quaternion.copy())
for f_ in range(0,NF,2):
    s.frame_set(f_);d_=sum(Q0[n_][1].rotation_difference(arm.pose.bones[n_].rotation_quaternion).angle for n_ in pal)
    if d_>mx[0]:mx=(d_,f_)
s.frame_set(mx[1]);QP={n_:(arm.pose.bones[n_].location.copy(),arm.pose.bones[n_].rotation_quaternion.copy()) for n_ in pal};s.frame_set(BF);arm.animation_data.action=None
def poe_(giros={},pisca=False):
    for b in arm.pose.bones:
        l_,q_=QP[b.name] if pisca and b.name in QP else Q0[b.name];e_=next((v for k_,v in giros.items() if b.name.startswith(k_)),None);b.location=l_
        b.rotation_quaternion=q_ if e_ is None else q_@Quat((1,0,0),math.radians(e_[0]))@Quat((0,1,0),math.radians(e_[1]))@Quat((0,0,1),math.radians(e_[2]))
    bpy.context.view_layer.update();return forma()
P0=poe_();DEL={'pisca':poe_(pisca=True)-P0,'orelhaL':poe_({'L_Ear1':(22,26,0)})-P0,'orelhaR':poe_({'R_Ear1':(22,-26,0)})-P0,'gx':poe_({'Head':(2,0,0)})-P0,'gy':poe_({'Head':(0,2,0)})-P0,'gz':poe_({'Head':(0,0,2)})-P0};poe_();print('piscada no quadro',mx,{k_:round(float(np.abs(v).max()),3) for k_,v in DEL.items()})
dg=bpy.context.evaluated_depsgraph_get();ev=rin.evaluated_get(dg);me=bpy.data.meshes.new_from_object(ev,preserve_all_data_layers=True,depsgraph=dg);me.transform(rin.matrix_world);n=len(me.vertices)
at=np.empty(n,'f');me.attributes['chifre'].data.foreach_get('value',at);P=np.empty(n*3,'f');me.vertices.foreach_get('co',P);P=P.reshape(-1,3);PL=np.empty(n*3,'f');rin.data.vertices.foreach_get('co',PL);PL=PL.reshape(-1,3)
fr=np.array(RUMO);h=P[at>.5];a=h@fr;fre=h[a>np.median(a)];topo=fre[fre[:,2].argmax()]
# chifre da frente: agrupa por ligação na malha
E=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',E);E=E.reshape(-1,2);ok=at>.5
from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
m_=ok[E[:,0]]&ok[E[:,1]];_,lab=cc(coo_matrix((np.ones(m_.sum()),(E[m_,0],E[m_,1])),shape=(n,n)),False);gs=[np.nonzero((lab==l)&ok)[0] for l in np.unique(lab[ok])];gs=[g_ for g_ in gs if len(g_)>100];g_=max(gs,key=lambda q:(P[q]@fr).mean());F=P[g_];ba=F[F[:,2]<np.quantile(F[:,2],.25)].mean(0);tp=F[F[:,2].argmax()]
ei=V((tp-ba).tolist()).normalized();ei=(ei+V(fr.tolist())*.25).normalized();co=V((ba+.24*(tp-ba)).tolist());dentro=set(g_.tolist())
print('chifres',[len(q) for q in gs],'base',ba,'ponta',tp)
mk=np.zeros(n,'f');mk[g_]=1;me.attributes.new('frente','FLOAT','POINT').data.foreach_set('value',mk);[me.attributes.new(k_,'FLOAT_VECTOR','POINT').data.foreach_set('vector',v.astype('f').ravel()) for k_,v in DEL.items()];bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();fs=[f_ for f_ in bm.faces if all(v.index in dentro for v in f_.verts)];ge=list({v for f_ in fs for v in f_.verts}|{e for f_ in fs for e in f_.edges}|set(fs));r_=bmesh.ops.bisect_plane(bm,geom=ge,plane_co=co,plane_no=ei,clear_outer=False,clear_inner=False)
corte=[x for x in r_['geom_cut'] if isinstance(x,bmesh.types.BMVert)];rq=(ei.to_track_quat('Z','Y')).inverted();lc=np.array([(rq@(v.co-co))[:] for v in corte]);co=co+ei.to_track_quat('Z','Y')@V((lc[:,:2].max(0)+lc[:,:2].min(0)).tolist()+[0])/2;raio=(np.ptp(lc[:,:2],axis=0)/2).tolist()
chf=bm.verts.layers.float.get('frente');alto=[f_ for f_ in bm.faces if (f_.calc_center_median()-co).dot(ei)>0 and (f_.calc_center_median()-co).length<1.2 and all(v[chf]>.45 for v in f_.verts)]
bmesh.ops.split(bm,geom=alto);b2=bm.copy();bm.faces.index_update()
def tira(b,manter_alto):
    b.verts.layers.float.get('frente');ch=b.verts.layers.float.get('frente');q=[f_ for f_ in b.faces if ((f_.calc_center_median()-co).dot(ei)>0 and (f_.calc_center_median()-co).length<1.2 and all(v[ch]>.45 for v in f_.verts))!=manter_alto];bmesh.ops.delete(b,geom=q,context='FACES')
    bo=[e for e in b.edges if e.is_boundary and all(abs((v.co-co).dot(ei))<2e-3 and (v.co-co).length<.4 for v in e.verts)];ce=b.verts.new(co);vs_=list({v for e in bo for v in e.verts});
    for k_ in DEL:
        ly=b.verts.layers.float_vector.get(k_);ce[ly]=sum((v[ly] for v in vs_),V())/len(vs_)
    nf=[b.faces.new((*e.verts,ce)) for e in bo];print('tampa',len(bo),len(nf))
    for x in nf:x.material_index=1;x.smooth=False
    return b
A=bpy.data.meshes.new('corpo');B=bpy.data.meshes.new('ponta')
tira(bm,False).to_mesh(A);tira(b2,True).to_mesh(B);print('peças',len(A.polygons),len(B.polygons))
for q in(A,B):
    ix=np.empty(len(q.polygons),'i');q.polygons.foreach_get('material_index',ix);q.materials.clear()
    q.materials.append(rin.data.materials[0]);q.materials.append(bpy.data.materials.get('tampa') or bpy.data.materials.new('tampa'));q.polygons.foreach_set('material_index',ix);print('faces da tampa',int((ix==1).sum()))
for i in bpy.data.images:
    if i.users and i.has_data and not i.packed_file:
        try:i.pack()
        except Exception as e:pass
bpy.data.libraries.write('/dev/shm/ob/tec/rino_pose.blend',{A,B});ca=(P[(P@fr)>np.quantile(P@fr,.80)].mean(0));json.dump({'corte':co[:],'eixo':ei[:],'raio':raio,'cabeca':ca.tolist(),'lado':[-RUMO.y,RUMO.x,0],'frente':RUMO[:]},open('/dev/shm/ob/tec/rino_pose.json','w'));print('salvo',raio,ca)
