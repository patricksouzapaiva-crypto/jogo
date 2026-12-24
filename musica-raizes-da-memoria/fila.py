"""Gera a fila de raizes-da-memoria/faixas.py com o modelo carregado uma vez só. Retomável: pula o que já existe.
Uso: venv/bin/python fila.py [DUR=200] [seeds=1,2] [id ...]"""
import sys, os, time, shutil, json
AQ = os.path.dirname(os.path.abspath(__file__)); root = AQ + '/acestep_src'; sys.path[:0] = [AQ + '/raizes-da-memoria', root]
from faixas import FAIXAS, COMUM
dur = float(sys.argv[1]) if len(sys.argv) > 1 else 200.; seeds = [int(s) for s in (sys.argv[2] if len(sys.argv) > 2 else '1,2').split(',')]
ids = sys.argv[3:] or list(FAIXAS); D = AQ + '/raizes-da-memoria/brutas'; os.makedirs(D, exist_ok=True); os.chdir(root)
import torch; torch.set_num_threads(os.cpu_count())
from acestep.handler import AceStepHandler
from acestep.llm_inference import LLMHandler
from acestep.inference import GenerationParams, GenerationConfig, generate_music
dit = AceStepHandler(); print(dit.initialize_service(project_root=root, config_path='acestep-v15-turbo', device='cpu')[1])
llm = LLMHandler(); print(llm.initialize(checkpoint_dir=root + '/checkpoints', lm_model_path='acestep-5Hz-lm-1.7B', backend='pt', device='cpu', dtype=torch.bfloat16))
for s in seeds:
    for k in ids:
        dst = f'{D}/{k}_s{s}.flac'
        if os.path.exists(dst): continue
        _, bpm, tom, cap, letra = FAIXAS[k]; t = time.time()
        p = GenerationParams(caption=cap + f' {bpm} BPM, {tom}.' + COMUM, lyrics=letra, instrumental=True, bpm=bpm, keyscale=tom, timesignature='4',
            duration=dur, inference_steps=8, seed=s, thinking=True, shift=3.0, use_cot_caption=False, lm_temperature=0.85)
        r = generate_music(dit, llm, p, GenerationConfig(batch_size=1, use_random_seed=False, seeds=[s], audio_format='flac'), save_dir=D + '/_tmp')
        if r.audios: shutil.move(r.audios[0]['path'], dst)
        print('OK' if r.audios else f'FALHOU {r.error}', k, s, round(time.time() - t), 's', flush=True)
print('FILA FIM')
