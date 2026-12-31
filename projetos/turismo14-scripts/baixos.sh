for c in ${1:-polo ka etios onix-hatch onix-sedan celta-2p corsa-2p}; do echo $c; done | xargs -P2 -I{} sh -c 'python foto.py {}.blend e-{}.png pf,pt 660x330 >/dev/null 2>&1'
python - <<'P'
from PIL import Image
S=Image.new('RGB',(2640,1320)); [S.paste(Image.open(f'e-{c}.png'),((i%2)*1320,(i//2)*330)) for i,c in enumerate('polo ka etios onix-hatch onix-sedan celta-2p corsa-2p'.split())]; S.save('baixos.png')
P
