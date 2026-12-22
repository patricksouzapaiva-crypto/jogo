import torch,torch.nn as nn,torch.nn.functional as F,numpy as np,sys,os,urllib.request
from PIL import Image
M='/dev/shm/m.pth'
if not os.path.exists(M):urllib.request.urlretrieve('https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.2.4/RealESRGAN_x4plus_anime_6B.pth',M)
class RDB(nn.Module):
    def __init__(s,n=64,g=32):
        super().__init__()
        for i in range(5): setattr(s,f'conv{i+1}',nn.Conv2d(n+i*g,g if i<4 else n,3,1,1))
    def forward(s,x):
        L=[x]
        for i in range(4): L.append(F.leaky_relu(getattr(s,f'conv{i+1}')(torch.cat(L,1)),.2))
        return s.conv5(torch.cat(L,1))*.2+x
class RR(nn.Module):
    def __init__(s): super().__init__();s.rdb1,s.rdb2,s.rdb3=RDB(),RDB(),RDB()
    def forward(s,x): return s.rdb3(s.rdb2(s.rdb1(x)))*.2+x
class Net(nn.Module):
    def __init__(s):
        super().__init__();c=lambda a,b:nn.Conv2d(a,b,3,1,1)
        s.conv_first=c(3,64);s.body=nn.Sequential(*[RR() for _ in range(6)]);s.conv_body=c(64,64);s.conv_up1=c(64,64);s.conv_up2=c(64,64);s.conv_hr=c(64,64);s.conv_last=c(64,3)
    def forward(s,x):
        f=s.conv_first(x);f=f+s.conv_body(s.body(f));l=lambda t:F.leaky_relu(t,.2)
        for u in(s.conv_up1,s.conv_up2): f=l(u(F.interpolate(f,scale_factor=2)))
        return s.conv_last(l(s.conv_hr(f)))
torch.set_num_threads(3);n=Net();n.load_state_dict(torch.load(M,map_location='cpu',weights_only=True)['params_ema']);n.eval()
for p in sys.argv[1:]:
    e,o=p.split(':');im=np.array(Image.open(f'/dev/shm/por/{e}.png').convert('RGB'));H=im.shape[0];out=[]
    for y in range(0,H,226): # fatias com sobra, para caber na memoria
        a,b=max(0,y-16),min(H,y+242);x=torch.from_numpy(im[a:b]).permute(2,0,1)[None].float()/255
        with torch.no_grad(): r=n(x)[0].clamp(0,1).permute(1,2,0).numpy()
        out.append(r[(y-a)*4:(y-a)*4+4*min(226,H-y)])
    i=Image.fromarray((np.vstack(out)*255).round().astype('uint8')).resize((1296,2288),Image.LANCZOS);i.save(f'/dev/shm/por/{o}.jpg',quality=95);print(o,flush=True)
