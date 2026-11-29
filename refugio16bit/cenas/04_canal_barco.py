# Canal com barco ao pôr do sol (imagens/04_canal_barco.png) — coordenadas em % (x, y)
IMAGEM = "imagens/04_canal_barco.png"
SEMENTE = 4

PETALAS = [[240, 130, 160], [250, 170, 190], [255, 205, 215], [230, 110, 140]]

EFEITOS = [
    {"tipo": "respira", "forca": 0.025},
    # água do canal (sem o barco e sem o pilar de pedra)
    {"tipo": "agua", "amp": 2, "onda": 10, "vel": 2, "brilhos": 90, "brilho_min": 170,
     "area": [(57.5, 58), (60, 55), (78, 55), (84, 57), (100, 60), (100, 100), (84, 100), (83, 91), (79, 83), (71, 83), (65.5, 75), (60, 69), (57.5, 64)],
     "menos": [[(64, 70.5), (70, 69.5), (99.5, 76), (99.5, 85), (84, 86), (72, 83), (65, 75)],
               [(70, 82), (80, 82), (80, 100), (70, 100)]]},
    # sol e lampiões
    {"tipo": "brilho", "pos": (64, 36), "raio": 14, "forca": 0.16, "cor": [255, 200, 120], "tremor": [(1, 0.6, 0), (2, 0.3, 1)]},
    {"tipo": "brilho", "pos": (27, 49), "raio": 7, "forca": 0.42, "fase": 0.3},
    {"tipo": "brilho", "pos": (49, 46), "raio": 4.5, "forca": 0.38, "fase": 1.1},
    {"tipo": "brilho", "pos": (48, 54), "raio": 4.5, "forca": 0.38, "fase": 2.3},
    {"tipo": "brilho", "pos": (47, 58), "raio": 5, "forca": 0.38, "fase": 3.0},
    {"tipo": "brilho", "pos": (52, 64), "raio": 8, "forca": 0.45, "fase": 4.2},
    {"tipo": "brilho", "pos": (84, 42), "raio": 5, "forca": 0.38, "fase": 5.0},
    {"tipo": "brilho", "pos": (17, 26), "raio": 9, "forca": 0.12, "fase": 0.8, "tremor": [(2, 0.5, 0), (5, 0.3, 2)]},
    # fumaça das chaminés
    {"tipo": "fumaca", "pos": (22, 10.5), "altura": 9, "vento": 4, "voltas": 2, "n": 12},
    {"tipo": "fumaca", "pos": (88, 27.5), "altura": 7, "vento": 3, "voltas": 2, "n": 10, "opac": 0.4},
    # bando de pássaros atravessando o céu
    {"tipo": "passaros", "n": 5, "y": (13, 22), "voltas": 1},
    # pétalas caindo da árvore e das floreiras
    {"tipo": "particulas", "n": 26, "x": (0, 55), "y": (5, 40), "deriva": (30, 70), "balanco": 3,
     "voltas": [1, 1, 2], "cores": PETALAS, "tam": [1, 1, 2]},
    # vagalumes perto das flores
    {"tipo": "vagalumes", "n": 14, "x": (35, 70), "y": (68, 96)},
]
