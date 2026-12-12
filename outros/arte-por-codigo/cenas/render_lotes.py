"""Renderiza um clipe salvo (cena.blend) em lotes curtos, retomando se o Blender cair.
uso: python3 render_lotes.py PASTA [lote=12]"""
import glob, os, subprocess, sys
pasta = sys.argv[1]; lote = int(sys.argv[2]) if len(sys.argv) > 2 else 12
codigo = r'''
import bpy, sys
bpy.ops.wm.open_mainfile(filepath=sys.argv[1])
sc = bpy.context.scene
ini = int(sys.argv[2]); sc.frame_start = ini; sc.frame_end = min(ini + int(sys.argv[3]) * 2 - 1, int(sys.argv[4]))
bpy.ops.render.render(animation=True)
'''
fim = int(sys.argv[3]) if len(sys.argv) > 3 else 240
for tentativa in range(200):
    feitos = {int(os.path.basename(f)[2:6]) for f in glob.glob(os.path.join(pasta, "q_*.png")) if os.path.getsize(f) > 0}
    for f in glob.glob(os.path.join(pasta, "q_*.png")):       # placeholder vazio de quadro que caiu
        if os.path.getsize(f) == 0:
            os.remove(f)
    falta = [q for q in range(1, fim + 1, 2) if q not in feitos]
    if not falta:
        print("pronto"); break
    print("faltam", len(falta), "a partir de", falta[0], flush=True)
    subprocess.run([sys.executable, "-c", codigo, os.path.join(pasta, "cena.blend"), str(falta[0]), str(lote), str(fim)],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
