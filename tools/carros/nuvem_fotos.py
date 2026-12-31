import json,os,shutil,sys,pycolmap,numpy as np
from PIL import Image
D='/home/claude/tub9'; R=json.load(open(D+'/lista.json'))
S={'ix_preto':[214,215,216,225,228,230,233,235,236,237,238,239,243,250,261,271,161],'ix_azul':[190,195,196,198,200,203,206,186,192],'x_v8':[85,120,121,125,152,154]}
for n,ids in S.items():
    P=f'{D}/{n}'; shutil.rmtree(P,ignore_errors=True); os.makedirs(P+'/im')
    for i in ids:
        a=Image.open(R[i][0]).convert('RGB'); k=1600/max(a.size); a=a.resize((int(a.width*k),int(a.height*k)),Image.LANCZOS) if k>1 else a; a.save(f'{P}/im/{i}.jpg',quality=95)
    db=P+'/db.db'; o=pycolmap.FeatureExtractionOptions(); o.sift.estimate_affine_shape=True; o.sift.domain_size_pooling=True; o.sift.peak_threshold=.003; o.num_threads=2
    pycolmap.extract_features(db,P+'/im',camera_mode=pycolmap.CameraMode.PER_IMAGE,extraction_options=o)
    m=pycolmap.FeatureMatchingOptions(); m.guided_matching=True; m.num_threads=2; m.sift.max_ratio=.85
    pycolmap.match_exhaustive(db,matching_options=m)
    d=pycolmap.Database.open(db) if hasattr(pycolmap.Database,'open') else pycolmap.Database(db); nm={i.image_id:i.name for i in d.read_all_images()}; pr,g=d.read_two_view_geometries(); L=[]
    for p,t in zip(pr,g):
        c=len(t.inlier_matches); 
        if c>=15: a,b=pycolmap.pair_id_to_image_pair(p); L.append((c,nm[a],nm[b]))
    L.sort(reverse=True); print('##',n,len(ids),'fotos; pares com 15+ pontos iguais:',len(L),L[:12])
    d.close(); os.makedirs(P+'/sp'); mp=pycolmap.IncrementalPipelineOptions(); mp.min_model_size=3; mp.mapper.init_min_num_inliers=20; mp.mapper.abs_pose_min_num_inliers=12; mp.min_num_matches=12
    try: rec=pycolmap.incremental_mapping(db,P+'/im',P+'/sp',mp); print('  modelos:',[(r.num_reg_images(),r.num_points3D(),[i.name for i in r.images.values()]) for r in rec.values()])
    except Exception as e: print('  erro',e)
