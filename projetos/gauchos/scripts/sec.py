import sys,numpy as np,trimesh
from PIL import Image,ImageDraw
g=np.load(sys.argv[1]);esc=float(sys.argv[3]);V=(g['P'] if 'P' in g.files else g['V'])/esc;m=trimesh.Trimesh(V,g['F'],process=False)
ax=int(sys.argv[2][0]);L=[float(x) for x in sys.argv[5:]];n=len(L);c=4;W,H=500,560;S=Image.new('RGB',(W*c,H*((n+c-1)//c)),'white')
a,b={0:(1,2),1:(0,2),2:(0,1)}[ax];lo={0:(-20,-20),1:(-1300,-20),2:(-1300,-20)}[ax];k={0:.47,1:.19,2:.19}[ax]
for i,x in enumerate(L):
    I=Image.new('RGB',(W,H),'white');D=ImageDraw.Draw(I)
    for w in range(-4500,1500,100):
        X=(w-lo[0])*k;Y=H-(w-lo[1])*k;D.line([(X,0),(X,H)],fill=(225,225,235) if w%500 else (170,170,220));D.line([(0,Y),(W,Y)],fill=(225,225,235) if w%500 else (170,170,220))
    n_=[0,0,0];n_[ax]=1;o=[0,0,0];o[ax]=x;s=trimesh.intersections.mesh_plane(m,n_,o)
    for e in s:D.line([((p[a]-lo[0])*k,H-(p[b]-lo[1])*k) for p in e],fill=(0,0,0),width=2)
    D.text((5,5),str(x),fill='red');S.paste(I,(i%c*W,i//c*H))
S.save(sys.argv[4])
