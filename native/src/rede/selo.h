// Selo dos pacotes: SHA-256 (FIPS 180-4) e HMAC (RFC 2104). Quem nao tem a senha do convite nao consegue montar um pacote que a outra ponta aceite.
// Prova de onde veio e que ninguem mexeu; nao esconde o conteudo (posicoes e nomes seguem legiveis no caminho).
#pragma once
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstring>
#include <string>
#include <vector>
namespace rede {
using Selo = std::array<uint8_t, 32>;
class Sha256 {
    uint32_t h_[8] = {0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19}; uint8_t b_[64]; size_t n_ = 0; uint64_t tudo_ = 0;
    static uint32_t gira(uint32_t x, int k) { return x >> k | x << (32 - k); }
    void bloco(const uint8_t *p) {
        static const uint32_t K[64] = {0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2};
        uint32_t w[64], v[8]; for (int i = 0; i < 16; i++) w[i] = (uint32_t)p[4 * i] << 24 | (uint32_t)p[4 * i + 1] << 16 | (uint32_t)p[4 * i + 2] << 8 | p[4 * i + 3];
        for (int i = 16; i < 64; i++) w[i] = w[i - 16] + (gira(w[i - 15], 7) ^ gira(w[i - 15], 18) ^ w[i - 15] >> 3) + w[i - 7] + (gira(w[i - 2], 17) ^ gira(w[i - 2], 19) ^ w[i - 2] >> 10);
        std::copy(h_, h_ + 8, v); for (int i = 0; i < 64; i++) { const uint32_t a = v[7] + (gira(v[4], 6) ^ gira(v[4], 11) ^ gira(v[4], 25)) + ((v[4] & v[5]) ^ (~v[4] & v[6])) + K[i] + w[i], c = (gira(v[0], 2) ^ gira(v[0], 13) ^ gira(v[0], 22)) + ((v[0] & v[1]) ^ (v[0] & v[2]) ^ (v[1] & v[2])); for (int k = 7; k > 0; k--) v[k] = v[k - 1]; v[4] += a; v[0] = a + c; }
        for (int i = 0; i < 8; i++) h_[i] += v[i];
    }
public:
    Sha256 &poe(const void *d, size_t n) { const uint8_t *p = (const uint8_t *)d; tudo_ += n; while (n) { const size_t q = std::min(n, 64 - n_); std::memcpy(b_ + n_, p, q); n_ += q; p += q; n -= q; if (n_ == 64) { bloco(b_); n_ = 0; } } return *this; }
    Selo fim() { const uint64_t bits = tudo_ * 8; const uint8_t um = 0x80, z = 0; poe(&um, 1); while (n_ != 56) poe(&z, 1); uint8_t t[8]; for (int i = 0; i < 8; i++) t[i] = (uint8_t)(bits >> (56 - 8 * i)); poe(t, 8); Selo r; for (int i = 0; i < 32; i++) r[i] = (uint8_t)(h_[i / 4] >> (24 - 8 * (i % 4))); return r; }
};
class Hmac {      // a chave preparada uma vez serve para muitos pacotes
    Sha256 dentro_, fora_;
public:
    Hmac() : Hmac("", 0) {} explicit Hmac(const std::string &k) : Hmac(k.data(), k.size()) {}
    Hmac(const void *k, size_t n) { uint8_t c[64] = {}; if (n > 64) { const Selo s = Sha256().poe(k, n).fim(); std::memcpy(c, s.data(), 32); } else if (n) std::memcpy(c, k, n); uint8_t a[64], b[64]; for (int i = 0; i < 64; i++) { a[i] = c[i] ^ 0x36; b[i] = c[i] ^ 0x5c; } dentro_.poe(a, 64); fora_.poe(b, 64); }
    Selo selo(const std::string &uso, const void *d, size_t n) const { Sha256 a = dentro_, b = fora_; a.poe(uso.data(), uso.size()).poe(d, n); const Selo s = a.fim(); return b.poe(s.data(), 32).fim(); }
};
inline bool iguais(const uint8_t *a, const uint8_t *b, size_t n) { uint8_t d = 0; for (size_t i = 0; i < n; i++) d |= a[i] ^ b[i]; return !d; }      // mesmo tempo, certo ou errado
inline std::string em_hex(const Selo &s) { std::string r; for (uint8_t x : s) { r += "0123456789abcdef"[x >> 4]; r += "0123456789abcdef"[x & 15]; } return r; }
}
