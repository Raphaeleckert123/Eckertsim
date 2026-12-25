"""Junta varios .avi do Godot em um .mp4. Uso: blender -b --factory-startup -P tools/junta_mp4.py -- saida.mp4 kbps [musica=trilha.wav:0.5] a.avi b.avi ... (a musica entra por baixo do som do jogo)"""
import sys, bpy
a = sys.argv[sys.argv.index("--")+1:]; s = bpy.context.scene; s.sequence_editor_create(); q = s.sequence_editor.strips; f0 = 1
mus = [x[7:] for x in a[2:] if x.startswith("musica=")]; a = [x for x in a if not x.startswith("musica=")]
for p in a[2:]:
    c = bpy.data.movieclips.load(p); W, H = c.size; n = c.frame_duration; q.new_movie("v", p, 1, f0); q.new_sound("a", p, 2, f0); f0 += n
for m in mus: arq, vol = m.rsplit(":", 1); z = q.new_sound("musica", arq, 3, 1); z.volume = float(vol); z.frame_final_end = min(z.frame_final_end, f0); [setattr(y, "volume", .8) for y in q if y.name.startswith("a")]
r = s.render; r.fps = 60; r.fps_base = 1; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; s.frame_start, s.frame_end = 1, f0-1; s.view_settings.view_transform = "Standard"
if hasattr(r.image_settings, "media_type"): r.image_settings.media_type = "VIDEO"
k = int(a[1]); r.image_settings.file_format = "FFMPEG"; f = r.ffmpeg; f.format = "MPEG4"; f.codec = "H264"; f.constant_rate_factor = "NONE"; f.video_bitrate, f.maxrate, f.buffersize = k, k*14//10, k*2; f.ffmpeg_preset = "GOOD"; f.gopsize = 60; f.audio_codec = "AAC"; f.audio_bitrate = 192; f.audio_mixrate = 48000
r.filepath = a[0]; r.use_file_extension = False; bpy.ops.render.render(animation=True); print("MP4", f0-1, "quadros", W, H)
