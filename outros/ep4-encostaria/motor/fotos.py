"""fotos.py nomes... : baixa a foto real no tamanho original, recorta (se pedido), mede a profundidade e grava /dev/shm/ep4/c/NOME.npy + .d.npy (para a câmera em profundidade)."""
import sys,os,json,io,glob,urllib.request as U,numpy as np,cv2
from PIL import Image;Image.MAX_IMAGE_PIXELS=None
F='/tmp/claude-0/outros/ep4-encostaria/fotos/';O=F+'orig/';C='/dev/shm/ep4/c/';os.makedirs(O,exist_ok=True);os.makedirs(C,exist_ok=True)
IND={x['nome']:x for a in glob.glob(F+'*/lista.json') for x in json.load(open(a))};LARG=3000
try:from recortes import RE
except ImportError:RE={}
def credito(n):
    x=IND[n];a=x['atrib'];a=a.replace('(c) ','').split(',')[0].strip() if a.startswith('(c)') else 'iNaturalist'
    return f"{a} ({x['lic'].upper().replace('-',' ',1)})"
if __name__=='__main__':
    mod=None
    for n in sys.argv[1:]:
        a=O+n+'.jpg'
        if not os.path.exists(a):open(a,'wb').write(U.urlopen(U.Request(IND[n]['orig'],headers={'User-Agent':'media-research/1.0'}),timeout=90).read())
        im=Image.open(a);from PIL import ImageOps;g=np.array(ImageOps.exif_transpose(im).convert('RGB'));h,w=g.shape[:2];x0,y0,x1,y1=RE.get(n,(0,0,1,1));g=g[int(y0*h):int(y1*h),int(x0*w):int(x1*w)]
        if g.shape[1]>LARG:g=cv2.resize(g,(LARG,round(LARG*g.shape[0]/g.shape[1])),interpolation=cv2.INTER_AREA)
        if g.shape[1]<1920:g=cv2.resize(g,(1920,round(1920*g.shape[0]/g.shape[1])),interpolation=cv2.INTER_LANCZOS4)
        np.save(C+n+'.npy',g)
        if mod is None:
            import torch;torch.set_num_threads(2);from transformers import AutoModelForDepthEstimation,AutoImageProcessor
            mod=AutoModelForDepthEstimation.from_pretrained('depth-anything/Depth-Anything-V2-Small-hf').eval();pr=AutoImageProcessor.from_pretrained('depth-anything/Depth-Anything-V2-Small-hf')
        p=Image.fromarray(g);p.thumbnail((1036,1036))
        with torch.no_grad():d=mod(**pr(images=p,return_tensors='pt')).predicted_depth[0].numpy()
        d=cv2.resize(d,(g.shape[1]//3,g.shape[0]//3),interpolation=cv2.INTER_CUBIC);lo,hi=np.percentile(d,(1,99));d=np.clip((d-lo)/(hi-lo),0,1).astype(np.float32);d=cv2.GaussianBlur(cv2.dilate(d,np.ones((9,9))),(0,0),5);np.save(C+n+'.d.npy',d)
        cv2.imwrite(f'/dev/shm/ep4/s/F_{n}.jpg',cv2.resize(g,(900,round(900*g.shape[0]/g.shape[1])),interpolation=cv2.INTER_AREA)[:,:,::-1]);print(n,g.shape,credito(n),flush=True)
