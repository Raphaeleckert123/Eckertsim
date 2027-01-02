import json,numpy as np
C=json.load(open('cams.json'))
def raio(k,u,v):
    c=C[k];M=np.array(c['M']);w,h=c['wh'];d=M[:3,:3]@np.array([(u-w/2)/c['f'],-(v-h/2)/c['f'],-1]);return M[:3,3],d
def em(k,u,v,eixo,val): o,d=raio(k,u,v);t=(val-o[eixo])/d[eixo];return (o+d*t).round(3)
def dois(a,b):
    (o,d),(p,e)=raio(*a),raio(*b);d=d/np.linalg.norm(d);e=e/np.linalg.norm(e);n=np.linalg.lstsq(np.stack([d,-e],1),p-o,rcond=None)[0];A=o+d*n[0];B=p+e*n[1];return ((A+B)/2).round(3),round(float(np.linalg.norm(A-B)),3)
