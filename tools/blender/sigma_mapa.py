"""Mapa da pintura do Sigma G5: vista de cima e um flanco para cada lado, 5200 mm em 4096 pontos. Usado por sigma.py e sigma_pintura.py."""
F0, LADO = 1150., 5200.; K = 4096/LADO
TOPO, ESQ, DIR = 1000., 2040., 3180.                     # origem de cada faixa, em mm
CAB_E, CAB_D = 4310., 4760.                                # flancos da cabine e do dorso, de z 580 a 1020
def uv(f, l, z, cima, cabine=False):
    """cima: a face olha para cima. Devolve (u, v) do Blender."""
    y = TOPO+l if cima else (CAB_E if l > 0 else CAB_D)+1015-max(z, 575) if cabine else (ESQ if l > 0 else DIR)+1120-z
    return (F0-f)/LADO, 1-y/LADO
X = lambda f: (F0-f)*K
T = lambda l: (TOPO+l)*K
def lado(s): b = ESQ if s > 0 else DIR; return lambda z: (b+1120-z)*K
def cab(s): b = CAB_E if s > 0 else CAB_D; return lambda z: (b+1015-z)*K
SOL = {"azul": (.985, .006), "branco": (.955, .006), "preto": (.925, .006)}
