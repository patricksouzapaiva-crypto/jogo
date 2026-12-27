"""Uma vez só: árvore leve, chão em 2K e céu em meia precisão sem as antenas do morro. uso: python -I prepara.py arvore | (python3) ceu"""
import sys
PH='/dev/shm/ob/ph/'
if sys.argv[1]=='arvore':
    import bpy,numpy as np
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components as cc
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=PH+'tree_small_02/tree_small_02.gltf')
    o=next(o for o in bpy.data.objects if o.type=='MESH');me=o.data;print([(m.name,) for m in me.materials],len(me.vertices),len(me.polygons))
    nv,nl,nf=len(me.vertices),len(me.loops),len(me.polygons);co=np.empty(nv*3,'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3)
    lv=np.empty(nl,'i');me.loops.foreach_get('vertex_index',lv);mi=np.empty(nf,'i');me.polygons.foreach_get('material_index',mi);lt=np.empty(nf,'i');me.polygons.foreach_get('loop_total',lt);assert (lt==3).all();T=lv.reshape(-1,3);uv=np.empty(nl*2,'f');me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,3,2)
    n,lab=cc(coo_matrix((np.ones(nf*2),(T[:,[0,1]].ravel(),T[:,[1,2]].ravel())),shape=(nv,nv)),False);lf=lab[T[:,0]];cont=np.bincount(lf,minlength=n);print('ilhas',n)
    g=np.random.default_rng(1);nomes=[m.name for m in me.materials];iF=nomes.index('tree_small_02_leaves');folha=np.zeros(n,bool);folha[lf[mi==iF]]=True
    fica=np.where(folha,g.random(n)<.30,True);S=np.where(folha,1.7,1.0);cen=np.stack([np.bincount(lab,co[:,k],n)/np.maximum(np.bincount(lab,minlength=n),1) for k in range(3)],1);co=cen[lab]+(co-cen[lab])*S[lab][:,None]
    m=fica[lf];T,uv,mi=T[m],uv[m],mi[m];us,inv=np.unique(T,return_inverse=True);T=inv.reshape(-1,3);nm=bpy.data.meshes.new('arvore');nm.from_pydata(co[us].tolist(),[],T.tolist());nm.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.astype('f').ravel())
    for x in me.materials:nm.materials.append(x)
    nm.polygons.foreach_set('material_index',mi);nm.polygons.foreach_set('use_smooth',[True]*len(T));a=bpy.data.objects.new('arvore',nm);bpy.context.collection.objects.link(a);bpy.context.view_layer.objects.active=a
    print('sem folhas demais',len(T),'por material',np.bincount(mi));d=a.modifiers.new('d','DECIMATE');d.ratio=min(1,260000/len(T));d.delimit={'UV'} if 0 else set();dg=bpy.context.evaluated_depsgraph_get();f=bpy.data.meshes.new_from_object(a.evaluated_get(dg));f.name='arvore_leve';print('leve',len(f.polygons))
    for im in bpy.data.images:
        if im.size[0]>1024:im.scale(1024,1024)
        im.pack()
    bpy.data.libraries.write(PH+'arvore.blend',{f},compress=False)
elif sys.argv[1]=='rino':
    import bpy,time;t0=time.time()
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='/dev/shm/ob/glb/32abc12d.glb');o=bpy.data.objects['Object_87'];print(len(o.data.vertices),len(o.data.polygons))
    for m in list(o.modifiers):o.modifiers.remove(m)
    bpy.context.view_layer.objects.active=o
    w=o.modifiers.new('w','WELD');w.merge_threshold=1e-5;bpy.ops.object.modifier_apply(modifier='w')
    if o.data.attributes.get('custom_normal'):o.data.attributes.remove(o.data.attributes['custom_normal'])
    s=o.modifiers.new('s','SUBSURF');s.levels=1;s.use_limit_surface=False;s.boundary_smooth='PRESERVE_CORNERS';bpy.ops.object.modifier_apply(modifier='s')
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));me=o.data;me.name='rino_liso';me.materials.clear();print('liso',len(me.vertices),len(me.polygons),round(time.time()-t0,1),'s')
    # os dois globos oculares são peças soltas da malha: marca para ganhar brilho de olho molhado
    import numpy as np;from scipy.sparse import coo_matrix;from scipy.sparse.csgraph import connected_components as cc
    n=len(me.vertices);E=np.empty(len(me.edges)*2,'i');me.edges.foreach_get('vertices',E);E=E.reshape(-1,2);c,l=cc(coo_matrix((np.ones(len(E)),(E[:,0],E[:,1])),shape=(n,n)),False);P=np.empty(n*3,'f');me.vertices.foreach_get('co',P);P=P.reshape(-1,3);olho=np.zeros(n,'f')
    for k in range(c):
        q=np.ptp(P[l==k],axis=0)
        if q.max()<40 and q.max()/q.min()<1.3:olho[l==k]=1
    me.attributes.new('olho','FLOAT','POINT').data.foreach_set('value',olho);print('olhos',int(olho.sum()))
    x,y,z=np.abs(P[:,0]),P[:,1],P[:,2];s=lambda v,k:np.clip(v/k+.5,0,1)
    c1=s(-608+(z-254)*.30-y,14)*(z>235);c2=s(z-(350+(y+562)*.72),12)*s(-516-y,10)*(x<34)*(z>340);ch=np.maximum(c1,c2)*(1-olho)
    me.attributes.new('chifre','FLOAT','POINT').data.foreach_set('value',ch.astype('f'));print('chifre',int((ch>.5).sum()))
    bpy.data.libraries.write(PH+'rino.blend',{me})
else:
    import os;os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
    import cv2,numpy as np
    a=cv2.imread(PH+'plains.hdr',-1)
    f=lambda x:(np.clip(x*1.0/(1+x*.5),0,1)**(1/2.2)*255).astype('u1')
    if len(sys.argv)>2:cv2.imwrite('/dev/shm/ob/ant.jpg',cv2.resize(f(a[1700:2060,6250:7350]),None,fx=2,fy=2));sys.exit()
    for k in('dry_ground_rocks','gravelly_sand'):
        for n in('Diffuse','Rough','Displacement'):
            i=cv2.imread(PH+k+'/'+n+'.jpg');
            if i is not None and i.shape[0]>2048:cv2.imwrite(PH+k+'/'+n+'.jpg',cv2.resize(i,(2048,2048),interpolation=cv2.INTER_AREA),[1,95])
    for x0,x1,y0,y1 in((6700,6726,1790,1833),(6844,6868,1810,1839),(6890,6948,1780,1838)):   # antenas: céu interpolado dos lados
        e=a[y0:y1,x0-6:x0].mean(1)[:,None];d=a[y0:y1,x1:x1+6].mean(1)[:,None];k=np.linspace(0,1,x1-x0)[None,:,None];a[y0:y1,x0:x1]=e*(1-k)+d*k
    cv2.imwrite('/dev/shm/ob/ant.jpg',cv2.resize(f(a[1740:1880,6650:7000]),None,fx=5,fy=5))
    cv2.imwrite(PH+'ceu8k.hdr',a)
