"""Gerador de imagem local e gratuito: FLUX.2 klein 4B (Apache 2.0) no processador, com aceleração AMX. Modelo em /dev/shm/g/k (instala.sh)
klein.py texto  pedido1.txt [pedido2.txt ...]          -> guarda o texto codificado (pedido1.pt)
klein.py imagem pedido.pt saida.png semente larg alt [ref.png ...]   (4 passos)"""
import sys,os,time,json,glob;sys.path.insert(0,'/dev/shm/g/py')
import torch;from safetensors import safe_open
K='/dev/shm/g/k/';T=torch.bfloat16;torch.set_num_threads(4);torch.set_grad_enabled(False)
def pesos(m,pasta,troca=lambda k:k,quer=lambda k:True):
    """Carrega sem duplicar a memória: os tensores apontam para o arquivo."""
    d={}
    for f in sorted(glob.glob(K+pasta+'/*.safetensors')):
        s=safe_open(f,'pt')
        for k in s.keys():
            if quer(k):
                t=s.get_tensor(k);d[troca(k)]=t if t.dtype==T or not t.is_floating_point() else t.to(T)
    print('faltando',[k for k in m.load_state_dict(d,strict=False,assign=True)[0]][:5],flush=True);return m.eval()
if sys.argv[1]=='texto':
    from transformers import AutoTokenizer,AutoConfig,AutoModel
    c=AutoConfig.from_pretrained(K+'text_encoder');c=getattr(c,'text_config',c);c.num_hidden_layers=28;c.layer_types=(getattr(c,'layer_types',None) or [])[:28] or None;c._attn_implementation='sdpa';c.dtype=T
    with torch.device('meta'):m=AutoModel.from_config(c,dtype=T)
    m=pesos(m,'text_encoder',lambda k:k.removeprefix('model.'),lambda k:k!='lm_head.weight' and not any(f'layers.{i}.' in k for i in range(28,36)))
    m.rotary_emb=type(m.rotary_emb)(config=c);tk=AutoTokenizer.from_pretrained(K+'tokenizer')
    for a in sys.argv[2:]:
        t=time.time();x=tk.apply_chat_template([{'role':'user','content':open(a).read().strip()}],tokenize=False,add_generation_prompt=True,enable_thinking=False);i=tk(x,return_tensors='pt',padding='max_length',truncation=True,max_length=512)
        h=m(input_ids=i['input_ids'],attention_mask=i['attention_mask'],output_hidden_states=True,use_cache=False).hidden_states;e=torch.stack([h[k] for k in(9,18,27)],1).permute(0,2,1,3).reshape(1,512,-1).to(T).clone();torch.save(e,a.replace('.txt','.pt'));print(a,int(i['attention_mask'].sum()),'fichas',round(time.time()-t,1),'s',flush=True)
else:
    from diffusers import Flux2KleinPipeline,Flux2Transformer2DModel,AutoencoderKLFlux2,FlowMatchEulerDiscreteScheduler;from PIL import Image
    def meta(C,p):
        with torch.device('meta'):return C.from_config(C.load_config(K+p)).to(T)
    tr=pesos(meta(Flux2Transformer2DModel,'transformer'),'transformer');va=AutoencoderKLFlux2.from_config(AutoencoderKLFlux2.load_config(K+'vae'));pesos(va,'vae');va=va.to(torch.float32);de,en=va.decode,va.encode;va.decode=lambda z,*a,**k:de(z.float(),*a,**k);va.encode=lambda z,*a,**k:en(z.float(),*a,**k)
    P=Flux2KleinPipeline(scheduler=FlowMatchEulerDiscreteScheduler.from_pretrained(K+'scheduler'),vae=va,text_encoder=None,tokenizer=None,transformer=tr,is_distilled=True);P.set_progress_bar_config(disable=True)
    J=[l.split() for l in open(sys.argv[2])] if sys.argv[1]=='lote' else [sys.argv[2:]]
    for pt,o,s,w,h,*r in J:
        t=time.time();im=P(image=[Image.open(x).convert('RGB') for x in r] or None,prompt_embeds=torch.load(pt),width=int(w),height=int(h),num_inference_steps=4,guidance_scale=1.0,generator=torch.Generator().manual_seed(int(s))).images[0];im.save(o);print(o,round(time.time()-t,1),'s',flush=True)
