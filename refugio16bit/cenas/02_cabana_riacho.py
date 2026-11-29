# Cabana na floresta com riacho e ponte (imagens/02_cabana_riacho.png) — coordenadas em % (x, y)
IMAGEM = "imagens/02_cabana_riacho.png"
SEMENTE = 2

FOLHAS = [[230, 170, 60], [210, 120, 40], [240, 200, 90], [170, 160, 55], [200, 90, 40]]

EFEITOS = [
    {"tipo": "respira", "forca": 0.02},
    # riacho (sem as pedras do meio)
    {"tipo": "agua", "amp": 1.5, "onda": 12, "vel": 3, "brilhos": 70, "brilho_min": 175,
     "area": [(69, 68.5), (79, 68.5), (83, 72), (87, 75), (88, 80), (93, 84), (100, 86), (100, 100), (71, 100),
              (69, 92), (65, 88), (61, 80), (61, 76.5), (66, 73.5)],
     "menos": [[(82.5, 84), (91, 84), (92, 88.5), (82.5, 88.5)],
               [(69, 70), (81, 70), (81, 76.3), (69, 76.3)], [(72, 82), (100, 82), (100, 86.3), (72, 86.3)]]},
    # quedas d'água: a espuma desce
    {"tipo": "cascata", "area": [(70, 70.5), (80, 70.5), (80, 75.8), (70, 75.8)], "voltas": 6},
    {"tipo": "cascata", "area": [(74.5, 82.6), (92.5, 82.6), (92.5, 85.8), (74.5, 85.8)], "voltas": 6},
    # sol, lanternas e janelas
    {"tipo": "brilho", "pos": (72, 40), "raio": 13, "forca": 0.15, "cor": [255, 200, 120], "tremor": [(1, 0.6, 0), (2, 0.3, 1)]},
    {"tipo": "brilho", "pos": (34, 50), "raio": 5.5, "forca": 0.42, "fase": 0.4},
    {"tipo": "brilho", "pos": (55, 50.8), "raio": 5.5, "forca": 0.42, "fase": 2.1},
    {"tipo": "brilho", "pos": (14, 51.5), "raio": 10, "forca": 0.14, "fase": 1.0, "tremor": [(2, 0.5, 0), (5, 0.3, 2)]},
    {"tipo": "brilho", "pos": (32, 37.5), "raio": 6, "forca": 0.14, "fase": 3.0, "tremor": [(2, 0.5, 0), (7, 0.3, 2)]},
    # fumaça da chaminé e vapor da caneca
    {"tipo": "fumaca", "pos": (17.5, 25.5), "altura": 10, "vento": 3, "voltas": 2, "n": 12},
    {"tipo": "fumaca", "pos": (45.3, 55.6), "altura": 3.2, "vento": 0.6, "voltas": 3, "n": 8, "opac": 0.45},
    # pássaros, folhas caindo e vagalumes
    {"tipo": "passaros", "n": 4, "y": (16, 24), "voltas": 1, "sentido": -1},
    {"tipo": "particulas", "n": 24, "x": (-5, 90), "y": (0, 30), "deriva": (18, 75), "balanco": 3.5,
     "voltas": [1, 1, 2], "cores": FOLHAS, "tam": [1, 1, 2]},
    {"tipo": "vagalumes", "n": 22, "x": (5, 95), "y": (58, 96)},
]
