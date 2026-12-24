"""Amplia desenho 4x com traço nítido (Real-ESRGAN anime 6B, BSD). amplia.py entrada.png saida.png"""
import sys,torch,numpy as np,time;from torch import nn;from PIL import Image
import torch.nn.functional as F
torch.set_grad_enabled(False);torch.set_num_threads(4);A=lambda x:F.leaky_relu(x,.2);C=lambda a,b:nn.Conv2d(a,b,3,1,1)
class D(nn.Module):
    def __init__(s):
        super().__init__()
        for i in range(5):setattr(s,f'conv{i+1}',C(64+32*i,32 if i<4 else 64))
    def forward(s,x):
        y=[x]
        for i in range(4):y.append(A(getattr(s,f'conv{i+1}')(torch.cat(y,1))))
        return s.conv5(torch.cat(y,1))*.2+x
class R(nn.Module):
    def __init__(s):super().__init__();s.rdb1,s.rdb2,s.rdb3=D(),D(),D()
    def forward(s,x):return s.rdb3(s.rdb2(s.rdb1(x)))*.2+x
class N(nn.Module):
    def __init__(s):super().__init__();s.conv_first=C(3,64);s.body=nn.Sequential(*[R() for _ in range(6)]);s.conv_body,s.conv_up1,s.conv_up2,s.conv_hr=[C(64,64) for _ in range(4)];s.conv_last=C(64,3)
    def forward(s,x):
        f=s.conv_first(x);f=f+s.conv_body(s.body(f));u=lambda z:F.interpolate(z,scale_factor=2,mode='nearest');f=A(s.conv_up1(u(f)));f=A(s.conv_up2(u(f)));return s.conv_last(A(s.conv_hr(f)))
n=N();n.load_state_dict(torch.load('/dev/shm/g/m/anime6b.pth',weights_only=True)['params_ema']);n=n.eval().to(memory_format=torch.channels_last);t=time.time()
x=torch.from_numpy(np.array(Image.open(sys.argv[1]).convert('RGB'))).permute(2,0,1)[None].float()/255;h,w=x.shape[2:];o=torch.zeros(1,3,h*4,w*4);L=256;P=16
for y in range(0,h,L):
    for z in range(0,w,L):
        a,b=max(0,y-P),max(0,z-P);p=x[:,:,a:min(h,y+L+P),b:min(w,z+L+P)]
        with torch.autocast('cpu',torch.bfloat16):q=n(p).float()
        H,W=min(L,h-y)*4,min(L,w-z)*4;o[:,:,y*4:y*4+H,z*4:z*4+W]=q[:,:,(y-a)*4:(y-a)*4+H,(z-b)*4:(z-b)*4+W]
Image.fromarray((o[0].clamp(0,1)*255).round().byte().permute(1,2,0).numpy()).save(sys.argv[2]);print(sys.argv[2],round(time.time()-t,1),'s')
