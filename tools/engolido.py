"""Acusa codigo que ficou dentro de comentario de linha (edicao que juntou duas linhas). Sai com 1 se achar."""
import re, sys
from pathlib import Path
R = Path(__file__).resolve().parent.parent; n = 0
for f in sorted([*R.glob("native/src/**/*"), *R.glob("engine/src/**/*"), *R.glob("conteudo/**/*"), *R.glob("native/tests/*.cpp")]):
    if f.suffix not in (".h", ".cpp", ".inc"): continue
    for i, l in enumerate(f.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        p = re.sub(r'"(\\.|[^"\\])*"', '""', l); k = p.find("//")
        if k > 0 and p[:k].strip() and re.search(r"(std::\w+\(|\w\s*[+\-*]=\s*[^=;]+;|[\w\])](\.|->)\w+\s*=\s*[^=;]+;|\bvt\s*=\s*[^=;]+;|\w=\w+\(.*;|\w\([^()]*\);|\breturn\b.*;|\bconst (float|double|int|bool|Cor) \w+ = |\bfor\s*\(|\belse \w+[(.]|\bif\s*\()", p[k+2:]): n += 1; print(f"{f.name}:{i}: codigo dentro do comentario? {p[k:k+140]}")
sys.exit(n > 0)
