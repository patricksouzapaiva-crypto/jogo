"""Amplia desenho 4x com a rede compacta do Real-ESRGAN para animação (BSD), muito mais leve que a 6B.
amplia_rapido.py a.png a4.png [b.png b4.png ...]"""
import sys,torch,numpy as np,time;from torch import nn;from PIL import Image
import torch.nn.functional as F
torch.set_grad_enabled(False);torch.set_num_threads(3)
class N(nn.Module):
    def __init__(s,f=64,k=16):
        super().__init__();c=lambda a,b:nn.Conv2d(a,b,3,1,1);l=[c(3,f),nn.PReLU(f)]
        for _ in range(k):l+=[c(f,f),nn.PReLU(f)]
        s.body=nn.ModuleList(l+[c(f,48)])
    def forward(s,x):
        y=x
        for m in s.body:y=m(y)
        return F.pixel_shuffle(y,4)+F.interpolate(x,scale_factor=4,mode='nearest')
n=N();n.load_state_dict(torch.load('/dev/shm/g/m/av3/animevideov3.pth',map_location='cpu',weights_only=True)['params']);n=n.eval().to(memory_format=torch.channels_last)
for i in range(1,len(sys.argv),2):
    t=time.time();x=torch.from_numpy(np.array(Image.open(sys.argv[i]).convert('RGB'))).permute(2,0,1)[None].float()/255;h,w=x.shape[2:];o=torch.zeros(1,3,h*4,w*4);L=256;P=20
    for y in range(0,h,L):
        for z in range(0,w,L):
            a,b=max(0,y-P),max(0,z-P);p=x[:,:,a:min(h,y+L+P),b:min(w,z+L+P)]
            with torch.autocast('cpu',torch.bfloat16):q=n(p.contiguous(memory_format=torch.channels_last)).float()
            H,W=min(L,h-y)*4,min(L,w-z)*4;o[:,:,y*4:y*4+H,z*4:z*4+W]=q[:,:,(y-a)*4:(y-a)*4+H,(z-b)*4:(z-b)*4+W]
    Image.fromarray((o[0].clamp(0,1)*255).round().byte().permute(1,2,0).numpy()).save(sys.argv[i+1]);print(sys.argv[i+1],round(time.time()-t,1),'s',flush=True)
