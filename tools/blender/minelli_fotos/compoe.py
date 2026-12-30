# compoe.py renders_%s.png saida_%s.jpg: foto | cinza | cinza por cima da foto (MINELLI_FOTOS aponta a pasta)
import os, sys; from PIL import Image
F = os.environ.get('MINELLI_FOTOS', 'fotos')+'/fotos/azul-1000339'; J = dict(L=('512', (130, 80, 720, 320)), Q=('513', (130, 155, 500, 405)), F=('514', (77, 120, 478, 434)))
for k, (n, bx) in J.items():
    if not os.path.exists(sys.argv[1] % k): continue
    b = Image.open(F+n+'.jpg').convert('RGBA'); a = Image.open(sys.argv[1] % k).convert('RGBA').resize(b.size, 1).crop(bx); b = b.crop(bx); t = (960, int((bx[3]-bx[1])*960/(bx[2]-bx[0]))); a, b = a.resize(t, 1), b.resize(t, 1)
    l = Image.new('RGBA', t, (222, 224, 227, 255)); l.alpha_composite(a); v = a.copy(); v.putalpha(a.getchannel('A').point(lambda x: int(x*.5))); o = b.copy(); o.alpha_composite(v); I = Image.new('RGB', (2880, t[1]))
    for x, q in enumerate((b, l, o)): I.paste(q.convert('RGB'), (960*x, 0))
    I.save(sys.argv[2] % k, quality=92)
