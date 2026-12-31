#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef double D; 
/* V nv*3, F nf*3, A nf*3 = face vizinha na aresta (k,k+1), -1 borda, -2 borda no plano l=0; trava nv = 1 nao mexe, 2 fica em l=0 */
void filtra(D*V,const int*F,const int*A,long nv,long nf,const unsigned char*trava,D sig,int itn,int itv){
 D*N=malloc(nf*24),*M=malloc(nf*24),*S=malloc(nf*8),*W=malloc(nv*24);int*c=malloc(nv*4);
 for(long i=0;i<nf;i++){const D*a=V+3*F[3*i],*b=V+3*F[3*i+1],*d=V+3*F[3*i+2];D u[3],v[3];for(int k=0;k<3;k++){u[k]=b[k]-a[k];v[k]=d[k]-a[k];}
  D n[3]={u[1]*v[2]-u[2]*v[1],u[2]*v[0]-u[0]*v[2],u[0]*v[1]-u[1]*v[0]};D l=sqrt(n[0]*n[0]+n[1]*n[1]+n[2]*n[2])+1e-12;S[i]=l;for(int k=0;k<3;k++)N[3*i+k]=n[k]/l;}
 D q=1/(2*sig*sig);
 for(int t=0;t<itn;t++){for(long i=0;i<nf;i++){const D*n=N+3*i;D s[3];for(int k=0;k<3;k++)s[k]=n[k]*S[i];
   for(int e=0;e<3;e++){int j=A[3*i+e];if(j==-1)continue;D m[3];D ar;if(j==-2){m[0]=n[0];m[1]=-n[1];m[2]=n[2];ar=S[i];}else{m[0]=N[3*j];m[1]=N[3*j+1];m[2]=N[3*j+2];ar=S[j];}
     D d=0;for(int k=0;k<3;k++)d+=(m[k]-n[k])*(m[k]-n[k]);D w=ar*exp(-d*q);for(int k=0;k<3;k++)s[k]+=w*m[k];}
   D l=sqrt(s[0]*s[0]+s[1]*s[1]+s[2]*s[2])+1e-12;for(int k=0;k<3;k++)M[3*i+k]=s[k]/l;} D*x=N;N=M;M=x;}
 for(int t=0;t<itv;t++){memset(W,0,nv*24);memset(c,0,nv*4);
  for(long i=0;i<nf;i++){D g[3];for(int k=0;k<3;k++)g[k]=(V[3*F[3*i]+k]+V[3*F[3*i+1]+k]+V[3*F[3*i+2]+k])/3;const D*n=N+3*i;
   for(int e=0;e<3;e++){int v=F[3*i+e];D d=0;for(int k=0;k<3;k++)d+=n[k]*(g[k]-V[3*v+k]);for(int k=0;k<3;k++)W[3*v+k]+=n[k]*d;c[v]++;}}
  for(long v=0;v<nv;v++)if(c[v]&&trava[v]!=1){V[3*v]+=W[3*v]/c[v];if(trava[v]!=2)V[3*v+1]+=W[3*v+1]/c[v];V[3*v+2]+=W[3*v+2]/c[v];}}
 free(N);free(M);free(S);free(W);free(c);}
