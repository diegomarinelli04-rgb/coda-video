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
static V env(V d){/* stanza: fondale chiaro dietro, lato camera scuro, softbox */float b=sm(.55f,-.55f,d.z);V c=mx(v3(.085f,.080f,.080f),mx(BB,BT,sm(-.5f,.8f,d.y)),b*.92f);c=mul(c,.55f+.45f*sm(-1.f,.1f,d.y));float up=sm(.55f,1.f,d.y);c=add(c,mul(v3(.20f,.19f,.18f),up));
 for(int i=0;i<5;i++){float z=dot(d,K[i]);if(z<=.05f)continue;V v=crs(K[i],KU[i]);float a=fabsf(dot(d,KU[i])/z),e=fabsf(dot(d,v)/z);float s=(1-sm(KW[i]-KS[i],KW[i]+KS[i],a))*(1-sm(KH[i]-KS[i],KH[i]+KS[i],e));if(s>0)c=add(c,mul(KC[i],s*KI[i]*(.82f+.18f*(1-a/KW[i]))));}return c;}
static int inited=0;
static void init(){if(inited)return;inited=1;for(int i=0;i<=4096;i++){float v=i/4096.f;v=v<=.0031308f?v*12.92f:1.055f*powf(v,1/2.4f)-.055f;lut[i]=v*255+.5f;}
 cz=nrm(sub(tgt,eye));cx=nrm(crs(cz,v3(0,1,0)));cy=crs(cx,cz);foc=WW/2/(2.18f/14.1f);Ld=nrm(v3(-.62f,1.45f,.75f));lx=nrm(crs(v3(0,1,0),Ld));ly=crs(Ld,lx);BT=hx(0xD8B7A4);BB=hx(0xF3E4D6);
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
static V marble(V p){V w=v3(fbm(mul(p,1.3f),4)-.5f,fbm(add(mul(p,1.3f),v3(9,2,4)),4)-.5f,fbm(add(mul(p,1.3f),v3(1,8,7)),4)-.5f);V q=add(p,mul(w,1.15f));float cloud=fbm(mul(q,1.1f),5);V c=mx(hx(0xCFC6BA),hx(0xF1ECE4),sm(.3f,.75f,cloud));
 float e1=edge(mul(q,.80f)),e2=edge(add(mul(q,2.1f),v3(4,1,2)));float m=sm(.36f,.62f,fbm(add(mul(p,1.0f),v3(2,9,1)),3)),m2=sm(.48f,.66f,fbm(add(mul(p,1.9f),v3(7,3,2)),3));
 c=mx(c,hx(0x7E7468),expf(-e1*e1/.0011f)*(.08f+.60f*m));c=mx(c,hx(0xA79A8B),expf(-e1*e1/.012f)*.40f*m);c=mx(c,hx(0xC79A55),expf(-e2*e2/.0006f)*m2*.55f);return c;}
static const V GOLD={1.0f,.70f,.30f},STEEL={.62f,.63f,.66f};
/* ---------- scena statica ---------- */
static V*SP,*SN;static int*SF,*SM;static int snv,snf;static float (*pcol)[3],(*pirr)[4],*pcov;static V*ppos,*pnor;static int8_t*pmat;static float*szb;/* 2x */
static V nats(const V*N,const int*F,int t,float u,float v){return nrm(add(add(mul(N[F[t*3]],1-u-v),mul(N[F[t*3+1]],u)),mul(N[F[t*3+2]],v)));}
static uint32_t rs=12345;static float rnd(){rs^=rs<<13;rs^=rs>>17;rs^=rs<<5;return (rs&0xffffff)/16777216.f;}
/* luce diffusa: campiona emisfero con un rimbalzo */
static V statalb(int m,V p){return m==0?marble(p):v3(.05f,.05f,.055f);}
static V gather(V p,V n,int ns,uint32_t seed){rs=seed|1;V s={0,0,0};V t=nrm(fabsf(n.y)<.9f?crs(n,v3(0,1,0)):crs(n,v3(1,0,0))),b=crs(n,t);int g=sqrtf(ns);for(int i=0;i<g*g;i++){float a=(i%g+rnd())/g,r2=(i/g+rnd())/g;float ph=6.2831853f*a,r=sqrtf(r2);V d=add(add(mul(t,cosf(ph)*r),mul(b,sinf(ph)*r)),mul(n,sqrtf(1-r2)));float tm=1e9,u,v;int h=hit(&BS,add(p,mul(n,.002f)),d,&tm,&u,&v,0);if(h<0)s=add(s,env(d));else{V q=add(p,mul(d,tm));int m=SM[SF[h*3]];V nn=nats(SN,SF,h,u,v);if(dot(nn,d)>0)nn=mul(nn,-1);V al=v3(.62f,.58f,.53f);float up=.5f+.5f*nn.y;s=add(s,mul(al,.25f+.5f*up));}}return mul(s,1.f/(g*g));}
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

/* ---------- blocco di gelatina + sfera cromata ---------- */
static const V*DP,*DN;static const int*DF;static int dnf;static V JC,SG;static V BC;static float BR;static float MILK=.38f;
#define IOR 1.36f
static inline V fres(V f0,float c){float f=1-cl(c,0,1);f=f*f*f*f*f;return add(f0,mul(sub(v3(1,1,1),f0),f));}
static inline float frd(float c){float f=1-cl(c,0,1);return .025f+.975f*f*f*f*f*f;}
static float sph(V o,V d,float tm){V oc=sub(o,BC);float b=dot(oc,d),c=dot(oc,oc)-BR*BR,q=b*b-c;if(q<0)return tm;q=sqrtf(q);float t=-b-q;if(t>1e-3f&&t<tm)return t;t=-b+q;if(c<0&&t>1e-3f&&t<tm)return t;return tm;}
static inline V expo(float d){return v3(expf(-SG.x*d),expf(-SG.y*d),expf(-SG.z*d));}
static V trace(V o,V d,int dep);
static float inshad(V p){return shad(p);}
static V statsh(V a,V p,V n,V ir,V d,int dep){float s=inshad(add(p,mul(n,.03f))),ao=dao(p,n);float k=(1-s)*cl(dot(n,Ld)*1.6f,0,1);/* ombra colorata: la luce passa nella gelatina */V tint=mx(v3(1,1,1),mx(v3(.30f,.29f,.28f),mul(JC,.85f),.62f),k*.86f);V c=mm(mm(a,mul(ir,mx(v3(ao,ao,ao),v3(1,1,1),.25f).x)),tint);V r=sub(d,mul(n,2*dot(n,d)));float F=frd(-dot(n,d))*.9f+.018f;if(dep<2)c=add(mul(c,1-F),mul(trace(add(p,mul(n,.004f)),r,dep+1),F));return c;}
static V stathit(int h,float u,float v,V p,V d,int dep){V n=nats(SN,SF,h,u,v);if(dot(n,d)>0)n=mul(n,-1);float up=.5f+.5f*n.y;V ir=mx(v3(.40f,.37f,.34f),v3(1.12f,1.07f,1.0f),up*up);return statsh(marble(p),p,n,ir,d,dep);}
static V chrome(V p,V d,int dep,int inside){V n=nrm(sub(p,BC));if(dot(n,d)>0)n=mul(n,-1);V r=sub(d,mul(n,2*dot(n,d)));V F=fres(v3(.80f,.81f,.84f),-dot(n,d));if(inside){/* dentro la gelatina: riflesso tinto */V e=env(r);float dd=.5f;return mm(F,mm(expo(dd),add(mul(e,.75f),v3(.10f,.10f,.11f))));}return mm(F,dep<2?trace(add(p,mul(n,.004f)),r,dep+1):env(r));}
static int refr(V d,V n,float eta,V*o){float c=-dot(n,d),k=1-eta*eta*(1-c*c);if(k<0)return 0;*o=nrm(add(mul(d,eta),mul(n,eta*c-sqrtf(k))));return 1;}
static V jelly(V p,V n,V d,int dep){float c=-dot(n,d);float F=frd(c);V r=sub(d,mul(n,2*c*-1));V col={0,0,0};
 if(dep<2)col=mul(trace(add(p,mul(n,.004f)),r,dep+1),F);else col=mul(env(r),F);
 /* corpo lattiginoso: luce diffusa + luce che attraversa verso la finestra */
 float w=cl(.42f+.58f*dot(n,Ld),0,1);float tm=9,u,v;V q=sub(p,mul(n,.03f));int h=hit(&BD,q,Ld,&tm,&u,&v,0);float dl=h<0?.1f:tm;float ts=sph(q,Ld,dl);float bl=ts<dl?.35f:1;V thr=mul(expo(dl*.55f),bl);float sh=.45f+.55f*shad(add(p,mul(n,.06f)));V amb=mul(v3(.62f,.60f,.58f),.55f+.45f*n.y*.5f+.2f);
 V m=mm(JC,add(mul(amb,.78f),mul(v3(1.0f,.96f,.90f),.55f*w*sh)));m=add(m,mul(mm(thr,mx(JC,v3(1,1,1),.25f)),.42f));
 if(dep>=2){return add(col,mul(m,1-F));}
 /* rifrazione */V rd;V tcol={0,0,0};if(refr(d,n,1/IOR,&rd)){V ro=sub(p,mul(n,.004f));V T={1,1,1};int done=0;for(int k=0;k<4;k++){float t1=1e9,u1,v1;int a=hit(&BD,ro,rd,&t1,&u1,&v1,0);float t2=t1;float u2,v2;int s=hit(&BS,ro,rd,&t2,&u2,&v2,0);float tb=sph(ro,rd,s>=0?t2:t1);
   if(tb<(s>=0?t2:t1)){T=mm(T,expo(tb));tcol=mm(T,chrome(add(ro,mul(rd,tb)),rd,dep+1,1));done=1;break;}
   if(s>=0){T=mm(T,expo(t2));tcol=mm(T,mul(stathit(s,u2,v2,add(ro,mul(rd,t2)),rd,2),1.12f));done=1;break;}
   if(a<0){tcol=mm(T,env(rd));done=1;break;}
   V nn=nats(DN,DF,a,u1,v1);if(dot(nn,rd)<0)nn=mul(nn,-1);V pp=add(ro,mul(rd,t1));T=mm(T,expo(t1));V od;if(refr(rd,mul(nn,-1),IOR,&od)&&k<3){tcol=mm(T,trace(add(pp,mul(nn,.004f)),od,dep+1));done=1;break;}
   rd=sub(rd,mul(nn,2*dot(rd,nn)));ro=sub(pp,mul(nn,.004f));}
  if(!done)tcol=mm(T,v3(.5f,.5f,.5f));}
 tcol.x=fminf(tcol.x,2.5f);tcol.y=fminf(tcol.y,2.5f);tcol.z=fminf(tcol.z,2.5f);
 return add(col,mul(mx(tcol,m,MILK),1-F));}
static V trace(V o,V d,int dep){float t1=1e9,t2=1e9,u1,v1,u2,v2;int a=hit(&BD,o,d,&t1,&u1,&v1,0);t2=t1;int s=hit(&BS,o,d,&t2,&u2,&v2,0);float t=s>=0?t2:t1;float tb=sph(o,d,t);
 if(tb<t)return chrome(add(o,mul(d,tb)),d,dep,0);
 if(s>=0)return stathit(s,u2,v2,add(o,mul(d,t2)),d,dep);
 if(a>=0){V n=nats(DN,DF,a,u1,v1);V p=add(o,mul(d,t1));if(dot(n,d)>0)n=mul(n,-1);return jelly(p,n,d,dep);}
 return env(d);}
static float fbuf[H][W][3];static float *g_irr;void setirr(float*i){g_irr=i;}static float (*salb)[3];
void plate(){if(!salb)salb=calloc(W*H,12);for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=y*W+x;pmat[i]=-1;float cov=0;for(int k=0;k<4;k++)cov+=szb[(y*2+(k>>1))*WW+x*2+(k&1)]<1e8;pcov[i]=cov*.25f;if(!cov)continue;V al={0,0,0},no={0,0,0},po={0,0,0};int c=0;for(int k=0;k<4;k++){V d=nrm(add(add(cz,mul(cx,(x*2+(k&1)+.5f-WW*.5f)/foc)),mul(cy,-(y*2+(k>>1)+.5f-HH*.5f)/foc)));float tm=1e9,u,v;int h=hit(&BS,eye,d,&tm,&u,&v,0);if(h<0)continue;V p=add(eye,mul(d,tm)),n=nats(SN,SF,h,u,v);if(dot(n,d)>0)n=mul(n,-1);pmat[i]=0;al=add(al,marble(p));no=add(no,n);po=add(po,p);c++;}
  salb[i][0]=al.x/c;salb[i][1]=al.y/c;salb[i][2]=al.z/c;pnor[i]=nrm(no);ppos[i]=mul(po,1.f/c);}}
static void vox(V g,float ar){float x=(g.x+2.03f)/VD,y=(g.y+.3f)/VD,z=(g.z+2.03f)/VD;if(x>0&&y>0&&z>0&&x<VX-1&&y<VY-1&&z<VX-1){int I=x,J=y,K_=z;float u=x-I,v=y-J,w=z-K_;for(int d=0;d<8;d++)vg[0][VI(I+(d&1),J+(d>>1&1),K_+(d>>2))]+=ar*((d&1?u:1-u)*(d>>1&1?v:1-v)*(d>>2?w:1-w));}}
static void tri(V a,V b,V c){V A=lp(a),B=lp(b),C=lp(c);float de=(B.x-A.x)*(C.y-A.y)-(B.y-A.y)*(C.x-A.x);if(fabsf(de)<1e-8f)return;int x0=cl(ceilf(fminf(A.x,fminf(B.x,C.x))-.5f),0,SMN-1),x1=cl(floorf(fmaxf(A.x,fmaxf(B.x,C.x))-.5f),0,SMN-1),y0=cl(ceilf(fminf(A.y,fminf(B.y,C.y))-.5f),0,SMN-1),y1=cl(floorf(fmaxf(A.y,fmaxf(B.y,C.y))-.5f),0,SMN-1);float ia=1/de;for(int yy=y0;yy<=y1;yy++)for(int xx=x0;xx<=x1;xx++){float px=xx+.5f,py=yy+.5f;float w0=((B.x-px)*(C.y-py)-(B.y-py)*(C.x-px))*ia,w1=((C.x-px)*(A.y-py)-(C.y-py)*(A.x-px))*ia,w2=1-w0-w1;if(w0<0||w1<0||w2<0)continue;float zz=w0*A.z+w1*B.z+w2*C.z;if(zz>smz[yy][xx])smz[yy][xx]=zz;}}
/* P,N,F blocco; col colore; ball x,y,z,r; jit scostamento sottopixel; add: accumula */
void render(uint8_t*o,const float*P,const float*N,int nv,const int*F,int nf,const float*col,const float*ball,float milk){init();MILK=milk;JC=v3(col[0],col[1],col[2]);SG=v3(-logf(cl(JC.x,.02f,.98f))*.62f+.03f,-logf(cl(JC.y,.02f,.98f))*.62f+.03f,-logf(cl(JC.z,.02f,.98f))*.62f+.03f);BC=v3(ball[0],ball[1],ball[2]);BR=ball[3];DP=(V*)P;DN=(V*)N;DF=F;dnf=nf;build(&BD,DP,F,nf);
 memset(vg[0],0,sizeof vg[0]);for(int y=0;y<SMN;y++)for(int x=0;x<SMN;x++)smz[y][x]=-9;
 float bmin[3]={1e9,1e9,1e9},bmax[3]={-1e9,-1e9,-1e9};
 for(int t=0;t<nf;t++){V a=DP[F[t*3]],b=DP[F[t*3+1]],c=DP[F[t*3+2]];V q=crs(sub(b,a),sub(c,a));vox(mul(add(add(a,b),c),1/3.f),.8f*.5f*sqrtf(dot(q,q))/(VD*VD));tri(a,b,c);}
 for(int i=0;i<24;i++)for(int j=0;j<48;j++){float t0=3.14159f*i/24,t1=3.14159f*(i+1)/24,p0=6.28319f*j/48,p1=6.28319f*(j+1)/48;
#define SP_(t,p) add(BC,mul(v3(sinf(t)*cosf(p),cosf(t),sinf(t)*sinf(p)),BR))
  V a=SP_(t0,p0),b=SP_(t1,p0),c=SP_(t1,p1),d=SP_(t0,p1);tri(a,b,c);tri(a,c,d);V q=crs(sub(b,a),sub(c,a));vox(a,.8f*sqrtf(dot(q,q))/(VD*VD));}
 for(int i=0;i<VX*VY*VX;i++)if(vg[0][i]>1)vg[0][i]=1;vbl(vg[0],vg[1]);vbl(vg[1],vg[2]);vbl(vg[2],vg[2]);vbl(vg[2],vg[2]);
 for(int y=0;y<SMN;y++)for(int x=0;x<SMN;x++){float z=smz[y][x];if(z<-8)z=-1.5f;m1[y][x]=z;m2[y][x]=z*z;}bb(m1,10);bb(m2,10);
 /* riquadro dinamico sullo schermo */float X0=W,X1=0,Y0=H,Y1=0;for(int i=0;i<nv;i+=3){V q=proj(DP[i]);X0=fminf(X0,q.x*.5f);X1=fmaxf(X1,q.x*.5f);Y0=fminf(Y0,q.y*.5f);Y1=fmaxf(Y1,q.y*.5f);}{V q=proj(BC);float r=BR*foc/q.z*.5f*1.06f;X0=fminf(X0,q.x*.5f-r);X1=fmaxf(X1,q.x*.5f+r);Y0=fminf(Y0,q.y*.5f-r);Y1=fmaxf(Y1,q.y*.5f+r);}X0-=6;X1+=6;Y0-=6;Y1+=6;(void)bmin;(void)bmax;
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){int i=y*W+x;float vy=(y+.5f)/H;V b=bgc(vy);float vg_=1-.15f*powf(hypotf((x/(float)W-.5f)*1.2f,vy-.42f)*1.4f,2.4f);b=mul(b,vg_);V c=b;int dyn=x>=X0&&x<=X1&&y>=Y0&&y<=Y1;
  static const float JX[4]={.25f,.75f,.25f,.75f},JY[4]={.25f,.25f,.75f,.75f};int nd=0;V acc={0,0,0};int kind[4]={0};
  V s=b;int sok=0;
  if(dyn){float th[4];int id[4];float U[4],Vv[4];V D_[4];for(int k=0;k<4;k++){V d=nrm(add(add(cz,mul(cx,((x+JX[k])*2-WW*.5f)/foc)),mul(cy,-((y+JY[k])*2-HH*.5f)/foc)));D_[k]=d;float tz=szb[(y*2+(k>>1))*WW+x*2+(k&1)];float tm=tz<1e8?tz/dot(d,cz)+1e-3f:1e9;id[k]=hit(&BD,eye,d,&tm,&U[k],&Vv[k],0);float tb=sph(eye,d,tm);if(tb<tm){id[k]=-2;tm=tb;}th[k]=tm;if(id[k]!=-1)nd++;kind[k]=id[k]==-1?0:id[k]==-2?2:1;}
   if(nd){int full=nd==4&&kind[0]==kind[3]&&kind[1]==kind[2]&&kind[0]==kind[1];int c_=0;for(int k=0;k<4;k++){if(id[k]==-1)continue;if(full&&k!=0&&k!=3)continue;V p=add(eye,mul(D_[k],th[k]));V e;if(id[k]==-2)e=chrome(p,D_[k],0,0);else{V n=nats(DN,DF,id[k],U[k],Vv[k]);float q=dot(n,D_[k]);if(q>-.02f)n=nrm(sub(n,mul(D_[k],q+.02f)));e=jelly(p,n,D_[k],0);}
     e.x=e.x/(1+e.x*.14f);e.y=e.y/(1+e.y*.14f);e.z=e.z/(1+e.z*.14f);acc=add(acc,e);c_++;}acc=mul(acc,1.f/c_);}}
  if(nd<4){if(pcov[i]>0){V p=ppos[i],n=pnor[i],d=nrm(sub(p,eye));V ir=v3(g_irr[i*3],g_irr[i*3+1],g_irr[i*3+2]);s=statsh(v3(salb[i][0],salb[i][1],salb[i][2]),p,n,mul(ir,1.03f),d,1);c=mx(b,s,pcov[i]);}else c=b;}
  (void)sok;if(nd)c=mx(c,acc,nd*.25f);fbuf[y][x][0]=c.x;fbuf[y][x][1]=c.y;fbuf[y][x][2]=c.z;}
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){uint32_t hs=(x*1973u+y*9277u+x*y*31u)*26699u;float di=((hs>>12&255)/255.f-.5f)*2.f;float*f=fbuf[y][x];for(int k=0;k<3;k++){float t=f[k];if(t>.62f)t=.62f+.38f*(1-expf(-(t-.62f)/.38f));o[(y*W+x)*3+k]=cl(lut[(int)(cl(t,0,1)*4096)]+di+.5f,0,255);}}}
