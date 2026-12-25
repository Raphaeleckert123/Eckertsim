// Interface: triangulos em pontos da tela; tex -1 = cor lisa, senao a cobertura da letra.
#pragma pack_matrix(row_major)
cbuffer P : register(b0) { float2 inv; };
struct V { float2 p, uv; float4 c; int tex; float3 s; }; StructuredBuffer<V> pontos : register(t0, space1); Texture2D T[] : register(t0, space0); SamplerState borda : register(s2);
struct S { float4 pos : SV_Position; float2 uv : UV; float4 c : C; nointerpolation int tex : TEX; nointerpolation float foto : FOTO; };
S vs(uint i : SV_VertexID) { V v = pontos[i]; S s; s.pos = float4(v.p.x * inv.x * 2 - 1, 1 - v.p.y * inv.y * 2, 0, 1); s.uv = v.uv; s.c = v.c; s.tex = v.tex; s.foto = v.s.x; return s; }
float4 ps(S s) : SV_Target { float4 c = s.c; if (s.foto > .5) { c.rgb *= T[NonUniformResourceIndex(s.tex)].Sample(borda, s.uv).rgb; return c; } if (s.tex >= 0) c.a *= T[NonUniformResourceIndex(s.tex)].Sample(borda, s.uv).a; return c; }
