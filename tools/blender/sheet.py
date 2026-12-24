import bpy,numpy as np,sys
fs=sys.argv[sys.argv.index('--')+1:]; o=fs.pop(0); A=[]
for f in fs:
    i=bpy.data.images.load(f); w,h=i.size; a=np.empty(w*h*4,'f4'); i.pixels.foreach_get(a); A.append(a.reshape(h,w,4))
if len(A)%2: A.append(np.zeros_like(A[0]))
P=np.vstack([np.hstack(A[k:k+2]) for k in range(0,len(A),2)][::-1]); n=bpy.data.images.new('o',P.shape[1],P.shape[0]); n.pixels.foreach_set(P.ravel()); n.scale(1600,int(1600*P.shape[0]/P.shape[1])); n.filepath_raw=o; n.file_format='PNG'; n.save()
