import sys, os, time, json, shutil
sys.path.insert(0, '/tmp/claude-0/outros/musica-elegia/acestep_src')
os.chdir('/tmp/claude-0/outros/musica-elegia/acestep_src')
import torch; torch.set_num_threads(4)
from acestep.handler import AceStepHandler
from acestep.llm_inference import LLMHandler
from acestep.inference import GenerationParams, GenerationConfig, generate_music
tag = sys.argv[1]; seeds = [int(s) for s in sys.argv[2].split(',')]; dur = float(sys.argv[3])
caption = open(sys.argv[4]).read().strip()
letra = open(sys.argv[6]).read().strip() if len(sys.argv)>6 else '[Instrumental]'
thinking = (sys.argv[5] if len(sys.argv)>5 else '1') == '1'
root = '/tmp/claude-0/outros/musica-elegia/acestep_src'
t0=time.time()
dit = AceStepHandler(); print(dit.initialize_service(project_root=root, config_path='acestep-v15-turbo', device='cpu'))
llm = LLMHandler()
if thinking: print(llm.initialize(checkpoint_dir=root+'/checkpoints', lm_model_path='acestep-5Hz-lm-1.7B', backend='pt', device='cpu', dtype=torch.bfloat16))
print('load', time.time()-t0)
for s in seeds:
    t1=time.time()
    p = GenerationParams(caption=caption, lyrics=letra, instrumental=True, bpm=60, keyscale='E minor',
        timesignature='4', duration=dur, inference_steps=8, seed=s, thinking=thinking, shift=3.0,
        use_cot_caption=False, lm_temperature=0.85)
    c = GenerationConfig(batch_size=1, use_random_seed=False, seeds=[s], audio_format='wav')
    r = generate_music(dit, llm, p, c, save_dir='/tmp/claude-0/outros/musica-elegia/out')
    for a in r.audios:
        dst=f'/tmp/claude-0/outros/musica-elegia/{tag}_s{s}.wav'; shutil.copy(a['path'], dst); print('OK', dst)
    print('tempo', s, time.time()-t1, getattr(r,'error',None) or getattr(r,'status_message',''))
