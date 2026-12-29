# Roda no Kaggle (GPU grátis): anima imagens com Wan 2.2 TI2V-5B.
# Lê pedidos.json (id do Drive, nome, prompt) e grava /kaggle/working/<nome>.mp4
import json, os, subprocess, sys, time, urllib.request
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "-U", "diffusers", "transformers", "accelerate", "ftfy", "imageio-ffmpeg"], check=True)
import torch
from diffusers import WanImageToVideoPipeline, AutoencoderKLWan
from diffusers.utils import export_to_video
from PIL import Image

NEG = ("camera movement, zoom, pan, shake, morphing, deformed face, extra limbs, melting, "
       "flicker, text, watermark, snow, modern objects, blurry, low quality, new objects appearing, "
       "objects changing shape, warping, distorted architecture, people appearing")
PED = json.loads(r"""__PEDIDOS__""")
M = "Wan-AI/Wan2.2-TI2V-5B-Diffusers"
dt = torch.float16 if torch.cuda.get_device_capability()[0] < 8 else torch.bfloat16
vae = AutoencoderKLWan.from_pretrained(M, subfolder="vae", torch_dtype=torch.float32)
pipe = WanImageToVideoPipeline.from_pretrained(M, vae=vae, torch_dtype=dt)
# T4 tem 15 GB: o texto é lido na 2ª placa, depois o leitor de texto sai e a animação roda inteira na 1ª
import gc
pipe.text_encoder.to("cuda:1")
EMB = {}
with torch.no_grad():
    for p in PED:
        pe, ne = pipe.encode_prompt(p["prompt"], negative_prompt=NEG, do_classifier_free_guidance=True, device="cuda:1")
        EMB[p["nome"]] = (pe.to("cuda:0", dt), ne.to("cuda:0", dt))
pipe.text_encoder = None
gc.collect(); torch.cuda.empty_cache()
pipe.enable_model_cpu_offload(gpu_id=0)  # animação e imagem se revezam na placa (720p não cabe junto)
pipe.vae.enable_tiling()
W, H = int(os.environ.get("W", 832)), int(os.environ.get("H", 480))
for p in PED:
    out = f"/kaggle/working/{p['nome']}.mp4"
    if os.path.exists(out): continue
    t = time.time()
    src = f"/kaggle/working/{p['nome']}.png"
    urllib.request.urlretrieve(f"https://drive.usercontent.google.com/download?id={p['id']}&export=download", src)
    w, h = p.get("w", W), p.get("h", H)
    img = Image.open(src).convert("RGB").resize((w, h), Image.LANCZOS)
    pe, ne = EMB[p["nome"]]
    v = pipe(image=img, prompt_embeds=pe, negative_prompt_embeds=ne, height=h, width=w,
             num_frames=p.get("frames", 121), guidance_scale=p.get("guia", 5.0), num_inference_steps=p.get("passos", 30)).frames[0]
    export_to_video(v, out, fps=24)
    os.remove(src)
    print("OK", p["nome"], round(time.time() - t), "s", flush=True)
print("FIM")
