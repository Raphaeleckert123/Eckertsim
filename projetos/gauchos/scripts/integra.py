import re,sys
R='/home/user/eck/';C={
 'mr18':dict(spec=14,som='SOM_MR18',ids=['mr18'],fn='mr18',medida='{2.17, 1.95, .91, false}',classe='{nullptr, "P2"}, 2',nota='correu o Gaucho de Endurance de 2013 a 2017, antes da divisao atual: P2 e proposta nossa'),
 'ajr':dict(spec=15,som='SOM_AJR',ids=['ajr'],fn='ajr',medida='{2.64, 2.63, .99, false}, {0, 1000}',classe='{nullptr, "P1"}, 0',nota='P1 2025, V8 GM: 1.000 kg e restritor de 44 mm'),
 'gt40_p2':dict(spec=16,som='SOM_GT40_P2',ids=['gt40_p2','gt40_p2_preto'],fn='gt40_p2',medida='{2.40, 2.00, 1.0, false}',classe='{nullptr, "P2"}, 0',nota='')}
k=sys.argv[1];c=C[k];ids=c['ids'];fn=c['fn']
def ed(f,*subs):
    p=R+f;t=open(p,encoding='utf-8',newline='').read()
    for a,b,n in subs:
        assert t.count(a)>=1,(f,a);t=t.replace(a,b,n) if n else t.replace(a,b)
    open(p,'w',encoding='utf-8',newline='').write(t)
q=''.join(f'"{i}", ' for i in ids)
ed('engine/src/interface/menu.cpp',('"vettore_hayabusa", "minelli_m3"' if k=='mr18' else f'"{list(C)[list(C).index(k)-1]}", "minelli_m3"', None,0) and (', "minelli_m3", "minelli_m3_azul"',f', {q}"minelli_m3", "minelli_m3_azul"',0),('{"minelli_m3", "Minelli M3 (F',open(f'/home/user/w/menu_{k}.txt',encoding='utf-8').read().strip()+' {"minelli_m3", "Minelli M3 (F',1))
ed('engine/src/jogo/sim.cpp',(f': CarSpec(); base_',f': m == {c["spec"]} ? {fn}_spec() : CarSpec(); base_',1))
ed('native/src/corrida/grade.h',('"vettore_hayabusa", ',f'"vettore_hayabusa", "{ids[0]}", ',1) if k=='mr18' else ('"minelli_m3", "techspeed", "ir18_road"',f'"{ids[0]}", "minelli_m3", "techspeed", "ir18_road"',1))
L=''.join(f'        {{"{i}", {c["classe"]}, {c["medida"]}}},'+(f'      // {c["nota"]}' if c['nota'] and i==ids[0] else '')+'\n' for i in ids)
ed('native/src/corrida/campeonato.h',('        {"minelli_m3", {nullptr',L+'        {"minelli_m3", {nullptr',1))
ed('native/src/carro/car.h',('#include "carros/techspeed.h"\n',f'#include "carros/{fn}.h"\n#include "carros/techspeed.h"\n',1))
ed('native/src/rede/sala.h',('{"minelli_m3", minelli_m3_spec}',''.join(f'{{"{i}", {fn}_spec}}, ' for i in ids)+'{"minelli_m3", minelli_m3_spec}',1))
ed('build.py',('"carros/techspeed.h",',f'"carros/techspeed.h", "carros/{fn}.h",',1))
ed('native/src/som/motores/perfil.h',('SOM_N }',f'{c["som"]}, SOM_N }}',1))
ed('native/src/som/motores/perfis.h',('#include "minelli_m3.h"\n',f'#include "minelli_m3.h"\n#include "{fn}.h"\n',1),('case SOM_MINELLI: return som_minelli();',f'case SOM_MINELLI: return som_minelli(); case {c["som"]}: return som_{fn}();',1))
ed('conteudo/carros/registro.h',('#include "techspeed/cockpit.h"\n',f'#include "techspeed/cockpit.h"\n#include "{fn}/cockpit.h"\n',1),('    };\n    n = (int)',''.join(f'        {{"{i}", "{i}", "native/src/carros/{fn}.h", "{c["som"]}", nullptr, &cockpit_{fn}()}},\n' for i in ids)+'    };\n    n = (int)',1),('    return nullptr;\n}',f'    if (!std::strncmp(id, "{fn}", {len(fn)})) return &cockpit_{fn}();\n    return nullptr;\n}}',1))
ed('native/tests/carros_novos_test.cpp',('{"minelli", minelli_m3_spec}',f'{{"minelli", minelli_m3_spec}}, {{"{fn}", {fn}_spec}}',1))
ed('tools/escola.py',('minelli_m3,techspeed',f'{fn},minelli_m3,techspeed',1))
