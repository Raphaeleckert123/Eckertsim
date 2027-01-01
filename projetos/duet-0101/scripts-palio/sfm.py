import pycolmap,os
db='sfm/db.db'
if os.path.exists(db): os.remove(db)
ro=pycolmap.ImageReaderOptions(); ro.camera_model='OPENCV'
pycolmap.extract_features(db,'sfm/img',camera_mode=pycolmap.CameraMode.SINGLE,reader_options=ro)
pycolmap.match_exhaustive(db)
os.makedirs('sfm/out',exist_ok=True)
m=pycolmap.incremental_mapping(db,'sfm/img','sfm/out')
for k,r in m.items():
    print(k,r.summary()); print([i.name for i in r.images.values() if i.has_pose])
    for c in r.cameras.values(): print(c)
