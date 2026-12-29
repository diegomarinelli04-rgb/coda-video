#include <math.h>
#include <stdlib.h>
#include <string.h>
typedef unsigned char u8;
static inline unsigned hs(unsigned a){ a^=a>>16;a*=0x7feb352dU;a^=a>>15;a*=0x846ca68bU;a^=a>>16;return a; }
static inline float bl(const float*g,int n,float x,float y){ if(x<0)x=0; if(y<0)y=0; if(x>n-1.01f)x=n-1.01f; if(y>n-1.01f)y=n-1.01f; int i=x,j=y; float a=x-i,b=y-j; const float*p=g+j*n+i; return (p[0]*(1-a)+p[1]*a)*(1-b)+(p[n]*(1-a)+p[n+1]*a)*b; }
// avvezione RK2; celle da C px, griglia n x n centrata
void step(const float*u,const float*v,int n,float C,int N,float*x,float*y,const float*born,float t,float dt0,float R,const float*dif,unsigned seed){
  float o=n*.5f,sq=sqrtf(dt0*60);
  for(int i=0;i<N;i++){ if(born[i]>t+dt0) continue; float dt=t+dt0-born[i]; if(dt>dt0)dt=dt0; float X=x[i],Y=y[i],gx=X/C+o,gy=Y/C+o; float a=bl(u,n,gx,gy),b=bl(v,n,gx,gy); gx+=a*dt*.5f/C; gy+=b*dt*.5f/C; a=bl(u,n,gx,gy); b=bl(v,n,gx,gy); unsigned h=hs(i*2654435761u+seed*40503u); X+=a*dt+dif[i]*sq*(((h&1023)+((h>>10)&1023))/1023.f-1)*1.9f; h=hs(h+77u); Y+=b*dt+dif[i]*sq*(((h&1023)+((h>>10)&1023))/1023.f-1)*1.9f; float r=sqrtf(X*X+Y*Y); if(r>R){X*=R/r;Y*=R/r;} x[i]=X;y[i]=Y; } }
static inline float ss(float a,float b,float x){ x=(x-a)/(b-a); x=x<0?0:x>1?1:x; return x*x*(3-2*x); }
#define F 2100.f
// una nuvola di particelle: cam = {cx,cy,Z,ox,oy}, camP = un istante prima (scia)
// kind 0 = mica fine, 1 = lustrini
void draw(float*B,int W,int H,int N,const float*x,const float*y,const float*xp,const float*yp,const float*dep,const float*rad,const float*ph,const float*born,const u8*cid,const float*pal,const float*sh,int gn,float GC,float t,const float*cam,const float*cp,int kind,float gain,int skip,const float*box){
  float D=F/cam[2],Dp=F/cp[2]; int y0=box[1]<0?0:box[1],y1=box[3]>H?H:box[3],x0=box[0]<0?0:box[0],x1=box[2]>W?W:box[2];
  for(int i=0;i<N;i++){ if(born[i]>t||i==skip) continue; float d=dep[i]; float q=D+d; if(q<D*.12f) continue; float s=F/q; float px=(x[i]-cam[0])*s+cam[3],py=(y[i]-cam[1])*s+cam[4];
    float r=rad[i]*s,coc=.016f*fabsf(d)*s; float rt=sqrtf(r*r+coc*coc); if(rt>420) continue; if(px<x0-rt-90||px>x1+rt+90||py<y0-rt-90||py>y1+rt+90) continue;
    float qp=Dp+d; if(qp<Dp*.1f)qp=Dp*.1f; float sp=F/qp; float qx=(xp[i]-cp[0])*sp+cp[3],qy=(yp[i]-cp[1])*sp+cp[4]; float dx=(px-qx)*.5f,dy=(py-qy)*.5f,len=sqrtf(dx*dx+dy*dy);
    float age=t-born[i]; float br=expf(-(d+32)*.013f)*gain*(age<.12f?age/.12f:1); br*=ss(.12f,.30f,q/D);
    const float*c=pal+3*cid[i]; float R=c[0],G=c[1],Bb=c[2]; float w=.8f+1.1f*(hs(i)&255)/255.f; float a=ph[i]+t*w*(kind?1.9f:2.6f); float cs=cosf(a),sn=sinf(a*.73f+ph[i]*2);
    if(!kind){ float g=bl(sh,gn,x[i]/GC+gn*.5f,y[i]/GC+gn*.5f); br*=g*(.55f+.9f*cs*cs); }
    else { float n=cs*.62f+sn*.38f; float sg=n*n;sg*=sg;sg*=sg; sg=sg*sg*sg; br*=.10f+.30f*fabsf(cs)+7.5f*sg; float k=.45f*sn; float R2=R*(1-fabsf(k))+(k>0?G:Bb)*fabsf(k),G2=G*(1-fabsf(k))+(k>0?Bb:R)*fabsf(k),B2=Bb*(1-fabsf(k))+(k>0?R:G)*fabsf(k); float wt=sg>1?1:sg; R=R2*(1-.55f*wt)+.55f*wt;G=G2*(1-.55f*wt)+.55f*wt;Bb=B2*(1-.55f*wt)+.55f*wt; }
    float e=br*(r*r)/(rt*rt);
    int ns=1+(int)(len/(rt*.7f+.5f)); if(ns>14)ns=14; e/=ns;
    int hex=kind&&coc<r*.6f&&r>1.3f; float ca=cosf(ph[i]*3+t*.5f*w),sa=sinf(ph[i]*3+t*.5f*w),fx=.45f+.55f*fabsf(cs);
    for(int k=0;k<ns;k++){ float f=ns>1?(k+.5f)/ns:0; float X=px-dx*f,Y=py-dy*f;
      if(rt<.95f){ // piccola: bilineare
        float gx=X-.5f,gy=Y-.5f; int ix=floorf(gx),iy=floorf(gy); if(ix<x0||iy<y0||ix>=x1-1||iy>=y1-1) continue; float u=gx-ix,v=gy-iy; float E=e*rt*rt*3.1f; float w4[4]={(1-u)*(1-v),u*(1-v),(1-u)*v,u*v};
        for(int m=0;m<4;m++){ float*p=B+3*((iy+(m>>1))*W+ix+(m&1)); float z=E*w4[m]; p[0]+=R*z;p[1]+=G*z;p[2]+=Bb*z; } continue; }
      float ro=rt+.8f; int ax=floorf(X-ro),bx=ceilf(X+ro),ay=floorf(Y-ro),by=ceilf(Y+ro); if(ax<x0)ax=x0; if(ay<y0)ay=y0; if(bx>x1-1)bx=x1-1; if(by>y1-1)by=y1-1;
      for(int j=ay;j<=by;j++){ float*p=B+3*(j*W+ax); for(int l=ax;l<=bx;l++,p+=3){ float u=l+.5f-X,v=j+.5f-Y,cv;
        if(hex){ float a1=(u*ca+v*sa)/fx,b1=-u*sa+v*ca; float h1=fabsf(a1)*.8660254f+fabsf(b1)*.5f,h2=fabsf(b1); float h=h1>h2?h1:h2; cv=(r*.8660254f-h)+.5f; cv=cv<0?0:cv>1?1:cv; if(r>7){ float ed=(r*.866f-h)/r; cv*=.72f+.28f*ss(0,.12f,ed)+.35f*(a1*.6f+b1*.8f)/r; } }
        else { float g=sqrtf(u*u+v*v); cv=ro-g; cv=cv<0?0:cv>1.6f?1:cv/1.6f; if(coc>4) cv*=.8f+.35f*ss(.6f,1,g/rt); }
        float z=e*cv; p[0]+=R*z;p[1]+=G*z;p[2]+=Bb*z; } } } } }
// superficie del liquido: riflesso della finestra mosso dalle onde. cam come sopra, drops: x,y,eta
void surf(float*B,int W,int H,const float*cam,float R,const float*dr,int nd,float t,const float*box){
  int y0=box[1]<0?0:box[1],y1=box[3]>H?H:box[3],x0=box[0]<0?0:box[0],x1=box[2]>W?W:box[2];
  for(int j=y0;j<y1;j++) for(int i=x0;i<x1;i++){ float X=(i+.5f-cam[3])/cam[2]+cam[0],Y=(j+.5f-cam[4])/cam[2]+cam[1]; float r2=X*X+Y*Y; if(r2>R*R) continue; float r=sqrtf(r2);
    float nx=.010f*sinf(X*.011f+t*1.7f+Y*.004f)+.007f*sinf(Y*.017f-t*1.3f),ny=.010f*sinf(Y*.012f-t*1.5f+X*.005f)+.007f*sinf(X*.019f+t*1.1f);
    float e=(r-R+34)/34; if(e>0){ nx+=X/r*e*e*.5f; ny+=Y/r*e*e*.5f; }
    for(int k=0;k<nd;k++){ float a=dr[3*k+2]; if(a<0||a>2.2f) continue; float dx=X-dr[3*k],dy=Y-dr[3*k+1],q=sqrtf(dx*dx+dy*dy)+1e-3f; float f=a*430; float u=(q-f)/(26+a*42); if(fabsf(u)>3) continue; float g=expf(-u*u)*sinf(u*5.2f)*.17f*expf(-a*1.6f)*ss(0,40,q); nx+=dx/q*g; ny+=dy/q*g; }
    float U=X/900+nx*3.4f,V=Y/900+ny*3.4f; // finestra: quattro vetri in alto a sinistra, un pannello morbido in basso a destra
    float a=ss(-.80f,-.74f,U)*ss(-.16f,-.22f,U)*ss(-.90f,-.84f,V)*ss(-.42f,-.48f,V); float m=1-.85f*ss(.022f,.010f,fabsf(U+.48f))-.85f*ss(.022f,.010f,fabsf(V+.66f)); if(m<0)m=0; float w=a*m*.115f+.028f*ss(.2f,1.f,U*.6f+V*.8f);
    w*=1+2.2f*(nx*nx+ny*ny)*30; float*p=B+3*(j*W+i); p[0]+=w*.93f;p[1]+=w*.97f;p[2]+=w*1.08f; } }
void tone(const float*B,int n,u8*o,float ex,unsigned seed){ for(int i=0;i<n;i++){ float c[3]; for(int k=0;k<3;k++) c[k]=B[3*i+k]*ex; float l=c[0]*.25f+c[1]*.6f+c[2]*.15f; float ds=l/(l+3.5f); for(int k=0;k<3;k++){ float v=c[k]*(1-ds)+l*ds; v=(v*(2.51f*v+.03f))/(v*(2.43f*v+.59f)+.14f); v=v<0?0:v>1?1:v; v=powf(v,1/2.2f)*255; float z=((hs(i*3+k+seed*7919u)&255)/255.f-.5f)*2.2f; v+=z; o[3*i+k]=v<0?0:v>255?255:v+.5f; } } }
