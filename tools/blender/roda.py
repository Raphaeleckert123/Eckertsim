import sys,runpy,types,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import curvas_np
for n in ('trimesh','scipy','scipy.interpolate','scipy.optimize','scipy.ndimage'): sys.modules.setdefault(n,types.ModuleType(n))
sys.modules['scipy'].__path__=[]; sys.modules['scipy.optimize'].least_squares=sys.modules['scipy.optimize'].minimize=None      # so o ajuste das cameras usa, e ele ja esta gravado
sys.modules['scipy.interpolate'].CubicSpline=curvas_np.CubicSpline; sys.modules['scipy.interpolate'].PchipInterpolator=curvas_np.PchipInterpolator
a=sys.argv[sys.argv.index('--')+1:]; sys.argv=a; runpy.run_path(a[0],run_name='__main__')

import subprocess      # carro exportado: troca as chapinhas mirror_glass_* por espelhos modelados
_py=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','cad','venv','Scripts','python.exe')
if not os.path.exists(_py): _py='P:/indysim/tools/cad/venv/Scripts/python.exe'
if 'cinza' not in a and 'previa' not in a:
    for _g in [x for x in a[1:] if x.endswith('.glb') and os.path.exists(x)]: print('ESPELHO',subprocess.run([_py,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','retrovisor.py'),_g],capture_output=True,text=True).stdout.strip()[:120])
