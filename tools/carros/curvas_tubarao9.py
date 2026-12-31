"""Tubarao IX: linhas da frente (quinas) lidas em quatro fotos -> curvas 3D, pelo metodo do MRX (mrx_curvas.py).
Usa as cameras de marcas_tubarao9.py. x esquerda, y cima, z tras, metros. O lado direito e espelhado: cada curva sai uma vez so."""
import sys, json, os, numpy as np
from scipy.optimize import least_squares
from scipy.interpolate import CubicSpline
from scipy.spatial.transform import Rotation as Q
AQ = os.path.dirname(os.path.abspath(__file__)); J = json.load(open(AQ + '/../../data/tubarao9/cameras.json')); E = J['escala']
def pr(k, X):
    c = np.array(J['C'][k]); Y = Q.from_rotvec(c[:3]).apply(np.asarray(X, float) / E - np.array([0, .4, 1.4])); f = np.exp(c[6]); w = f / np.exp(c[5]) + Y[:, 2]; return np.stack([c[3] + f * Y[:, 0] / w, c[4] - f * Y[:, 1] / w], -1)
D = {   # curva: (foto, lado, pontos em px), da ponta para tras
 'bico': [('261','L','805 857 817 830 825 810 835 780 848 740 858 700 874 647'), ('261','R','758 858 745 840 737 815 727 790 712 740 698 700 677 647'), ('225','L','1008 720 1013 680 1018 640 1025 600 1030 560'), ('225','R','937 720 900 680 868 640 835 605 800 570 765 540 730 515'),
          ('216','L','1211 886 1205 850 1195 815 1180 780 1163 745 1145 720'), ('216','R','1147 887 1110 850 1070 810 1030 780 990 750 940 725 890 700'), ('233','L','681 853 705 825 740 795 780 760 820 735 860 710 900 685'), ('233','R','635 848 645 820 655 785 668 750 690 715 715 690')],
 'aba': [('261','L','845 757 870 750 900 745 940 742 957 743'), ('261','R','716 757 680 748 640 744 605 742'), ('225','L','1028 630 1060 618 1100 612 1150 610 1170 611'), ('225','R','845 628 810 618 770 610 720 608 680 612'),
         ('216','L','1190 806 1220 801 1260 797 1300 797'), ('216','R','1030 795 1000 785 960 777 920 773 885 772'), ('233','L','770 772 800 765 840 757 872 752')],
 'fora': [('261','L','1052 850 1062 810 1075 760 1080 700 1078 650'), ('261','R','513 850 503 810 492 760 485 700 480 650'), ('225','L','1334 715 1350 662 1355 610 1347 557'), ('216','L','1467 911 1472 864 1474 826 1474 783 1463 740'),
          ('233','L','928 820 935 792 942 755 951 713'), ('233','R','447 884 438 843 433 801 438 764 449 732')],
 'dentro': [('261','L','1008 850 1002 830 992 790 980 740 975 690'), ('261','R','557 848 563 830 572 790 583 740 590 690'), ('225','L','1262 722 1250 690 1240 650 1228 600 1218 560'), ('216','L','1422 909 1413 892 1401 835 1379 793 1360 750 1341 721'),
            ('233','L','891 822 886 806 879 773 875 741 879 709 891 681'), ('233','R','479 889 491 857 502 820 512 783 519 755')],
 'pe_fora': [('225','L','1284 773 1258 765 1221 736 1198 694 1187 660'), ('216','L','1398 933 1370 914 1341 878 1320 840'), ('233','R','484 919 514 894 542 861 560 822')],
 'pe_bico': [('225','R','909 781 875 752 857 715 841 662'), ('225','L','1027 762 1035 715 1035 662'), ('216','R','1104 935 1085 919 1047 873 1021 826'), ('233','L','704 882 736 866 759 847 773 815 771 778')],
}
I0 = {'bico': [(.09,.17,-.88),(.12,.27,-.62),(.17,.38,-.35),(.23,.47,-.05),(.32,.54,.35)], 'aba': [(.18,.35,-.33),(.28,.365,-.33),(.40,.375,-.33),(.53,.375,-.33)], 'fora': [(.73,.12,-.80),(.76,.30,-.62),(.78,.45,-.40),(.79,.55,-.12)],
      'dentro': [(.62,.12,-.80),(.60,.30,-.62),(.58,.45,-.40),(.56,.56,-.12)], 'pe_fora': [(.62,.07,-.88),(.55,.09,-.72),(.52,.15,-.55),(.50,.22,-.35)], 'pe_bico': [(.15,.07,-.88),(.20,.10,-.72),(.24,.16,-.52),(.26,.23,-.35)]}
def avalia(C, m=120): C = np.asarray(C, float); t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1) ** .6)]; return CubicSpline(t, C, bc_type='natural')(np.linspace(0, t[-1], m))
def dist(k, s, X, P):
    q = pr(k, X * [1 if s == 'L' else -1, 1, 1]); a, ab = q[:-1], np.diff(q, axis=0); w = P[:, None] - a; u = np.clip((w * ab).sum(2) / ((ab ** 2).sum(1) + 1e-9), 0, 1); d = np.linalg.norm(w - u[..., None] * ab, axis=2); return d.min(1), q
def ajusta(n):
    C0 = np.array(I0[n]); O = [(k, s, np.array(t.split(), float).reshape(-1, 2)) for k, s, t in D[n]]
    def f(p):
        C = p.reshape(-1, 3); X = avalia(C, 80); r = []
        for k, s, P in O: d, q = dist(k, s, X, P); r += list(d / 3); 
        if n in ('bico', 'fora', 'dentro'):      # a ponta lida e a ponta da curva
            for k, s, P in O: r += list((pr(k, X[:1] * [1 if s == 'L' else -1, 1, 1])[0] - P[0]) / 6)
        r += list(((C - C0) / [.25, .15, .15]).ravel() * .5); r += list((np.diff(C - C0, 2, axis=0) / .08).ravel() * .4); return np.array(r)
    C = least_squares(f, C0.ravel(), loss='soft_l1', f_scale=2, x_scale=.05, max_nfev=200).x.reshape(-1, 3); X = avalia(C); print(n, C.round(3).tolist(), 'px:', ' '.join('%s%s %.1f' % (k, s, np.median(dist(k, s, X, P)[0])) for k, s, P in O)); return C
if __name__ == '__main__': json.dump({n: ajusta(n).round(4).tolist() for n in D}, open(AQ + '/../../data/tubarao9/curvas_frente.json', 'w'))
