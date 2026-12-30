R=$(cd "$(dirname "$0")/../.." && pwd); O=${O:-$R/build/mingw}; mkdir -p $O; CXX=x86_64-w64-mingw32-g++-posix      # compila os objetos no Linux; antes, $O/gen/assinatura.h (build.py gera)
F="-std=gnu++20 -fno-char8_t -include $R/tools/mingw/falta.h -O2 -w -DNOMINMAX -DWIN32_LEAN_AND_MEAN -DUNICODE -D_UNICODE -I$O/gen -iquote $R/native/src $(for d in $R/native/src/*/ $R/engine/src/*/; do echo -n "-iquote $d "; done)"
export CXX F O; ls $R/engine/src/*/*.cpp $(find $R/native/src -name '*.cpp' ! -name 'gd_*') | xargs -P 2 -I{} bash -c 'b=$(basename {} .cpp); [ $O/$b.o -nt {} ] && [ -z "$TUDO" ] || $CXX $F -c {} -o $O/$b.o 2>$O/$b.err && true || { echo FALHA $b; grep -m4 error: $O/$b.err | cut -c1-400; }'
echo fim $(ls $O/*.o | wc -l)
