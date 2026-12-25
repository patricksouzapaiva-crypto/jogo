"""Acerto dos recortes: canto sujo do amblipígio, mariposa simétrica (a asa direita da foto está rasgada) e o quadro do lóris com a cor corrigida."""
import numpy as np,cv2
C='/dev/shm/ep4/c/';q=np.load(C+'amrec.rgba.npy').copy();h,w=q.shape[:2];q[:int(.05*h),:int(.06*w),3]=0;np.save(C+'amrec.rgba.npy',q)
q=np.load(C+'marrec.rgba.npy').copy();h,w=q.shape[:2];m=w//2;q[:,w-m:]=q[:,:m][:,::-1];np.save(C+'marrec.rgba.npy',q)
c=cv2.VideoCapture('/dev/shm/ep4/v/lo_rosto2.mp4');c.set(0,5000);f=c.read()[1][...,::-1].astype(np.float32);f=(f*np.float32([1.45,1.5,1.95])+4).clip(0,255).astype(np.uint8);np.save(C+'loris_r.npy',f);cv2.imwrite('/dev/shm/ep4/s/loris_r.jpg',f[...,::-1]);np.save(C+'loris_r.d.npy',np.full((360,640),.5,np.float32))
