V=${1:-34,tras}; for c in polo ka etios onix-hatch onix-sedan celta-2p corsa-2p; do echo $c; done | xargs -P2 -I{} sh -c "python foto.py {}.blend q-{}.png $V 660x400 > /dev/null 2>&1"
python - <<'P'
from PIL import Image
C='polo ka etios onix-hatch onix-sedan celta-2p corsa-2p'.split(); S=Image.new('RGB',(2640,1600),(120,121,124))
for i,c in enumerate(C): S.paste(Image.open(f'q-{c}.png'),((i%2)*1320,(i//2)*400))
S.save('todos.png')
P
