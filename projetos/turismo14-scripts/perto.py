import sys; from prev import *
c=sys.argv[1]; M=carrega(c); S=Image.new('RGB',(2000,1240)); [S.paste(foto(*M,a,e,zoom=z,alvo=al),((i%2)*1000,(i//2)*620)) for i,(a,e,z,al) in enumerate(((195,12,2.4,(-2800,300,750)),(15,10,2.4,(500,0,600)),(60,12,1.8,(-900,300,800)),(20,8,5,(650,300,520))))]; S.save(sys.argv[2])
