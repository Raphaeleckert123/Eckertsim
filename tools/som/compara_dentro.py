"""Compara o som de dentro do jogo com a onboard do MC50 (data/som/mc50_taruma.json): ordens, ruido por Hz e quanto do som e nota. Tudo relativo ao volume total."""
import json, os, subprocess, sys, numpy as np
SR = 48000; R = json.load(open('data/som/mc50_taruma.json')); OR = np.arange(1, 41)*.5; EXE = os.path.abspath('build/tmp/dentro_dump.exe')
JS = open('tools/som/mede_onboard.js', encoding='utf-8').read(); import re
FB = np.array(json.loads('['+re.search(r'FB = \[([^\]]*)\]', JS).group(1)+']'), float)
def mede(x, rpm):
    L = round(16*120/rpm*SR); w = np.blackman(L); w /= w.sum(); t = np.arange(L)/SR; o, v, r = [], [], []
    for c in np.linspace(0, len(x)-L, 40).astype(int):
        s = x[c:c+L]*w; P = lambda f: 2*abs((s*np.exp(-2j*np.pi*f*t)).sum())**2
        o.append([P(h*rpm/60) for h in OR]); v.append([np.mean([P(f*q)/(1.73*SR/L) for q in np.linspace(.8, 1.25, 11)]) if f > 20*rpm/60 else np.mean([P((h+.25)*rpm/60)/(1.73*SR/L) for h in OR if f/1.3 < (h+.25)*rpm/60 < f*1.3] or [P(f)/(1.73*SR/L)]) for f in FB]); r.append((x[c:c+L]**2).mean())
    m = lambda a: 10*np.log10(np.median(a, 0)+1e-14); return m(o), m(v), float(m(r))
def ruido(den, a=60, b=16000): f = np.geomspace(a, b, 400); return 10*np.log10(np.trapezoid(10**(np.interp(np.log(f), np.log(FB), den)/10), f))
if __name__ == '__main__':
    mic = sys.argv[1] if len(sys.argv) > 1 else '0'
    print('faixas Hz', FB.astype(int))
    for k in sorted(R):
        q = R[k]; rpm = float(k[1:]); 
        if q['n'] < 5: continue
        subprocess.check_call([EXE, 'build/tmp/d.f32', str(rpm), '1' if k[0] == 'c' else '0', mic]+sys.argv[2:3]); o, d, r = mede(np.fromfile('build/tmp/d.f32', np.float32).astype(float), rpm)
        ro, rd = np.array(q['od'])-q['rms'], np.array(q['den'])-q['rms']; o, d = o-r, d-r
        print(f"{k} n={q['n']}: ruido total  MC50 {ruido(rd):6.1f}  jogo {ruido(d):6.1f} dB | meias ordens (soma) MC50 {10*np.log10((10**(ro[0::2]/10)).sum()):6.1f} jogo {10*np.log10((10**(o[0::2]/10)).sum()):6.1f}")
        print('   ordens 1-10 dif', np.round((o-ro)[[1,3,5,7,9,11,13,15,17,19]], 0).astype(int), '| meias .5-9.5 dif', np.round((o-ro)[0:20:2], 0).astype(int)); print('   ruido dif        ', np.round(d-rd, 0).astype(int))
