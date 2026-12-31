p='/home/user/eck/tools/tripo/carros/ajr_limpa.py';s=open(p).read()
def r(a,b):
    global s
    assert a in s,a[:70];s=s.replace(a,b)
r("for s in preto: V, F = risca(V, F, s(V))","""# pintura do 46 de Guapore 2026: laranja no alto do bico com filete branco e o V preto embaixo do para-brisa; vermelho no flanco (2 laranja, 3 branco, 4 vermelho)
qn = [-420, -330, -200, -100, 0, 100, 200, 300, 380, 450, 600, 750, 900]; ln = lambda f: np.interp(f, qn, [364, 359, 346, 335, 313, 286, 260, 230, 212, 195, 160, 135, 112]); zn = lambda f: np.interp(f, qn, [534, 539, 541, 533, 528, 521, 506, 483, 460, 438, 383, 319, 255])-34
def bico_(rec): return lambda V: mx(l_(V)-ln(f_(V))+rec, zn(f_(V))-z_(V), f_(V)-700+rec, 190+rec-400*(l_(V)/300)**2.4-f_(V), -250-f_(V))
tinta = [(3, bico_(5)), (2, bico_(15)), (4, lambda V: mx(540-l_(V), z_(V)-452, f_(V)+1190, -2440-f_(V), np.interp(f_(V), [-2440, -1500, -1190], [80, 150, 235])-z_(V)))]
for s in preto+[q for _, q in tinta]: V, F = risca(V, F, s(V))""")
r("cl[np.logical_or.reduce([s(m) < 0 for s in preto])] = 0;","\nfor c_, q in tinta: cl[q(m) < 0] = c_\ncl[np.logical_or.reduce([s(m) < 0 for s in preto])] = 0;")
open(p,'w').write(s)
p='/home/user/eck/tools/tripo/carros/ajr.py';s=open(p).read()
r("m('branco', (.72, .72, .72), .25, 0, 1.)","m('branco', (.30, .31, .33) if CINZA else (.72, .72, .72), .28, 0, 1.); m('vermelho', (.30, .31, .33) if CINZA else (.62, .022, .012), .28, 0, 1.); m('louca', (.72, .72, .72), .25)")
r("['escuro', 'livery', 'laranja', 'carbon']","['escuro', 'livery', 'laranja', 'branco', 'vermelho']")
r(".034, 'branco', 28)",".034, 'louca', 28)")
r("grava(os.path.abspath(sys.argv[3]))","""if not CINZA:                                            # numero 46: amarelo no bico, branco na chapa de tras
    P_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ajr_46_%s.png'); placa('num_bico', co, (.812*E, 0, .30*E), .150*E, .118*E, P_ % 'amarelo', (-.45, 0, -.89), (-.89, 0, .45), .0015)
    for s in (1, -1): placa('num_lado_%d' % s, co, (-3.205*E, s*.95*E, .285*E), .250*E, .195*E, P_ % 'branco', (0, -s, 0), (0, 0, 1), .0015)
grava(os.path.abspath(sys.argv[3]))""")
open(p,'w').write(s)
from PIL import Image,ImageDraw,ImageFont
f='/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
import os
if not os.path.exists(f):
    import glob;f=[x for x in glob.glob('/usr/share/fonts/opentype/inter/*') if 'Display-Bold.' in x or 'Display-Black' in x][0]
for n,c in(('amarelo',(255,214,0)),('branco',(236,236,236))):
    im=Image.new('RGB',(512,400),(29,29,32));d=ImageDraw.Draw(im);ft=ImageFont.truetype(f,380);b=d.textbbox((0,0),'46',font=ft);t=Image.new('RGB',(b[2]-b[0],b[3]-b[1]),(29,29,32));ImageDraw.Draw(t).text((-b[0],-b[1]),'46',font=ft,fill=c);t=t.resize((460,330));im.paste(t,(26,35));im.save('/home/user/eck/tools/tripo/carros/ajr_46_%s.png'%n)
