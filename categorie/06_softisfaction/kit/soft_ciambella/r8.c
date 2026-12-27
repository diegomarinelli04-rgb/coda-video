#include <math.h>
#include <string.h>
#include <stdlib.h>
#include <stdint.h>
#include <stdio.h>
#define W 1080
#define H 1920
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
/* ---------- luce da studio ---------- */
static V eye={0,9.1f,12.4f},tgt={0,2.66f,0},cx,cy,cz;static float foc;static V Ld,lx,ly;
static V K[5],KU[5];static float KW[5],KH[5],KS[5],KI[5];static V KC[5];
static V BT,BB;
static inline V bgc(float v){return mx(BT,BB,sm(-.05f,1.05f,v));}
static V env(V d){/* stanza: fondale chiaro dietro, lato camera scuro, softbox */float b=sm(.55f,-.55f,d.z);V c=mx(v3(.030f,.033f,.042f),mx(BB,BT,sm(-.5f,.8f,d.y)),b*.92f);c=mul(c,.55f+.45f*sm(-1.f,.1f,d.y));float up=sm(.55f,1.f,d.y);c=add(c,mul(v3(.20f,.19f,.18f),up));
 for(int i=0;i<5;i++){float z=dot(d,K[i]);if(z<=.05f)continue;V v=crs(K[i],KU[i]);float a=fabsf(dot(d,KU[i])/z),e=fabsf(dot(d,v)/z);float s=(1-sm(KW[i]-KS[i],KW[i]+KS[i],a))*(1-sm(KH[i]-KS[i],KH[i]+KS[i],e));if(s>0)c=add(c,mul(KC[i],s*KI[i]*(.82f+.18f*(1-a/KW[i]))));}return c;}
static int inited=0;
static void init(){if(inited)return;inited=1;for(int i=0;i<=4096;i++){float v=i/4096.f;v=v<=.0031308f?v*12.92f:1.055f*powf(v,1/2.4f)-.055f;lut[i]=v*255+.5f;}
 cz=nrm(sub(tgt,eye));cx=nrm(crs(cz,v3(0,1,0)));cy=crs(cx,cz);foc=WW/2/(2.18f/14.1f);Ld=nrm(v3(-.62f,1.45f,.75f));lx=nrm(crs(v3(0,1,0),Ld));ly=crs(Ld,lx);BT=hx(0x8E9BB8);BB=hx(0xD3DAE8);
 V k[5]={{-.75f,1.05f,.85f},{1.3f,.35f,.45f},{.15f,1.f,-.55f},{-1.4f,.15f,.1f},{.35f,.25f,1.3f}};float w[5]={.55f,.13f,.85f,.10f,.18f},h[5]={.42f,1.05f,.28f,.9f,.30f},s[5]={.035f,.03f,.08f,.03f,.10f},in[5]={7.5f,4.2f,2.6f,2.4f,.55f};
 for(int i=0;i<5;i++){K[i]=nrm(k[i]);KU[i]=nrm(crs(v3(0,1,0),K[i]));KW[i]=w[i];KH[i]=h[i];KS[i]=s[i];KI[i]=in[i];KC[i]=i==0?v3(1,.965f,.91f):i==1?v3(.93f,.97f,1):v3(1,.98f,.95f);}}
static inline V proj(V p){V d=sub(p,eye);float z=dot(d,cz);return v3(WW*.5f+foc*dot(d,cx)/z,HH*.5f-foc*dot(d,cy)/z,z);}
/* ---------- marmo ---------- */
static float h3(int x,int y,int z){uint32_t h=x*374761393u+y*668265263u+z*2147483647u;h=(h^(h>>13))*1274126177u;h^=h>>16;return (h&0xffff)/65535.f;}
static float vn(float x,float y,float z){int i=floorf(x),j=floorf(y),k=floorf(z);float a=x-i,b=y-j,c=z-k;a=a*a*(3-2*a);b=b*b*(3-2*b);c=c*c*(3-2*c);
#define L_(u,v,t) ((u)+((v)-(u))*(t))
 return L_(L_(L_(h3(i,j,k),h3(i+1,j,k),a),L_(h3(i,j+1,k),h3(i+1,j+1,k),a),b),L_(L_(h3(i,j,k+1),h3(i+1,j,k+1),a),L_(h3(i,j+1,k+1),h3(i+1,j+1,k+1),a),b),c);}
static float fbm(V p,int o){float s=0,a=.5f;for(int i=0;i<o;i++){s+=a*vn(p.x,p.y,p.z);p=add(mul(p,2.03f),v3(3.1f,1.7f,5.3f));a*=.5f;}return s;}
static float edge(V p){int i=floorf(p.x),j=floorf(p.y),k=floorf(p.z);float d1=1e9,d2=1e9;for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)for(int z=-1;z<=1;z++){int a=i+x,b=j+y,c=k+z;float dx=a+h3(a,b,c)-p.x,dy=b+h3(a+71,b,c)-p.y,dz=c+h3(a,b+37,c)-p.z;float d=dx*dx+dy*dy+dz*dz;if(d<d1){d2=d1;d1=d;}else if(d<d2)d2=d;}return sqrtf(d2)-sqrtf(d1);}
static V marble(V p){V w=v3(fbm(mul(p,1.3f),4)-.5f,fbm(add(mul(p,1.3f),v3(9,2,4)),4)-.5f,fbm(add(mul(p,1.3f),v3(1,8,7)),4)-.5f);V q=add(p,mul(w,1.15f));float cloud=fbm(mul(q,1.1f),5);V c=mx(hx(0x0B0B0F),hx(0x25252D),sm(.3f,.75f,cloud));
 float e1=edge(mul(q,.80f)),e2=edge(add(mul(q,2.1f),v3(4,1,2)));float m=sm(.36f,.62f,fbm(add(mul(p,1.0f),v3(2,9,1)),3)),m2=sm(.48f,.66f,fbm(add(mul(p,1.9f),v3(7,3,2)),3));
 c=mx(c,hx(0xF3EFE8),expf(-e1*e1/.0007f)*(.10f+.85f*m));c=mx(c,hx(0x9A948C),expf(-e1*e1/.010f)*.22f*m);c=mx(c,hx(0xD9B77A),expf(-e2*e2/.0006f)*m2*.65f);return c;}
static const V GOLD={1.0f,.70f,.30f},STEEL={.62f,.63f,.66f};
/* ---------- scena statica ---------- */
static V*SP,*SN;static int*SF,*SM;static int snv,snf;static float (*pcol)[3],(*pirr)[4],*pcov;static V*ppos,*pnor;static int8_t*pmat;static float*szb;/* 2x */
static V nats(const V*N,const int*F,int t,float u,float v){return nrm(add(add(mul(N[F[t*3]],1-u-v),mul(N[F[t*3+1]],u)),mul(N[F[t*3+2]],v)));}
static uint32_t rs=12345;static float rnd(){rs^=rs<<13;rs^=rs>>17;rs^=rs<<5;return (rs&0xffffff)/16777216.f;}
/* luce diffusa: campiona emisfero con un rimbalzo */
static V statalb(int m,V p){return m==0?marble(p):v3(.05f,.05f,.055f);}
static V gather(V p,V n,int ns,uint32_t seed){rs=seed|1;V s={0,0,0};V t=nrm(fabsf(n.y)<.9f?crs(n,v3(0,1,0)):crs(n,v3(1,0,0))),b=crs(n,t);int g=sqrtf(ns);for(int i=0;i<g*g;i++){float a=(i%g+rnd())/g,r2=(i/g+rnd())/g;float ph=6.2831853f*a,r=sqrtf(r2);V d=add(add(mul(t,cosf(ph)*r),mul(b,sinf(ph)*r)),mul(n,sqrtf(1-r2)));float tm=1e9,u,v;int h=hit(&BS,add(p,mul(n,.002f)),d,&tm,&u,&v,0);if(h<0)s=add(s,env(d));else{V q=add(p,mul(d,tm));int m=SM[SF[h*3]];V nn=nats(SN,SF,h,u,v);if(dot(nn,d)>0)nn=mul(nn,-1);V al=m==0?v3(.05f,.05f,.055f):v3(.35f,.35f,.36f);float up=.5f+.5f*nn.y;s=add(s,mul(al,.25f+.5f*up));}}return mul(s,1.f/(g*g));}
void statics(const float*P,const float*N,const int*M,int nv,const int*F,int nf,int y0,int y1,int ns,float*irr){init();SP=(V*)P;SN=(V*)N;SF=(int*)F;SM=(int*)M;snv=nv;snf=nf;build(&BS,SP,F,nf);
 if(!pcol){pcol=calloc(W*H,12);ppos=calloc(W*H,12);pnor=calloc(W*H,12);pmat=malloc(W*H);pcov=calloc(W*H,4);szb=malloc(WW*HH*4);}
 for(int i=0;i<WW*HH;i++)szb[i]=1e9;
 for(int y=0;y<HH;y++)for(int x=0;x<WW;x++){V d=nrm(add(add(cz,mul(cx,(x+.5f-WW*.5f)/foc)),mul(cy,-(y+.5f-HH*.5f)/foc)));float tm=1e9,u,v;int h=hit(&BS,eye,d,&tm,&u,&v,0);if(h>=0)szb[y*WW+x]=tm*dot(d,cz);}
 for(int y=y0;y<y1;y++)for(int x=0;x<W;x++){int i=y*W+x;V d=nrm(add(add(cz,mul(cx,(x*2+1-WW*.5f)/foc)),mul(cy,-(y*2+1-HH*.5f)/foc)));float tm=1e9,u,v;int h=hit(&BS,eye,d,&tm,&u,&v,0);irr[i*3]=irr[i*3+1]=irr[i*3+2]=0;if(h<0)continue;V p=add(eye,mul(d,tm)),n=nats(SN,SF,h,u,v);if(dot(n,d)>0)n=mul(n,-1);if(SM[SF[h*3]]==0){V g=gather(p,n,ns,i*7919u+13);irr[i*3]=g.x;irr[i*3+1]=g.y;irr[i*3+2]=g.z;}}}
/* ombre morbide dell'oggetto: mappa di varianza */
#define SMN 768
static float smz[SMN][SMN],m1[SMN][SMN],m2[SMN][SMN],tp[SMN][SMN];static float lsc=SMN/7.5f;static V lp(V p){return v3(SMN*.5f+dot(p,lx)*lsc,SMN*.5f-(dot(p,ly)-1.2f)*lsc,dot(p,Ld));}
static void bb(float (*d)[SMN],int r){for(int it=0;it<2;it++){for(int y=0;y<SMN;y++){float a=0;for(int x=-r;x<=r;x++)a+=d[y][x<0?0:x];for(int x=0;x<SMN;x++){tp[y][x]=a/(2*r+1);int o=x-r,i=x+r+1;a+=d[y][i>=SMN?SMN-1:i]-d[y][o<0?0:o];}}static float c[SMN];memset(c,0,sizeof c);for(int y=-r;y<=r;y++)for(int x=0;x<SMN;x++)c[x]+=tp[y<0?0:y][x];for(int y=0;y<SMN;y++){int o=y-r<0?0:y-r,i=y+r+1>=SMN?SMN-1:y+r+1;for(int x=0;x<SMN;x++){d[y][x]=c[x]/(2*r+1);c[x]+=tp[i][x]-tp[o][x];}}}}
static float shad(V p){V l=lp(p);float x=l.x-.5f,y=l.y-.5f;if(x<1||y<1||x>SMN-3||y>SMN-3)return 1;int i=x,j=y;float u=x-i,v=y-j;
#define BI(M) ((M[j][i]*(1-u)+M[j][i+1]*u)*(1-v)+(M[j+1][i]*(1-u)+M[j+1][i+1]*u)*v)
 float a=BI(m1),b=BI(m2),d=a-l.z-.03f;if(d<=0)return 1;float va=fmaxf(b-a*a,.004f);return sm(.18f,1,va/(va+d*d));}
#define VX 46
#define VY 70
#define VD .09f
static float vg[3][VX*VY*VX],vt[VX*VY*VX];
#define VI(i,j,k) (((i)*VY+(j))*VX+(k))
static float vs(float*g,V p){float x=(p.x+2.03f)/VD,y=(p.y+.3f)/VD,z=(p.z+2.03f)/VD;if(x<0||y<0||z<0||x>=VX-1||y>=VY-1||z>=VX-1)return 0;int i=x,j=y,k=z;float a=x-i,b=y-j,c=z-k;float*q=g+VI(i,j,k);float u=(q[0]*(1-c)+q[1]*c)*(1-b)+(q[VX]*(1-c)+q[VX+1]*c)*b;q+=VY*VX;float v=(q[0]*(1-c)+q[1]*c)*(1-b)+(q[VX]*(1-c)+q[VX+1]*c)*b;return u*(1-a)+v*a;}
static void vbl(float*s,float*d){memcpy(d,s,sizeof vt);for(int ax=0;ax<3;ax++){int st=ax==0?VY*VX:ax==1?VX:1;for(int i=1;i<VX-1;i++)for(int j=1;j<VY-1;j++)for(int k=1;k<VX-1;k++){int q=VI(i,j,k);vt[q]=.25f*d[q-st]+.5f*d[q]+.25f*d[q+st];}memcpy(d,vt,sizeof vt);}}
static float dao(V p,V n){float a=vs(vg[0],add(p,mul(n,.14f))),b=vs(vg[1],add(p,mul(n,.30f))),c=vs(vg[2],add(p,mul(n,.65f)));return (1-.55f*cl(a,0,1))*(1-.5f*cl(b,0,1))*(1-.55f*cl(c,0,1));}
/* ---------- oggetto dorato ---------- */
static const V*DP,*DN;static const int*DF;static int dnf;static V OBJ={1.0f,.70f,.30f};
static inline V fres(V f0,float c){float f=1-cl(c,0,1);f=f*f*f*f*f;return add(f0,mul(sub(v3(1,1,1),f0),f));}
static V shstat(int h,float u,float v,V p,V d,int full);
static V trace(V o,V d,int dep){float t1=1e9,t2=1e9,u1,v1,u2,v2;int a=hit(&BD,o,d,&t1,&u1,&v1,0);t2=t1;int s=hit(&BS,o,d,&t2,&u2,&v2,0);
 if(s>=0)return shstat(s,u2,v2,add(o,mul(d,t2)),d,dep);
 if(a>=0){V n=nats(DN,DF,a,u1,v1);if(dot(n,d)>0)n=mul(n,-1);V p=add(o,mul(d,t1));V r=sub(d,mul(n,2*dot(n,d)));V f=fres(OBJ,-dot(n,d));if(dep>=2)return mm(f,mul(env(r),.75f));return mm(f,trace(add(p,mul(n,.004f)),r,dep+1));}
 return env(d);}
static V shstat(int h,float u,float v,V p,V d,int dep){int m=SM[SF[h*3]];V n=nats(SN,SF,h,u,v);if(dot(n,d)>0)n=mul(n,-1);V r=sub(d,mul(n,2*dot(n,d)));
 if(m==0){V a=marble(p);float up=.5f+.5f*n.y;V ir=mul(mx(v3(.30f,.28f,.26f),v3(1.15f,1.10f,1.03f),up*up),dao(p,n)*(.55f+.45f*shad(add(p,mul(n,.03f)))));float r2=p.x*p.x+p.z*p.z;if(p.y<1.3f&&r2<1.6f*1.6f)ir=mul(ir,.62f);V c=mm(a,ir);V f=fres(v3(.045f,.045f,.045f),-dot(n,d));return add(c,mm(f,env(r)));}
 V f=fres(STEEL,-dot(n,d));return mm(f,mul(env(r),dep>1?.8f:1));}
static float zb[HH][WW];static int ib[HH][WW];static float fbuf[H][W][3];static float *g_irr;
void setirr(float*i){g_irr=i;}
/* colore statico per pixel (albedo ecc.) calcolato una volta */
static float (*salb)[3];
void plate(){if(!salb)salb=calloc(W*H,12);for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=y*W+x;pmat[i]=-1;float cov=0;for(int k=0;k<4;k++)cov+=szb[(y*2+(k>>1))*WW+x*2+(k&1)]<1e8;pcov[i]=cov*.25f;if(!cov)continue;V al={0,0,0},no={0,0,0},po={0,0,0};int c=0;for(int k=0;k<4;k++){V d=nrm(add(add(cz,mul(cx,(x*2+(k&1)+.5f-WW*.5f)/foc)),mul(cy,-(y*2+(k>>1)+.5f-HH*.5f)/foc)));float tm=1e9,u,v;int h=hit(&BS,eye,d,&tm,&u,&v,0);if(h<0)continue;int m=SM[SF[h*3]];V p=add(eye,mul(d,tm)),n=nats(SN,SF,h,u,v);if(dot(n,d)>0)n=mul(n,-1);if(!c||m==pmat[i]){pmat[i]=m;al=add(al,m==0?marble(p):v3(0,0,0));no=add(no,n);po=add(po,p);c++;}}
  salb[i][0]=al.x/c;salb[i][1]=al.y/c;salb[i][2]=al.z/c;pnor[i]=nrm(no);ppos[i]=mul(po,1.f/c);}}
void render(uint8_t*o,const float*P,const float*N,int nv,const int*F,int nf,const float*obj){init();OBJ=v3(obj[0],obj[1],obj[2]);DP=(V*)P;DN=(V*)N;DF=F;dnf=nf;build(&BD,DP,F,nf);
 /* occlusione e ombre dell'oggetto */memset(vg[0],0,sizeof vg[0]);for(int y=0;y<SMN;y++)for(int x=0;x<SMN;x++)smz[y][x]=-9;
 for(int t=0;t<nf;t++){V a=DP[F[t*3]],b=DP[F[t*3+1]],c=DP[F[t*3+2]];V g=mul(add(add(a,b),c),1/3.f);V q=crs(sub(b,a),sub(c,a));float ar=.5f*sqrtf(dot(q,q))/(VD*VD);float x=(g.x+2.03f)/VD,y=(g.y+.3f)/VD,z=(g.z+2.03f)/VD;if(x>0&&y>0&&z>0&&x<VX-1&&y<VY-1&&z<VX-1){int I=x,J=y,K_=z;float u=x-I,v=y-J,w=z-K_;for(int d=0;d<8;d++)vg[0][VI(I+(d&1),J+(d>>1&1),K_+(d>>2))]+=ar*.8f*((d&1?u:1-u)*(d>>1&1?v:1-v)*(d>>2?w:1-w));}
  V A=lp(a),B=lp(b),C=lp(c);float de=(B.x-A.x)*(C.y-A.y)-(B.y-A.y)*(C.x-A.x);if(fabsf(de)<1e-8f)continue;int x0=cl(ceilf(fminf(A.x,fminf(B.x,C.x))-.5f),0,SMN-1),x1=cl(floorf(fmaxf(A.x,fmaxf(B.x,C.x))-.5f),0,SMN-1),y0=cl(ceilf(fminf(A.y,fminf(B.y,C.y))-.5f),0,SMN-1),y1=cl(floorf(fmaxf(A.y,fmaxf(B.y,C.y))-.5f),0,SMN-1);float ia=1/de;for(int yy=y0;yy<=y1;yy++)for(int xx=x0;xx<=x1;xx++){float px=xx+.5f,py=yy+.5f;float w0=((B.x-px)*(C.y-py)-(B.y-py)*(C.x-px))*ia,w1=((C.x-px)*(A.y-py)-(C.y-py)*(A.x-px))*ia,w2=1-w0-w1;if(w0<0||w1<0||w2<0)continue;float zz=w0*A.z+w1*B.z+w2*C.z;if(zz>smz[yy][xx])smz[yy][xx]=zz;}}
 for(int i=0;i<VX*VY*VX;i++)if(vg[0][i]>1)vg[0][i]=1;vbl(vg[0],vg[1]);vbl(vg[1],vg[2]);vbl(vg[2],vg[2]);vbl(vg[2],vg[2]);
 for(int y=0;y<SMN;y++)for(int x=0;x<SMN;x++){float z=smz[y][x];if(z<-8)z=-1.5f;m1[y][x]=z;m2[y][x]=z*z;}bb(m1,9);bb(m2,9);
 /* piatto statico + ombre e riflessi dinamici */
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=y*W+x;float vy=(y+.5f)/H;V b=bgc(vy);float vg_=1-.14f*powf(hypotf((x/(float)W-.5f)*1.2f,vy-.42f)*1.4f,2.4f);b=mul(b,vg_);V c=b;if(pcov[i]>0){V p=ppos[i],n=pnor[i],d=nrm(sub(p,eye));V r=sub(d,mul(n,2*dot(n,d)));V s;if(pmat[i]==0){float sh=shad(add(p,mul(n,.03f))),ao=dao(p,n);V ir=v3(g_irr[i*3],g_irr[i*3+1],g_irr[i*3+2]);ir=mul(ir,ao*(1-.58f*(1-sh)*cl(dot(n,Ld)*1.6f,0,1)));V a=v3(salb[i][0],salb[i][1],salb[i][2]);s=mm(a,mul(ir,1.05f));V f=fres(v3(.045f,.045f,.045f),-dot(n,d));V q=trace(add(p,mul(n,.004f)),r,1);s=add(s,mm(f,q));}
   else{V f=fres(STEEL,-dot(n,d));s=mm(f,trace(add(p,mul(n,.004f)),r,1));}c=mx(b,s,pcov[i]);}fbuf[y][x][0]=c.x;fbuf[y][x][1]=c.y;fbuf[y][x][2]=c.z;}
 /* oggetto */for(int y=0;y<HH;y++)for(int x=0;x<WW;x++){zb[y][x]=1e9;ib[y][x]=-1;}int Y0=HH,Y1=0;
 for(int t=0;t<nf;t++){V A=proj(DP[F[t*3]]),B=proj(DP[F[t*3+1]]),C=proj(DP[F[t*3+2]]);float de=(B.x-A.x)*(C.y-A.y)-(B.y-A.y)*(C.x-A.x);if(fabsf(de)<1e-7f)continue;int x0=ceilf(fminf(A.x,fminf(B.x,C.x))-.5f),x1=floorf(fmaxf(A.x,fmaxf(B.x,C.x))-.5f),y0=ceilf(fminf(A.y,fminf(B.y,C.y))-.5f),y1=floorf(fmaxf(A.y,fmaxf(B.y,C.y))-.5f);if(x0<0)x0=0;if(y0<0)y0=0;if(x1>=WW)x1=WW-1;if(y1>=HH)y1=HH-1;if(y0<Y0)Y0=y0;if(y1>Y1)Y1=y1;float ia=1/de;for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px=x+.5f,py=y+.5f;float w0=((B.x-px)*(C.y-py)-(B.y-py)*(C.x-px))*ia,w1=((C.x-px)*(A.y-py)-(C.y-py)*(A.x-px))*ia,w2=1-w0-w1;if(w0<0||w1<0||w2<0)continue;float z=w0*A.z+w1*B.z+w2*C.z;if(z<zb[y][x]){zb[y][x]=z;ib[y][x]=t;}}}
 for(int y=Y0/2;y<=Y1/2&&y<H;y++)for(int x=0;x<W;x++){int nh=0;V acc={0,0,0};for(int k=0;k<4;k++){int yy=y*2+(k>>1),xx=x*2+(k&1);int t=ib[yy][xx];if(t<0||zb[yy][xx]>szb[yy*WW+xx])continue;nh++;}if(!nh)continue;
  int st=nh==4?1:0;/* interno: 2 campioni in diagonale; bordo: tutti */int c=0;for(int k=0;k<4;k++){if(st&&k!=0&&k!=3)continue;int yy=y*2+(k>>1),xx=x*2+(k&1);int t=ib[yy][xx];if(t<0||zb[yy][xx]>szb[yy*WW+xx])continue;V A=proj(DP[F[t*3]]),B=proj(DP[F[t*3+1]]),C=proj(DP[F[t*3+2]]);float ia=1/((B.x-A.x)*(C.y-A.y)-(B.y-A.y)*(C.x-A.x));float px=xx+.5f,py=yy+.5f;float w0=((B.x-px)*(C.y-py)-(B.y-py)*(C.x-px))*ia,w1=((C.x-px)*(A.y-py)-(C.y-py)*(A.x-px))*ia,w2=1-w0-w1;V p=add(add(mul(DP[F[t*3]],w0),mul(DP[F[t*3+1]],w1)),mul(DP[F[t*3+2]],w2)),n=nrm(add(add(mul(DN[F[t*3]],w0),mul(DN[F[t*3+1]],w1)),mul(DN[F[t*3+2]],w2)));V d=nrm(sub(p,eye));float nd=dot(n,d);if(nd>-.02f)n=nrm(sub(n,mul(d,nd+.02f)));V r=sub(d,mul(n,2*dot(n,d)));V f=fres(OBJ,-dot(n,d));V q=trace(add(p,mul(n,.004f)),r,0);q.x=fminf(q.x,6);q.y=fminf(q.y,6);q.z=fminf(q.z,6);V e=mm(f,q);e.x=e.x/(1+e.x*.16f);e.y=e.y/(1+e.y*.16f);e.z=e.z/(1+e.z*.16f);acc=add(acc,e);c++;}
  acc=mul(acc,1.f/c);float a=nh*.25f;for(int k=0;k<3;k++){float v=k==0?acc.x:k==1?acc.y:acc.z;fbuf[y][x][k]+=(v-fbuf[y][x][k])*a;}}
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){uint32_t hs=(x*1973u+y*9277u+x*y*31u)*26699u;float di=((hs>>12&255)/255.f-.5f)*2.2f;float*f=fbuf[y][x];for(int k=0;k<3;k++){float t=f[k]*1.0f;/* curva filmica morbida */if(t>.60f)t=.60f+.40f*(1-expf(-(t-.60f)/.40f));o[(y*W+x)*3+k]=cl(lut[(int)(cl(t,0,1)*4096)]+di+.5f,0,255);}}}
