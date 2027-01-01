"""Luzes 3D de cada carro. Uso: python tools/luzes/carros.py <carro> [saida.glb]. Le o modelo do jogo SEM luz 3D (git show da versao anterior, se ja tiver) e grava por cima.
Medidas (mm) no quadro da peca. F = foto do carro real; E = estimado."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb import Glb
from luz3d import Luz, macia, ret, roda
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'game', 'carros')


def nos(g, *nomes): return [i for n in nomes for i, x in enumerate(g.j['nodes']) if x.get('name') == n]


def vettore(g):
    """Farol: contorno e sobrancelha escura da foto do no 01 (F); cubas contadas na foto, posicao E. Lanterna: nenhuma foto da traseira, divisao E."""
    no = nos(g, 'carroceria'); t = 0
    for s in (1, -1):
        c = macia([(150, 47), (95, 48), (30, 40), (-30, 33), (-80, 21), (-128, 2), (-158, -20), (-173, -41), (-158, -51), (-113, -52), (-20, -52), (41, -51), (92, -43), (124, -20), (142, 10)], cantos=(0, 7)).buffer(-.007).buffer(.007)
        l = Luz(g, no, (.708, .513, -1.857), (.791, .268, -.549), s, c); print('folga da folha', round(l.forma()*1000, 1), 'mm'); A = l.eixo((.28, .05, -.96)); l.corta(); l.troca(('farol',), 'livery')
        dentro = macia([(134, 28), (80, 26), (20, 18), (-40, 8), (-90, -8), (-122, -28), (-132, -44), (-110, -47), (-20, -47), (41, -46), (88, -38), (116, -16), (130, 8)], cantos=(0, 6))
        l.moldura('farol_mold'); l.parede('farol_fundo', c, -.002, -.052, .006); l.chapa('farol_fundo', c.buffer(-.005), -.052, passo=.02); l.chapa('lente', c.buffer(-.0015), -.0005)
        l.chapa('farol_fundo', c.buffer(-.002).difference(dentro), -.006, passo=.02); l.parede('farol_cinza', dentro, -.006, -.046, .004); l.escamas('farol_cinza', dentro.buffer(-.004), -.046, .012, .003); l.parede('lente', dentro.buffer(-.004), -.004, -.007, .0)
        l.cuba(76, -6, 25, -.022, A); l.cuba(14, -14, 23, -.022, A); l.cuba(-44, -23, 16, -.018, A, ref='refletor', lamp='bulbo_ambar'); [l.led(u, v, 3.2, -.012, A, m) for u, v, m in ((-82, -33, 'led_posicao'), (-95, -35, 'lampada'), (-108, -37, 'led_posicao'))]      # o do meio puxa o clarao da noite para a frente da lataria
        t += l.fecha()
        c = ret(-110, -55, 110, 51, 30); l = Luz(g, no, (.53, .717, 1.70), (.195, .443, .875), s, c); print('folga da folha', round(l.forma()*1000, 1), 'mm'); A = l.eixo((.10, .12, 1)); l.corta(); l.troca(('lanterna',), 'livery')
        d = .0025; g1, g2, g3 = [c.buffer(-.004).intersection(ret(a, -60, b, 60, 0)).buffer(-.0) for a, b in ((-4, 120), (-58, -8), (-120, -62))]; l.moldura('farol_mold'); l.chapa('farol_mold', c.buffer(-.001).difference(g1.union(g2).union(g3)), -.0035, passo=.03)
        for p, lente, fundo in ((g1, 'lanterna_lente', 'lanterna_fundo'), (g2, 'ambar', 'refletor_ambar'), (g3, 'lente_re', 'refletor')): l.chapa(lente, p, -.001, .003); l.parede(fundo, p, -.002, -.034, .003); l.escamas(fundo, p.buffer(-.002), -.034, .010, .003)
        l.cuba(31, 21, 21, -.012, A, ref='lanterna', lamp='red_light', aro='lanterna_fundo', corpo='lanterna_fundo'); l.cuba(31, -26, 21, -.012, A, ref='lanterna', lamp='red_light', aro='lanterna_fundo', corpo='lanterna_fundo'); l.cuba(-33, -2, 20, -.012, A, ref='refletor_ambar', lamp='bulbo_ambar', aro='refletor_ambar', corpo='refletor_ambar'); l.cuba(-82, -2, 17, -.012, A, lamp='bulbo', corpo='refletor')
        t += l.fecha()
    return t



def aldee118(g):
    """Nas fotos do no 118 (F) o farol de rua esta fechado e pintado de azul; quem ilumina sao dois LED quadrados no para-choque, em chapa preta com parafusos. Traseira sem foto: divisao do modelo antigo (ambar em cima, vermelho embaixo, re por dentro), E."""
    no = nos(g, 'carroceria'); t = 0
    for s in (1, -1):
        Luz(g, no, (.506, .485, -2.0), (0, 0, -1), s, ret(-190, -70, 190, 80)).plana().troca(('farol',), 'livery')
        l = Luz(g, no, (.579, .312, -2.06), (.08, .05, -1), s, ret(-69, -43, 69, 43, 9)); print('folga da folha', round(l.forma(.006, .022)*1000, 1), 'mm'); A = l.eixo((.03, .02, -1)); l.corta(.07, .04); l.troca(('farol',), 'escuro', .01)
        q = ret(-38, -34, 38, 34, 8); l.moldura('farol_mold', r=.003); l.chapa('farol_mold', l.c.buffer(-.001).difference(q), .001, passo=.02); l.parede('farol_mold', q, .001, .009, -.0, False); l.moldura('farol_mold', q, .003, .012, False, .009); l.parede('farol_fundo', q, .009, -.016, .002); l.chapa('farol_cinza', q, -.016, passo=.02); l.chapa('lente', q, .0085, .0015)
        for u in (-17.5, 17.5):
            for v in (-15.5, 15.5): l.cuba(u, v, 13, .002, A, lamp='lampada', n=20, bulbo=.42, manga=14)
        [l.led(u, v, 3.6, .001, (0, 0, 1), 'refletor', 8) for u in (-56, 56) for v in (-20, 20)]; t += l.fecha()
        from shapely.geometry import Polygon
        c = Polygon(np.array([(-203, -80), (-203, 71), (184, 72), (198, -80)])/1000).buffer(-.010).buffer(.010); l = Luz(g, no, (.558, .594, 1.647), (.19, .03, .98), s, c); print('folga da folha', round(l.forma(.008, .024)*1000, 1), 'mm'); A = l.eixo((.06, .03, 1)); l.corta(.06, .05); l.troca(('lanterna', 'pisca', 'farol'), 'livery', .03)
        g1, g2, g3 = [c.buffer(-.005).intersection(ret(*x, 0)) for x in ((-108, -90, 220, -1.5), (-108, 3.5, 220, 90), (-220, -90, -113, 90))]; l.moldura('farol_mold', r=.0045); l.chapa('farol_mold', c.buffer(-.001).difference(g1.union(g2).union(g3)), -.003, passo=.04)
        for p, lente, fundo in ((g1, 'lanterna_lente', 'lanterna_fundo'), (g2, 'ambar', 'refletor_ambar'), (g3, 'lente_re', 'refletor')): l.chapa(lente, p, -.0005, .003, .02); l.parede(fundo, p, -.002, -.036, .003); l.escamas(fundo, p.buffer(-.002), -.036, .012, .003)
        for u in (-55, 40, 135): l.cuba(u, -39, 31, -.012, A, ref='lanterna', lamp='red_light', aro='lanterna_fundo', corpo='lanterna_fundo'); l.cuba(u-3, 36, 28, -.012, A, ref='refletor_ambar', lamp='bulbo_ambar', aro='refletor_ambar', corpo='refletor_ambar')
        l.cuba(-156, -4, 35, -.012, A, lamp='bulbo', corpo='refletor'); t += l.fecha()
    return t


def aldee_spyder(g):
    """Duas redondas de cada lado, no nicho da traseira (posicao do modelo; sem foto da traseira, E). Os dois farois de LED do capo ja tem corpo e leds (F) e ganham so a lente."""
    no = nos(g, 'carroceria'); t = 0; g.tira('cabine', ('dark', 'red_light'), (.48, .49, 1.44, .78, .615, 1.49))
    for s in (1, -1):
        Luz(g, no, (.64, .555, 1.485), (0, 0, 1), s, ret(-250, -75, 210, 75)).plana().troca(('lanterna',), 'livery', .03)
        for x in (.545, .715): l = Luz(g, no, (x, .553, 1.474), (0, 0, 1), s, roda(0, 0, 53)).plana(); l.corta(.05, .004); l.redonda(51); t += l.fecha()
    return t


def mrx(g):
    """Duas redondas em cada casulo, como na foto do no 65 (F: posicao e diametro; miolo E)."""
    t = 0
    for s, a in ((1, 'R'), (-1, 'L')):
        for i, x in ((0, .654), (1, .786)):
            i = i if any(n.get('name') == 'lanterna_%s%dred_light0.057' % (a, i) for n in g.j['nodes']) else i; alvo = [q for q in nos(g, *['lanterna_%s%dred_light0.057' % (a, k) for k in (0, 1)])]; c = {q: abs(g.le([p for p in g.pecas() if p[0] == q][0])['a']['POSITION'].mean(0)[0]-x) for q in alvo}; n = min(c, key=c.get); nm = g.j['nodes'][n]['name'][:11]
            for z in ('dark0.064', 'red_light0.057', 'red_light0.03'): g.tira(nm+z)
            l = Luz(g, [n]+nos(g, 'casulo_'+a), (x, .497, 1.612), (0, 0, 1), s, roda(0, 0, 60)).plana(); l.corta(.05, .005); l.redonda(58); t += l.fecha()
    return t


def mc40(g):
    """Redonda de LED atras da tela: aro escuro, lugar e inclinacao do modelo medido (F); caneca, leds e lente E."""
    t = 0
    for s, a in ((1, 'R'), (-1, 'L')):
        for z in ('lamp_', 'lamp_aro_'): [g.tira(z+a+k) for k in ('', '1', '2')]
        l = Luz(g, nos(g, 'lamp_'+a), (.656, .4745, 1.628), (0, -.1, .995), s, roda(0, 0, 68)).plana(); l.redonda(67, leds=12, prof=24); t += l.fecha()
    return t


mc40_2022 = mc40

if __name__ == '__main__':
    import glob
    a = sys.argv[1]; p = glob.glob(os.path.join(RAIZ, '*', a+'.glb'))[0]; g = Glb(sys.argv[3] if len(sys.argv) > 3 else p); assert not any(m.get('extras', {}).get('luz3d') for m in g.j['materials']), 'ja tem luz 3D: parta da versao anterior'
    t = globals()[a](g); q = sys.argv[2] if len(sys.argv) > 2 else p; n = g.tam; g.salva(q); print(a, '+%d triangulos' % t, 'de %.2f para %.2f MB' % (n/1e6, os.path.getsize(q)/1e6))
