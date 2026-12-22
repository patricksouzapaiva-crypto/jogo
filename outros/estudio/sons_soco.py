"""Sons gravados (banco Sonniss, uso livre) para a cena do soco. Nada de whoosh, chiado ou glitch."""
import json,subprocess,urllib.parse;from pathlib import Path
I=json.load(open(Path(__file__).resolve().parents[2]/'video/painel/sons/sonniss/indice.json'))
for n,a in {'fundo':'Ivo Vicic - Underwater textures/91','bolhas':'Justsoundeffects - Water in Motion/WATRUndwtr_Evolving Underwater Bubbles','baque':'Soundrangers - Hydrology Underwater/explosion_underwater_blast_04','casca':'Bluezone - Crab - Creature/Bluezone_BC0263_creature_crab_organic_texture_carapace_crack_squishy_003','impacto':'Bluezone - Crab - Creature/Bluezone_BC0263_creature_crab_organic_texture_attack_impact_009','couro':'SoundBits - Unsettling Creaks and Squeaks/Leather_Creak_11','patas':'TheWorkRoom Audio Post - Animal Footsteps Foley - Paws With Claws/ANF003','pecas':'UberDuo - Game Night Audio Props/GAMEBoard_Scrabble'}.items():
    f=next(x for x in I if x['arq'].startswith(a));d=Path('/dev/shm/bl/sfx')/f'{n}.flac'
    if not d.exists():subprocess.run(['curl','-sL','--fail','--retry','3','-m','100','-o',str(d),f"https://archive.org/download/{f['id']}/"+urllib.parse.quote(f['arq'])])
    print(n,f['mb'],d.exists() and round(d.stat().st_size/1e6,1),flush=True)
