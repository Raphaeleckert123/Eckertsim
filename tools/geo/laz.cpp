// Leitor de LASzip por pontos em blocos (compressor 2; POINT10 v2, GPSTIME11 v2, BYTE v2), o formato das nuvens EPT do USGS.
// uso: laz ORGX ORGY ORGZ saida.bin arquivo.laz...     (origem em UTM 16N / NAD83, metros)
// saida: u32 n, depois colunas: f4 x, f4 y, f4 z (m, relativos a origem), u2 intensidade, u1 classe, u1 retorno (numero*16+total), u2 linha de voo
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <memory>
#include <string>
#include <vector>
typedef uint8_t U8; typedef uint16_t U16; typedef uint32_t U32; typedef uint64_t U64; typedef int32_t I32; typedef int64_t I64;

struct Sym {                                                    // modelo adaptativo de n simbolos
    U32 n = 0, last = 0, tsize = 0, tshift = 0, total = 0, cycle = 0, left = 0; std::vector<U32> dist, cnt, tab;
    void init(U32 symbols) {
        n = symbols; last = n-1; dist.assign(n, 0); cnt.assign(n, 1); tab.clear(); tsize = tshift = 0;
        if (n > 16) { U32 b = 3; while (n > (1u << (b+2))) ++b; tsize = 1u << b; tshift = 15-b; tab.assign(tsize+2, 0); }
        total = 0; cycle = n; update(); left = cycle = (n+6) >> 1;
    }
    void update() {
        if ((total += cycle) > 32768) { total = 0; for (U32 i = 0; i < n; i++) total += (cnt[i] = (cnt[i]+1) >> 1); }
        U32 sum = 0, s = 0, scale = 0x80000000u/total;
        for (U32 k = 0; k < n; k++) {
            dist[k] = (scale*sum) >> 16; sum += cnt[k];
            if (tsize) { U32 w = dist[k] >> tshift; while (s < w) tab[++s] = k-1; }
        }
        if (tsize) { tab[0] = 0; while (s <= tsize) tab[++s] = n-1; }
        cycle = (5*cycle) >> 2; U32 mx = (n+6) << 3; if (cycle > mx) cycle = mx; left = cycle;
    }
};

struct Bit {
    U32 cycle = 4, left = 4, p0 = 4096, c0 = 1, c = 2;
    void init() { c0 = 1; c = 2; p0 = 4096; cycle = left = 4; }
    void update() {
        if ((c += cycle) > 8192) { c = (c+1) >> 1; c0 = (c0+1) >> 1; if (c0 == c) ++c; }
        U32 scale = 0x80000000u/c; p0 = (c0*scale) >> 18; cycle = (5*cycle) >> 2; if (cycle > 64) cycle = 64; left = cycle;
    }
};

struct Dec {
    const U8 *p = nullptr, *e = nullptr; U32 value = 0, length = 0;
    U32 byte() { return p < e ? *p++ : 0; }
    void init(const U8* a, const U8* b) { p = a; e = b; length = 0xFFFFFFFFu; value = byte() << 24; value |= byte() << 16; value |= byte() << 8; value |= byte(); }
    void renorm() { do { value = (value << 8) | byte(); } while ((length <<= 8) < 0x01000000u); }
    U32 bit(Bit& m) {
        U32 x = m.p0*(length >> 13), s = value >= x;
        if (!s) { length = x; ++m.c0; } else { value -= x; length -= x; }
        if (length < 0x01000000u) renorm();
        if (--m.left == 0) m.update();
        return s;
    }
    U32 sym(Sym& m) {
        U32 n, s, x, y = length;
        if (m.tsize) {
            U32 dv = value/(length >>= 15), t = dv >> m.tshift; s = m.tab[t]; n = m.tab[t+1]+1;
            while (n > s+1) { U32 k = (s+n) >> 1; if (m.dist[k] > dv) n = k; else s = k; }
            x = m.dist[s]*length; if (s != m.last) y = m.dist[s+1]*length;
        } else {
            x = s = 0; length >>= 15; U32 k = (n = m.n) >> 1;
            do { U32 z = length*m.dist[k]; if (z > value) { n = k; y = z; } else { s = k; x = z; } } while ((k = (s+n) >> 1) != s);
        }
        value -= x; length = y-x; if (length < 0x01000000u) renorm();
        ++m.cnt[s]; if (--m.left == 0) m.update();
        return s;
    }
    U32 raw(U32 b) { U32 s = value/(length >>= b); value -= length*s; if (length < 0x01000000u) renorm(); return s; }
    U32 bits(U32 b) { if (b > 19) { U32 lo = raw(16); return (bits(b-16) << 16) | lo; } return raw(b); }
    U32 u32() { U32 lo = raw(16); return (raw(16) << 16) | lo; }
};

struct Int {                                                    // compressor de inteiros com correcao
    U32 nb, range, hi, k = 0; I32 mn; std::vector<Sym> mb, mc; Bit c0;
    Int(U32 bits, U32 ctx, U32 high = 8) : nb(bits), range(bits < 32 ? 1u << bits : 0), hi(high), mn(bits < 32 ? -(I32)((1u << bits)/2) : INT32_MIN), mb(ctx), mc(bits+1) {}
    void init() { for (auto& m : mb) m.init(nb+1); c0.init(); for (U32 i = 1; i <= nb; i++) mc[i].init(1u << (i <= hi ? i : hi)); k = 0; }
    I32 corr(Dec& d, U32 ctx) {
        k = d.sym(mb[ctx]); if (!k) return (I32)d.bit(c0);
        if (k >= 32) return mn;
        I32 c = (I32)d.sym(mc[k]); if (k > hi) { U32 k1 = k-hi; c = (I32)(((U32)c << k1) | d.bits(k1)); }
        return c >= (I32)(1u << (k-1)) ? c+1 : c-(I32)((1u << k)-1);
    }
    I32 get(Dec& d, I32 pred, U32 ctx) {
        I32 r = (I32)((U32)pred+(U32)corr(d, ctx)); if (range) { if (r < 0) r += (I32)range; else if ((U32)r >= range) r -= (I32)range; } return r;
    }
};

struct Med {
    I32 v[5]; bool high;
    void init() { memset(v, 0, sizeof v); high = true; }
    void add(I32 x) {
        if (high) {
            if (x < v[2]) { v[4] = v[3]; v[3] = v[2]; if (x < v[0]) { v[2] = v[1]; v[1] = v[0]; v[0] = x; } else if (x < v[1]) { v[2] = v[1]; v[1] = x; } else v[2] = x; }
            else { if (x < v[3]) { v[4] = v[3]; v[3] = x; } else v[4] = x; high = false; }
        } else {
            if (v[2] < x) { v[0] = v[1]; v[1] = v[2]; if (v[4] < x) { v[2] = v[3]; v[3] = v[4]; v[4] = x; } else if (v[3] < x) { v[2] = v[3]; v[3] = x; } else v[2] = x; }
            else { if (v[1] < x) { v[0] = v[1]; v[1] = x; } else v[0] = x; high = true; }
        }
    }
};

static const U8 RMAP[8][8] = {{15,14,13,12,11,10,9,8},{14,0,1,3,6,10,10,9},{13,1,2,4,7,11,11,10},{12,3,4,5,8,12,12,11},{11,6,7,8,9,13,13,12},{10,10,11,12,13,14,14,13},{9,10,11,12,13,14,15,14},{8,9,10,11,12,13,14,15}};
struct Pt { I32 x, y, z; U16 in; U8 bits, cls, ang, user; U16 src; };

struct Chunk {
    Sym changed, angle[2], bitb[256], cls[256], user[256], t0, tm, ex[16]; bool ub[256], uc[256], uu[256];
    Int in{16, 4}, src{16, 1}, dx{32, 2}, dy{32, 22}, dz{32, 20}, gt{32, 9}; Med mx[16], my[16]; U16 li[16]; I32 lh[8]; Pt last; U64 g[4]; I32 gd[4], gx[4]; U32 gl, gn; int nex; U8 le[16];
    void start(const U8* r, int extra) {
        memcpy(&last.x, r, 4); memcpy(&last.y, r+4, 4); memcpy(&last.z, r+8, 4); last.in = 0; last.bits = r[14]; last.cls = r[15]; last.ang = r[16]; last.user = r[17]; memcpy(&last.src, r+18, 2);
        changed.init(64); angle[0].init(256); angle[1].init(256); memset(ub, 0, 256); memset(uc, 0, 256); memset(uu, 0, 256); in.init(); src.init(); dx.init(); dy.init(); dz.init(); gt.init();
        for (int i = 0; i < 16; i++) { mx[i].init(); my[i].init(); li[i] = 0; lh[i/2] = 0; }
        t0.init(6); tm.init(516); memset(g, 0, sizeof g); memset(gd, 0, sizeof gd); memset(gx, 0, sizeof gx); gl = gn = 0; memcpy(&g[0], r+20, 8); nex = extra; for (int i = 0; i < nex; i++) { ex[i].init(256); le[i] = r[28+i]; }
    }
    void time(Dec& d) {
        if (gd[gl] == 0) {
            U32 m = d.sym(t0);
            if (m == 1) { gd[gl] = gt.get(d, 0, 0); g[gl] += (I64)gd[gl]; gx[gl] = 0; }
            else if (m == 2) { gn = (gn+1)&3; U64 h = (U64)(I64)gt.get(d, (I32)(g[gl] >> 32), 8); g[gn] = h << 32; g[gn] |= d.u32(); gl = gn; gd[gl] = 0; gx[gl] = 0; }
            else if (m > 2) { gl = (gl+m-2)&3; time(d); }
            return;
        }
        I32 m = (I32)d.sym(tm);
        if (m == 1) { g[gl] += (I64)gt.get(d, gd[gl], 1); gx[gl] = 0; }
        else if (m < 511) {
            I32 v; auto extremo = [&] { if (++gx[gl] > 3) { gd[gl] = v; gx[gl] = 0; } };
            if (m == 0) { v = gt.get(d, 0, 7); extremo(); }
            else if (m < 500) v = gt.get(d, (I32)((U32)m*(U32)gd[gl]), m < 10 ? 2 : 3);
            else if (m == 500) { v = gt.get(d, (I32)(500u*(U32)gd[gl]), 4); extremo(); }
            else { m = 500-m; if (m > -10) v = gt.get(d, (I32)((U32)m*(U32)gd[gl]), 5); else { v = gt.get(d, (I32)((U32)-10*(U32)gd[gl]), 6); extremo(); } }
            g[gl] += (I64)v;
        }
        else if (m == 512) { gn = (gn+1)&3; U64 h = (U64)(I64)gt.get(d, (I32)(g[gl] >> 32), 8); g[gn] = h << 32; g[gn] |= d.u32(); gl = gn; gd[gl] = 0; gx[gl] = 0; }
        else if (m > 512) { gl = (gl+(U32)m-512)&3; time(d); }
        // m == 511: hora igual
    }
    const Pt& next(Dec& d) {
        U32 ch = d.sym(changed), r, n, m, l; auto lazy = [&](Sym* a, bool* u, U8 i) -> Sym& { if (!u[i]) { a[i].init(256); u[i] = true; } return a[i]; };
        if (ch & 32) last.bits = (U8)d.sym(lazy(bitb, ub, last.bits));
        r = last.bits&7; n = (last.bits >> 3)&7; m = RMAP[n][r]; l = n > r ? n-r : r-n;
        if (ch & 16) { last.in = (U16)in.get(d, li[m], m < 3 ? m : 3); li[m] = last.in; } else last.in = li[m];
        if (ch & 8) last.cls = (U8)d.sym(lazy(cls, uc, last.cls));
        if (ch & 4) last.ang = (U8)(d.sym(angle[(last.bits >> 6)&1])+last.ang);
        if (ch & 2) last.user = (U8)d.sym(lazy(user, uu, last.user));
        if (ch & 1) last.src = (U16)src.get(d, last.src, 0);
        I32 v = dx.get(d, mx[m].v[2], n == 1); last.x += v; mx[m].add(v); U32 k = dx.k;
        v = dy.get(d, my[m].v[2], (n == 1)+(k < 20 ? k&~1u : 20)); last.y += v; my[m].add(v); k = (dx.k+dy.k)/2;
        last.z = dz.get(d, lh[l], (n == 1)+(k < 18 ? k&~1u : 18)); lh[l] = last.z;
        time(d); for (int i = 0; i < nex; i++) le[i] = (U8)(le[i]+d.sym(ex[i]));
        return last;
    }
};

template <class T> static T rd(const U8* p) { T v; memcpy(&v, p, sizeof v); return v; }

static void utm16(double lat, double lon, double& x, double& y) {
    const double a = 6378137., f = 1/298.257222101, k0 = .9996, e2 = f*(2-f), ep2 = e2/(1-e2); double p = lat, l = lon+87*M_PI/180, s = sin(p), c = cos(p), t = tan(p), n = a/sqrt(1-e2*s*s), T = t*t, C = ep2*c*c, A = l*c;
    double m = a*((1-e2/4-3*e2*e2/64-5*e2*e2*e2/256)*p-(3*e2/8+3*e2*e2/32+45*e2*e2*e2/1024)*sin(2*p)+(15*e2*e2/256+45*e2*e2*e2/1024)*sin(4*p)-(35*e2*e2*e2/3072)*sin(6*p));
    x = k0*n*(A+(1-T+C)*A*A*A/6+(5-18*T+T*T+72*C-58*ep2)*pow(A, 5)/120)+500000; y = k0*(m+n*t*(A*A/2+(5-T+9*C+4*C*C)*pow(A, 4)/24+(61-58*T+T*T+600*C-330*ep2)*pow(A, 6)/720));
}

int main(int argc, char** argv) {
    if (argc < 6) { fprintf(stderr, "uso: laz ORGX ORGY ORGZ saida.bin arquivo.laz...\n"); return 2; }
    double ox = atof(argv[1]), oy = atof(argv[2]), oz = atof(argv[3]); std::vector<float> X, Y, Z; std::vector<U16> I, F; std::vector<U8> C, R; int bad = 0; auto ck = std::make_unique<Chunk>(); const char* gl = getenv("LAZ_GRAUS"); const double giro = (gl ? atof(gl) : 0)*3.14159265358979323846/180;   // soma a longitude: leva outra zona UTM ao meridiano da 16
    for (int a = 5; a < argc; a++) {
        FILE* fh = fopen(argv[a], "rb"); if (!fh) { fprintf(stderr, "nao abri %s\n", argv[a]); bad++; continue; }
        fseek(fh, 0, SEEK_END); std::vector<U8> b(ftell(fh)); fseek(fh, 0, SEEK_SET); size_t got = fread(b.data(), 1, b.size(), fh); fclose(fh); const U8* p = b.data();
        if (got < 375 || memcmp(p, "LASF", 4)) { fprintf(stderr, "nao e LAZ: %s\n", argv[a]); bad++; continue; }
        U32 off = rd<U32>(p+96), n = rd<U32>(p+107); U16 len = rd<U16>(p+105); int extra = len-28; double sc[3], of[3]; for (int i = 0; i < 3; i++) { sc[i] = rd<double>(p+131+8*i); of[i] = rd<double>(p+155+8*i); }
        if ((p[104]&63) != 1 || extra < 0 || extra > 16) { fprintf(stderr, "formato %d nao suportado: %s\n", p[104]&63, argv[a]); bad++; continue; }
        U32 csize = 50000; const U8* q = p+rd<U16>(p+94); for (U32 i = rd<U32>(p+100); i--; q += 54+rd<U16>(q+20)) if (rd<U16>(q+18) == 22204) csize = rd<U32>(q+54+12);
        I64 tp = rd<I64>(p+off); U32 nc = (n+csize-1)/csize; std::vector<size_t> st(nc+1, off+8);
        if (nc > 1) { const U8* t = p+tp; Dec d; d.init(t+8, p+b.size()); Int ic(32, 2); ic.init(); I32 v = 0; for (U32 i = 1; i <= rd<U32>(t+4) && i <= nc; i++) { v = ic.get(d, i > 1 ? v : 0, 1); st[i] = st[i-1]+(U32)v; } }
        I32 lo[3] = {INT32_MAX, INT32_MAX, INT32_MAX}, up[3] = {INT32_MIN, INT32_MIN, INT32_MIN}; U32 ret[5] = {0};
        for (U32 c = 0; c < nc; c++) {
            const U8* s = p+st[c]; ck->start(s, extra); Dec d; d.init(s+len, p+b.size()); U32 m = c+1 < nc ? csize : n-c*csize;
            for (U32 i = 0; i < m; i++) {
                Pt t = i ? ck->next(d) : ck->last; if (!i) t.in = rd<U16>(s+12); I32 w[3] = {t.x, t.y, t.z}; for (int k = 0; k < 3; k++) { if (w[k] < lo[k]) lo[k] = w[k]; if (w[k] > up[k]) up[k] = w[k]; } int r = t.bits&7; if (r >= 1 && r <= 5) ret[r-1]++;
                double mx = t.x*sc[0]+of[0], my = t.y*sc[1]+of[1], ux, uy; utm16(atan(sinh(my/6378137.)), mx/6378137.+giro, ux, uy);
                X.push_back((float)(ux-ox)); Y.push_back((float)(uy-oy)); Z.push_back((float)(t.z*sc[2]+of[2]-oz)); I.push_back(t.in); C.push_back(t.cls&31); R.push_back((U8)((r << 4) | ((t.bits >> 3)&7))); F.push_back(t.src);
            }
        }
        bool ok = true; for (int k = 0; k < 3; k++) { double mx = rd<double>(p+179+16*k), mn = rd<double>(p+187+16*k); if (fabs(up[k]*sc[k]+of[k]-mx) > .006 || fabs(lo[k]*sc[k]+of[k]-mn) > .006) ok = false; if (argc == 6) printf("eixo %d: %.2f a %.2f, cabecalho %.2f a %.2f\n", k, lo[k]*sc[k]+of[k], up[k]*sc[k]+of[k], mn, mx); }
        for (int k = 0; k < 5; k++) if (ret[k] != rd<U32>(p+111+4*k)) ok = false;
        if (argc == 6) printf("retornos %u %u %u %u %u, cabecalho %u %u %u %u %u\n", ret[0], ret[1], ret[2], ret[3], ret[4], rd<U32>(p+111), rd<U32>(p+115), rd<U32>(p+119), rd<U32>(p+123), rd<U32>(p+127));
        if (!ok) { fprintf(stderr, "NAO CONFERE com o cabecalho: %s\n", argv[a]); bad++; }
    }
    FILE* o = fopen(argv[4], "wb"); if (!o) { fprintf(stderr, "nao gravei %s\n", argv[4]); return 1; } U32 n = (U32)X.size(); fwrite(&n, 4, 1, o);
    fwrite(X.data(), 4, n, o); fwrite(Y.data(), 4, n, o); fwrite(Z.data(), 4, n, o); fwrite(I.data(), 2, n, o); fwrite(C.data(), 1, n, o); fwrite(R.data(), 1, n, o); fwrite(F.data(), 2, n, o); fclose(o);
    printf("%u pontos de %d arquivos, %d com problema\n", n, argc-5, bad); return bad ? 1 : 0;
}
