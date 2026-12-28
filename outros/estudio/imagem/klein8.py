"""klein8.py lote lote.txt : o mesmo FLUX.2 klein do klein.py, com as contas em 8 bits (instrução VNNI), para processador sem AMX.
Cada ficha (linha) é escalada pelo próprio máximo antes de virar 8 bits, para não perder detalhe. Lote igual ao do klein.py.
Antes, uma vez: klein8.py compacta   (grava /dev/shm/g/k/q8-NN.safetensors, metade do tamanho; depois o transformer original pode sair da memória)"""
import sys,time,glob,gc;sys.path.insert(0,'/dev/shm/g/py')
import torch;from torch import nn;from safetensors import safe_open
K='/dev/shm/g/k/';torch.set_num_threads(4);torch.set_grad_enabled(False);torch.backends.quantized.engine='fbgemm'
MAN=('x_embedder','context_embedder','time','guidance','norm_out','proj_out','modulation')# ficam em precisão cheia (pequenas e sensíveis)
if sys.argv[1]=='compacta':
    from safetensors.torch import save_file
    d={};n=0;tam=0
    def grava():
        global d,n,tam
        save_file(d,f'{K}q8-{n:02d}.safetensors');d={};n+=1;tam=0;gc.collect()
    for f in glob.glob(K+'transformer/*.safetensors'):
        s=safe_open(f,'pt')
        for k in s.keys():
            w=s.get_tensor(k)
            if k.endswith('.weight') and w.ndim==2 and not any(q in k for q in MAN):w=w.float();e=w.abs().amax(1).clamp_min(1e-8)/127;d[k]=(w/e[:,None]).round().clamp(-127,127).to(torch.int8);d[k+'.e']=e
            else:d[k]=w.clone()
            tam+=w.numel();del w
            if tam>6e8:grava()
    grava();print(n,'partes');sys.exit()
class L8(nn.Module):
    def __init__(s,w,e,b):
        super().__init__();s.p=torch.ops.quantized.linear_prepack(torch._make_per_channel_quantized_tensor(w,e.double(),torch.zeros(len(e),dtype=torch.int64),0),None);s.b=None if b is None else b.float();s.in_features,s.out_features=w.shape[1],w.shape[0]
    def forward(s,x):
        f=x.shape;x=x.reshape(-1,f[-1]).float();m=x.abs().amax(1,keepdim=True).clamp_min(1e-8);y=torch.ops.quantized.linear_dynamic(x/m,s.p,False)*m;y=y if s.b is None else y+s.b;return y.reshape(*f[:-1],-1)
from diffusers import Flux2KleinPipeline,Flux2Transformer2DModel,AutoencoderKLFlux2,FlowMatchEulerDiscreteScheduler;from PIL import Image
t0=time.time()
with torch.device('meta'):tr=Flux2Transformer2DModel.from_config(Flux2Transformer2DModel.load_config(K+'transformer'))
A={}
for f in sorted(glob.glob(K+'q8-*.safetensors')):
    s=safe_open(f,'pt');A.update({k:s for k in s.keys()})
n=0
for nome,m in list(tr.named_modules()):
    if isinstance(m,nn.Linear) and nome+'.weight.e' in A:
        b=A[nome+'.bias'].get_tensor(nome+'.bias') if nome+'.bias' in A else None;q=L8(A[nome+'.weight'].get_tensor(nome+'.weight'),A[nome+'.weight.e'].get_tensor(nome+'.weight.e'),b);pai=tr.get_submodule(nome.rsplit('.',1)[0]);setattr(pai,nome.rsplit('.',1)[1],q) if not isinstance(pai,(nn.ModuleList,nn.Sequential)) else pai.__setitem__(int(nome.rsplit('.',1)[1]),q);n+=1
for k,p in list(tr.named_parameters()):
    pai=tr.get_submodule(k.rsplit('.',1)[0]);setattr(pai,k.rsplit('.',1)[1],nn.Parameter(A[k].get_tensor(k).float(),requires_grad=False))
del s;print('8 bits:',n,'camadas; sobrou vazio:',[k for k,p in tr.named_parameters() if p.is_meta][:3],[k for k,p in tr.named_buffers() if p.is_meta][:3],round(time.time()-t0,1),'s',flush=True)
A.clear();gc.collect();tr.eval()
va=AutoencoderKLFlux2.from_config(AutoencoderKLFlux2.load_config(K+'vae'));d={}
for f in glob.glob(K+'vae/*.safetensors'):
    s=safe_open(f,'pt');d.update({k:s.get_tensor(k).float() if s.get_tensor(k).is_floating_point() else s.get_tensor(k) for k in s.keys()})
va.load_state_dict(d,strict=False,assign=True);va.eval()
P=Flux2KleinPipeline(scheduler=FlowMatchEulerDiscreteScheduler.from_pretrained(K+'scheduler'),vae=va,text_encoder=None,tokenizer=None,transformer=tr,is_distilled=True);P.set_progress_bar_config(disable=True)
for l in open(sys.argv[2]):
    if not l.strip():continue
    pt,o,s,w,h,*r=l.split();t=time.time();im=P(image=[Image.open(x).convert('RGB') for x in r] or None,prompt_embeds=torch.load(pt).float(),width=int(w),height=int(h),num_inference_steps=4,guidance_scale=1.0,generator=torch.Generator().manual_seed(int(s))).images[0];im.save(o);print(o,round(time.time()-t,1),'s',flush=True)
