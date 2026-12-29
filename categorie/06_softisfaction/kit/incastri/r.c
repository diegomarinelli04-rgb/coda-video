#include <math.h>
#include <string.h>
#include <stdlib.h>
typedef unsigned char u8; typedef struct{float x,y,z;} v3;
#define V(a,b,c) ((v3){a,b,c})
static inline v3 ad(v3 a,v3 b){return V(a.x+b.x,a.y+b.y,a.z+b.z);} static inline v3 su(v3 a,v3 b){return V(a.x-b.x,a.y-b.y,a.z-b.z);} static inline v3 mu(v3 a,float s){return V(a.x*s,a.y*s,a.z*s);} static inline v3 mm(v3 a,v3 b){return V(a.x*b.x,a.y*b.y,a.z*b.z);} static inline float dt(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;} static inline v3 nm(v3 a){return mu(a,1/sqrtf(dt(a,a)+1e-12f));}
static inline float mx(float a,float b){return a>b?a:b;} static inline float mn(float a,float b){return a<b?a:b;} static inline float cl(float x){return x<0?0:x>1?1:x;} static inline float ss(float a,float b,float x){x=cl((x-a)/(b-a));return x*x*(3-2*x);}
#define NC 15
#define TN 512
#define RG 1.2f
#define PX 2.16f
#define PY 2.14f
#define TK 1.15f
#define PH 1.115f
#define BX 3.52f
#define BY 5.72f
#define BZ 3.3f
static float *ST; static v3 COL[NC]; static float cz[NC]; static int on[NC]; static float PLY; static int nm_; static float M[8][12]; static int mid[8]; static v3 L; static float *NZ;
typedef struct{float R[9];v3 c;} X_;
void init(float*st,const float*col,const float*l,float*nz){ ST=st;NZ=nz; for(int i=0;i<NC;i++) COL[i]=V(col[3*i],col[3*i+1],col[3*i+2]); L=V(l[0],l[1],l[2]); }
static inline float s2(int k,float x,float y){ float ex=mx(fabsf(x)-RG*.985f,0),ey=mx(fabsf(y)-RG*.985f,0); float u=(x/RG*.5f+.5f)*TN-.5f,v=(y/RG*.5f+.5f)*TN-.5f; u=u<0?0:u>TN-1.01f?TN-1.01f:u; v=v<0?0:v>TN-1.01f?TN-1.01f:v; int i=u,j=v; float a=u-i,b=v-j; const float*p=ST+(k*TN+j)*TN+i; float d=(p[0]*(1-a)+p[1]*a)*(1-b)+(p[TN]*(1-a)+p[TN+1]*a)*b; return (ex+ey>0)?d*.7f+ (ex+ey)*.7f:d; }
static inline float ext(float d2,float dz,float r){ float a=d2+r,b=dz+r; float m=mx(a,b); a=mx(a,0);b=mx(b,0); return sqrtf(a*a+b*b)+mn(m,0)-r; }
static inline float box(v3 p,v3 h,float r){ float a=fabsf(p.x)-h.x+r,b=fabsf(p.y)-h.y+r,c=fabsf(p.z)-h.z+r; float m=mx(a,mx(b,c)); a=mx(a,0);b=mx(b,0);c=mx(c,0); return sqrtf(a*a+b*b+c*c)+mn(m,0)-r; }
static inline int cell(float x,float y){ int i=(int)floorf(x/PX+1.5f),j=(int)floorf(y/PY+2.5f); i=i<0?0:i>2?2:i; j=j<0?0:j>4?4:j; return j*3+i; }
static inline v3 cc(int k){ return V((k%3-1)*PX,(k/3-2)*PY,0); }
static int HM; // materiale: 0 lastra 1 corpo 2 piatto 3 tavolo 10+ pezzo
static inline float map(v3 p,int w){ float d=1e9f; int m=0;
  float zt=p.z; // lastra coi fori
  if(p.z>1.6f){ d=p.z-1.2f*0-.0f; d=mx(d-0.0f,0.01f); float bd=box(V(p.x,p.y,p.z+BZ*.5f),V(BX,BY,BZ*.5f),.10f); d=bd; }
  else { int k=cell(p.x,p.y); v3 c=cc(k); float qx=p.x-c.x,qy=p.y-c.y; float sd=s2(k,qx,qy); float brd=.22f+mn(PX*.5f-fabsf(qx),PY*.5f-fabsf(qy)); float sb=(brd<.22f)?sd:mn(sd,brd);
    float bd=box(V(p.x,p.y,p.z+BZ*.5f),V(BX,BY,BZ*.5f),.10f); // blocco
    float hole=.014f-sb; // >0 dentro il foro
    float slab=ext(hole,fabsf(p.z+TK*.5f)-TK*.5f,.045f); float cav=box(V(p.x,p.y,p.z+2.2f),V(BX-.3f,BY-.3f,1.4f),.05f); // cavita sotto
    float body=mx(bd,p.z>-TK-.001f? slab: -1e9f); if(p.z<-TK*.5f) { float lo=mx(bd,-cav); if(p.z<-TK) body=mn(mx(slab,bd),lo); else body=mn(body,mx(lo,p.z+TK)); }
    float sl=mx(box(V(p.x,p.y+BY,p.z+TK+.065f),V(BX-.34f,.5f,.085f),.01f),0); if(p.y<-BY+.45f) body=mx(body,-box(V(p.x,p.y+BY,p.z+TK+.065f),V(BX-.34f,.5f,.085f),.02f)); (void)sl;(void)zt;
    d=body; m=p.z<-TK-.2f||p.y<-BY+.02f?1:0;
    if(on[k]){ float pc=ext(sb,fabsf(p.z-cz[k]-PH*.5f)-PH*.5f,.055f); if(pc<d){d=pc;m=10+k;} } }
  { float pl=box(V(p.x,p.y-PLY,p.z+TK+.065f),V(BX-.40f,BY-.05f,.055f),.03f); if(p.y<-BY-.02f||p.z<0){ float g=box(V(p.x,p.y-PLY+BY-.05f-.42f,p.z+TK+.065f),V(.55f,.16f,.3f),.15f); pl=mx(pl,-g);} if(pl<d){d=pl;m=2;} }
  { float tb=p.z+BZ; if(tb<d){d=tb;m=3;} }
  for(int i=0;i<nm_;i++){ float*T=M[i]; float x=p.x-T[9],y=p.y-T[10],z=p.z-T[11]; float r=sqrtf(x*x+y*y+z*z); if(r>2.1f){ if(r-1.4f<d){d=r-1.4f;m=99;} continue; } float a=T[0]*x+T[3]*y+T[6]*z,b=T[1]*x+T[4]*y+T[7]*z,c=T[2]*x+T[5]*y+T[8]*z; float q=ext(s2(mid[i],a,b),fabsf(c)-PH*.5f,.055f); if(q<d){d=q;m=10+mid[i];} }
  if(w) HM=m; return d; }
static inline v3 nor(v3 p,float e){ float a=map(ad(p,V(e,-e,-e)),0),b=map(ad(p,V(-e,-e,e)),0),c=map(ad(p,V(-e,e,-e)),0),d=map(ad(p,V(e,e,e)),0); return nm(V(a-b-c+d,-a-b+c+d,-a+b-c+d)); }
static inline float nz2(float x,float y){ int i=((int)floorf(x))&1023,j=((int)floorf(y))&1023; return NZ[j*1024+i]; }
static inline float nzb(float x,float y){ float a=x-floorf(x),b=y-floorf(y); return (nz2(x,y)*(1-a)+nz2(x+1,y)*a)*(1-b)+(nz2(x,y+1)*(1-a)+nz2(x+1,y+1)*a)*b; }
// studio: grande finestra a sinistra, striscia a destra, soffitto chiaro
static inline v3 env(v3 d,float r){ float s=.05f+r*.55f; float u=cl(d.z*.5f+.5f); v3 c=V(.30f+.42f*u,.30f+.44f*u,.31f+.50f*u); c=mu(c,.55f+.45f*u);
  float iz=1/mx(d.z,.05f),x=d.x*iz,y=d.y*iz; if(d.z>.02f){ float w=ss(-2.5f-s,-2.5f+s,x)*ss(-.55f+s,-.55f-s,x)*ss(-.9f-s,-.9f+s,y)*ss(2.2f+s,2.2f-s,y); float m=1-.75f*ss(.05f+s*.3f,.0f,fabsf(x+1.5f))*(1-r); c=ad(c,mu(V(3.6f,3.4f,3.05f),w*m)); w=ss(1.2f-s,1.2f+s,x)*ss(1.75f+s,1.75f-s,x)*ss(-2.2f-s,-2.2f+s,y)*ss(2.8f+s,2.8f-s,y); c=ad(c,mu(V(1.5f,1.65f,1.9f),w)); float e=ss(.62f,.45f,d.z); c=mu(c,1-.45f*e); }
  else c=mu(V(.34f,.30f,.25f),.8f); return c; }
static inline float shad(v3 p,v3 n){ v3 o=ad(p,mu(n,.012f)); float t=.02f,s=1; for(int i=0;i<40;i++){ v3 q=ad(o,mu(L,t)); if(q.z>0.02f&&nm_==0) break; float h=map(q,0); s=mn(s,.5f+h/(t*.085f+.004f)*.5f); if(s<0) return 0; t+=mx(mn(h,.7f),.012f+t*.01f); if(t>16) break; } return s*s*(3-2*s); }
static inline float ao(v3 p,v3 n){ float a=0,w=1; for(int i=1;i<=5;i++){ float h=.05f*i*i*.55f+.02f; float d=map(ad(p,mu(n,h)),0); a+=(h-mn(d,h))*w/h; w*=.72f; } a=1-a*.30f; return cl(a); }
static v3 shade(v3 p,v3 rd,int m,int dep,float px){ v3 n=nor(p,m>=10?.0035f:.004f); float lit=shad(p,n),a=ao(p,n); float dk=p.z<-.02f&&fabsf(p.x)<BX-.1f&&fabsf(p.y)<BY-.1f? expf((p.z+.02f)*(p.z<-TK?1.6f:.55f)):1; if(p.z<-TK-.15f&&fabsf(p.x)<BX-.05f&&fabsf(p.y)<BY-.05f) dk*=.35f; v3 r=su(rd,mu(n,2*dt(rd,n)));
  float nl=mx(dt(n,L),0);
  if(m<10&&m!=2){ v3 al; if(m==3){ float g=nzb(p.x*90,p.y*90)*.03f+nzb(p.x*7,p.y*7)*.05f; al=mu(V(.105f,.235f,.225f),1+g); } else { // pietra avorio con schegge
      float u=p.x,v=p.y; if(fabsf(n.y)>.7f){v=p.z;} else if(fabsf(n.x)>.7f){u=p.y;v=p.z;} al=V(.80f,.745f,.655f); float g=nzb(u*150,v*150)*.028f+nzb(u*17,v*17)*.022f; al=mu(al,1+g); float q=nzb(u*26+300,v*26+90)+.35f*nzb(u*60,v*60); float ch=ss(2.05f,2.2f,q),c2=ss(2.05f,2.2f,nzb(u*31+700,v*31+511)+.35f*nzb(u*70+9,v*70)); al=ad(mu(al,1-ch),mu(V(.50f,.36f,.25f),ch)); al=ad(mu(al,1-c2),mu(V(.42f,.44f,.43f),c2)); }
    v3 am=mu(V(.42f,.445f,.49f),(.62f+.38f*n.z)*a*dk); v3 k=mu(V(1.62f,1.50f,1.30f),nl*lit); v3 c=mm(al,ad(am,k)); if(m==0||m==1){ v3 bo=mu(V(.10f,.075f,.05f),(1-a)*dk); c=ad(c,mm(al,bo)); float f=powf(1-mx(-dt(rd,n),0),5); c=ad(c,mu(env(r,.9f),(.015f+.10f*f)*a*dk)); } return c; }
  v3 F0; float ro; if(m==2){ F0=V(.62f,.62f,.63f); ro=.55f; } else { F0=COL[m-10]; ro=.30f; }
  float flat=n.z; if(m==2||flat>.97f){ float b=m==2?nzb(p.x*160,p.y*4):nzb(p.x*3.f+m*31,p.y*170+m*57); v3 lc=V(0,0,0); if(m!=2){ int mv_=-1; for(int i=0;i<nm_;i++) if(mid[i]==m-10) mv_=i; if(mv_>=0) lc=su(p,V(M[mv_][9],M[mv_][10],0)); else lc=su(p,cc(m-10)); lc=mu(lc,.21f); lc.y*=.6f; } n=nm(ad(n,V(m==2?b*.02f:lc.x,m==2?0:lc.y+b*.022f,0))); r=su(rd,mu(n,2*dt(rd,n))); ro=m==2?.5f:.38f; }
  v3 e; int hit=0; if(!dep&&(r.z<.35f||nm_)){ float t=.03f; v3 o=ad(p,mu(n,.01f)); for(int i=0;i<34;i++){ v3 q=ad(o,mu(r,t)); if(q.z>.05f&&r.z>0&&!nm_) break; float h=map(q,1); if(h<.004f){ hit=1; break; } t+=h; if(t>9) break; } if(hit){ int mm_=HM; if(mm_==99) hit=0; else e=shade(ad(o,mu(r,t)),r,mm_,1,px); } }
  if(!hit) e=mu(env(r,ro),(.35f+.65f*a)*dk); float f=powf(1-mx(-dt(rd,n),0),5); v3 F=ad(F0,mu(su(V(1,1,1),F0),f)); v3 c=mm(F,e); v3 h=nm(su(L,rd)); float sp=powf(mx(dt(n,h),0),m==2?40:120)*(m==2?1.2f:4.5f)*lit; c=ad(c,mm(F,mu(V(1.5f,1.4f,1.25f),sp+nl*lit*.42f))); return c; }
static int near(v3 p,v3 o,v3 rd,int metal,const float*S,int n){ for(int i=0;i<n;i++){ v3 c=V(S[4*i],S[4*i+1],S[4*i+2]); float r=S[4*i+3]; v3 d=su(c,o); float a=dt(d,rd); if(dt(d,d)-a*a<r*r) return 1; d=su(c,p); float q=dt(d,d); if(q<(r+1.1f)*(r+1.1f)) return 1; a=dt(d,L); if(a>-r){ float k=r+.10f*mx(a,0); if(q-a*a<k*k) return 1; } if(metal){ v3 rr=V(rd.x,rd.y,-rd.z); a=dt(d,rr); if(a>0&&q-a*a<(r+.05f*a)*(r+.05f*a)) return 1; } } return 0; }
// un campione per pixel; col,pos,mat = memoria del fotogramma fermo. mode: 0 tutto, 1 solo zone toccate, piu fori/fronte se holes
void render(int W,int H,int y0,int y1,const float*cam,float jx,float jy,float*out,float*col,float*pos,u8*mat,const float*cz_,const int*on_,float ply,int nmv,const float*mv,const int*mi,const float*S,int nS,int store,int holes){
  for(int i=0;i<NC;i++){cz[i]=cz_[i];on[i]=on_[i];} PLY=ply; nm_=nmv; for(int i=0;i<nmv;i++){ memcpy(M[i],mv+12*i,48); mid[i]=mi[i]; }
  v3 o=V(cam[0],cam[1],cam[2]),f=V(cam[3],cam[4],cam[5]),r=V(cam[6],cam[7],cam[8]),u=V(cam[9],cam[10],cam[11]); float k=cam[12];
  for(int j=y0;j<y1;j++) for(int i=0;i<W;i++){ int q=j*W+i; v3 rd=nm(ad(f,ad(mu(r,(i+jx-W*.5f)*k),mu(u,-(j+jy-H*.5f)*k))));
    int go=store==2; if(!go){ v3 p=V(pos[3*q],pos[3*q+1],pos[3*q+2]); go=near(p,o,rd,mat[q]>=10||mat[q]==2,S,nS); if(!go&&holes) go=p.z<-.03f&&(p.z>-2.f||fabsf(p.x)<BX+1.5f); }
    if(!go){ out[3*q]=col[3*q];out[3*q+1]=col[3*q+1];out[3*q+2]=col[3*q+2]; continue; }
    float t=(o.z-14)/-rd.z; if(!nm_) t=(o.z-.4f)/-rd.z; int h=0; for(int s=0;s<110;s++){ v3 p=ad(o,mu(rd,t)); float d=map(p,1); if(d<.0012f&&HM!=99){h=1;break;} t+=d*.93f; if(t>90) break; }
    v3 p=ad(o,mu(rd,t)); int m=HM; if(m==99)m=3; v3 c=shade(p,rd,m,0,k*t);
    out[3*q]=c.x;out[3*q+1]=c.y;out[3*q+2]=c.z; if(store){ col[3*q]=c.x;col[3*q+1]=c.y;col[3*q+2]=c.z; pos[3*q]=p.x;pos[3*q+1]=p.y;pos[3*q+2]=p.z; mat[q]=m; } } }
