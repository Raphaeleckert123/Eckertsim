import sys;sys.path.insert(0,'/home/user/eck/tools/tripo')
import numpy as np;from medida import Foto
L,Fr,T=[Foto('t_ajr/ba.npz',i) for i in range(3)]
z1=lambda X,Y:(262+X/5,340+Y/5);z2=lambda X,Y:(662+X*.24,310+Y*.24)
print('LADO l=0,500,800,1000')
for n,p in dict(ponta_cima=(62,688),ponta_baixo=(60,812),bandeja_tras=(295,575),chapa_f=(240,690),pe_f=(235,768),pe_t=(335,800),aleta_t=(468,650),aleta_f=(290,705)).items():print(n,*[L.plano(*z1(*p),1,l)[[0,2]].round() for l in(0,500,800,1000)])
print('ASA lado l=-980,-130,130,980')
for n,p in dict(pl_perto_ft=(1625,185),pl_perto_rt=(1895,190),pl_perto_fb=(1665,585),pl_perto_rb=(1925,595),pl_longe_ft=(1330,110),pl_longe_rt=(1520,105),pl_longe_fb=(1345,300),braco_b=(1330,345),braco_b2=(1435,385),braco_cot=(1450,150),braco_p=(1650,175),barb_topo_t=(1235,183),barb_t=(1300,345),cauda_t=(1455,430),cauda_b=(1530,770),faixa=(1470,470),lamp1=(183,125),lamp2=(255,222),barb_ini=(265,85),asa_f=(1540,195),asa_r=(1700,235)).items():print(n,*[L.plano(*z2(*p),1,l)[[0,2]].round() for l in(-980,-130,130,980)])
print('FRENTE em f=1100,950,800,500 (l,z)')
for n,p in dict(lam_f_baixo=(690,652),lam_f_cima=(690,636),lam_tras=(600,617),canto=(965,652),canto_cima=(957,634),pe_i=(975,667),pe_o=(1081,677),fin=(1052,650),box=(1050,650),asa3_i=(803,607),asa3_o=(928,607),asa3_cima=(815,574),asa3_o2=(921,572),supA=(740,597),supB=(752,632),bico_b=(735,600),dive_i=(1048,606),dive_o=(1074,609),dive_t=(1066,570)).items():print(n,*[Fr.plano(*p,0,f)[1:].round() for f in(1100,950,800,500)])
print('SUSP em f=150,0,-150')
f2=lambda X,Y:(740+(X*1.1325-1040)/3.5,370+Y*1.1325/3.5)
for n,p in dict(sup_int=(1035,385),sup_ext=(1450,378),sup_int2=(1130,390),dir_int=(1130,400),dir_ext=(1420,590),psh_int=(1230,400),psh_ext=(1475,565),inf_int1=(1000,600),inf_int2=(1050,565),inf_ext=(1430,615),cabo_i=(1045,305),cabo_e=(1325,630),mola1=(1050,310),mola2=(1180,390)).items():print(n,np.round(f2(*p)),*[Fr.plano(*f2(*p),0,f)[1:].round() for f in(150,0,-150)])
print('ASA frente f=-3650,-3900')
for n,p in dict(tl=(468,310),bl=(468,343),tr=(917,314),br=(917,346),pb=(470,357)).items():print(n,*[Fr.plano(*p,0,f)[1:].round() for f in(-3650,-3900)])
print('PARABRISA');
