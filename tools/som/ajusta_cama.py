"""Acha os ganhos da cama do som de dentro (sound.h, cama) para o ruido bater com a onboard do MC50."""
import subprocess, numpy as np; from concurrent.futures import ThreadPoolExecutor
from compara_dentro import *
CF = np.array([60, 100, 170, 280, 460, 760, 1250, 2050, 3400.]); g = np.array([.022, 1.5, 1.2, 1.3, .7, .3, .2, .1, .02]); K = ['c5600', 'c6000', 'c6800', 'c7200', 'c7600', 's5600', 's7200', 's7600']
ALIVIO = np.interp(np.log(CF), np.log([60, 100, 1300, 2050, 3400]), [-6, -1, -1, -5, -13])      # dB abaixo da onboard: o celular/camera pega mais vento e o usuario pediu pouco chiado
def um(k):
    a = f'build/tmp/d_{k}.f32'; subprocess.check_call([EXE, a, k[1:], '1' if k[0] == 'c' else '0', '0']+[f'{x:.5f}' for x in g]); o, d, r = mede(np.fromfile(a, np.float32).astype(float), float(k[1:])); return d-r-(np.array(R[k]['den'])-R[k]['rms'])
for it in range(6):
    with ThreadPoolExecutor(6) as p: D = np.median(list(p.map(um, K)), 0)
    e = np.interp(np.log(CF), np.log(FB), D)-ALIVIO; g = np.clip(g*10**(-np.clip(e, -8, 8)*.7/20), .001, 2.5); print(it, np.round(e, 1))
print('cama = {'+', '.join(f'{x:.3f}' for x in g)+'}')
