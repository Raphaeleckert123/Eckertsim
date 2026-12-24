"""Converte o .avi do Godot em .mp4 (H.264 + AAC). Uso: blender -b --factory-startup -P tools/to_mp4.py -- entrada.avi saida.mp4 [largura] [som=outro.avi] [kbps=2000]"""
import sys, bpy
a = sys.argv[sys.argv.index("--")+1:]; c = bpy.data.movieclips.load(a[0]); W, H = c.size; n = c.frame_duration; w = int(a[2]) if len(a) > 2 and a[2].isdigit() else W; w -= w % 2; h = round(w*H/W/2)*2
s = bpy.context.scene; s.sequence_editor_create(); q = s.sequence_editor.strips; v = q.new_movie("v", a[0], 1, 1); q.new_sound("a", next((x[4:] for x in a if x.startswith("som=")), a[0]), 2, 1); v.transform.scale_x = v.transform.scale_y = w/W
r = s.render; r.fps = 60; r.fps_base = 1; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; s.frame_start, s.frame_end = 1, n; s.view_settings.view_transform = "Standard"
if hasattr(r.image_settings, "media_type"): r.image_settings.media_type = "VIDEO"
r.image_settings.file_format = "FFMPEG"; f = r.ffmpeg; f.format = "MPEG4"; f.codec = "H264"; k = next((int(x[5:]) for x in a if x.startswith("kbps=")), 0); f.constant_rate_factor = "NONE" if k else "MEDIUM"; f.video_bitrate, f.maxrate, f.buffersize = (k, k*14//10, k*2) if k else (6000, 9000, 1792); f.ffmpeg_preset = "GOOD" if k else "REALTIME"; f.gopsize = 60; f.audio_codec = "AAC"; f.audio_bitrate = 192; f.audio_mixrate = 48000
r.filepath = a[1]; r.use_file_extension = False; bpy.ops.render.render(animation=True); print("MP4", n, "quadros", w, h)
