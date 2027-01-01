#!/bin/bash
# copia o repositorio para a arvore de teste (mingw/wine), sem tocar no repositorio
S=/home/claude/eckertsim; T=/root/w/src0
rsync -a --delete --exclude .git --exclude build --exclude game --exclude build.py $S/ $T/ ; ln -sfn $S/game $T/game; mkdir -p $T/build
python3 - <<'P'
import re
s=open('/home/claude/eckertsim/build.py').read()
s=s.replace('R/"toolchain/llvm/bin/x86_64-w64-mingw32-clang++.exe"','"x86_64-w64-mingw32-g++-posix"').replace('R/"toolchain/llvm/bin/llvm-ar.exe"','"x86_64-w64-mingw32-ar"').replace('(os.cpu_count() or 4) - 4','4').replace('JOBS = max(2,','JOBS = max(4,')
s=s.replace('"-DUNICODE",','"-DUNICODE", "-DD3D12_RESOURCE_STATE_ALL_SHADER_RESOURCE=((D3D12_RESOURCE_STATES)0xC0)", "-fpermissive", "-w",',1)
open('/root/w/src0/build.py','w').write(s)
import glob
def sub(p,a,b):
    t=open(p).read();assert a in t,(p,a);open(p,'w').write(t.replace(a,b))
g=glob.glob('/root/w/src0/engine/src/*/gpu.cpp')[0];sub(g,'D3D_FEATURE_LEVEL_12_0','D3D_FEATURE_LEVEL_11_0')
sub('/root/w/src0/engine/src/desenho/desenho.h','bool operator==(const Grafico &) const = default','bool operator==(const Grafico &o) const { return !__builtin_memcmp(this, &o, sizeof *this); }')
P
python3 - <<'P'
p='/root/w/src0/engine/src/jogo/jogo.cpp';t=open(p).read()
a='for (int k = 0; k < 5; k++) { while (t < onde[k])';assert a in t
t=t.replace(a,'const char *vq = std::getenv("FOTO_K"); if (const char *q9 = std::getenv("FOTO_T")) for (auto &zz : onde) const_cast<double &>((const double &)zz) = atof(q9); for (int k = 0; k < 5; k++) { if (vq && !strchr(vq, 48 + k)) continue; while (t < onde[k])');i=t.index('vista_ = k; for (int i = 0; i < 90;');t=t[:i]+t[i:].replace('i < 90;','i < 8;',1);open(p,'w').write(t)
P
