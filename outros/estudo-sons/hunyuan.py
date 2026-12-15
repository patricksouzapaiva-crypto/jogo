import os, sys, shutil, time
from gradio_client import Client, handle_file
P = [
 "close-up ASMR kitchen: chef knife chopping onion on a wooden cutting board, then chicken sizzling in butter in an iron skillet, rice tossed in the hot pan, ketchup squeezed",
 "close-up ASMR kitchen: rice pressed into a bowl and turned onto a plate, an egg cracked on a bowl edge, eggs whisked with a metal whisk in a ceramic bowl",
 "close-up ASMR kitchen: beaten eggs poured into a hot oiled skillet, sizzling, omelette rolled with chopsticks, omelette slid onto rice on a plate",
 "close-up ASMR kitchen: knife slicing softly into a fluffy omelette, thick demi-glace sauce poured slowly, parsley sprinkled",
 "close-up ASMR kitchen: metal spoon scooping soft omurice from a ceramic plate, quiet room",
]
NEG = "music, speech, voice, singing, background noise, hum, rumble, vacuum, wind, glitch, distortion, crowd"
c = Client("tencent/HunyuanVideo-Foley", token=open("/tmp/claude-0/s/791443530232/scratchpad/.hft").read().strip(), verbose=False)
for i in map(int, sys.argv[1:]):
    t = time.time()
    r = c.predict(handle_file(f"seg/s{i}.mp4") and {"video": handle_file(f"seg/s{i}.mp4")}, P[i], NEG, 4.5, 50, 2, api_name="/process_inference")
    print(i, r[-1], round(time.time() - t))
    for k in range(2):
        v = r[k]
        if v and v.get("video"):
            shutil.copy(v["video"], f"hy/s{i}_{k}.mp4")
