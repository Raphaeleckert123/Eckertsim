"""Painel do treino da disputa, lido dos arquivos que ele esta gravando. Uso: telemetria_treino.py <saida.png> <corridas previstas>"""
import glob, os, re, sys, time
import numpy as np
from PIL import Image, ImageDraw, ImageFont
S, PAG, TI, SE, AZ, GR = "#191919", "#0b0b0b", "#efefef", "#9c9c9c", "#338ced", "#383838"
F = lambda t, b=0: ImageFont.truetype("C:/Windows/Fonts/" + ("segoeuib.ttf" if b else "segoeui.ttf"), t)
fs = sorted(glob.glob("build/tmp/ia/aulas/*.bin"), key=os.path.getmtime); z = [np.fromfile(f, np.float32) for f in fs]; z = np.concatenate([q[:len(q) // 38 * 38].reshape(-1, 38) for q in z]); A, D = z[z[:, 0] == 0], z[z[:, 0] == 1]; y, x = A[:, 1], A[:, 2:]
n = lambda v, c=0: f"{v:,.{c}f}".replace(",", "_").replace(".", ",").replace("_", ".")
largada = x[:, 0] < .5; ideal, cruza = x[:, 24] > .5, x[:, 25] > .5; dentro = ~ideal & ~cruza & (x[:, 27] > .1); fora = ~ideal & ~cruza & (x[:, 27] < -.1)
I = Image.new("RGB", (1600, 1180), PAG); d = ImageDraw.Draw(I); log = open("build/tmp/ia/ml1.log").read() if os.path.exists("build/tmp/ia/ml1.log") else ""
rod = max(int(re.search(r"r(\d+)_", os.path.basename(f))[1]) for f in fs); d.text((40, 28), "Treino da disputa: o que os pilotos já experimentaram", font=F(38, 1), fill=TI); d.text((40, 82), f"Rodada {rod + 1} de 4, {time.strftime('%H:%M')}. " + ("Nesta rodada as manobras são sorteadas; a rede ainda não decide nada." if not rod else "A rede já ajuda a decidir; parte das manobras ainda é sorteada."), font=F(23), fill=SE)
for i, (a, b) in enumerate(((f"{len(fs)}", "corridas abertas ou prontas"), (n(len(A)), "decisões de linha e ataque"), (n(len(D)), "decisões de defesa"), (n(100 * (y < -1).mean(), 1) + "%", "das linhas com prêmio abaixo de -1"))):
    X = 40 + i * 385; d.rounded_rectangle((X, 130, X + 365, 250), 10, fill=S); d.text((X + 20, 140), a, font=F(44, 1), fill=TI); d.text((X + 20, 204), b, font=F(18), fill=SE)
def barras(X, Y, W, H, tit, sub, itens):
    d.rounded_rectangle((X, Y, X + W, Y + H), 10, fill=S); d.text((X + 24, Y + 16), tit, font=F(25, 1), fill=TI); d.text((X + 24, Y + 52), sub, font=F(18), fill=SE); v = [(t, q.mean() if len(q) else 0, 1.96 * q.std() / max(1, len(q)) ** .5, len(q)) for t, q in itens]; m = max(.05, max(abs(a) + e for _, a, e, _ in v)); cx = X + 24 + 230 + (W - 430) / 2; k = (W - 430) / 2 / m; P = (H - 100) / len(v)
    d.line((cx, Y + 88, cx, Y + H - 14), fill=GR, width=2)
    for i, (t, a, e, q) in enumerate(v):
        yy = Y + 92 + P * (i + .5); d.text((X + 24, yy - 24), t, font=F(20), fill=TI); d.text((X + 24, yy + 1), f"{n(q)} vezes", font=F(16), fill=SE)
        if q: d.rounded_rectangle((min(cx, cx + a * k), yy - 11, max(cx, cx + a * k) + 1, yy + 11), 4, fill=AZ); d.line((cx + (a - e) * k, yy, cx + (a + e) * k, yy), fill=TI, width=2)
        d.text((X + W - 120, yy - 14), ("+" if a > 0 else "") + n(a, 2), font=F(21, 1), fill=TI)
L = [("Linha ideal", ideal), ("Por dentro", dentro), ("Por fora", fora), ("X (cruza a linha)", cruza)]
barras(40, 270, 750, 420, "Largada: prêmio por manobra", "Primeiros 20 s. Média 7 s depois; traço branco = margem de erro", [(t, y[m & largada]) for t, m in L]); barras(810, 270, 750, 420, "Depois da largada: prêmio por manobra", "Positivo = ganhou posição ou chão; negativo = perdeu", [(t, y[m & ~largada]) for t, m in L])
m = D[:, 2 + 16] * 2; barras(40, 710, 750, 420, "Defesa: quanto fechar a porta", "Antes da freada, com alguém chegando", [(t, D[abs(m - v) < .2, 1]) for t, v in (("Deixa", 0), ("Encosta 0,7 m", .7), ("Fecha 1,4 m", 1.4), ("Fecha 2,1 m", 2.1))])
X, Y, W, H = 810, 710, 750, 420; d.rounded_rectangle((X, Y, X + W, Y + H), 10, fill=S); d.text((X + 24, Y + 16), "Como as decisões de linha terminaram", font=F(25, 1), fill=TI); d.text((X + 24, Y + 52), "Parte das decisões em cada faixa de prêmio", font=F(18), fill=SE); b = np.arange(-3, 3.01, .5); h = np.histogram(np.clip(y, -2.99, 2.99), b)[0] / len(y) * 100; w = (W - 60) / len(h)
for i, q in enumerate(h):
    a = X + 30 + i * w; t = Y + H - 50 - q / h.max() * (H - 180); d.rounded_rectangle((a + 1, t, a + w - 2, Y + H - 50), 4, fill=AZ)
    if q >= 1: s = n(q) + "%"; d.text((a + w / 2 - d.textlength(s, font=F(17)) / 2, t - 26), s, font=F(17), fill=TI)
for v in range(-3, 4): s = ("≤ " if v == -3 else "≥ +" if v == 3 else "+" if v > 0 else "") + str(v); d.text((X + 30 + (v + 3) * 2 * w - d.textlength(s, font=F(17)) / 2 + (14 if v == -3 else -14 if v == 3 else 0), Y + H - 42), s, font=F(17), fill=SE)
I.save(sys.argv[1]); print(len(fs), len(A), len(D), log[:400])
