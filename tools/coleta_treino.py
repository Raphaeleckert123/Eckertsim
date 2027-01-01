"""Coleta o treino sozinho, sem ninguem olhando: a cada minuto le foco.log e escreve treino/painel.html (abre no navegador e se atualiza) e treino/ciclos.csv. Termina com o treino. Uso: coleta_treino.py [--uma]"""
import csv, html, os, re, subprocess, sys, time
LOG, SAI = "build/tmp/ia/foco.log", "build/treino"; os.makedirs(SAI, exist_ok=True)
def coleta():
    t = open(LOG, encoding="utf-8", errors="replace").read() if os.path.exists(LOG) else ""; L = []
    for l in t.splitlines():
        if m := re.match(r"(\d\d:\d\d) ciclo (\d+) (\w+): melhor candidato ganha ([-+.\d]+) .*batidas (\d+) x (\d+)", l): L.append(dict(hora=m[1], ciclo=int(m[2]), parte=m[3], candidato=m[4], batidas=f"{m[5]} x {m[6]}", duelo="", nota="", resultado="sem duelo"))
        elif (m := re.match(r"\d\d:\d\d   duelo \w+: ([-+.\d]+) lugar .*batidas (\d+) x (\d+); nota ([\d.]+) -> ([\d.]+): (\w+)", l)) and L: L[-1].update(duelo=m[1], batidas=f"{m[2]} x {m[3]}", nota=f"{m[4]} → {m[5]}", resultado="entrou" if m[6] == "TROCA" else "reprovado")
    fim = t[t.index("PROVA FINAL"):] if "PROVA FINAL" in t else ""; vivas = subprocess.run(["tasklist", "/FI", "IMAGENAME eq largada_f.exe"], capture_output=True, text=True, errors="ignore").stdout.count("largada_f"); e = lambda x: html.escape(str(x))
    with open(f"{SAI}/ciclos.csv", "w", newline="", encoding="utf-8-sig") as f: w = csv.DictWriter(f, ["hora", "ciclo", "parte", "candidato", "duelo", "batidas", "nota", "resultado"], delimiter=";"); w.writeheader(); w.writerows(L)
    partes = "".join(f"<div><b>{sum(x['parte'] == p and x['resultado'] == 'entrou' for x in L)}</b><span>melhorias em {p}<br>{sum(x['parte'] == p for x in L)} ciclos</span></div>" for p in ("largada", "defesa", "disputa"))
    lin = "".join(f"<tr class='{'ok' if x['resultado'] == 'entrou' else ''}'>" + "".join(f"<td>{e(x[k]) or '–'}</td>" for k in ("hora", "parte", "candidato", "duelo", "batidas", "nota", "resultado")) + "</tr>" for x in reversed(L)); estado = "Terminou" if "FIM" in fim else "Prova final" if fim else f"Treinando: {vivas} corridas agora" if vivas else "Calculando ou em espera"
    p = f"""<!doctype html><html lang=pt-BR><meta charset=utf-8><meta http-equiv=refresh content=60><meta name=viewport content="width=device-width"><title>Treino da IA</title><style>body{{background:#000;color:#efefef;font:16px/1.5 Segoe UI,sans-serif;max-width:980px;margin:32px auto;padding:0 16px}}h1{{margin:0}}p,span,th{{color:#9c9c9c}}section{{display:flex;flex-wrap:wrap;gap:12px;margin:20px 0}}section div{{background:#191919;border-radius:8px;padding:14px 20px;flex:1 1 200px}}section b{{font-size:36px;display:block}}table{{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}}td,th{{text-align:left;padding:7px 8px;border-bottom:1px solid #2a2a2a}}.ok td{{color:#ff8a1f;font-weight:600}}pre{{background:#191919;padding:14px;border-radius:8px;white-space:pre-wrap}}.r{{overflow-x:auto}}</style>
<h1>Treino da IA</h1><p>{e(estado)}. Atualizado às {time.strftime('%H:%M')}. Para às 19:45.</p><section>{partes}</section>{'<h2>Prova final</h2><pre>' + e(fim) + '</pre>' if fim else ''}<div class=r><table><tr><th>Hora<th>Parte<th>Candidato (lugares)<th>Duelo (lugares)<th>Batidas novo x atual<th>Nota<th>Resultado</tr>{lin or '<tr><td colspan=7>Primeiro ciclo ainda correndo.</td></tr>'}</table></div></html>"""
    open(f"{SAI}/painel.tmp", "w", encoding="utf-8").write(p); os.replace(f"{SAI}/painel.tmp", f"{SAI}/painel.html"); return "FIM" in fim
if __name__ == "__main__":
    while True:
        try: acabou = coleta()
        except OSError as x: print("tento de novo:", x, flush=True); acabou = False      # arquivo aberto em outro programa
        if acabou or "--uma" in sys.argv or time.localtime()[3:5] >= (20, 30): break
        time.sleep(60)
