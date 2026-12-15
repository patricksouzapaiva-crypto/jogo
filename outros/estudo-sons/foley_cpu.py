"""HunyuanVideo-Foley (XL) em CPU com pouca RAM, em duas etapas, para não estourar a memória.

etapa "feat": só os codificadores (SigLIP2, CLAP, Synchformer) -> salva as características de cada trecho.
etapa "gen":  só o modelo principal (mmap, sem cópia) + DAC -> gera o áudio de cada trecho/semente.
Entre as etapas os pesos que não são usados podem sair do /dev/shm (é RAM).

Uso: python foley_cpu.py feat jobs.json  |  python foley_cpu.py gen jobs.json PASSOS SEMENTES
jobs.json: [{"id": "s0", "video": "...mp4", "prompt": "..."}]
Código do modelo: github.com/Tencent-Hunyuan/HunyuanVideo-Foley (clonado em /dev/shm/hvf).
"""
import json, os, sys, time
import torch, torchaudio
from torchvision import transforms
from torchvision.transforms import v2
from transformers import AutoTokenizer, AutoModel, ClapTextModelWithProjection
from hunyuanvideo_foley.utils.config_utils import load_yaml, AttributeDict
from hunyuanvideo_foley.utils.feature_utils import feature_process
from hunyuanvideo_foley.utils.model_utils import denoise_process
from hunyuanvideo_foley.models.hifi_foley import HunyuanVideoFoley
from hunyuanvideo_foley.models.dac_vae.model.dac import DAC
from hunyuanvideo_foley.models.synchformer import Synchformer

W = "/dev/shm/w"; F = "/dev/shm/feats"; O = "/dev/shm/foley_out"
NEG = "music, speech, voice, singing, background noise, hum, rumble, vacuum, wind, glitch, distortion, crowd"
cfg = load_yaml("/dev/shm/hvf/configs/hunyuanvideo-foley-xl.yaml")
dev = torch.device("cpu")
torch.set_num_threads(4)
etapa, jobs = sys.argv[1], json.load(open(sys.argv[2]))

if etapa == "feat":
    os.makedirs(F, exist_ok=True)
    sync = Synchformer()
    sync.load_state_dict(torch.load(f"{W}/synchformer_state_dict.pth", map_location="cpu", mmap=True))
    md = AttributeDict(dict(
        siglip2_preprocess=transforms.Compose([transforms.Resize((512, 512)), transforms.ToTensor(),
                                               transforms.Normalize([0.5] * 3, [0.5] * 3)]),
        siglip2_model=AutoModel.from_pretrained("google/siglip2-base-patch16-512").eval(),
        clap_tokenizer=AutoTokenizer.from_pretrained("laion/larger_clap_general"),
        clap_model=ClapTextModelWithProjection.from_pretrained("laion/larger_clap_general").eval(),
        syncformer_preprocess=v2.Compose([v2.Resize(224, interpolation=v2.InterpolationMode.BICUBIC), v2.CenterCrop(224),
                                          v2.ToImage(), v2.ToDtype(torch.float32, scale=True),
                                          v2.Normalize([0.5] * 3, [0.5] * 3)]),
        syncformer_model=sync.eval(), device=dev))
    for j in jobs:
        t = time.time()
        with torch.inference_mode():
            vf, tf, dur = feature_process(j["video"], j["prompt"], md, cfg, neg_prompt=j.get("neg", NEG))
        torch.save({"v": vf, "t": tf, "d": dur}, f"{F}/{j['id']}.pt")
        print("feat", j["id"], round(time.time() - t), "s", flush=True)

else:
    passos, sementes = int(sys.argv[3]), [int(s) for s in sys.argv[4].split(",")]
    os.makedirs(O, exist_ok=True)
    with torch.device("meta"):
        fm = HunyuanVideoFoley(cfg, dtype=torch.bfloat16, device="meta")
    fm.load_state_dict(torch.load(f"{W}/hunyuanvideo_foley_xl.pth", map_location="cpu", mmap=True, weights_only=False),
                       strict=False, assign=True)
    dac = DAC.load(f"{W}/vae_128d_48k.pth").eval().requires_grad_(False)
    md = AttributeDict(dict(foley_model=fm.eval(), dac_model=dac, device=dev))
    for j in jobs:
        f = torch.load(f"{F}/{j['id']}.pt", weights_only=False)
        for s in sementes:
            saida = f"{O}/{j['id']}_s{s}.wav"
            if os.path.exists(saida):
                continue
            torch.manual_seed(s)
            t = time.time()
            audio, sr = denoise_process(f["v"], f["t"], f["d"], md, cfg, guidance_scale=4.5, num_inference_steps=passos)
            torchaudio.save(saida, audio[0].float().cpu(), sr)
            print("gen", j["id"], s, round(time.time() - t), "s", flush=True)
