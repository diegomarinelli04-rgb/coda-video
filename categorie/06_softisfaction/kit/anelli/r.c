#include <math.h>
#include <string.h>
#include <stdlib.h>
#include <stdint.h>
#include <stdio.h>
#include "cfg.h"
#define WW (W*2)
#define HH (H*2)
typedef struct{float x,y,z;}V;
static inline V v3(float x,float y,float z){return (V){x,y,z};}static inline V add(V a,V b){return v3(a.x+b.x,a.y+b.y,a.z+b.z);}static inline V sub(V a,V b){return v3(a.x-b.x,a.y-b.y,a.z-b.z);}static inline V mul(V a,float k){return v3(a.x*k,a.y*k,a.z*k);}static inline V mm(V a,V b){return v3(a.x*b.x,a.y*b.y,a.z*b.z);}static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static inline V crs(V a,V b){return v3(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}static inline V nrm(V a){return mul(a,1/sqrtf(dot(a,a)+1e-20f));}static inline V mx(V a,V b,float t){return add(mul(a,1-t),mul(b,t));}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}static inline float sm(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static float s2l(int v){float c=v/255.f;return c<=.04045f?c/12.92f:powf((c+.055f)/1.055f,2.4f);}static V hx(int h){return v3(s2l(h>>16&255),s2l(h>>8&255),s2l(h&255));}
static uint8_t lut[4097];
/* ---------- BVH ---------- */
typedef struct{float lo[3],hi[3];int l,n;}Nd;typedef struct{V a,e1,e2;int id;}Tr;typedef struct{Nd*nd;Tr*t;int nn,cap,nt;}Bv;
static Bv BS,BD;static float*cenb;static int cenc;
static void split(Bv*b,int ni,int s,int e,float*cen,int*ix,float*tb){Nd*q=b->nd+ni;float cl_[3]={1e9,1e9,1e9},ch[3]={-1e9,-1e9,-1e9};for(int k=0;k<3;k++){q->lo[k]=1e9;q->hi[k]=-1e9;}
 for(int i=s;i<e;i++){float*t=tb+ix[i]*6,*c=cen+ix[i]*3;for(int k=0;k<3;k++){if(t[k]<q->lo[k])q->lo[k]=t[k];if(t[k+3]>q->hi[k])q->hi[k]=t[k+3];if(c[k]<cl_[k])cl_[k]=c[k];if(c[k]>ch[k])ch[k]=c[k];}}
 int n=e-s;if(n<=4){q->l=s;q->n=n;return;}int ax=0;for(int k=1;k<3;k++)if(ch[k]-cl_[k]>ch[ax]-cl_[ax])ax=k;float w=ch[ax]-cl_[ax];int m=s;
 if(w>1e-7f){enum{BN=12};int cnt[BN]={0};float lo[BN][3],hi[BN][3];for(int i=0;i<BN;i++)for(int k=0;k<3;k++){lo[i][k]=1e9;hi[i][k]=-1e9;}float sc=BN*.9999f/w;for(int i=s;i<e;i++){int bi=(cen[ix[i]*3+ax]-cl_[ax])*sc;cnt[bi]++;float*t=tb+ix[i]*6;for(int k=0;k<3;k++){if(t[k]<lo[bi][k])lo[bi][k]=t[k];if(t[k+3]>hi[bi][k])hi[bi][k]=t[k+3];}}
  float best=1e18;int bs=-1;float RA[BN];int RC[BN];float l_[3]={1e9,1e9,1e9},h_[3]={-1e9,-1e9,-1e9};int c=0;for(int i=BN-1;i>0;i--){c+=cnt[i];for(int k=0;k<3;k++){if(lo[i][k]<l_[k])l_[k]=lo[i][k];if(hi[i][k]>h_[k])h_[k]=hi[i][k];}float dx=h_[0]-l_[0],dy=h_[1]-l_[1],dz=h_[2]-l_[2];RA[i]=c?dx*dy+dy*dz+dz*dx:0;RC[i]=c;}
  for(int k=0;k<3;k++){l_[k]=1e9;h_[k]=-1e9;}c=0;for(int i=0;i<BN-1;i++){c+=cnt[i];for(int k=0;k<3;k++){if(lo[i][k]<l_[k])l_[k]=lo[i][k];if(hi[i][k]>h_[k])h_[k]=hi[i][k];}float dx=h_[0]-l_[0],dy=h_[1]-l_[1],dz=h_[2]-l_[2];float co=(c?dx*dy+dy*dz+dz*dx:0)*c+RA[i+1]*RC[i+1];if(c&&RC[i+1]&&co<best){best=co;bs=i;}}
  if(bs>=0){int i=s,j=e-1;while(i<=j){int bi=(cen[ix[i]*3+ax]-cl_[ax])*sc;if(bi<=bs)i++;else{int t=ix[i];ix[i]=ix[j];ix[j]=t;j--;}}m=i;}}
 if(m==s||m==e)m=(s+e)/2;int l=b->nn;b->nn+=2;q->l=l;q->n=0;split(b,l,s,m,cen,ix,tb);split(b,l+1,m,e,cen,ix,tb);}
static void build(Bv*b,const V*p,const int*F,int nf){if(nf>b->cap){b->cap=nf*3/2;b->nd=realloc(b->nd,sizeof(Nd)*2*b->cap+64);b->t=realloc(b->t,sizeof(Tr)*b->cap);}static float*cen=0,*tb=0;static int*ix=0;static int cc=0;if(nf>cc){cc=nf*3/2;cen=realloc(cen,cc*12);tb=realloc(tb,cc*24);ix=realloc(ix,cc*4);}
 b->nt=nf;b->nn=1;if(!nf)return;for(int i=0;i<nf;i++){V a=p[F[i*3]],c=p[F[i*3+1]],d=p[F[i*3+2]];float*t=tb+i*6;t[0]=fminf(a.x,fminf(c.x,d.x));t[1]=fminf(a.y,fminf(c.y,d.y));t[2]=fminf(a.z,fminf(c.z,d.z));t[3]=fmaxf(a.x,fmaxf(c.x,d.x));t[4]=fmaxf(a.y,fmaxf(c.y,d.y));t[5]=fmaxf(a.z,fmaxf(c.z,d.z));for(int k=0;k<3;k++)cen[i*3+k]=(t[k]+t[k+3])*.5f;ix[i]=i;}
 split(b,0,0,nf,cen,ix,tb);for(int i=0;i<nf;i++){int j=ix[i];V a=p[F[j*3]];b->t[i]=(Tr){a,sub(p[F[j*3+1]],a),sub(p[F[j*3+2]],a),j};}}
static inline float bx(const Nd*q,V o,V id,float tm){float a=(q->lo[0]-o.x)*id.x,b=(q->hi[0]-o.x)*id.x;float t0=fminf(a,b),t1=fmaxf(a,b);a=(q->lo[1]-o.y)*id.y;b=(q->hi[1]-o.y)*id.y;t0=fmaxf(t0,fminf(a,b));t1=fminf(t1,fmaxf(a,b));a=(q->lo[2]-o.z)*id.z;b=(q->hi[2]-o.z)*id.z;t0=fmaxf(t0,fminf(a,b));t1=fminf(t1,fmaxf(a,b));return t1>=fmaxf(t0,0)&&t0<tm?t0:1e30f;}
static int hit(const Bv*b,V o,V d,float*tm,float*bu,float*bv,int any){if(!b->nt)return -1;V id=v3(1/(fabsf(d.x)<1e-9f?1e-9f:d.x),1/(fabsf(d.y)<1e-9f?1e-9f:d.y),1/(fabsf(d.z)<1e-9f?1e-9f:d.z));int st[64],sp=0,r=-1;if(bx(b->nd,o,id,*tm)>1e29f)return -1;st[sp++]=0;
 while(sp){const Nd*q=b->nd+st[--sp];if(q->n){for(int i=q->l;i<q->l+q->n;i++){const Tr*t=b->t+i;V p=crs(d,t->e2);float de=dot(t->e1,p);if(fabsf(de)<1e-12f)continue;float iv=1/de;V s=sub(o,t->a);float u=dot(s,p)*iv;if(u<0||u>1)continue;V qv=crs(s,t->e1);float v=dot(d,qv)*iv;if(v<0||u+v>1)continue;float tt=dot(t->e2,qv)*iv;if(tt>1e-4f&&tt<*tm){*tm=tt;*bu=u;*bv=v;r=t->id;if(any)return r;}}}
  else{float a=bx(b->nd+q->l,o,id,*tm),c=bx(b->nd+q->l+1,o,id,*tm);if(a<c){if(c<1e29f)st[sp++]=q->l+1;if(a<1e29f)st[sp++]=q->l;}else{if(a<1e29f)st[sp++]=q->l;if(c<1e29f)st[sp++]=q->l+1;}}}return r;}
static float h3(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*2147483647u;h=(h^(h>>13))*1274126177u;h^=h>>16;return (h&0xffff)/65535.f;}
static float vn(float x,float y,float z){int i=floorf(x),j=floorf(y),k=floorf(z);float a=x-i,b=y-j,c=z-k;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);
#define L_(u,v,t) ((u)+((v)-(u))*(t))
 return L_(L_(L_(h3(i,j,k),h3(i+1,j,k),a),L_(h3(i,j+1,k),h3(i+1,j+1,k),a),b),L_(L_(h3(i,j,k+1),h3(i+1,j,k+1),a),L_(h3(i,j+1,k+1),h3(i+1,j+1,k+1),a),b),c);}
static float fbm(V p,int o){float s=0,a=.5f;for(int i=0;i<o;i++){s+=a*vn(p.x,p.y,p.z);p=add(mul(p,2.03f),v3(3.1f,1.7f,5.3f));a*=.5f;}return s;}
static float edge(V p){int i=floorf(p.x),j=floorf(p.y),k=floorf(p.z);float d1=1e9,d2=1e9;for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)for(int z=-1;z<=1;z++){int a=i+x,b=j+y,c=k+z;float dx=a+h3(a,b,c)-p.x,dy=b+h3(a+71,b,c)-p.y,dz=c+h3(a,b+37,c)-p.z;float d=dx*dx+dy*dy+dz*dz;if(d<d1){d2=d1;d1=d;}else if(d<d2)d2=d;}return sqrtf(d2)-sqrtf(d1);}

static V eye=EYE,tgt=TGT,cx,cy,cz,Ld,lx,ly;static float foc;static float LU[260][340][3];static V CE,CD;static float CYE,CSL;
static int inited=0;
static void init(){if(inited)return;inited=1;for(int i=0;i<=4096;i++){float v=i/4096.f;v=v<=.0031308f?v*12.92f:1.055f*powf(v,1/2.4f)-.055f;lut[i]=v*255+.5f;}
 cz=nrm(sub(tgt,eye));cx=nrm(crs(cz,v3(0,1,0)));cy=crs(cx,cz);V d=sub(tgt,eye);foc=W/WID*sqrtf(dot(d,d));Ld=nrm(SUND);lx=nrm(crs(v3(0,1,0),Ld));ly=crs(Ld,lx);
 }
static inline V proj(V p){V d=sub(p,eye);float z=dot(d,cz);return v3(W*.5f+foc*dot(d,cx)/z,H*.5f-foc*dot(d,cy)/z,z);}
static inline V ray(float x,float y){return nrm(add(add(cz,mul(cx,(x-W*.5f)/foc)),mul(cy,-(y-H*.5f)/foc)));}
/* giardino: cielo tra le foglie */
#define WALLK mul(WALLA,.86f)
static V env(V d){float up=d.y;float a=fbm(v3(d.x*3.1f+5,d.y*3.1f,d.z*3.1f),4);V leaf=mx(v3(.030f,.055f,.014f),v3(.22f,.34f,.075f),sm(.35f,.70f,fbm(add(mul(d,8),v3(2,2,2)),3)));V sky=v3(1.55f,1.75f,2.0f);float s=sm(.44f,.60f,a+.30f*(up-.35f));V c=mx(leaf,sky,s);if(up<.05f)c=mx(v3(.20f,.16f,.12f),c,sm(-.3f,.05f,up));c=mx(c,mul(WALLK,1.15f),sm(.05f,-.25f,d.z));return c;}
static V envd(V n){float u=.5f+.5f*n.y;return mx(v3(.20f,.17f,.11f),v3(.70f,.80f,.86f),u);}
/* materiali */
static V walnut(V p,float*sp){V q=v3(p.x*.95f+p.z*.31f,p.y,-p.x*.31f+p.z*.95f);/* asse del tronco ~x */
 V w=v3(fbm(v3(q.x*.55f,q.y*1.1f,q.z*1.1f),3)-.5f,fbm(v3(q.x*.55f+7,q.y*1.1f,q.z*1.1f+3),3)-.5f,0);float y=q.y+2.6f+w.x*.80f,z=q.z*.86f+.35f+w.y*.80f;float r=sqrtf(y*y+z*z)*8.5f+fbm(v3(q.x*1.3f,q.y*3,q.z*3),3)*.9f;float f=r-floorf(r);float late=sm(.15f,.80f,f)*(1-sm(.82f,1.f,f));float big=fbm(v3(r*.33f,q.x*.12f,3),3);
 V c=mx(hx(0xA8703F),hx(0x7A4826),sm(.3f,.7f,big));c=mx(c,hx(0x4A2814),late*.58f);
 float fib=fbm(v3(q.x*2.2f,q.y*38,q.z*38),3);c=mul(c,.80f+.42f*fib);float po=vn(q.x*5.5f,q.y*95,q.z*95);float pore=sm(.76f,.90f,po)*(.35f+.65f*late);c=mul(c,1-.55f*pore);*sp=1-.6f*pore;return c;}
static V oak(V p,float*bump){float pw=1.36f;float X=p.x*.985f+p.z*.174f,Z=-p.x*.174f+p.z*.985f;float k=floorf((X+.32f)/pw),u=(X+.32f)/pw-k;float sd=h3(k,3,9);float zz=Z+sd*37;float xw=(u-.5f)*pw+.10f*(fbm(v3(zz*.35f,sd*9,1),3)-.5f)*2;
 float ca=xw*(1.7f+sd)+.0f;float arch=ca*ca*2.6f+zz*.16f+fbm(v3(xw*1.6f,zz*.30f,sd*20),4)*2.2f;float r=arch*3.0f;float f=r-floorf(r);float late=sm(.25f,.9f,f)*(1-sm(.93f,1.f,f));V c=mx(hx(0xCDB08A),hx(0xB99870),sd);c=mx(c,hx(0x94714A),late*.50f);float fib=fbm(v3(xw*55,zz*1.6f,sd*7),3);c=mul(c,.80f+.38f*fib);float po=sm(.72f,.88f,vn(xw*110,zz*3.2f,sd*5));c=mul(c,1-.36f*po*(.4f+.6f*late));
 float g=fminf(u,1-u)*pw;float gap=1-sm(.006f,.016f,g);c=mul(c,(1-.90f*gap)*(.86f+.14f*sm(.01f,.07f,g)));c=mul(c,.88f+.24f*fbm(v3(p.x*.6f,1,p.z*.6f),3));*bump=gap;return c;}
static V bamboo(V p,V n,float s,float*sp){/* s lungo la canna */V sd=v3(CD.z,0,-CD.x);V o=add(CE,mul(CD,-s));float l=dot(sub(p,o),sd),h=p.y-(CYE+.215f+CSL*s);float a=atan2f(h,l);float ns=(s-1.15f)/2.35f;float kn=ns-floorf(ns+.5f);float dn=fabsf(kn)*2.35f;V c=mx(hx(0xD9BC78),hx(0xB99C52),fbm(v3(a*2.2f,s*.35f,4),3));float inn=dot(n,sub(v3(0,0,0),add(mul(sd,l),v3(0,h,0))));if(inn>0)c=mx(c,hx(0xE6CF9C),.55f);c=mul(c,.82f+.36f*fbm(v3(a*46,s*1.1f,2),3));c=mx(c,hx(0x7D6230),.62f*(1-sm(.0f,.045f,dn)));c=mx(c,hx(0x8F9A4E),.28f*sm(.45f,.75f,fbm(v3(a*1.3f+3,s*.5f,8),3)));*sp=1;return c;}

#ifndef WOOD
#define WOOD 0
#endif
static V plaster(V p,V*n){float a=fbm(v3(p.x*1.1f,p.y*1.1f,2),4),b=fbm(v3(p.x*7,p.y*7,5),4),c=fbm(v3(p.x*34,p.y*34,8),3);V k=mx(WALLA,WALLB,sm(.3f,.7f,a));k=mul(k,.90f+.14f*b+.06f*c);float e=.02f;float bx=fbm(v3((p.x+e)*9,p.y*9,3),3)-fbm(v3((p.x-e)*9,p.y*9,3),3),by=fbm(v3(p.x*9,(p.y+e)*9,3),3)-fbm(v3(p.x*9,(p.y-e)*9,3),3);*n=nrm(v3(-bx*.55f,-by*.55f,1));return k;}
static V woodr(V p,float*sp){if(WOOD==0){V q=v3(p.x*1.25f,p.y*1.6f,p.z*1.6f);return mul(walnut(q,sp),.92f);}
 float X=p.x,Y=p.y*1.f+p.z*.6f;float r=Y*9+fbm(v3(X*.8f,Y*3,p.z*3),4)*3.2f;float f=r-floorf(r);float late=sm(.2f,.85f,f)*(1-sm(.88f,1.f,f));V c=WOOD==1?mx(hx(0xDDBE93),hx(0xC9A371),fbm(v3(X*.5f,Y,1),3)):mx(hx(0xB4683C),hx(0x8E4527),fbm(v3(X*.5f,Y,1),3));c=mx(c,WOOD==1?hx(0xA67B4B):hx(0x5E2A18),late*.45f);c=mul(c,.84f+.32f*fbm(v3(X*2,p.y*50,p.z*50),3));*sp=.9f;return c;}
static V bamb(V p,float*sp){float u=p.x/.74f+.13f;float kn=u-floorf(u+.5f);float dn=fabsf(kn)*.74f;V c=mx(hx(0xD9BC78),hx(0xB99C52),fbm(v3(p.x*.7f,p.y*4,p.z*4),3));c=mul(c,.82f+.36f*fbm(v3(p.x*1.4f,p.y*40,p.z*40),3));c=mx(c,hx(0x7D6230),.65f*(1-sm(.0f,.028f,dn)));c=mx(c,hx(0x8F9A4E),.30f*sm(.45f,.75f,fbm(v3(p.x,p.y*2,8),3)));*sp=1;return c;}
static V*SP,*SN;static int*SF,*SM;static V nats(const V*N,const int*F,int t,float u,float v){return nrm(add(add(mul(N[F[t*3]],1-u-v),mul(N[F[t*3+1]],u)),mul(N[F[t*3+2]],v)));}
static __thread uint32_t rs=1;static float rnd(){rs^=rs<<13;rs^=rs>>17;rs^=rs<<5;return (rs&0xffffff)/16777216.f;}
static float vis(V p,V n,int k){float s=0;for(int i=0;i<k;i++){float a=6.2831853f*rnd(),r=.028f*sqrtf(rnd());V d=nrm(add(Ld,add(mul(lx,r*cosf(a)),mul(ly,r*sinf(a)))));if(dot(n,d)<=0)continue;float tm=1e9,u,v;s+=hit(&BS,add(p,mul(n,.004f)),d,&tm,&u,&v,1)<0;}return s/k;}
void setscene(const float*P,const float*N,const int*M,int nv,const int*F,int nf){init();SP=(V*)P;SN=(V*)N;SF=(int*)F;SM=(int*)M;build(&BS,SP,F,nf);}
static const float SUN[3]={3.1f,2.65f,2.0f};
static V rough(int m){return m==0?(WOOD==1?hx(0xCBA676):hx(0x7A4826)):m==1?WALLA:m==3?hx(0xC79A4A):m==4?hx(0xEAE4D8):hx(0xCDB078);}
/* luce indiretta a mezza risoluzione */
void indirect(int y0,int y1,int ns,float*o){for(int y=y0;y<y1;y++)for(int x=0;x<W/2;x++){float*q=o+(y*(W/2)+x)*8;V d=ray(x*2+1,y*2+1);float tm=1e9,u,v;int h=hit(&BS,eye,d,&tm,&u,&v,0);if(h<0)continue;rs=(y*7919u+x*104729u)|1;for(int i=0;i<5;i++)rnd();V p=add(eye,mul(d,tm)),n=nats(SN,SF,h,u,v);if(dot(n,d)>0)n=mul(n,-1);V t=nrm(fabsf(n.y)<.9f?crs(n,v3(0,1,0)):crs(n,v3(1,0,0))),b=crs(n,t);V s={0,0,0};int g=sqrtf(ns);
  for(int i=0;i<g*g;i++){float a=6.2831853f*(i%g+rnd())/g,r2=(i/g+rnd())/g,r=sqrtf(r2);V e=add(add(mul(t,cosf(a)*r),mul(b,sinf(a)*r)),mul(n,sqrtf(1-r2)));float t2=1e9,u2,v2;int k=hit(&BS,add(p,mul(n,.003f)),e,&t2,&u2,&v2,0);if(k<0)s=add(s,envd(e));else{V pp=add(p,mul(e,t2)),nn=nats(SN,SF,k,u2,v2);if(dot(nn,e)>0)nn=mul(nn,-1);float c=dot(nn,Ld);V L=mul(envd(nn),.45f);if(c>0){float t3=1e9,a1,a2;if(hit(&BS,add(pp,mul(nn,.004f)),Ld,&t3,&a1,&a2,1)<0)L=add(L,mul(v3(SUN[0],SUN[1],SUN[2]),c*.62f));}s=add(s,mm(rough(SM[SF[k*3]]),L));}}
  s=mul(s,1.f/(g*g));q[0]=s.x;q[1]=s.y;q[2]=s.z;q[3]=tm;q[4]=n.x;q[5]=n.y;q[6]=n.z;q[7]=1+SM[SF[h*3]];}}
/* piatto statico: A ambiente, S sole, G posizione, z */
void plate(int y0,int y1,const float*ind,float*A,float*S,float*G,float*Z){for(int y=y0;y<y1;y++)for(int x=0;x<W;x++){int i=y*W+x;rs=(i*7919u)|1;for(int k=0;k<4;k++)rnd();V a={0,0,0},s={0,0,0},pp={0,0,0},nn={0,0,0};float zz=0;const int K=3;for(int k=0;k<K*K;k++){V d=ray(x+(k%K+.5f)/K,y+(k/K+.5f)/K);float tm=1e9,u,v;int h=hit(&BS,eye,d,&tm,&u,&v,0);if(h<0)continue;V p=add(eye,mul(d,tm)),n=nats(SN,SF,h,u,v);if(dot(n,d)>0)n=mul(n,-1);V gn=n;int m=SM[SF[h*3]];
   V I={0,0,0};float ws=0;float hx_=(x+(k%K+.5f)/K)*.5f-.5f,hy=(y+(k/K+.5f)/K)*.5f-.5f;int ix=floorf(hx_),iy=floorf(hy);for(int e=0;e<16;e++){int X=ix-1+(e&3),Y=iy-1+(e>>2);if(X<0||Y<0||X>=W/2||Y>=H/2)continue;const float*q=ind+(Y*(W/2)+X)*8;float dx=X-hx_,dy=Y-hy;float dn=n.x*q[4]+n.y*q[5]+n.z*q[6];float w=expf(-(dx*dx+dy*dy)*.55f)*((int)q[7]==m+1)*powf(fmaxf(dn,0),24)*expf(-fabsf(q[3]-tm)*9)+1e-7f*(q[7]>0);I=add(I,mul(v3(q[0],q[1],q[2]),w));ws+=w;}if(ws>0)I=mul(I,1/ws);
   float sp=1,sh=1,gl;V al;if(m==0){al=woodr(p,&sp);gl=60;}else if(m==1){V ln;al=plaster(p,&ln);n=ln;sp=.12f;gl=12;}else if(m==2){al=bamb(p,&sp);gl=40;}else if(m==4){al=mx(hx(0xF3EEE4),hx(0xDDD6C8),fbm(v3(p.x*2,p.y*2,p.z*2),3));sp=1;gl=110;}else{al=hx(0xB07A2E);sp=1;gl=90;}
   float nv=fmaxf(-dot(n,d),.02f),fr=m==3?.62f:.04f+.96f*powf(1-nv,5);V r=sub(d,mul(n,2*dot(n,d)));V e0=v3(0,0,0);{float t2=1e9,a1,a2;V o=add(p,mul(gn,.004f));V jr=nrm(add(r,mul(v3(rnd()-.5f,rnd()-.5f,rnd()-.5f),m==0?.16f:.4f)));if(hit(&BS,o,jr,&t2,&a1,&a2,1)<0)e0=mx(env(jr),envd(jr),m==0?.35f:.8f);else e0=mul(I,.35f);}
   a=add(a,add(mm(al,mul(I,1-.25f*(1-sh))),mul(e0,fr*sp*(m==3?1.2f:m==1?.35f:.9f))));float c=dot(n,Ld);if(c>0&&dot(gn,Ld)>0){float vv=vis(p,gn,10)*sh;V hv=nrm(sub(Ld,d));float nh=fmaxf(dot(n,hv),0);float spc=(gl+8)/25.13f*powf(nh,gl)*(.04f+.96f*powf(1-fmaxf(dot(hv,Ld),0),5))*sp;V L=mul(v3(SUN[0],SUN[1],SUN[2]),vv*c);s=add(s,add(mm(al,L),mul(L,spc)));}
   pp=add(pp,p);nn=add(nn,n);zz+=dot(sub(p,eye),cz);}
  float q=1.f/(K*K);A[i*3]=a.x*q;A[i*3+1]=a.y*q;A[i*3+2]=a.z*q;S[i*3]=s.x*q;S[i*3+1]=s.y*q;S[i*3+2]=s.z*q;pp=mul(pp,q);nn=nrm(nn);G[i*6]=pp.x;G[i*6+1]=pp.y;G[i*6+2]=pp.z;G[i*6+3]=nn.x;G[i*6+4]=nn.y;G[i*6+5]=nn.z;Z[i]=zz*q;}}
/* ---- ombre delle fronde: due strati che ondeggiano ---- */
#define GN 1024
static const float*g1,*g2;static const float*pA,*pS,*pG,*pZ;static float (*lc)[2];static float gt[8];
static inline float gs(const float*g,float x,float y){x-=floorf(x);y-=floorf(y);x*=GN;y*=GN;int i=x,j=y;float u=x-i,v=y-j;i&=GN-1;j&=GN-1;int i1=(i+1)&(GN-1),j1=(j+1)&(GN-1);return (g[j*GN+i]*(1-u)+g[j*GN+i1]*u)*(1-v)+(g[j1*GN+i]*(1-u)+g[j1*GN+i1]*u)*v;}
static inline float gobo(float a,float b){/* leggera ondulazione */float x=a*gt[0]-b*gt[1]+gt[2],y=a*gt[1]+b*gt[0]+gt[3];float u=a*gt[4]-b*gt[5]+gt[6],v=a*gt[5]+b*gt[4]+gt[7];return gs(g1,x*.118f,y*.118f)*gs(g2,u*.092f+.37f,v*.092f+.61f);}
void setplate(const float*A,const float*S,const float*G,const float*Z,const float*a,const float*b){init();pA=A;pS=S;pG=G;pZ=Z;g1=a;g2=b;lc=malloc(W*H*8);for(int i=0;i<W*H;i++){V p=v3(G[i*6],G[i*6+1],G[i*6+2]);lc[i][0]=dot(p,lx);lc[i][1]=dot(p,ly);}}
static const uint8_t*BID;static const float*BS_;static int BN_;void setbars(const uint8_t*b){BID=b;}void bars(const float*a,int n){BS_=a;BN_=n;}/* 8 per barra: r g b k e x y - */
static float FB[H][W][3],SH[H][W][3],AO[H][W];
static const V TINT[13]={{0.960f,0.015f,0.015f},{0.960f,0.052f,0.015f},{0.960f,0.264f,0.015f},{0.960f,0.639f,0.015f},{0.624f,0.960f,0.015f},{0.015f,0.960f,0.015f},{0.015f,0.960f,0.407f},{0.015f,0.750f,0.960f},{0.015f,0.168f,0.960f},{0.015f,0.015f,0.960f},{0.383f,0.015f,0.960f},{0.960f,0.015f,0.510f},{1.000f,0.620f,0.200f}};
static const V SW1[13]={{0.845f,0.013f,0.013f},{0.845f,0.046f,0.013f},{0.845f,0.233f,0.013f},{0.845f,0.562f,0.013f},{0.549f,0.845f,0.013f},{0.013f,0.845f,0.013f},{0.013f,0.845f,0.358f},{0.013f,0.660f,0.845f},{0.013f,0.148f,0.845f},{0.013f,0.013f,0.845f},{0.337f,0.013f,0.845f},{0.845f,0.013f,0.448f},{1.000f,0.620f,0.200f}};
static const V SW2[13]={{0.928f,0.172f,0.172f},{0.928f,0.202f,0.172f},{0.928f,0.372f,0.172f},{0.928f,0.671f,0.172f},{0.659f,0.928f,0.172f},{0.172f,0.928f,0.172f},{0.172f,0.928f,0.485f},{0.172f,0.760f,0.928f},{0.172f,0.294f,0.928f},{0.172f,0.172f,0.928f},{0.466f,0.172f,0.928f},{0.928f,0.172f,0.568f},{1.000f,0.620f,0.200f}};
static inline V sfb(float x,float y){x=cl(x-.5f,0,W-1.01f);y=cl(y-.5f,0,H-1.01f);int i=x,j=y;float u=x-i,v=y-j;float*a=FB[j][i],*b=FB[j][i+1],*c=FB[j+1][i],*d=FB[j+1][i+1];float o[3];for(int k=0;k<3;k++)o[k]=(a[k]*(1-u)+b[k]*u)*(1-v)+(c[k]*(1-u)+d[k]*u)*v;return v3(o[0],o[1],o[2]);}
static int down(V o,V d,int bow,V*q){if(!bow){float tm=1e9,u,v;if(hit(&BS,o,d,&tm,&u,&v,0)<0)return 0;*q=add(o,mul(d,tm));return 1;}V p=o;float t=0;for(int k=0;k<14;k++){float r=sqrtf(p.x*p.x+p.z*p.z)*100,c=(p.y+1.2f)*100;if(r>258||c>338||c<0)return 0;int I=r,J=c;float u=r-I,v=c-J;float s=(LU[I][J][0]*(1-v)+LU[I][J+1][0]*v)*(1-u)+(LU[I+1][J][0]*(1-v)+LU[I+1][J+1][0]*v)*u;if(s<.006f){*q=p;return 1;}t+=s;if(t>5)return 0;p=add(o,mul(d,t));}*q=p;return d.y<.2f;}
static int cmp(const void*a,const void*b){float x=((float*)a)[0],y=((float*)b)[0];return x<y?1:x>y?-1:0;}
void render(uint8_t*o,const float*M,int n,const float*gp){memcpy(gt,gp,32);
 for(int i=0;i<W*H;i++)((float*)SH)[i*3]=((float*)SH)[i*3+1]=((float*)SH)[i*3+2]=((float*)AO)[i]=1;
 static float od[1600][2];int m=0;
 for(int k=0;k<n;k++){const float*b=M+k*10;float R=b[7];if(R<=0)continue;V c=v3(b[0],b[1],b[2]);V s=proj(c);if(s.z<1)continue;od[m][0]=s.z;od[m++][1]=k;V tn=TINT[(int)b[8]];
  float ex=foc/s.z*R;V e=proj(sub(c,mul(Ld,R*7.2f)));int x0=fminf(s.x,e.x)-ex*2.6f,x1=fmaxf(s.x,e.x)+ex*2.6f,y0=fminf(s.y,e.y)-ex*2.6f,y1=fmaxf(s.y,e.y)+ex*2.6f;x0=x0<0?0:x0;y0=y0<0?0:y0;x1=x1>=W?W-1:x1;y1=y1>=H?H-1:y1;
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){const float*g=pG+(y*W+x)*6;V d=sub(c,v3(g[0],g[1],g[2]));float d2=dot(d,d);if(d2>R*R*64)continue;float l=sqrtf(d2)+1e-6f;V N=v3(g[3],g[4],g[5]);float cn=dot(d,N)/l;float oc=cl(cn*.8f+.2f,0,1)*R*R/fmaxf(d2,R*R);oc*=sm(22*R*R,8*R*R,d2);{float ct=cl(cn,0,1)*sm(1.9f*R*R,.98f*R*R,d2);AO[y][x]*=(1-.62f*oc)*(1-.42f*ct);}
   float t=dot(d,Ld);if(t<-.3f*R)continue;V q=sub(d,mul(Ld,t));float rh=sqrtf(dot(q,q))/R;float pen=.05f+.030f*fmaxf(t,0)/R;float in=(1-sm(1-pen,1+pen,rh))*sm(64*R*R,40*R*R,d2);if(in<=0&&rh>1.6f)continue;
   /* vetro: il sole si concentra in una macchia colorata */float tf=t/R;float w=fabsf(1-tf/1.62f)*.78f+.17f;float fo=.62f/(w*w);if(fo>6.5f)fo=6.5f;float ca=fo*expf(-rh*rh/(w*w*.75f));float ring=.55f*expf(-(rh-w*1.05f)*(rh-w*1.05f)/.006f)*fminf(fo*.35f,1);float*S=SH[y][x];float f[3]={tn.x,tn.y,tn.z};for(int j=0;j<3;j++){float tr=(int)b[8]==12?.05f+.03f*f[j]:.16f+.30f*f[j]+(ca+ring)*sm(64*R*R,30*R*R,d2)*(.10f+.90f*f[j]);S[j]*=1-in+in*tr;}}}
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=y*W+x;float g=gobo(lc[i][0],lc[i][1]);float a=AO[y][x]*(.90f+.10f*g);for(int k=0;k<3;k++)FB[y][x][k]=pA[i*3+k]*a+pS[i*3+k]*g*SH[y][x][k];}
 if(BID){for(int i=0;i<W*H;i++){int b=BID[i];if(!b)continue;const float*q=BS_+(b-1)*8;float*f=&FB[0][0][0]+i*3;for(int k=0;k<3;k++)f[k]=f[k]*(1+(q[k]-1)*q[3])+q[k]*q[4]*.85f;}
  for(int b=0;b<BN_;b++){const float*q=BS_+b*8;if(q[4]<.01f)continue;V c=proj(v3(q[5],q[6],.35f));int rr=230;for(int y=cl(c.y-rr,0,H-1);y<=(int)cl(c.y+rr,0,H-1);y++)for(int x=cl(c.x-rr,0,W-1);x<=(int)cl(c.x+rr,0,W-1);x++){int i=y*W+x;if(BID[i])continue;const float*g=pG+i*6;float dx=g[0]-q[5],dy=g[1]-q[6],dz=g[2]-.35f;float d2=dx*dx+dy*dy+dz*dz;if(d2>1.1f)continue;float w=q[4]*sm(1.1f,.0f,d2)/(1+9*d2)*2.6f;for(int k=0;k<3;k++)FB[y][x][k]+=pA[i*3+k]*q[k]*w;}}}
 qsort(od,m,8,cmp);
 for(int z=0;z<m;z++){const float*b=M+(int)od[z][1]*10;float R=b[7];V c=v3(b[0],b[1],b[2]);int C=b[8],va=0;float glow=b[9];V tn=TINT[C];V s=proj(c);float ex=foc/s.z*R*1.03f+2;int x0=cl(s.x-ex,0,W-1),x1=cl(s.x+ex,0,W-1),y0=cl(s.y-ex,0,H-1),y1=cl(s.y+ex,0,H-1);if(x1<=x0||y1<=y0)continue;float q0=b[3],q1=b[4],q2=b[5],q3=b[6];float Rm[9]={1-2*(q2*q2+q3*q3),2*(q1*q2+q0*q3),2*(q1*q3-q0*q2),2*(q1*q2-q0*q3),1-2*(q1*q1+q3*q3),2*(q2*q3+q0*q1),2*(q1*q3+q0*q2),2*(q2*q3-q0*q1),1-2*(q1*q1+q2*q2)};
  float gb=gobo(dot(c,lx),dot(c,ly));int bow=0;V eo=sub(eye,c);float cc=dot(eo,eo)-R*R;float pix=s.z/foc;static float tmp[1900][1900][4];int bw=x1-x0+1,bh=y1-y0+1;if(bw>1900||bh>1900)continue;
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float*T=tmp[y-y0][x-x0];T[3]=0;V acc={0,0,0};float al=0;for(int k=0;k<4;k++){V d=ray(x+(k==0?.125f:k==1?.375f:k==2?.625f:.875f),y+(k==0?.625f:k==1?.125f:k==2?.875f:.375f));float B=dot(eo,d);V pc=sub(eo,mul(d,B));float dist=sqrtf(dot(pc,pc));float cov=cl((R-dist)/pix+.5f,0,1);if(cov<=0)continue;float disc=B*B-cc;float t=-B-sqrtf(fmaxf(disc,0));V p=add(eo,mul(d,t));if(disc<0)p=mul(p,R/sqrtf(dot(p,p)));
    float zp=dot(sub(add(c,p),eye),cz);if(zp>pZ[y*W+x]+.012f)continue;
    V N=mul(p,1/R);float cs=fmaxf(-dot(N,d),0.f);
    if(C==12){V rr=add(d,mul(N,2*cs));V W0=add(c,p),rf=mx(env(rr),envd(rr),.12f);float wt=0;if(rr.z<-.02f){float tt=-W0.z/rr.z;V h=add(W0,mul(rr,tt));V sp=proj(h);if(sp.x>0&&sp.x<W&&sp.y>0&&sp.y<H){rf=sfb(sp.x,sp.y);wt=1;}}else{float tt=R*2.2f;V sp=proj(add(W0,mul(rr,tt)));float e=sm(.75f,.05f,rr.z);if(e>0)rf=mx(rf,sfb(cl(sp.x,2,W-2),cl(sp.y,2,H-2)),e*.8f);}
     V f0=v3(1.f,.70f,.29f);float k5=powf(1-cs,5);V fr=mx(mul(f0,1-.55f*sm(.55f,.12f,cs)),v3(.8f,.74f,.6f),k5*.6f);V hv=nrm(sub(Ld,d));float nh=fmaxf(dot(N,hv),0);float gg=.35f+.65f*gb;float spc=powf(nh,900)*34*gg+powf(nh,60)*.55f*gg;float dl=fmaxf(dot(N,Ld),0);V e=add(mul(mm(rf,fr),1.05f),mul(f0,spc+.10f*dl*gg+.03f));acc=add(acc,mul(e,cov));al+=cov;continue;}
    float F=.04f+.50f*powf(1-cs,5);V rr=add(d,mul(N,2*cs));V rf=env(rr);if(rr.y<0){V sp=proj(add(add(c,p),mul(rr,R*1.2f)));rf=sfb(sp.x,sp.y);}
    /* rifrazione dentro la biglia */const float et=1/1.5f;float k2=1-et*et*(1-cs*cs);V di=nrm(add(mul(d,et),mul(N,et*cs-sqrtf(k2))));float len=-2*dot(p,di);V px=add(p,mul(di,len));V n2=mul(px,-1/R);float c2=-dot(n2,di);float k3=1-2.25f*(1-c2*c2);V dq;float F2=.04f;if(k3>0)dq=nrm(add(mul(di,1.5f),mul(n2,1.5f*c2-sqrtf(k3))));else dq=di;
    V bk;V q;if(down(add(c,mul(px,1.01f)),dq,bow,&q)){V sp=proj(q);bk=sfb(sp.x,sp.y);}else bk=mx(env(dq),envd(dq),.3f);
    /* nastro di colore attorcigliato */V tr={1,1,1},em={0,0,0};const int NS=va==1?0:22;float dl=len/22;for(int j=0;j<NS;j++){V a=mul(add(p,mul(di,(j+.5f)*dl)),1/R);float lx_=Rm[0]*a.x+Rm[1]*a.y+Rm[2]*a.z,ly_=Rm[3]*a.x+Rm[4]*a.y+Rm[5]*a.z,lz=Rm[6]*a.x+Rm[7]*a.y+Rm[8]*a.z;if(va==3){float ra=sqrtf(lx_*lx_+ly_*ly_);float lim=.575f;float hh=.05f+.20f*sm(.6f,.0f,ra);float ins=sm(lim+.015f,lim-.02f,ra)*sm(hh,hh*.55f,fabsf(lz+.05f-.35f*ra*ra));if(ins<=0)continue;float th=atan2f(ly_,lx_)+4.6f*ra;float ar=th*4/6.2831853f;ar-=floorf(ar);float ww=.60f-.22f*ra/.575f;if(ar>ww+.02f&&ra>.02f)continue;float q_=ar/ww;float ed=sm(.0f,.06f,q_)*sm(1.03f,.95f,q_);V sc=q_<.36f?v3(1.f,.90f,.70f):v3(1.f,.30f,.03f);sc=mx(v3(1.f,.90f,.70f),v3(1.f,.27f,.02f),sm(.34f,.42f,q_));sc=mx(sc,v3(1.f,.72f,.10f),sm(.80f,.88f,q_));float op=1-expf(-ins*ed*dl/R*34.f);float li=.50f+1.15f*gb;em=add(em,mm(tr,mul(sc,op*li*.72f)));tr=mul(tr,1-op);continue;}
float an=lz*2.3f;float a2=an*an;float sn=an*(1-a2*(1/6.f-a2*(1/120.f-a2/5040.f))),co=1-a2*(.5f-a2*(1/24.f-a2/720.f));float u=lx_*co-ly_*sn,v=lx_*sn+ly_*co;float rad=sqrtf(u*u+v*v);float lim=.66f*sqrtf(fmaxf(0,1-lz*lz*1.18f));float ins=sm(lim+.05f,lim-.10f,rad);if(ins<=0)continue;float r1=fabsf(v+.16f*sinf(u*5)),r2=fabsf(u+.14f*sinf(v*5+1));float D1=ins*sm(.095f,.03f,r1),D2=va==2?0:ins*sm(.065f,.018f,r2)*.8f;float D=D1+D2;if(D<=0)continue;V sc=mul(add(mul(SW1[C],D1),mul(SW2[C],D2)),1/D);float op=1-expf(-D*dl/R*9.f);float li=.42f+1.75f*gb*(.55f+.45f*cl(dot(a,Ld)*.8f+.5f,0,1));em=add(em,mm(tr,mul(sc,op*li*.62f)));tr=mul(tr,1-op);}
    float L=len/R*.5f;V ab=v3(powf(tn.x,L*.85f),powf(tn.y,L*.85f),powf(tn.z,L*.85f));V col=add(mm(mm(bk,tr),ab),mm(em,mx(v3(1,1,1),tn,va==3?.10f:.25f)));
    /* luce raccolta sul lato opposto al sole */float gw=fmaxf(-dot(mul(px,1/R),Ld),0);gw=powf(gw,5);col=add(col,mul(tn,gw*gb*1.9f*(.3f+.7f*tr.x)));
    col=add(mul(col,1+glow*.9f),mul(tn,glow*.55f*(.35f+.65f*cs)));V hv=nrm(sub(Ld,d));float nh=fmaxf(dot(N,hv),0);float spc=fminf(powf(nh,700)*9*gb,3.2f)+powf(nh,90)*.10f*gb;V e=add(mul(col,(1-F)*(1-F2)),add(mul(rf,F),v3(spc,spc*.96f,spc*.88f)));acc=add(acc,mul(e,cov));al+=cov;}
   if(al>0){T[0]=acc.x/al;T[1]=acc.y/al;T[2]=acc.z/al;T[3]=al*.25f;}}
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float*T=tmp[y-y0][x-x0];if(T[3]>0)for(int k=0;k<3;k++)FB[y][x][k]+=(T[k]-FB[y][x][k])*T[3];}}
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){float vx=(x+.5f)/W-.5f,vy=(y+.5f)/H-.5f;float vg=1-.62f*(vx*vx*.8f+vy*vy*.9f);uint32_t hs=(x*1973u+y*9277u+x*y*31u)*26699u;float di=((hs>>12&255)/255.f-.5f)*1.6f;for(int k=0;k<3;k++){float t=FB[y][x][k]*vg*.80f;t=t*(1+t*.10f)/(1+t*.62f);t=t*1.08f-.004f;o[(y*W+x)*3+k]=cl(lut[(int)(cl(t,0,1)*4096)]+di,0,255);}}}
