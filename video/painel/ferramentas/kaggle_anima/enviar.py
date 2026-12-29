"""Envia pedidos de animação para o Kaggle e baixa os clipes.
uso: python3 enviar.py pedidos.json SLUG      (envia e roda)
     python3 enviar.py status SLUG
     python3 enviar.py baixar SLUG PASTA
O token fica no proxy; a CLI só precisa de um valor de formato válido."""
import hashlib, json, os, subprocess, sys, tempfile, time
TOK = "KGAT_" + "0" * 32
os.environ["KAGGLE_API_TOKEN"] = TOK
USER = "patrickfsouza"
cache = os.path.expanduser("~/.kaggle/access_token_cache.json")
os.makedirs(os.path.dirname(cache), exist_ok=True)
json.dump({"token_sha256": hashlib.sha256(TOK.encode()).hexdigest(), "username": USER,
           "cached_at": int(time.time()), "expires_at": None}, open(cache, "w"))
AQUI = os.path.dirname(os.path.abspath(__file__))
k = lambda *a: subprocess.run(["kaggle", "kernels", *a], text=True)
cmd, slug = sys.argv[1], sys.argv[2]
if cmd == "status": k("status", f"{USER}/{slug}")
elif cmd == "baixar": k("output", f"{USER}/{slug}", "-p", sys.argv[3])
else:
    ped = open(cmd).read()
    d = tempfile.mkdtemp()
    open(f"{d}/anima.py", "w").write(open(f"{AQUI}/anima.py").read().replace("__PEDIDOS__", ped))
    json.dump({"id": f"{USER}/{slug}", "title": slug, "code_file": "anima.py", "language": "python",
               "kernel_type": "script", "is_private": True, "enable_gpu": True, "enable_internet": True, "machine_shape": "NvidiaTeslaT4",
               "dataset_sources": [], "competition_sources": [], "kernel_sources": []},
              open(f"{d}/kernel-metadata.json", "w"))
    k("push", "-p", d)
