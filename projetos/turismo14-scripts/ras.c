#include <math.h>
#include <float.h>
/* z-buffer ortografico: X,Y em pixels, Z maior = mais perto */
void ras(const float*P,const int*F,long nf,int w,int h,float*Z,int*I){
 for(long i=0;i<(long)w*h;i++){Z[i]=-FLT_MAX;I[i]=-1;}
 for(long t=0;t<nf;t++){const float*a=P+3*F[3*t],*b=P+3*F[3*t+1],*c=P+3*F[3*t+2];
  float x0=fminf(a[0],fminf(b[0],c[0])),x1=fmaxf(a[0],fmaxf(b[0],c[0])),y0=fminf(a[1],fminf(b[1],c[1])),y1=fmaxf(a[1],fmaxf(b[1],c[1]));
  int i0=(int)ceilf(x0-.5f),i1=(int)floorf(x1-.5f),j0=(int)ceilf(y0-.5f),j1=(int)floorf(y1-.5f); if(i0<0)i0=0;if(j0<0)j0=0;if(i1>=w)i1=w-1;if(j1>=h)j1=h-1;
  double d=(double)(b[0]-a[0])*(c[1]-a[1])-(double)(c[0]-a[0])*(b[1]-a[1]); if(fabs(d)<1e-9)continue;
  for(int j=j0;j<=j1;j++)for(int i=i0;i<=i1;i++){double x=i+.5-a[0],y=j+.5-a[1];double u=(x*(c[1]-a[1])-y*(c[0]-a[0]))/d,v=(y*(b[0]-a[0])-x*(b[1]-a[1]))/d; if(u<-1e-6||v<-1e-6||u+v>1+1e-6)continue;
   float z=a[2]+u*(b[2]-a[2])+v*(c[2]-a[2]); long k=(long)j*w+i; if(z>Z[k]){Z[k]=z;I[k]=t;}}}}
