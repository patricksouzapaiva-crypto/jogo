"""Biblioteca de efeitos sonoros do canal gerada no ElevenLabs (16/12).
Uso: python3 sfx_elevenlabs.py [nome ...]  → /home/user/jogo/previas/biblioteca_sons/elevenlabs/<pasta>/<nome>.mp3
Sem nome: gera tudo o que ainda não existe. Para se houver cobrança extra (current_overage > 0)."""
import json, subprocess, sys, time
from pathlib import Path

OUT = Path("/home/user/jogo/previas/biblioteca_sons/elevenlabs")
API = "https://api.elevenlabs.io/v1"
SEM = ", realistic foley recording, no music"
# pasta, nome, segundos, texto
SONS = [
    # casa / terror (Vigia, Registros, Custódia)
    ("casa", "porta_madeira_rangendo_lenta", 5, "an old heavy wooden door slowly creaking open on rusty hinges in a silent empty house"),
    ("casa", "porta_batendo_longe", 3, "a wooden door slamming shut somewhere far away inside a large empty house, natural reverb"),
    ("casa", "passos_andar_de_cima", 7, "slow heavy footsteps walking across old wooden floorboards on the floor above, heard from below, muffled"),
    ("casa", "assoalho_rangido_unico", 2, "a single old floorboard creaking under weight in a quiet dark room"),
    ("casa", "tres_batidas_porta", 4, "three slow deliberate knocks on a thick wooden front door at night, quiet house"),
    ("casa", "arranhado_dentro_parede", 6, "slow scratching from inside a wall, fingernails on wood and plaster, quiet room"),
    ("casa", "corrente_arrastando", 4, "a heavy iron chain being dragged slowly across a stone floor in a basement, echo"),
    ("casa", "porta_metal_pesada_eco", 4, "a heavy metal door closing with a deep clang and long echo in an empty concrete corridor"),
    ("casa", "relogio_pendulo_tictac", 10, "an old grandfather pendulum clock ticking slowly in a silent room, steady tick tock"),
    ("casa", "gotas_porao", 8, "slow water drops falling into a puddle in a dark stone cellar, sparse, echo"),
    # presença (sem sustos: entram baixos, por baixo da voz)
    ("presenca", "respiracao_atras", 5, "slow raspy breathing very close behind the listener in a dark silent room, unsettling, quiet"),
    ("presenca", "sussurro_ininteligivel", 4, "close audible creepy whispering voice, breathy murmured syllables with no clear words, a ghost whispering in the dark"),
    # fitas e aparelhos (Registros, Vigia)
    ("fita", "vhs_inserindo_fita", 4, "a VHS cassette being pushed into an old VCR, mechanical loading clunks and motor whir"),
    ("fita", "vhs_ejetando", 3, "an old VCR ejecting a VHS tape, motor whir and mechanical clunk"),
    ("fita", "projetor_filme_antigo", 10, "an old 16mm film projector running, steady mechanical clatter of film through the gate, fan hum"),
    ("fita", "estatica_tv_corte", 2, "a short burst of analog television static noise that cuts off abruptly"),
    ("fita", "cassete_play_clique", 2, "pressing the play button on an old cassette tape recorder, mechanical click and tape hiss starting"),
    ("fita", "telefone_disco_tocando", 6, "an old rotary telephone with metal bells ringing twice in an empty house"),
    ("fita", "camera_foto_antiga", 2, "an old film camera shutter click and manual film advance lever"),
    # exterior / noite
    ("exterior", "trovao_distante", 7, "a distant rolling thunder rumble at night, no rain, deep and long"),
    ("exterior", "sino_igreja_uma_badalada", 7, "a single toll of a large old church bell heard from far away across a village, long natural decay"),
    ("exterior", "corvo_grasnando_longe", 3, "a single crow cawing twice in the distance over an empty field"),
    ("exterior", "cachorro_uivando_longe", 6, "a lone dog howling far away in the night, rural, distant"),
    ("exterior", "vento_uivando_fresta", 10, "cold wind howling through a gap in an old window frame, low moaning whistle"),
    ("exterior", "carroca_cavalo_pedras", 7, "a horse drawn wooden cart passing slowly over cobblestones in a medieval street, hooves and creaking wheels"),
    # objetos (Contos e geral)
    ("objetos", "fosforo_acendendo", 2, "a wooden match being struck and igniting with a small flare, quiet room, close"),
    ("objetos", "vela_apagando_sopro", 2.5, "close up: a person takes a breath and blows out a candle with a clear audible puff of air, the flame goes out with a soft flutter"),
    ("objetos", "pagina_livro_antigo", 2, "turning one thick page of a very old leather bound book, dry paper, close and quiet"),
    ("objetos", "livro_antigo_fechando", 2, "closing a heavy old leather bound book softly, dull thump of the cover"),
    ("objetos", "papel_amassado_carta", 3, "slowly unfolding an old dry paper letter, crisp crackle, close"),
    # Contos #3 (inverno no Japão, sem sustos)
    ("contos", "passos_neve_lentos", 7, "slow footsteps crunching through deep fresh snow at night, calm, no wind"),
    ("contos", "porta_shoji_deslizando", 3, "a traditional Japanese paper shoji door sliding open softly on a wooden track"),
    ("contos", "gelo_estalando", 4, "ice gently cracking and creaking on a frozen surface in the cold, soft and calm"),
    ("contos", "pingente_gelo_caindo", 3, "a long icicle snapping off a roof and falling softly into deep snow, gentle"),
    ("contos", "pedra_arrastando_leve", 4, "a small heavy stone statue being slowly dragged across stone and snow, soft scraping"),
    ("contos", "chaleira_ferro_fogo", 10, "a cast iron kettle quietly simmering over a small charcoal fire in a traditional Japanese room, gentle"),
]


def api(path, data=None):
    cmd = ["curl", "-s", "-H", "xi-api-key: dummy", f"{API}{path}"]
    return json.loads(subprocess.run(cmd, capture_output=True, text=True).stdout)


def gerar(pasta, nome, seg, texto):
    p = OUT / pasta / f"{nome}.mp3"; p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists(): return "já existe"
    corpo = json.dumps({"text": texto + SEM, "duration_seconds": seg, "prompt_influence": 0.65, "model_id": "eleven_text_to_sound_v2"})
    r = subprocess.run(["curl", "-s", "-o", str(p), "-w", "%{http_code}", "-X", "POST",
                        f"{API}/sound-generation?output_format=mp3_44100_192", "-H", "xi-api-key: dummy",
                        "-H", "Content-Type: application/json", "-d", corpo], capture_output=True, text=True).stdout
    if r != "200": t = p.read_text(errors="ignore")[:300]; p.unlink(); return f"ERRO {r} {t}"
    return "ok"


if __name__ == "__main__":
    quais = set(sys.argv[1:])
    for i, (pasta, nome, seg, texto) in enumerate(SONS):
        if quais and nome not in quais: continue
        print(nome, gerar(pasta, nome, seg, texto), flush=True)
        if i % 5 == 4:
            ov = float(api("/user/subscription").get("current_overage", {}).get("amount", "0"))
            if ov > 0: sys.exit(f"PAROU: cobrança extra {ov} USD")
