p='/home/user/eck/tools/tripo/carros/ajr_limpa.py';s=open(p).read()
def r(a,b):
    global s
    assert a in s,a[:70];s=s.replace(a,b)
i=s.index("V, F = derrete(V, F, CIMA, [(168, -1500)");j=s.index("w = np.clip((V[:, 0]+1650)/250")
s=s[:i]+'''R = raios(V, F); Y, X_ = [q.ravel() for q in np.meshgrid(np.arange(-1720, -690, 14.), np.arange(4, 440, 9.))]; q, ir, _ = R.intersects_location(np.c_[Y, X_, 0*Y+3000], np.broadcast_to([0, 0, -1.], (len(Y), 3)), multiple_hits=False); y, x, z = q.T; an = (z > 780) & (((x > 335) & (z > 830)) | ((y > -880) & (y < -720)) | ((y < -1530) & (x > 95)))
B_ = lambda y, x: np.stack([((y+1200)/500)**i*(x/400)**(2*k) for i in range(6) for k in range(4) if i+2*k < 8], 1); w = np.ones(an.sum()); 
for _ in range(8): co = np.linalg.lstsq(B_(y[an], x[an])*w[:, None], z[an]*w, rcond=None)[0]; e = z[an]-B_(y[an], x[an])@co; w = 1/(1+(e/6)**2)
print('teto liso: resto', np.percentile(abs(e), [50, 90]).round(1)); a = abs(V[:, 1]); k = (a > 146) & (a < 372) & (V[:, 0] > -1580) & (V[:, 0] < -840) & (V[:, 2] > 820); d = B_(V[k, 0], a[k])@co-V[k, 2]; u = lambda t: np.clip(t, 0, 1)**2*(3-2*np.clip(t, 0, 1)); m = abs(d) < 60; g_ = u((a[k]-146)/26)*u((372-a[k])/45)*u((V[k, 0]+1580)/70)*u((-840-V[k, 0])/60)*m; V[np.where(k)[0], 2] += d*g_; print('teto andou', np.percentile(abs(d*g_), [50, 95, 100]).round(1))
'''+s[j:]
r("((a > 630) | (k[:, 2] < 62)","((a > np.interp(k[:, 0], [-1185, -950, -700], [760, 700, 620])) | (k[:, 2] < 62)")
r("505-l_(V), -1900-f_(V))","505-l_(V), -1900-f_(V), f_(V)+1185), lambda V: mx(z_(V)-171, l_(V)-560, f_(V)-700, -420-f_(V))")
r("V, F = risca(V, F, np.maximum(-1185-V[:, 0], V[:, 2]-62))","V, F = risca(V, F, np.maximum(-1185-V[:, 0], V[:, 2]-62)); V, F = risca(V, F, np.maximum(700-V[:, 0], V[:, 2]-171)); V, F = risca(V, F, np.maximum(abs(V[:, 1])-45, np.interp(V[:, 0], [-3385, -3275, -2750, -2250, -1960], [600, 858, 899, 943, 973])-V[:, 2]))")
r("((a < 62) & (k[:, 0] < -1735) & (k[:, 2] > np.interp(k[:, 0], [-3385, -3275, -2700, -2200, -1650], [560, 815, 862, 905, 960])))","((k[:, 0] > 700) & (k[:, 2] < 171)) | ((a < 45) & (k[:, 0] < -1960) & (k[:, 2] > np.interp(k[:, 0], [-3385, -3275, -2750, -2250, -1960], [600, 858, 899, 943, 973])))")
open(p,'w').write(s)
p='/home/user/eck/tools/tripo/carros/ajr.py';s=open(p).read()
r("# suspensao da frente, lida","""plate('queixo', K.rnd([(.69, .163), (.935, .163), (.935, .174), (.69, .174)], .003, 3), 'l', -.106, .106, 'livery', .002)
fs = np.linspace(-1.60, -2.12, 24); ls = np.linspace(-.066, .066, 9); W = []     # emenda da barbatana com o capo
for f in fs: a, b = topo(f*E, -.070*E)/E, topo(f*E, .070*E)/E; W += [(f, l, (a+b)/2+.0012+.004*(1-(l/.066)**2)) for l in ls]
malha_('emenda', W, [(i*9+j, i*9+j+1, (i+1)*9+j+1, (i+1)*9+j) for i in range(23) for j in range(8)], 'livery')
# suspensao da frente, lida""")
i=s.index("((.779, .469)");j=s.index("): p = X[",i);s=s[:i]+"((.742, .409), (.771, .428), (.797, .447), (.818, .460)"+s[j:]
r("[(.794*E, .385*E), (.782*E, .271*E)]","[(.757*E, .326*E), (.748*E, .213*E)]")
open(p,'w').write(s)
