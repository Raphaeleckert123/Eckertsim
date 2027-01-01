import sys,re,subprocess,numpy as np
R='/home/claude/eckertsim/native/';sys.path.insert(0,'.')
car=sys.argv[1]
C={'mcr':dict(tag='SOM_MCR',ant='SOM_TNBR',rm=7400,alvo=(-1.8,-6,-9,-22,-34,-45),spec='mcr_spec',troca=('mcr.h','SOM_SIGMA'),
 cab='// Som do MCR no 71: VW 1.8 8V turbo (motor publicado em curvados.com.br, 2026). Sem onboard medida: tudo (E). Turbina pequena num oito valvulas que respira pouco: cheio embaixo, rouco no meio, espirro longo e grosso; cockpit aberto.',
 p='"MCR VW 1.8 8V turbo", true, .90, 1.20, .85, .50, 1.10, 1.05, 0, 0, .026, 0, 1.45, 1.05, 1.45, 1.10, 23',
 f='''    case SOM_MCR:        // VW AP 1.8 8V turbo (81 x 86,4 mm): duas valvulas, comando manso, coletor de ferro desigual e saida lateral de bom diametro; rouco e cheio
        s = quatro(1.781, .9375, 8.5, 7400, {.26, .34, .48, .38}); s.idle = 1500; s.rodRatio = 1.67; s.breath = .88; sopra(s, 1.4); s.headerDia = .038; s.evo = 122; s.evc = 382; s.burnVar = .07; s.exhaust = {{.95, .070, 6500, .96}}; s.steep = .95; s.inLevel = .38; s.runnerLen = .28;
        f = {s, .55, {0, 0, 0, 0, 0, 0, 0, 0, 0}}; return true;'''),
'dtr01':dict(tag='SOM_DTR01',ant='SOM_MCR',rm=7900,alvo=(-6,-2.2,-12,-17,-28,-42),spec='dtr01_spec',troca=('dtr01.h','SOM_MC40'),
 cab='// Som do DTR-01 no 110: Honda K20 turbo (motor publicado, docs/dtr01.md). Sem onboard medida: tudo (E). O mesmo motor do MC40, outra montagem: dois canos curtos atras, turbina maior e cabine fechada; agudo de quatro cilindros 16V por cima, espirro seco.',
 p='"DTR-01 Honda K20 turbo", true, 1.10, .95, 1.10, 1.05, .90, 1.10, 0, 0, .036, .35, .75, 1.30, 1.25, .75, 31',
 f='''    case SOM_DTR01:      // Honda K20 turbo (86 x 86 mm): coletor tubular quase igual, turbina grande e dois canos curtos; sobe limpo e canta alto
        s = quatro(1.998, 1., 9.5, 7900, {.50, .54, .58, .52}); s.idle = 1500; s.breath = 1.2; sopra(s, 1.3); s.headerDia = .043; s.evo = 118; s.evc = 386; s.ivo = 334; s.ivc = 604; s.burnVar = .025; s.exhaust = {{.70, .076, 9500, .97}}; s.steep = 1.1; s.inLevel = .40; s.runnerLen = .22;
        f = {s, .4, {0, 0, 0, 0, 0, 0, 0, 0, 0}}; return true;''')}
c=C[car];m=R+'src/som/motores/'
def sub(p,a,b):
    t=open(p).read();assert a in t,(p,a);open(p,'w').write(t.replace(a,b,1))
if '--so-mede' not in sys.argv:
    sub(m+'perfil.h',', SOM_N }',', %s, SOM_N }'%c['tag']);open(m+car+'.h','w').write(c['cab']+'\n#pragma once\n#include "perfil.h"\ninline const SomMotor &som_%s() { static const SomMotor p{%s}; return p; }\n'%(car,c['p']))
    t=open(m+'perfis.h').read();k=t.index('inline const SomMotor &som_motor(');t=t[:k]+'#include "%s.h"\n'%car+t[k:];t=t.replace('        default: return som_ir18();','        case %s: return som_%s();\n        default: return som_ir18();'%(c['tag'],car));open(m+'perfis.h','w').write(t)
    t=open(m+'fichas_gases.h').read();i=t.index('    case SOM_TNBR:');i=t.index('return true;',i)+len('return true;');open(m+'fichas_gases.h','w').write(t[:i]+'\n'+c['f']+t[i:])
    a,b=c['troca'];sub(R+'src/carros/'+a,'c.som = '+b,'c.som = '+c['tag']);t=open(R+'src/carros/'+a).read();t=re.sub(r'      // som do [^\n]*provisorio','',t);open(R+'src/carros/'+a,'w').write(t)
    sub(R+'tests/som_mostra.cpp','{"mr18", mr18_spec}','{"mr18", mr18_spec}, {"%s", %s}'%(car,c['spec']));sub(R+'tests/som_carros_test.cpp','SOM_TNBR};','SOM_TNBR, %s};'%c['tag']) if 'SOM_TNBR};' in open(R+'tests/som_carros_test.cpp').read() else sub(R+'tests/som_carros_test.cpp','SOM_MCR};','SOM_MCR, %s};'%c['tag'])
    g='/home/claude/eckertsim/conteudo/carros/registro.h';t=open(g).read();L=t.split('\n');L=[l.replace(b,c['tag']) if '"%s", "%s"'%(car,car) in l else l for l in L];open(g,'w').write('\n'.join(L))
    (open(m+'ondas/%s.h'%car,'w')).write('#pragma once\nnamespace onda_%s { using onda_sigma::N; }\n'%car)
    t=open(m+'ondas/todas.h').read();t=t.replace('struct OndaDoCarro','#include "%s.h"\nstruct OndaDoCarro'%car,1);t=t.replace('}};','}, {%s, onda_%s::N}};'%(c['tag'],car));open(m+'ondas/todas.h','w').write(t)
FL='-std=c++20 -O2 -march=x86-64-v2 -ffast-math -Isrc -Isrc/som -Isrc/carro -Isrc/pista -Isrc/base -Isrc/fisica -w'
def sh(x): r=subprocess.run(x,shell=True,cwd=R,capture_output=True,text=True);assert r.returncode==0,(x,(r.stderr+r.stdout)[-700:])
subprocess.run('mkdir -p /tmp/b',shell=True);idx=[e.strip() for e in re.search(r'\{(.*?)\}',open(m+'perfil.h').read()).group(1).split(',')].index(c['tag'])
sh('g++ %s -c src/carro/car.cpp -o /tmp/b/car.o & g++ %s -c src/pista/track.cpp -o /tmp/b/track.o; wait'%(FL,FL))
import mede;mede.RM[car]=c['rm'];F=[60,120,250,500,1000,2000,3500,6000,10000];bc=np.log([200,630,1400,2800,5600,10500])
for it in range(4):
    sh('g++ %s tests/gera_ondas.cpp -o /tmp/b/gera -lpthread'%FL);sh('/tmp/b/gera %d %s src/som/motores/ondas/%s.h'%(idx,car,car));sh('g++ %s tests/som_mostra.cpp /tmp/b/car.o /tmp/b/track.o -o /tmp/b/mostra -lpthread'%FL)
    a=10*np.log10(np.mean([10**(np.array(mede.med(car,fr,1)[3])/10) for fr in (.72,.88,.97)],0));d=np.array(c['alvo'])-a;print(it,a.round(1),'falta',d.round(1))
    if it==3 or abs(d).max()<1.5: break
    t=open(m+'fichas_gases.h').read();g=re.search(r'(case %s:.*?f = \{s, [.\d]+, \{)([^}]*)(\}\};)'%c['tag'],t,re.S);eq=np.array([float(v) for v in g[2].split(',')])+.85*np.interp(np.log(F),bc,d);eq-=eq.max()-4;eq=np.clip(eq,-26,6);open(m+'fichas_gases.h','w').write(t[:g.start(2)]+', '.join(str(int(round(v))) for v in eq)+t[g.end(2):])
