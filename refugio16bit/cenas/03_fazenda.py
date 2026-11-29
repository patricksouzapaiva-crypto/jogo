# Fazendinha com horta ao pôr do sol (imagens/03_fazenda.png) — coordenadas em % (x, y)
IMAGEM = "imagens/03_fazenda.png"
SEMENTE = 3

FOLHAS = [[230, 170, 60], [210, 120, 40], [240, 200, 90], [170, 160, 55], [200, 90, 40]]

EFEITOS = [
    {"tipo": "respira", "forca": 0.02},
    # sol, lanternas e janelas
    {"tipo": "brilho", "pos": (66, 31), "raio": 12, "forca": 0.15, "cor": [255, 205, 130], "tremor": [(1, 0.6, 0), (2, 0.3, 1)]},
    {"tipo": "brilho", "pos": (19.4, 77), "raio": 9, "forca": 0.45, "fase": 0.5},
    {"tipo": "brilho", "pos": (41.4, 54), "raio": 5, "forca": 0.42, "fase": 2.0},
    {"tipo": "brilho", "pos": (74, 50.6), "raio": 4, "forca": 0.40, "fase": 3.3},
    {"tipo": "brilho", "pos": (31, 41.8), "raio": 7, "forca": 0.12, "fase": 0.9, "tremor": [(2, 0.5, 0), (5, 0.3, 2)]},
    {"tipo": "brilho", "pos": (7, 53.5), "raio": 7, "forca": 0.12, "fase": 1.9, "tremor": [(2, 0.5, 0), (5, 0.3, 2)]},
    {"tipo": "brilho", "pos": (26, 55), "raio": 6, "forca": 0.12, "fase": 2.9, "tremor": [(2, 0.5, 0), (5, 0.3, 2)]},
    # chaminé, pássaros, folhas caindo das árvores
    {"tipo": "fumaca", "pos": (10.5, 29.3), "altura": 10, "vento": 4, "voltas": 2, "n": 12},
    {"tipo": "passaros", "n": 5, "y": (14, 22), "voltas": 1, "sentido": -1},
    {"tipo": "particulas", "n": 20, "x": (-5, 45), "y": (0, 18), "deriva": (25, 70), "balanco": 3.5,
     "voltas": [1, 1, 2], "cores": FOLHAS, "tam": [1, 1, 2]},
    {"tipo": "particulas", "n": 8, "x": (80, 100), "y": (36, 50), "deriva": (-12, 30), "balanco": 2,
     "voltas": [1, 2], "cores": FOLHAS, "tam": [1]},
    # borboletas sobre a horta e as flores, brilhinhos no fim de tarde
    {"tipo": "borboletas", "n": 5, "x": (45, 95), "y": (64, 82),
     "cores": [[250, 250, 240], [255, 200, 80], [240, 140, 170], [255, 235, 140]]},
    {"tipo": "vagalumes", "n": 14, "x": (5, 95), "y": (60, 95)},
]
