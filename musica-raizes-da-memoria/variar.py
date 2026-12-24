"""Gera variações com a melodia da base. Uso: venv/bin/python variar.py FORCAS(0.6,0.8) SEEDS id [id ...]  (retomável)"""
import sys, os, time, shutil, subprocess
AQ=os.path.dirname(os.path.abspath(__file__)); root=AQ+'/acestep_src'; sys.path[:0]=[AQ+'/raizes-da-memoria',root]
from variacoes import VARIACOES,BPM_BASE
from faixas import COMUM
import soundfile as sf
fs=sys.argv[1].split(','); seeds=[int(s) for s in sys.argv[2].split(',')]; ids=sys.argv[3:] or list(VARIACOES)
D=AQ+'/raizes-da-memoria/brutas'; os.makedirs(D+'/_src',exist_ok=True); os.chdir(root)
import torch; torch.set_num_threads(os.cpu_count())
from acestep.handler import AceStepHandler
from acestep.llm_inference import LLMHandler
from acestep.inference import GenerationParams,GenerationConfig,generate_music
dit=AceStepHandler(); print(dit.initialize_service(project_root=root,config_path='acestep-v15-turbo',device='cpu')[1]); llm=LLMHandler()
for k in ids:
    base,bpm,tom,cap=VARIACOES[k]; src=f'{D}/_src/{k}.wav'; v=bpm/BPM_BASE[base]
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'{D}/{base}.flac','-t','194','-af',f'atempo={v}'+(',lowshelf=f=160:g=-12,dynaudnorm=f=500:g=31:m=4' if 'caverna' in k else ''),'-ar','48000',src],check=True); dur=sf.info(src).duration
    for f in fs:
        for s in seeds:
            dst=f'{D}/{k}_f{f}_s{s}.flac'
            if os.path.exists(dst): continue
            t=time.time()
            p=GenerationParams(task_type='cover',src_audio=src,audio_cover_strength=float(f),caption=cap+f' {bpm} BPM, {tom}.'+COMUM,lyrics='[Instrumental]',instrumental=True,
                bpm=bpm,keyscale=tom,timesignature='4',duration=dur,inference_steps=8,seed=s,thinking=False,shift=3.0)
            r=generate_music(dit,llm,p,GenerationConfig(batch_size=1,use_random_seed=False,seeds=[s],audio_format='flac'),save_dir=D+'/_tmp')
            if r.audios: shutil.move(r.audios[0]['path'],dst)
            print('OK' if r.audios else f'FALHOU {r.error}',k,f,s,round(time.time()-t),'s',flush=True)
print('FIM',flush=True)
