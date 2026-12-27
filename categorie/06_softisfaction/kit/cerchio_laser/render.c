#include <math.h>
#include <string.h>
#include <stdlib.h>
#include <stdint.h>
#define W 1080
#define H 1920
#define QW 270
#define QH 480
#define CX 540.f
#define CY 1010.f
#define RR 430.f
#define LB 292.f
typedef struct{float r,g,b;}C;
static float fb[H][W][3];static float gl0[QH][QW][3],gl1[QH][QW][3],gl2[QH][QW][3],tmp[QH][QW][3],oc[QH][QW],oct[QH][QW];static uint8_t lut[4097];static int inited;
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}static inline float sm(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}static inline float mix(float a,float b,float t){return a+(b-a)*t;}
static float s2l(int v){float c=v/255.f;return c<=.04045f?c/12.92f:powf((c+.055f)/1.055f,2.4f);}static C hx(int h){return (C){s2l(h>>16&255),s2l(h>>8&255),s2l(h&255)};}
static C pal[9];static const float ANG[3]={-1.5707963f,.5235988f,2.6179939f};
static inline void px(float*d,float r,float g,float b,float a){d[0]+=(r-d[0])*a;d[1]+=(g-d[1])*a;d[2]+=(b-d[2])*a;}
void init(){if(inited)return;inited=1;int P[9]={0xFF4365,0xFF8C1F,0xFFD53D,0x4BE585,0x22DCCB,0x3A9DFF,0x7E62FF,0xD857FF,0xFF5FB4};for(int i=0;i<9;i++)pal[i]=hx(P[i]);for(int i=0;i<=4096;i++){float v=i/4096.f;v=v<=.0031308f?v*12.92f:1.055f*powf(v,1/2.4f)-.055f;lut[i]=v*255+.5f;}}
static void blur3(float (*s)[QW][3],float (*d)[QW][3],int r,int it){memcpy(d,s,sizeof gl0);for(int k=0;k<it;k++){float iv=1.f/(2*r+1);for(int y=0;y<QH;y++)for(int c=0;c<3;c++){float a=0;for(int x=-r;x<=r;x++)a+=d[y][x<0?0:x][c];for(int x=0;x<QW;x++){tmp[y][x][c]=a*iv;int o=x-r,i=x+r+1;a+=d[y][i>=QW?QW-1:i][c]-d[y][o<0?0:o][c];}}
  static float cc[QW][3];memset(cc,0,sizeof cc);for(int y=-r;y<=r;y++)for(int x=0;x<QW;x++)for(int c=0;c<3;c++)cc[x][c]+=tmp[y<0?0:y][x][c];for(int y=0;y<QH;y++){int o=y-r<0?0:y-r,i=y+r+1>=QH?QH-1:y+r+1;for(int x=0;x<QW;x++)for(int c=0;c<3;c++){d[y][x][c]=cc[x][c]*iv;cc[x][c]+=tmp[i][x][c]-tmp[o][x][c];}}}}
static void blur1(float (*d)[QW],int r,int it){for(int k=0;k<it;k++){float iv=1.f/(2*r+1);for(int y=0;y<QH;y++){float a=0;for(int x=-r;x<=r;x++)a+=d[y][x<0?0:x];for(int x=0;x<QW;x++){oct[y][x]=a*iv;int o=x-r,i=x+r+1;a+=d[y][i>=QW?QW-1:i]-d[y][o<0?0:o];}}static float cc[QW];memset(cc,0,sizeof cc);for(int y=-r;y<=r;y++)for(int x=0;x<QW;x++)cc[x]+=oct[y<0?0:y][x];for(int y=0;y<QH;y++){int o=y-r<0?0:y-r,i=y+r+1>=QH?QH-1:y+r+1;for(int x=0;x<QW;x++){d[y][x]=cc[x]*iv;cc[x]+=oct[i][x]-oct[o][x];}}}}
static inline C s3(float (*s)[QW][3],float x,float y){x=cl(x*.25f-.5f,0,QW-1.01f);y=cl(y*.25f-.5f,0,QH-1.01f);int i=x,j=y;float u=x-i,v=y-j;C c;float*o=&c.r;for(int k=0;k<3;k++)o[k]=(s[j][i][k]*(1-u)+s[j][i+1][k]*u)*(1-v)+(s[j+1][i][k]*(1-u)+s[j+1][i+1][k]*u)*v;return c;}
static inline float s1(float (*s)[QW],float x,float y){x=cl(x*.25f-.5f,0,QW-1.01f);y=cl(y*.25f-.5f,0,QH-1.01f);int i=x,j=y;float u=x-i,v=y-j;return (s[j][i]*(1-u)+s[j][i+1]*u)*(1-v)+(s[j+1][i]*(1-u)+s[j+1][i+1]*u)*v;}
static void gsplat(float x,float y,float r,C c,float k){x/=4;y/=4;r/=4;int y0=cl(y-r-1,0,QH-1),y1=cl(y+r+2,0,QH-1),x0=cl(x-r-1,0,QW-1),x1=cl(x+r+2,0,QW-1);for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){float d=hypotf(i+.5f-x,j+.5f-y);float a=cl(r+.5f-d,0,1)*k;if(r<.5f)a*=r*2;gl0[j][i][0]+=c.r*a;gl0[j][i][1]+=c.g*a;gl0[j][i][2]+=c.b*a;}}
/* --- pallina luminosa, con scia da movimento --- */
static void ball(const float*b,int ph,float shut){float X=b[0],Y=b[1],R=b[2];C c=pal[(int)b[3]];float clp=b[4],nx=b[5],ny=b[6],z=b[7],vx=b[8]*shut,vy=b[9]*shut;int cut=clp<90,small=R<6.5f;float len=hypotf(vx,vy);float al=1;if(len>R*.25f){float ar=3.1416f*R*R;al=sqrtf(ar/(ar+2*R*len));}else{vx=vy=0;len=0;}
 float soft=ph==2&&z>0?1+z*z/70000.f*.5f:1;if(soft>26)soft=26;float ax=X-vx*.5f,ay=Y-vy*.5f;float e=R+soft+1;
 int y0=cl(fminf(ay,ay+vy)-e,0,H),y1=cl(fmaxf(ay,ay+vy)+e+1,0,H),x0=cl(fminf(ax,ax+vx)-e,0,W),x1=cl(fmaxf(ax,ax+vx)+e+1,0,W);float il=len>0?1/(len*len):0;
 for(int y=y0;y<y1;y++)for(int x=x0;x<x1;x++){float qx=x+.5f-ax,qy=y+.5f-ay;float t=cl((qx*vx+qy*vy)*il,0,1);float dx=qx-vx*t,dy=qy-vy*t,d2=dx*dx+dy*dy;if(d2>e*e)continue;float d=sqrtf(d2);float a=cl((R-d)/soft+.5f,0,1)*al;float kk=1;if(cut){float q=dx*nx+dy*ny+clp;a*=cl(q+.5f,0,1);kk=cl(q/(R*.13f+2),0,1);}if(a<=0)continue;
  float ux=dx/R,uy=dy/R,u2=ux*ux+uy*uy;if(u2>1){float s=1/sqrtf(u2);ux*=s;uy*=s;u2=1;}float nz=sqrtf(1-u2);if(kk<1){float q=1-kk;q*=q;ux=mix(ux,-nx,q*.8f);uy=mix(uy,-ny,q*.8f);}
  float nl=-.42f*ux-.62f*uy+.66f*nz;float df=cl(.5f+.5f*nl,0,1);float k=.34f+.72f*df*df;float core=cl(1-u2*1.5f,0,1)*.22f;float tr=cl(.42f*ux+.6f*uy,0,1);tr*=tr*.55f;
  float r=c.r*(k+core+tr),g=c.g*(k+core+tr),bb=c.b*(k+core+tr);
  float f=1-nz;f=f*f*f*.38f;r+=f*mix(1,c.r,.5f);g+=f*mix(1,c.g,.5f);bb+=f*mix(1,c.b,.5f);
  if(!small){float rx=2*nz*ux,ry=2*nz*uy,rz=2*nz*nz-1;if(rz>-.2f){float qx_=rx+.50f,qy_=ry+.62f,lx=qx_*.8f-qy_*.6f,ly=qx_*.6f+qy_*.8f,w=2.2f/R+.045f;float s=(1-sm(.20f-w,.20f+w,fabsf(lx)))*(1-sm(.13f-w,.13f+w,fabsf(ly)));float s2=(1-sm(.05f-w*.6f,.05f+w*.8f,fabsf(rx*.8f+ry*.6f-.86f)))*(1-sm(.26f-w,.26f+w,fabsf(-rx*.6f+ry*.8f)))*.25f;s=s*.95f+s2;r+=s;g+=s;bb+=s;}}
  px(fb[y][x],r,g,bb,a);}}
/* --- forbici --- */
static float seg(float x,float y,float ax,float ay,float bx,float by){float vx=bx-ax,vy=by-ay,t=cl(((x-ax)*vx+(y-ay)*vy)/(vx*vx+vy*vy),0,1);return hypotf(x-ax-vx*t,y-ay-vy*t);}
/* coordinate locali del pezzo: u lungo la lama, v>0 = lato esterno. */
static float blade(float u,float v){float t=cl(u/LB,0,1);float w=3+30.f*powf(1-t,.75f);float c=u<0?hypotf(fmaxf(-u-6,0),fmaxf(fmaxf(-v,v-w),0)):0;float d=fmaxf(-v,(v-w)*.985f);d=fmaxf(d,u-LB);if(u<0)d=fmaxf(d,-u-14);return d;}
static float handle(float u,float v){/* braccio + anello, lato opposto */float a=seg(u,v,-4,6,-70,-26)-11+ (0);float lx=(u+138),ly=(v+50);float ca=.966f,sa=.259f;float X=lx*ca+ly*sa,Y=-lx*sa+ly*ca;float ro=hypotf(X/66,Y/47);float g=hypotf(X/(66*66),Y/(47*47))+1e-6f;float d=(ro-1)*ro/g;float ring=fabsf(d+10)-10.5f;return fminf(a,ring);}
static void half(float PX,float PY,float ang,int h,float al,float sc,C hc,int lit){/* h=+1/-1 specchia v */float c=cosf(ang),s=sinf(ang);float ex=320*sc;int y0=cl(PY-ex,0,H),y1=cl(PY+ex,0,H),x0=cl(PX-ex,0,W),x1=cl(PX+ex,0,W);
 for(int y=y0;y<y1;y++)for(int x=x0;x<x1;x++){float dx=(x+.5f-PX)/sc,dy=(y+.5f-PY)/sc;float u=dx*c+dy*s,v=(-dx*s+dy*c)*h;if(u<-222||u>LB+3||v>60||v<-118)continue;
  float db=u>-20&&v>-3&&v<38?blade(u,v):9,dh=u<14?handle(u,v):9;float a=cl(.5f-db*sc,0,1);
  if(a>0){float t=cl(u/LB,0,1),w=3+30.f*powf(1-t,.75f);float phi=ang;float br=.30f+.10f*sinf(u*.9f)*.25f+.04f*sinf(v*3.1f);float gl=expf(-powf((u-LB*(.42f+.10f*sinf(phi*3))+v*1.4f)/38,2));float g2=expf(-powf((u-LB*.80f+v*1.4f)/16,2))*.6f;float k=br+.55f*gl+.4f*g2;
   float ed=v;/*filo*/if(ed<8.5f){float q=sm(8.5f,6.8f,ed);k=mix(k,.78f+.35f*gl,q);}float ou=w-v;k*=1-.45f*sm(5,0,ou);k+=.25f*sm(2.2f,.6f,ou);if(ou>9&&ou<11.5f&&u>30&&u<LB*.72f)k*=.62f;
   float r=k*.93f,g=k*.97f,b=k*1.06f;if(lit){C L=s3(gl1,x,y),L2=s3(gl2,x,y);float m=.45f+.8f*(ed<8.5f);r+=(L.r*.9f+L2.r*1.6f)*m;g+=(L.g*.9f+L2.g*1.6f)*m;b+=(L.b*.9f+L2.b*1.6f)*m;}px(fb[y][x],r,g,b,a*al);}
  a=cl(.5f-dh*sc,0,1);if(a>0){float e=1.5f;float gx=(handle(u+e,v)-handle(u-e,v))/(2*e),gy=(handle(u,v+e)-handle(u,v-e))/(2*e)*h;float q=cl(1+dh/10.5f,0,1);/*0 centro 1 bordo*/float nx=(gx*c-gy*s)*q,ny=(gx*s+gy*c)*q,nz=sqrtf(fmaxf(0,1-nx*nx-ny*ny));float nl=-.42f*nx-.62f*ny+.66f*nz;float df=.5f+.5f*nl;float sp=powf(cl(-.25f*nx-.38f*ny+.89f*nz,0,1),40)*.55f+.25f*powf(1-nz,3);float k=.10f+.80f*df*df;float r=hc.r*k+sp,g=hc.g*k+sp,b=hc.b*k+sp;if(lit){C L2=s3(gl2,x,y);r+=L2.r*.7f;g+=L2.g*.7f;b+=L2.b*.7f;}px(fb[y][x],r,g,b,a*al);}}}
static void screw(float X,float Y,float R,float al){for(int y=cl(Y-R-2,0,H);y<cl(Y+R+3,0,H);y++)for(int x=cl(X-R-2,0,W);x<cl(X+R+3,0,W);x++){float dx=x+.5f-X,dy=y+.5f-Y,d=hypotf(dx,dy);float a=cl(R-d+.5f,0,1);if(a<=0)continue;float k=.42f+.42f*(-.45f*dx-.62f*dy)/R;if(d>R*.8f)k*=.55f+.6f*cl((-.5f*dx-.7f*dy)/d,0,1);if(fabsf(dx*.8f+dy*.6f)<1.9f&&d<R*.68f)k=.05f;px(fb[y][x],k,k*1.02f,k*1.08f,a*al);}}
static void scis(float PX,float PY,float dir,float th,float al,float sc,C hc,int lit){half(PX,PY,dir-th,-1,al,sc,hc,lit);
 half(PX,PY,dir+th,1,al,sc,hc,lit);screw(PX,PY,13*sc,al);}
static void bg(float dim){static float base[H][W][3];static int ok=0;if(!ok){ok=1;C a=hx(0x1C1430),b=hx(0x07050D);for(int y=0;y<H;y++)for(int x=0;x<W;x++){float d=hypotf((x-540)/900.f,(y-980)/1250.f);float t=sm(0,1,d);base[y][x][0]=mix(a.r,b.r,t);base[y][x][1]=mix(a.g,b.g,t);base[y][x][2]=mix(a.b,b.b,t);}}
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){float*f=fb[y][x];C g=s3(gl2,x,y),g1=s3(gl1,x,y);float in=cl(RR-hypotf(x+.5f-CX,y+.5f-CY),0,1);float pat=1;{float gx=fmodf(x+.5f-CX+6000,36)-18,gy=fmodf(y+.5f-CY+6000,36)-18;float d=hypotf(gx,gy);pat=1+.9f*cl(2.6f-d,0,1)*in*dim;}
  float sh=1-.55f*s1(oc,x-10,y-18);float k1=.10f+.10f*in*dim,k2=.55f+.45f*in*dim;f[0]=(base[y][x][0]*(1+.5f*in*dim)+g1.r*k1+g.r*k2)*pat*sh;f[1]=(base[y][x][1]*(1+.5f*in*dim)+g1.g*k1+g.g*k2)*pat*sh;f[2]=(base[y][x][2]*(1+.5f*in*dim)+g1.b*k1+g.b*k2)*pat*sh;}}
static C ringc(float f){C a=hx(0xEAF4FF),b=hx(0xFFC04A),c=hx(0xFF2E3E);if(f<.5f){float t=sm(.2f,.5f,f);return (C){mix(a.r,b.r,t),mix(a.g,b.g,t),mix(a.b,b.b,t)};}float t=sm(.5f,.85f,f);return (C){mix(b.r,c.r,t),mix(b.g,c.g,t),mix(b.b,c.b,t)};}
static void ring(C c,float pw,float wob,float t){for(int y=CY-RR-110;y<CY+RR+110;y++)for(int x=0;x<W;x++){float dx=x+.5f-CX,dy=y+.5f-CY,d=hypotf(dx,dy);if(d<RR-100||d>RR+110)continue;float R=RR;if(wob>0){float a=atan2f(dy,dx);R+=wob*(sinf(5*a+t*31)+.7f*sinf(8*a-t*43)+.5f*sinf(13*a+t*57));}float e=fabsf(d-R);float h=(expf(-e/8)*.45f+expf(-e/26)*.12f)*pw*cl((96-e)/50,0,1);float*f=fb[y][x];f[0]+=c.r*h;f[1]+=c.g*h;f[2]+=c.b*h;float a=cl(3.4f-e,0,1);px(f,mix(c.r,1,.55f)*1.05f,mix(c.g,1,.55f)*1.05f,mix(c.b,1,.55f)*1.05f,a);}}
static void bloom(float k){for(int y=0;y<H;y++)for(int x=0;x<W;x++){C g=s3(gl1,x,y);float*f=fb[y][x];f[0]+=g.r*k;f[1]+=g.g*k;f[2]+=g.b*k;}}
static void out(uint8_t*o){for(int y=0;y<H;y++)for(int x=0;x<W;x++){uint32_t h=(x*1973u+y*9277u+x*y*31u)*26699u;float di=((h>>12&255)/255.f-.5f);for(int c=0;c<3;c++){float v=fb[y][x][c];if(v>.75f)v=.75f+.25f*(1-expf(-(v-.75f)/.25f));float s=lut[(int)(cl(v,0,1)*4096)]+di;o[(y*W+x)*3+c]=cl(s+.5f,0,255);}}}
static void light(const float*b,int n,float k){memset(gl0,0,sizeof gl0);for(int i=0;i<n;i++)gsplat(b[i*10],b[i*10+1],fminf(b[i*10+2],160),pal[(int)b[i*10+3]],k);blur3(gl0,gl1,2,2);blur3(gl1,gl2,11,3);}
static void hub(float on,float ex){float R=34;for(int y=CY-190;y<CY+190;y++)for(int x=CX-190;x<CX+190;x++){float dx=x+.5f-CX,dy=y+.5f-CY,d=hypotf(dx,dy);float a=cl(R-d+.5f,0,1);if(a>0){float q=d/R;float bev=q>.72f?1:0;float nl=(-.45f*dx-.62f*dy)/(d+1e-3f);float k=bev>0?.30f+.38f*nl:.16f+.10f*(-.45f*dx-.62f*dy)/R;if(fabsf(q-.72f)<.035f)k*=.4f;px(fb[y][x],k*.95f,k*.95f,k*1.1f,a);float c=cl((13-d)/3,0,1);px(fb[y][x],.12f+1.f*on,.03f+.75f*on,.06f+.85f*on,c);}float g=expf(-d/16)*on*cl((180-d)/80,0,1),ge=expf(-d/(14+26*ex))*2.6f*ex*cl((186-d)/90,0,1);fb[y][x][0]+=g*1.f+ge;fb[y][x][1]+=g*.12f+ge*.9f;fb[y][x][2]+=g*.32f+ge;}}
static void beamd(float A,float s,float t,int under){if(s<=.01f)return;float c=cosf(A),q=sinf(A);C bc={1.f,.07f,.26f};
 if(under){for(float l=30;l<RR;l+=4){C k=bc;gsplat(CX+c*l,CY+q*l,5,k,.55f*s);}return;}
 float x1=CX+c*RR,y1=CY+q*RR;int X0=cl(fminf(CX,x1)-60,0,W),X1=cl(fmaxf(CX,x1)+60,0,W),Y0=cl(fminf(CY,y1)-60,0,H),Y1=cl(fmaxf(CY,y1)+60,0,H);
 for(int y=Y0;y<Y1;y++)for(int x=X0;x<X1;x++){float dx=x+.5f-CX,dy=y+.5f-CY;float l=dx*c+dy*q;float p=fabsf(dy*c-dx*q);float lc=cl(l,24,RR);float d=hypotf(l-lc,p);float e=0;if(d<58){float fl=1+.10f*sinf(l*.05f-t*60)+.07f*sinf(l*.13f+t*83);float h=(expf(-d/4.5f)*.95f+expf(-d/17)*.26f)*fl*s*cl((56-d)/20,0,1);float*f=fb[y][x];f[0]+=bc.r*h;f[1]+=bc.g*h;f[2]+=bc.b*h;float a=cl(2.9f*s-d+.5f,0,1);px(f,1.2f,.86f,.92f,a);}
  float hd=hypotf(x+.5f-x1,y+.5f-y1);if(hd<58){float h=expf(-hd/9)*1.3f*s*cl((56-hd)/20,0,1);float*f=fb[y][x];f[0]+=h;f[1]+=h*.55f;f[2]+=h*.6f;}}}
void render(uint8_t*o,const float*b,int n,const float*m,float fill,float pulse){init();float hero=m[11];if(hero>0)n=0;float H1[10];if(hero>0){float q=hero;float R=62*powf(1900/62.f,q*q*(.35f+.65f*q));float B[10]={CX,CY-130*(1-q)-50*q,R,0,99,1,0,0,0,0};memcpy(H1,B,sizeof B);}
 static const float OF[4]={0,3.1415927f,1.5707963f,-1.5707963f};float st[4]={1,m[4],m[5],m[5]};
 {const float*bb=hero>0?H1:b;int nn=hero>0?1:n;memset(gl0,0,sizeof gl0);for(int i=0;i<nn;i++)gsplat(bb[i*10],bb[i*10+1],fminf(bb[i*10+2],160),pal[(int)bb[i*10+3]],.8f);for(int k=0;k<4;k++)beamd(m[3]+OF[k],st[k]*m[6],m[0],1);if(m[9]==1)for(int y=0;y<QH;y++)for(int x=0;x<QW;x++)for(int c=0;c<3;c++)if(gl0[y][x][c]>3)gl0[y][x][c]=3;blur3(gl0,gl1,2,2);blur3(gl1,gl2,11,3);}
 memset(oc,0,sizeof oc);bg(1);C rc=ringc(fill);ring(rc,.8f+.5f*fill+.6f*pulse,pulse>0?pulse*6:0,m[0]);{float ex=m[9]==1?cl((m[10]-1.0f)/.95f,0,1):0;hub(m[6],0);for(int i=0;i<n;i++)ball(b+i*10,m[9]==1,.0085f);if(ex>0)hub(0,ex*ex);}for(int k=0;k<4;k++)beamd(m[3]+OF[k],st[k]*m[6],m[0],0);bloom(.10f);if(hero>0)ball(H1,2,0);out(o);}
/* pezzi di anello: arr k*6: x,y,ang,len,alpha,larg ; forbici: 3*5 x,y,dir,scale,th */
void boom(uint8_t*o,const float*b,int n,const float*arc,int na,const float*sc,float flash,float rg,float hero,float dim){init();light(b,n,1.1f);memset(oc,0,sizeof oc);C hc[3]={hx(0xFF4B5C),hx(0x2A8CFF),hx(0xFFB42E)};bg(dim);
 (void)hc;
 C rc=hx(0xFF5A4A);for(int i=0;i<na;i++){const float*a=arc+i*6;if(a[4]<=.01f)continue;float c=cosf(a[2]),s=sinf(a[2]),l=a[3]*.5f,wd=a[5];float ax=a[0]-c*l,ay=a[1]-s*l,bx=a[0]+c*l,by=a[1]+s*l;float e=wd*7+2;for(int y=cl(fminf(ay,by)-e,0,H);y<cl(fmaxf(ay,by)+e,0,H);y++)for(int x=cl(fminf(ax,bx)-e,0,W);x<cl(fmaxf(ax,bx)+e,0,W);x++){float d=seg(x+.5f,y+.5f,ax,ay,bx,by);float h=expf(-d/(wd*1.8f))*.5f*a[4]*cl((e-d)/8,0,1);float*f=fb[y][x];f[0]+=rc.r*h;f[1]+=rc.g*h;f[2]+=rc.b*h;px(f,1,.75f,.7f,cl(wd-d+.5f,0,1)*a[4]);}}
 for(int i=0;i<n;i++)ball(b+i*10,2,.013f);bloom(.16f);
 if(rg>0){float R=rg*1500,wd=40+R*.2f,al=.6f*(1-rg);for(int y=0;y<H;y++)for(int x=0;x<W;x++){float d=(hypotf(x-CX,y-CY)-R)/wd;if(d>1||d<-1.7f)continue;float a=al*expf(-d*d*4);fb[y][x][0]+=a*.9f;fb[y][x][1]+=a*.8f;fb[y][x][2]+=a*.95f;}}
 if(flash>0)for(int i=0;i<W*H;i++)px(&fb[0][0][0]+i*3,1.f,.95f,.93f,flash);
 if(hero>0){float R=14*powf(1900/14.f,hero*(.45f+.55f*hero));float B[10]={CX,CY-50*hero,R,0,99,1,0,0,0,0};ball(B,2,0);}out(o);}
