import torch,sys,time
from diffusers import StableDiffusionPipeline,LCMScheduler
from huggingface_hub import snapshot_download
d=snapshot_download('Lykon/dreamshaper-8-lcm',allow_patterns=['*.json','*.txt','text_encoder/model.safetensors','unet/diffusion_pytorch_model.safetensors','vae/diffusion_pytorch_model.safetensors'],cache_dir='/dev/shm/hf')
p=StableDiffusionPipeline.from_pretrained(d,torch_dtype=torch.float32,safety_checker=None,feature_extractor=None,requires_safety_checker=False);p.scheduler=LCMScheduler.from_config(p.scheduler.config)
p.set_progress_bar_config(disable=True);torch.set_num_threads(4)
NEG='text, watermark, signature, people, person, diver, creature, character, turtle, shark, big fish, lobster, house, blurry, photo, lowres, frame, border'
C=', hand painted illustration, painterly brushwork, atmospheric haze, depth layers, cinematic lighting, rich detail'
T={'recife':'underwater coral reef, colorful corals framing left and right, pale sand floor in the lower third, turquoise blue open water in the center, sun rays from the surface above, sea fans, rocks'+C,
'toca':'underwater coral reef at golden hour, close to the pale sandy sea floor with scattered shells and coral rubble, orange and purple corals on both sides, deep blue open water in the center with light shafts'+C,
'fundo':'deep blue underwater reef at dusk, dark silhouettes of corals and sea fans framing left and right, violet and teal water, soft light shafts, sandy bottom'+C}
for k in sys.argv[1].split(','):
  for s in map(int,sys.argv[2].split(',')):
    t=time.time();im=p(T[k],negative_prompt=NEG,width=512,height=904,num_inference_steps=7,guidance_scale=1.8,generator=torch.Generator().manual_seed(s)).images[0]
    im.save(f'/dev/shm/tam/{k}_{s}.png');print(k,s,round(time.time()-t),'s',flush=True)
