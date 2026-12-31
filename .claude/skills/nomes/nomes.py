"""Confere nomes do Eckert Sim. Uso: nomes.py proxima | nomes.py ramo <nome>"""
import re, subprocess, sys

GRUPOS = "carros pistas fisica som rede tela motor conserta projetos".split()
VAZIAS = "teste tudo novo nova final ajuste ajustes correcao correcoes coisas wip temp tmp".split()
QUEM = "claude duet muse gpt chatgpt grok codex".split()


def publicadas():
    linhas = subprocess.run(["git", "tag", "-l", "v*"], capture_output=True, text=True, check=True).stdout.split()
    # beta nao conta: o numero dela ainda nao saiu
    return [tuple(int(x) for x in t[1:].split(".")) for t in linhas if re.fullmatch(r"v\d+(\.\d+){1,3}", t)]


def proxima(vs):
    a, b, c, d = (max(v + (0,) * (4 - len(v)) for v in vs))
    return f"{a}.{b}.{c}.{d + 1}"


def defeito(nome):
    if nome == "main":
        return None
    m = re.fullmatch(r"versao/(\d+(?:\.\d+){1,3})", nome)
    if m:
        return None
    if nome.count("/") != 1:
        return "falta o grupo: grupo/assunto"
    grupo, resto = nome.split("/")
    if grupo not in GRUPOS:
        return f"grupo '{grupo}' nao existe; use versao, {', '.join(GRUPOS)}"
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", resto):
        return "so minusculas sem acento, numeros e hifen"
    ps = resto.split("-")
    if len(ps) > 3:
        return "mais de tres palavras"
    for p in ps:
        if p in QUEM:
            return f"nome de assistente: {p}"
        if p in VAZIAS:
            return f"palavra que nao diz nada: {p}"
        if re.fullmatch(r"0\d{2,3}", p):
            return f"numero de versao: {p}"
        if re.fullmatch(r"\d{4,}", p):
            return f"data ou numero solto: {p}"
        if len(p) >= 6 and len(re.findall(r"[a-z]\d|\d[a-z]", p)) >= 2:
            return f"codigo sorteado: {p}"
    return None


if __name__ == "__main__":
    if sys.argv[1:] == ["proxima"]:
        vs = publicadas()
        sys.exit("sem etiquetas aqui: rode git fetch --tags") if not vs else print(proxima(vs))
    elif len(sys.argv) == 3 and sys.argv[1] == "ramo":
        d = defeito(sys.argv[2])
        sys.exit(f"nao serve: {d}") if d else print("serve")
    else:
        sys.exit(__doc__)
