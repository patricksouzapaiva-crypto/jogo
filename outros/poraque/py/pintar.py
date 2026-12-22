import torch,sys,time
from diffusers import StableDiffusionPipeline,LCMScheduler
from huggingface_hub import snapshot_download
d=snapshot_download('Lykon/dreamshaper-8-lcm',allow_patterns=['*.json','*.txt','text_encoder/model.safetensors','unet/diffusion_pytorch_model.safetensors','vae/diffusion_pytorch_model.safetensors'],cache_dir='/dev/shm/hf')
p=StableDiffusionPipeline.from_pretrained(d,torch_dtype=torch.float32,safety_checker=None,feature_extractor=None,requires_safety_checker=False);p.scheduler=LCMScheduler.from_config(p.scheduler.config)
p.set_progress_bar_config(disable=True);torch.set_num_threads(4)
NEG='text, watermark, signature, people, person, animal, fish, creature, character, house, blurry, photo, lowres, coral'
T={'ar':'hand painted illustration, flooded amazon rainforest at dawn seen from the water level, giant trees with hanging vines, soft golden mist, still dark green river water in the lower half with reflections, painterly brushwork, atmospheric haze, depth layers, cinematic, detailed','rio':'hand painted illustration, underwater view of a flooded amazon rainforest river, deep green and teal water, light rays from the bright surface above, big submerged tree roots on both sides, sunken branches, dark river bed with fallen leaves, empty open water in the center, painterly brushwork, atmospheric haze, depth layers, cinematic, detailed',
'escuro':'hand painted illustration, underwater amazon river at dusk, dark teal and amber water, giant twisted tree roots framing left and right, soft golden light shafts from above, leaf litter on the river bed, empty open water in the center, painterly brushwork, atmospheric haze, depth layers, moody, cinematic, detailed'}
for k in sys.argv[1].split(','):
  for s in map(int,sys.argv[2].split(',')):
    t=time.time();im=p(T[k],negative_prompt=NEG,width=512,height=904,num_inference_steps=7,guidance_scale=1.8,generator=torch.Generator().manual_seed(s)).images[0]
    im.save(f'/dev/shm/por/{k}_{s}.png');print(k,s,round(time.time()-t),'s',flush=True)
