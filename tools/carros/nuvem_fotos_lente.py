import pycolmap,shutil,os,numpy as np,sys
from PIL import Image,ImageDraw
P='/home/claude/tub9/ix_preto'; best=None
F0={'215.jpg':1250,'238.jpg':1500,'230.jpg':1500}
for tele in (5000,):
    db=f'{P}/d{tele}.db'; shutil.copy(P+'/db.db',db); d=pycolmap.Database.open(db)
    im={i.camera_id:i.name for i in d.read_all_images()}
    for c in d.read_all_cameras():
        f=F0.get(im[c.camera_id],tele); c.model=pycolmap.CameraModelId.SIMPLE_PINHOLE; c.params=[f,c.width/2,c.height/2]; c.has_prior_focal_length=True; d.update_camera(c)
    d.close(); 
    v=pycolmap.TwoViewGeometryOptions() if 0 else None
    import sqlite3; q=sqlite3.connect(db); q.execute('delete from two_view_geometries'); q.commit(); q.close()
    m=pycolmap.FeatureMatchingOptions(); m.guided_matching=False; m.num_threads=2; m.sift.max_ratio=.85; g=pycolmap.TwoViewGeometryOptions(); g.min_num_inliers=12; g.ransac.max_error=3
    pycolmap.match_exhaustive(db,matching_options=m,verification_options=g)
    o=pycolmap.IncrementalPipelineOptions(); o.min_model_size=3; o.ba_refine_focal_length=False; o.ba_refine_extra_params=False; o.mapper.init_min_num_inliers=20; o.mapper.init_min_tri_angle=4; o.mapper.abs_pose_min_num_inliers=10; o.mapper.abs_pose_min_inlier_ratio=.1; o.mapper.abs_pose_max_error=16; o.mapper.filter_max_reproj_error=5; o.mapper.filter_min_tri_angle=.8; o.triangulation.min_angle=.8; o.min_num_matches=10; o.multiple_models=True
    s=f'{P}/s{tele}'; shutil.rmtree(s,ignore_errors=True); os.makedirs(s)
    for k,r in pycolmap.incremental_mapping(db,P+'/im',s,o).items():
        X=np.array([p.xyz for p in r.points3D.values()]); mm=np.median(X,0); X=X-mm; X=X[np.linalg.norm(X,axis=1)<np.percentile(np.linalg.norm(X,axis=1),92)]; e=np.linalg.svd(X-X.mean(0),compute_uv=False)
        print("R",tele,k,'fotos',r.num_reg_images(),sorted(i.name[:-4] for i in r.images.values()),'pontos',r.num_points3D(),'erro',round(r.compute_mean_reprojection_error(),2),'proporcao',(e/e[0]).round(2)); 
        if best is None or r.num_reg_images()*1000+r.num_points3D()>best[0]: best=(r.num_reg_images()*1000+r.num_points3D(),tele,k)
_,t,k=best; r=pycolmap.Reconstruction(f'{P}/s{t}/{k}'); X=np.array([p.xyz for p in r.points3D.values()]); C=np.array([p.color for p in r.points3D.values()]); d=np.linalg.norm(X-np.median(X,0),axis=1); K=d<np.percentile(d,95); X,C=X[K],C[K]; X=X-X.mean(0); u,s,v=np.linalg.svd(X,full_matrices=False); Q=X@v.T; print('usado',t,k)
W=Image.new('RGB',(1500,1300),(25,25,28)); dr=ImageDraw.Draw(W); e=680/np.percentile(abs(Q[:,0]),99)
for a,b,oy in ((0,1,350),(0,2,950)):
    for q,c in zip(Q,C): x,y=750+q[a]*e,oy-q[b]*e; dr.ellipse([x-2,y-2,x+2,y+2],fill=tuple(int(min(255,z*1.3+40)) for z in c))
W.save('/home/claude/tub9/nuvem2.png')
