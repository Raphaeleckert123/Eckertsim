"""Monta o trailer: cortes, letreiros (png), musica e som do jogo. Uso: blender -b --factory-startup -P tools/monta_trailer.py -- <roteiro.json> <saida.mp4> <kbps> <altura>
roteiro: {"musica": [wav, volume], "fim": quadros, "cortes": [[mp4, quadro inicial, quadros, onde entra, volume do jogo]], "letras": [[png, onde entra, quadros]], "escuro": [[onde, quadros]]}"""
import sys, json, bpy
j, sai, k, alt = sys.argv[sys.argv.index("--")+1:][:4]; d = json.load(open(j, encoding="utf-8")); k, alt = int(k), int(alt); s = bpy.context.scene; s.render.fps = 60; s.render.fps_base = 1; q = s.sequence_editor_create().strips
r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = alt*16//9, alt, 100      # antes das tiras: elas entram ja no tamanho do quadro
def esmaece(t, a, n, e, lim=1.):
    for f, v in ((a, 0), (a+e, lim), (a+n-e, lim), (a+n, 0)): t.blend_alpha = v; t.keyframe_insert("blend_alpha", frame=f)
for p, a, n, em, vol in d["cortes"]:
    v = q.new_movie("v", p, 1, 1, fit_method="FIT"); v.frame_offset_start = a; v.frame_start = 1+em-a; v.frame_final_duration = n
    z = q.new_sound("a", p, 2, 1); z.frame_offset_start = a; z.frame_start = 1+em-a; z.frame_final_duration = n; z.volume = vol
z = q.new_sound("m", d["musica"][0], 3, 1); z.volume = d["musica"][1]; z.frame_final_end = min(z.frame_final_end, d["fim"]+1)
for i, (p, em, n, e) in enumerate(d["letras"]): t = q.new_image("t", p, 4+i % 2, 1+em, fit_method="FIT"); t.frame_final_duration = n; t.blend_type = "ALPHA_OVER"; esmaece(t, 1+em, n, e)
s.frame_start, s.frame_end = 1, d["fim"]; s.view_settings.view_transform = "Standard"
if hasattr(r.image_settings, "media_type"): r.image_settings.media_type = "VIDEO"
r.image_settings.file_format = "FFMPEG"; f = r.ffmpeg; f.format = "MPEG4"; f.codec = "H264"; f.constant_rate_factor = "NONE"; f.video_bitrate, f.maxrate, f.buffersize = k, k*14//10, k*2; f.ffmpeg_preset = "GOOD"; f.gopsize = 60; f.audio_codec = "AAC"; f.audio_bitrate = 192; f.audio_mixrate = 48000
r.filepath = sai; r.use_file_extension = False; bpy.ops.render.render(animation=True); print("MP4", d["fim"], "quadros")
