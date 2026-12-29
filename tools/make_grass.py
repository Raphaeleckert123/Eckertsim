"""Textura de grama ladrilhavel feita de laminas desenhadas, com mapa de normais. Rodar com o Python do Blender."""
import os, bpy, numpy as np
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); n = 1024; rng = np.random.default_rng(11); col = np.zeros((n, n, 3), "f4"); h = np.zeros((n, n), "f4"); col[:] = (.10, .12, .05)
for layer in range(4):                                             # de baixo para cima: mais claro e mais alto
    m = 26000; x, y = rng.uniform(0, n, (2, m)); a = rng.uniform(0, 2*np.pi, m); L = rng.uniform(9, 26, m); bend = rng.uniform(-.05, .05, m); v = rng.uniform(.7, 1.25, m)*(.55+.17*layer); dry = rng.random(m) < .10
    base = np.where(dry[:, None], (.62, .56, .30), (.36, .50, .16))*v[:, None]
    for t in np.linspace(0, 1, 30):
        an = a+bend*L*t; px = (x+np.cos(an)*L*t); py = (y+np.sin(an)*L*t); c = np.clip(base*(.65+.5*t), 0, 1)
        for w in ((0, 0), (1, 0)) if t < .7 else ((0, 0),): i, j = (py+w[1]).astype(int) % n, (px+w[0]).astype(int) % n; col[i, j] = c; h[i, j] = layer+t
def save(name, a):
    im = bpy.data.images.new(name, n, n, alpha=False); im.pixels.foreach_set(np.dstack([a, np.ones((n, n))]).astype("f4").ravel()); im.filepath_raw = os.path.join(R, "legado/godot/textures", name+".png"); im.file_format = "PNG"; im.save()
g = (h+np.roll(h, 1, 0)+np.roll(h, -1, 0)+np.roll(h, 1, 1)+np.roll(h, -1, 1))/5; dx, dy = (np.roll(g, -1, 1)-np.roll(g, 1, 1))*.45, (np.roll(g, -1, 0)-np.roll(g, 1, 0))*.45; N = np.dstack([-dx, -dy, np.ones_like(g)]); N /= np.linalg.norm(N, axis=2, keepdims=True)
save("grass_blades", col); save("grass_normal", N*.5+.5); print("media", col.mean((0, 1)))
