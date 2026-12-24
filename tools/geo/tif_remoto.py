"""Le um recorte de um GeoTIFF remoto por pedidos parciais (HTTP Range), sem baixar o arquivo inteiro. So numpy."""
import struct, urllib.request, zlib, numpy as np
from concurrent.futures import ThreadPoolExecutor


class Tif:
    def __init__(s, url):
        s.u = url; h = s.r(0, 65536); s.tot = s.size; e = "<" if h[:2] == b"II" else ">"; s.e = e; v = struct.unpack(e+"H", h[2:4])[0]; s.big = v == 43; s.t = {}
        off = struct.unpack(e+("Q" if s.big else "I"), h[8:16] if s.big else h[4:8])[0]; b = s.r(off, 4096) if off+4096 > len(h) else h[off:off+4096]; n = struct.unpack(e+("Q" if s.big else "H"), b[:8 if s.big else 2])[0]; p, sz, il = (8, 20, 8) if s.big else (2, 12, 4)
        T = {1: "B", 2: "s", 3: "H", 4: "I", 5: "II", 11: "f", 12: "d", 13: "I", 16: "Q", 8: "h", 9: "i"}; B = {1: 1, 2: 1, 3: 2, 4: 4, 5: 8, 11: 4, 12: 8, 13: 4, 16: 8, 8: 2, 9: 4}
        for i in range(n):
            q = b[p+i*sz:p+(i+1)*sz]; tg, ty = struct.unpack(e+"HH", q[:4]); c = struct.unpack(e+("Q" if s.big else "I"), q[4:4+il])[0]; L = c*B.get(ty, 1); d = q[4+il:4+il+L] if L <= il else (struct.unpack(e+("Q" if s.big else "I"), q[4+il:]) [0], L, ty, c); s.t[tg] = (d, ty, c)
        s.T, s.B = T, B

    def r(s, a, n):
        for k in range(4):
            try:
                x = urllib.request.urlopen(urllib.request.Request(s.u, headers={"Range": f"bytes={a}-{a+n-1}", "User-Agent": "Mozilla/5.0"}), timeout=40)
                if x.status != 206: raise SystemExit("servidor nao aceita pedido parcial: %s, tamanho %s" % (x.status, x.headers.get("Content-Length")))
                s.size = int(x.headers["Content-Range"].split("/")[1]); return x.read()
            except OSError as e: er = e
        raise er

    def g(s, tag, i0=0, n=None):
        d, ty, c = s.t[tag]; b = s.B[ty]; n = c-i0 if n is None else n
        raw = d[i0*b:(i0+n)*b] if isinstance(d, bytes) else s.r(d[0]+i0*b, n*b)
        return raw if ty == 2 else np.frombuffer(raw, s.e+{1: "u1", 3: "u2", 4: "u4", 13: "u4", 16: "u8", 11: "f4", 12: "f8"}[ty])

    def info(s): return {k: (s.g(k)[:8].tolist() if s.t[k][1] != 2 else s.g(k)[:120]) for k in s.t if s.t[k][2] < 200}

    def janela(s, x0, y0, x1, y1):
        """Recorte em coordenadas do arquivo; devolve matriz (linha 0 no norte), x e y do canto do primeiro pixel e passo."""
        sx, sy = s.g(33550)[:2]; tp = s.g(33922); ox, oy = tp[3]-tp[0]*sx, tp[4]+tp[1]*sy; W, H = int(s.g(256)[0]), int(s.g(257)[0]); a, b, c, d = int((x0-ox)/sx), int((x1-ox)/sx)+1, int((oy-y1)/sy), int((oy-y0)/sy)+1
        cp = int(s.g(259)[0]); pr = int(s.g(317)[0]) if 317 in s.t else 1; bt = int(s.g(258)[0]); sf = int(s.g(339)[0]) if 339 in s.t else 1; dt = s.e+{1: "u", 2: "i", 3: "f"}[sf]+str(bt//8); tl = 322 in s.t
        tw, th = (int(s.g(322)[0]), int(s.g(323)[0])) if tl else (W, int(s.g(278)[0])); to, tc = (324, 325) if tl else (273, 279); nx = -(-W//tw); out = np.full((d-c, b-a), np.nan)
        def um(k):
            j, i = k; q = j*nx+i; o_, n_ = int(s.g(to, q, 1)[0]), int(s.g(tc, q, 1)[0])
            if not n_: return k, None
            raw = s.r(o_, n_); raw = {1: lambda z: z, 8: zlib.decompress, 32946: zlib.decompress, 5: lzw}[cp](raw)
            if pr == 3:
                z = np.frombuffer(raw, "u1").reshape(-1, tw*bt//8).copy(); z = np.cumsum(z, 1, dtype="u1").reshape(-1, bt//8, tw)[:, ::-1 if s.e == "<" else 1]; return k, np.ascontiguousarray(z.transpose(0, 2, 1)).view(dt)[..., 0]
            z = np.frombuffer(raw, dt); z = z[:z.size//tw*tw].reshape(-1, tw); return k, np.cumsum(z, 1, dtype=z.dtype) if pr == 2 else z
        ks = [(j, i) for j in range(c//th, (d-1)//th+1) for i in range(a//tw, (b-1)//tw+1)]; print("blocos", len(ks), "de", tw, "x", th)
        with ThreadPoolExecutor(6) as ex:
            for (j, i), z in ex.map(um, ks):
                if z is None: continue
                r0, c0 = j*th, i*tw; r1, r2, c1, c2 = max(c, r0), min(d, r0+len(z)), max(a, c0), min(b, c0+tw); out[r1-c:r2-c, c1-a:c2-a] = z[r1-r0:r2-r0, c1-c0:c2-c0]
        return out, ox+a*sx, oy-c*sy, sx, sy


def lzw(d):
    out = bytearray(); tb = [bytes([i]) for i in range(256)]+[b"", b""]; w = 9; bb = bn = 0; pv = None
    for x in d:
        bb = (bb << 8 | x) & 0xffffffff; bn += 8
        while bn >= w:
            c = (bb >> (bn-w)) & ((1 << w)-1); bn -= w
            if c == 256: tb = tb[:258]; w = 9; pv = None; continue
            if c == 257: return bytes(out)
            if pv is None: s = tb[c]
            else: s = tb[c] if c < len(tb) else pv+pv[:1]; tb.append(pv+s[:1])
            out += s; pv = s; w = 12 if len(tb) >= 2047 else 11 if len(tb) >= 1023 else 10 if len(tb) >= 511 else 9
    return bytes(out)
