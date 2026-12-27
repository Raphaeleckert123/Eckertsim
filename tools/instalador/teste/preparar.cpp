// Completa a versao de teste com arquivos do jogo ja instalado: so le de la, confere cada um (tamanho e soma) e copia para a pasta do teste.
// Uso: preparar <jogo instalado> <pasta do teste> <lista>. Lista: tamanho, soma FNV-1a de 64 bits em hexa e caminho, separados por tab. Sai com 0 se ficou completo, 2 se faltou algo (lista em falta.txt)
#include <windows.h>
#include <cstdio>
#include <cstdint>
#include <string>
#include <vector>
static std::wstring w(const std::string &s) { std::wstring r(MultiByteToWideChar(CP_UTF8, 0, s.data(), (int)s.size(), nullptr, 0), 0); MultiByteToWideChar(CP_UTF8, 0, s.data(), (int)s.size(), &r[0], (int)r.size()); return r; }
static bool confere(const std::wstring &a, uint64_t tam, uint64_t soma) {
    FILE *f = _wfopen(a.c_str(), L"rb"); if (!f) return false; static std::vector<uint8_t> b(1 << 20); uint64_t h = 14695981039346656037ull, n = 0; size_t k;
    if (_fseeki64(f, 0, SEEK_END) || (uint64_t)_ftelli64(f) != tam) { std::fclose(f); return false; } std::rewind(f);
    while ((k = std::fread(b.data(), 1, b.size(), f)) > 0) { for (size_t i = 0; i < k; i++) h = (h ^ b[i]) * 1099511628211ull; n += k; } std::fclose(f); return n == tam && h == soma;
}
int wmain(int n, wchar_t **a) {
    if (n < 4) return 1; const std::wstring de = a[1], para = a[2]; FILE *f = _wfopen(a[3], L"rb"); if (!f) return 1; std::vector<std::string> falta; char l[2048]; int ja = 0, copiados = 0;
    while (std::fgets(l, sizeof l, f)) {
        unsigned long long tam, soma; int p = 0; if (std::sscanf(l, "%llu\t%llx\t%n", &tam, &soma, &p) < 2 || !p) continue; std::string c = l + p; while (!c.empty() && (c.back() == '\n' || c.back() == '\r')) c.pop_back(); std::wstring r = w(c); for (auto &x : r) if (x == L'/') x = L'\\'; const std::wstring d = para + L"\\" + r, o = de + L"\\" + r;
        if (confere(d, tam, soma)) { ja++; continue; } if (!confere(o, tam, soma)) { falta.push_back(c); continue; }
        for (size_t i = para.size() + 1; (i = d.find(L'\\', i)) != std::wstring::npos; i++) CreateDirectoryW(d.substr(0, i).c_str(), nullptr);
        if (!CopyFileW(o.c_str(), d.c_str(), FALSE)) { falta.push_back(c); continue; } SetFileAttributesW(d.c_str(), FILE_ATTRIBUTE_NORMAL); if (confere(d, tam, soma)) copiados++; else falta.push_back(c);
    }
    std::fclose(f); const std::wstring t = para + L"\\falta.txt"; DeleteFileW(t.c_str()); if (!falta.empty()) if (FILE *g = _wfopen(t.c_str(), L"wb")) { for (auto &x : falta) std::fprintf(g, "%s\r\n", x.c_str()); std::fclose(g); }
    std::printf("%d copiados, %d ja estavam, %d faltando\n", copiados, ja, (int)falta.size()); return falta.empty() ? 0 : 2;
}
