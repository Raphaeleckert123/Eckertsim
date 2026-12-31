A="${1:-polo ka etios onix-hatch onix-sedan celta-2p corsa-2p}"; V=${2:-34,lado}
for c in $A; do echo $c; done | xargs -P4 -I{} sh -c "python turismo14.py {} \$PWD/{}-limpo.glb {}.blend > b-{}.txt 2>&1"; grep -HE "Error|^tri|calombo" b-*.txt
for c in $A; do echo $c; done | xargs -P2 -I{} sh -c "python foto.py {}.blend q-{}.png $V 900x520 > /dev/null 2>&1"
python - $A <<'P'
import sys; from PIL import Image
C=sys.argv[1:]; I=[Image.open(f'q-{c}.png') for c in C]; w,h=I[0].size; S=Image.new('RGB',(w,h*len(C))); [S.paste(x,(0,h*i)) for i,x in enumerate(I)]; S.save('todos.png'); print(S.size)
P
