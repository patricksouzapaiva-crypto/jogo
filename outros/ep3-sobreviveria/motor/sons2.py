"""Sons gravados (Sonniss GDC, uso livre) dos casos 5 a 1. Baixa só o começo de cada arquivo e guarda até 40 s."""
import json,subprocess,urllib.parse,re;from pathlib import Path;from concurrent.futures import ThreadPoolExecutor as T
I=json.load(open(Path(__file__).resolve().parents[3]/'video/painel/sons/sonniss/indice.json'));D=Path('/dev/shm/ep3/sfx');B=Path('/dev/shm/ep3/sfxb');D.mkdir(exist_ok=True,parents=True);B.mkdir(exist_ok=True)
L={'esqui':'snow_skiing_rougher_slalom','neve_vento':'snow_ambience_wind_strong_08','neve_passo':'snow_foley_walking_on_snow_02','gelo1':'Bluezone_BC0278_ice_crack_break_002','gelo2':'Bluezone_BC0278_ice_crack_break_189','gelo3':'ICE Thin Cracked Crust on Lake 16','iceberg':'Iceberg,Designed,Impact,Crack,Shatter,Huge_08',
'heli':'Helicopter,Bell,222,Idle,Grow,Take Off','heli2':'Apache AH64 helicopter 03','pa':'0026_Shovel_Scraping_Dirt','pa_hit':'Spade - HIT - Drumstick - Ring - Mute','bombam':'Rotating_Pumps_Constant','aviaoint':'Airplane Interior Small Plane Cruise Altitude Calm Flight 01','voob25':'B-25_t4_int_startup_taxiing_cockpit_front',
'queda':'Skydiver - ONBRD - FLYING - Exit Plane Jump and Flying 2','mar1':'17 Heavy waves_on rocks_near field_rain 3','mar2':'43 Inside boat_rain 2','mar3':'water_lapping_sea_waves_sandy_beach_03','barcoagua':'W 04 Water_19_Splashing, Sailing, Ship_T03','motorb':'0051 - motor boat ride','motoroff':'boat Arvor 215 engine neutral gear than turn off',
'rebocador':'tugboat_t1_onbrd_slow_drive','gaiv':'Crazy Harbor Seagulls','remo':'boat plastic foley using paddles swimming interior 2','geme1':'shipwreck, submarine deformation under pressure 07','geme2':'heavy sheet metal low groan 13','geme3':'shipwreck, ship scraping its broadside 02','gotas':'cave_drips_05_30_loop','gotas2':'ambient bunker water dripping',
'corre':'FLWA 74 - Dam, water','cacho':'Waterfall_Rainforest_Fienup_002','onda':'SFX Large Wave Splash on Rocks 21','bat1':'Metal plate bang 01 B','bat2':'sci-fi metal impact, steel bulkhead hit, low 01','bat3':'Metal Shelf Hit 02','escot':'tiger_ii_t29_var_sfx_hatch_close_slam','riach':'Calm small river flow','riach2':'water river Guber small stream',
'mata':'TROPICAL Rainforest morning sheltered','mata2':'TROPICAL Rainforest night sleep','bala':'WR 028','rasgo':'RIPS AND TEARS Carpet Tear 02','catraca':'Ratchet Clicking, Spin Once','respf':'JC Audio - Breathing In Hell/scared breath 12','respt':'Underwater_Breathing_Fienup_002','sub_mov':'Underwater_Motion_Fienup_024','bolhasf':'Underwater_Bubbles_Fienup_026','bolhasg':'STFX Underwater Liquid very slow',
'garrafas':'Arranging Bottles 01','panelas':'Kitchen Sounds 1.2/Arranging','geradorm':'Spaces - Generator_08','trafo':'electricity_transformer_hum_low_003','mergulho2':'Splash_Dive_Fienup_002','navio':'Ship|foghorn','vento1':'Wind_Heavy_Fienup_001','alta':'SFX Medium Wave Splash on Rocks 12'}
def um(k):
    f=next((x for x in I if L[k] in x['arq']),None)
    if not f:return k,'NÃO ACHADO'
    d=D/f'{k}.flac'
    if not d.exists():
        b=B/k;subprocess.run(['curl','-sL','--fail','--retry','2','-m','100','-r','0-14000000','-o',str(b),f"https://archive.org/download/{f['id']}/"+urllib.parse.quote(f['arq'])]);subprocess.run(['ffmpeg','-y','-v','quiet','-i',str(b),'-t','40','-ac','2','-ar','48000','-sample_fmt','s16',str(d)]);b.exists() and b.unlink()
    r=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(d)],capture_output=True,text=True).stdout.strip() if d.exists() else 'FALHOU'
    return k,r
with T(12) as t:print(*t.map(um,L))
