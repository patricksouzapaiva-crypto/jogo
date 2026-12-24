"""Gera faixas no método aprovado (ACE-Step 1.5 turbo + LM 1.7B, local, CPU, grátis) em FLAC.
Uso: BPM=70 TOM="C major" venv/bin/python gerar_faixas.py TAG SEEDS DUR caption.txt letra.txt PASTA"""
import sys, os, time, shutil
AQ = os.path.dirname(os.path.abspath(__file__)); root = AQ + '/acestep_src'
tag = sys.argv[1]; seeds = [int(s) for s in sys.argv[2].split(',')]; dur = float(sys.argv[3])
caption = open(sys.argv[4]).read().strip(); letra = open(sys.argv[5]).read().strip()
pasta = os.path.abspath(sys.argv[6]); os.makedirs(pasta, exist_ok=True)
sys.path.insert(0, root); os.chdir(root)
import torch; torch.set_num_threads(os.cpu_count())
from acestep.handler import AceStepHandler
from acestep.llm_inference import LLMHandler
from acestep.inference import GenerationParams, GenerationConfig, generate_music
dit = AceStepHandler(); print(dit.initialize_service(project_root=root, config_path='acestep-v15-turbo', device='cpu'))
llm = LLMHandler(); print(llm.initialize(checkpoint_dir=root + '/checkpoints', lm_model_path='acestep-5Hz-lm-1.7B', backend='pt', device='cpu', dtype=torch.bfloat16))
falhas = 0
for s in seeds:
    t1 = time.time()
    p = GenerationParams(caption=caption, lyrics=letra, instrumental=True, bpm=int(os.environ.get('BPM', '70')),
        keyscale=os.environ.get('TOM', 'C major'), timesignature='4', duration=dur, inference_steps=8, seed=s,
        thinking=True, shift=3.0, use_cot_caption=False, lm_temperature=0.85)
    c = GenerationConfig(batch_size=1, use_random_seed=False, seeds=[s], audio_format='flac')
    r = generate_music(dit, llm, p, c, save_dir=pasta + '/_tmp')
    if not r.audios: falhas += 1; print('FALHOU', s, r.error or r.status_message, flush=True)
    for a in r.audios:
        dst = f'{pasta}/{tag}_s{s}.flac'; shutil.move(a['path'], dst); print('OK', dst, flush=True)
    print('tempo', s, round(time.time() - t1), flush=True)
sys.exit(bool(falhas))
