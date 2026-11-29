# Pracinha da vila com fonte (imagens/01_vila_fonte.png) — coordenadas em % (x, y)
IMAGEM = "imagens/01_vila_fonte.png"
SEMENTE = 1

PETALAS = [[200, 150, 230], [175, 120, 210], [240, 130, 165], [250, 185, 205], [225, 170, 240]]

EFEITOS = [
    {"tipo": "respira", "forca": 0.02},
    # fonte: jatos descendo e água da bacia
    {"tipo": "cascata", "area": [(61.5, 63.5), (77, 63.5), (77, 72.3), (61.5, 72.3)], "voltas": 8, "periodo": 3,
     "limiar": 170, "forca": 70},
    {"tipo": "agua", "amp": 1, "onda": 6, "vel": 2, "brilhos": 25, "brilho_min": 150,
     "area": [(60, 71.2), (80, 71.2), (81, 72.6), (79, 73.6), (61, 73.6), (59, 72.6)],
     "menos": [[(66, 70), (73, 70), (73, 72.6), (66, 72.6)]]},
    # sol, lanternas, varal de luzes e janelas
    {"tipo": "brilho", "pos": (71, 32.5), "raio": 12, "forca": 0.14, "cor": [255, 205, 130], "tremor": [(1, 0.6, 0), (2, 0.3, 1)]},
    {"tipo": "brilho", "pos": (87.5, 32), "raio": 7, "forca": 0.42, "fase": 0.2},
    {"tipo": "brilho", "pos": (14.6, 57.8), "raio": 8, "forca": 0.42, "fase": 1.7},
    {"tipo": "brilho", "pos": (41.7, 46.9), "raio": 3.5, "forca": 0.45, "fase": 0.0, "tremor": [(4, 0.6, 0), (9, 0.3, 1)]},
    {"tipo": "brilho", "pos": (47.6, 47.8), "raio": 3.5, "forca": 0.45, "fase": 1.0, "tremor": [(4, 0.6, 0), (9, 0.3, 1)]},
    {"tipo": "brilho", "pos": (55.3, 49.4), "raio": 3.5, "forca": 0.45, "fase": 2.0, "tremor": [(4, 0.6, 0), (9, 0.3, 1)]},
    {"tipo": "brilho", "pos": (62.5, 50.4), "raio": 3.5, "forca": 0.45, "fase": 3.0, "tremor": [(4, 0.6, 0), (9, 0.3, 1)]},
    {"tipo": "brilho", "pos": (70.8, 50.0), "raio": 3.5, "forca": 0.45, "fase": 4.0, "tremor": [(4, 0.6, 0), (9, 0.3, 1)]},
    {"tipo": "brilho", "pos": (76.4, 49.0), "raio": 3.5, "forca": 0.45, "fase": 5.0, "tremor": [(4, 0.6, 0), (9, 0.3, 1)]},
    {"tipo": "brilho", "pos": (25, 37), "raio": 8, "forca": 0.12, "fase": 0.7, "tremor": [(2, 0.5, 0), (5, 0.3, 2)]},
    {"tipo": "brilho", "pos": (91, 47), "raio": 7, "forca": 0.12, "fase": 2.7, "tremor": [(2, 0.5, 0), (5, 0.3, 2)]},
    # chaminé, pássaros, pétalas de glicínia e rosas, brilhinhos nas flores
    {"tipo": "fumaca", "pos": (12.5, 15.5), "altura": 9, "vento": 4, "voltas": 2, "n": 12},
    {"tipo": "passaros", "n": 5, "y": (13, 21), "voltas": 1},
    {"tipo": "particulas", "n": 28, "x": (-5, 60), "y": (44, 62), "deriva": (22, 45), "balanco": 3,
     "voltas": [1, 1, 2], "cores": PETALAS, "tam": [1, 1, 2]},
    {"tipo": "vagalumes", "n": 12, "x": (40, 98), "y": (64, 92)},
]
