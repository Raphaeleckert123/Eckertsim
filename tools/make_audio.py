"""Sintetiza os sons (sem amostras de terceiros). Loops exatos a 44,1 kHz."""
import math, os, random, struct, wave
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "legado/godot/audio"); os.makedirs(D, exist_ok=True); SR = 44100; random.seed(4)
def save(n, x):
    m = max(map(abs, x)); w = wave.open(os.path.join(D, n), "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(b"".join(struct.pack("<h", int(v/m*29000)) for v in x)); w.close()
# V6 a 9000 rpm: 150 voltas/s; um ciclo de 4 tempos = 588 amostras; 40 ciclos com pequena variacao
CYC, N = 588, 40
def engine(harm, rough, noise, CYC=CYC, N=N, ign=6):
    ph = [random.uniform(0, 6.28) for _ in range(60)]; amp = [0]*60
    for h in range(1, 60): amp[h] = (1 if h % ign == 0 else .42 if h % (ign//2) == 0 else rough)*math.exp(-h/harm)      # ign = explosoes por ciclo
    base = [sum(amp[h]*math.sin(2*math.pi*h*i/CYC+ph[h]) for h in range(1, 60)) for i in range(CYC)]; g = [1+random.uniform(-.05, .05) for _ in range(N)]; out = []; lp = 0
    for c in range(N):
        for i in range(CYC): k = i/CYC; lp += (random.uniform(-1, 1)-lp)*.35; out.append(math.tanh(1.1*base[i]*(g[c]*(1-k)+g[(c+1) % N]*k))+noise*lp)
    return out
save("engine_on.wav", engine(17, .16, .10)); save("engine_off.wav", engine(8, .22, .16))
# Quatro cilindros aspirado (K20) a 6500 rpm: ciclo de 814 amostras
save("k20_on.wav", engine(20, .10, .12, 814, 30, 4)); save("k20_off.wav", engine(9, .16, .18, 814, 30, 4))
def noise(sec, a, b):
    n = int(SR*sec); f = 4000; x = []; l1 = l2 = 0
    for _ in range(n+f): r = random.uniform(-1, 1); l1 += (r-l1)*a; l2 += (l1-l2)*b; x.append(l1-l2)
    return [x[i]*(i/f)+x[n+i]*(1-i/f) if i < f else x[i] for i in range(n)]
save("wind.wav", noise(3, .25, .02)); save("scrub.wav", noise(2, .12, .05))
