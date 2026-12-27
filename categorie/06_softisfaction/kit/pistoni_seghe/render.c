#include <math.h>
#include <string.h>
#include <stdlib.h>
#include <stdint.h>
#define W 1080
#define H 1920
#define QW 270
#define QH 480
#define XL 60.f
#define XR 1020.f
#define YT 440.f
#define YB 1590.f
typedef struct{float r,g,b;}C;
static float fb[H][W][3];static float bg0[H][W][3];static float inner[H][W];/*sdf of chamber interior, neg inside*/
static float occ[QH][QW],occ2[QH][QW],tmp[QH][QW];static float bo[QH][QW];
static uint8_t lut[4097];static uint8_t*edge;static uint8_t*lab;static int inited=0;
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float sm(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static inline float mix(float a,float b,float t){return a+(b-a)*t;}
static float s2l(int v){float c=v/255.f;return c<=.04045f?c/12.92f:powf((c+.055f)/1.055f,2.4f);}
static C hx(int h){return (C){s2l(h>>16&255),s2l(h>>8&255),s2l(h&255)};}
static inline float rr(float x,float y,float cx,float cy,float hw,float hh,float r){float dx=fabsf(x-cx)-hw+r,dy=fabsf(y-cy)-hh+r;float ax=dx>0?dx:0,ay=dy>0?dy:0;float m=dx>dy?dx:dy;return sqrtf(ax*ax+ay*ay)+(m<0?m:0)-r;}
static C pal[9];
void set_maps(uint8_t*e,uint8_t*l){edge=e;lab=l;}
static inline void px(float*d,float r,float g,float b,float a){d[0]+=(r-d[0])*a;d[1]+=(g-d[1])*a;d[2]+=(b-d[2])*a;}
void init(){if(inited)return;inited=1;int P[9]={0xFF4B45,0xFF8420,0xFFC01A,0x57C75E,0x10B3A6,0x2494FF,0x5A55EE,0xA548E6,0xF43F93};for(int i=0;i<9;i++)pal[i]=hx(P[i]);
 for(int i=0;i<=4096;i++){float v=i/4096.f;v=v<=.0031308f?v*12.92f:1.055f*powf(v,1/2.4f)-.055f;lut[i]=v*255+.5f;}
 C a=hx(0xFBDCC6),b=hx(0xEFA98F);
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){inner[y][x]=rr(x+.5f,y+.5f,540,(YT+YB)/2,480,(YB-YT)/2,90);
  float t=sm(0,1.15,y/1920.f+.12f*(x/1080.f-.5f));float v=1-.10f*powf(hypotf((x-540)/760.f,(y-860)/1250.f),3);
  bg0[y][x][0]=mix(a.r,b.r,t)*v;bg0[y][x][1]=mix(a.g,b.g,t)*v;bg0[y][x][2]=mix(a.b,b.b,t)*v;}}
static void blur(float (*s)[QW],float (*d)[QW],int r,int it){ if(d!=s)memcpy(d,s,sizeof(occ));
 for(int k=0;k<it;k++){for(int y=0;y<QH;y++){float a=0;for(int x=-r;x<=r;x++)a+=d[y][x<0?0:x];for(int x=0;x<QW;x++){tmp[y][x]=a/(2*r+1);int o=x-r,i=x+r+1;a+=d[y][i>=QW?QW-1:i]-d[y][o<0?0:o];}}
  static float col[QW];memset(col,0,sizeof col);for(int y=-r;y<=r;y++)for(int x=0;x<QW;x++)col[x]+=tmp[y<0?0:y][x];
  for(int y=0;y<QH;y++){int o=y-r,i=y+r+1;o=o<0?0:o;i=i>=QH?QH-1:i;for(int x=0;x<QW;x++){d[y][x]=col[x]/(2*r+1);col[x]+=tmp[i][x]-tmp[o][x];}}}}
static inline float smp(float (*s)[QW],float x,float y){x=x*.25f-.5f;y=y*.25f-.5f;x=cl(x,0,QW-1.01f);y=cl(y,0,QH-1.01f);int i=x,j=y;float u=x-i,v=y-j;return (s[j][i]*(1-u)+s[j][i+1]*u)*(1-v)+(s[j+1][i]*(1-u)+s[j+1][i+1]*u)*v;}
static void od(float cx,float cy,float r){cx/=4;cy/=4;r/=4;int y0=cl(cy-r-1,0,QH-1),y1=cl(cy+r+2,0,QH-1),x0=cl(cx-r-1,0,QW-1),x1=cl(cx+r+2,0,QW-1);for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float dx=x+.5f-cx,dy=y+.5f-cy;float a=cl(r+.5f-sqrtf(dx*dx+dy*dy),0,1);if(a>occ[y][x])occ[y][x]=a;}}
static void orc(float x0,float y0,float x1,float y1){for(int y=cl(y0/4,0,QH-1);y<=cl(y1/4,0,QH-1);y++)for(int x=cl(x0/4,0,QW-1);x<=cl(x1/4,0,QW-1);x++)occ[y][x]=1;}
/* ---- ball ---- */
static void ball(const float*b,int ph){float X=b[0],Y=b[1],R=b[2];C c=pal[(int)b[3]];float clp=b[4],nx=b[5],ny=b[6],z=b[7];int cut=clp<90;int small=R<9;
 float soft=ph==2&&z>0?1+z*z/60000.f*.55f:1; if(soft>28)soft=28;
 int y0=cl(Y-R-soft-1,0,H),y1=cl(Y+R+soft+2,0,H),x0=cl(X-R-soft-1,0,W),x1=cl(X+R+soft+2,0,W);
 for(int y=y0;y<y1;y++)for(int x=x0;x<x1;x++){float dx=x+.5f-X,dy=y+.5f-Y,d2=dx*dx+dy*dy;if(d2>(R+soft)*(R+soft))continue;float d=sqrtf(d2);float a=cl((R-d)/soft+.5f,0,1);
  float kk=1;if(cut){float q=dx*nx+dy*ny+clp;a*=cl(q+.5f,0,1);if(a<=0)continue;kk=cl(q/(R*.13f+2),0,1);}
  if(a<=0)continue;if(ph==0&&inner[y][x]>0&&R<300){a*=cl(.5f-inner[y][x],0,1);if(a<=0)continue;}
  float ux=dx/R,uy=dy/R,u2=ux*ux+uy*uy;if(u2>1){float s=1/sqrtf(u2);ux*=s;uy*=s;u2=1;}float nz=sqrtf(1-u2);
  if(kk<1){float e=(1-kk);e*=e;ux=mix(ux,-nx,e*.8f);uy=mix(uy,-ny,e*.8f);nz*=1-.5f*e;}
  float nl=-.42f*ux-.60f*uy+.68f*nz;float df=cl(.5f+.5f*nl,0,1);df*=df;
  float ao=1;if(ph<2&&!small){float o=smp(bo,X+ux*R*1.25f,Y+uy*R*1.25f);ao=1-.55f*o*sm(.35f,1,sqrtf(u2));}
  float tr=cl(.42f*ux+.6f*uy,0,1);tr*=tr*.42f; /* light passing through */
  float k=(.20f+.92f*df+tr)*ao;
  float r=c.r*k,g=c.g*k,bb=c.b*k;
  r+=tr*ao*.10f*c.r;
  if(!small){float rx=2*nz*ux,ry=2*nz*uy,rz=2*nz*nz-1;
   if(rz>-.2f){float qx=rx+.50f,qy=ry+.62f;float lx=qx*.80f-qy*.6f,ly=qx*.6f+qy*.8f;float w=2.2f/R+.045f;float s=(1-sm(.20f-w,.20f+w,fabsf(lx)))*(1-sm(.13f-w,.13f+w,fabsf(ly)));
    float s2=(1-sm(.05f-w*.6f,.05f+w*.8f,fabsf(rx*.8f+ry*.6f-.86f)))*(1-sm(.26f-w,.26f+w,fabsf(-rx*.6f+ry*.8f)))*.20f;s=s*.92f+s2;
    r+=s;g+=s;bb+=s*.97f;}
   float f=1-nz;f=f*f*f*.30f*ao;r+=f*1.f;g+=f*.86f;bb+=f*.76f;}
  else{float s=cl(1-hypotf(ux+.35f,uy+.4f)*3,0,1)*.7f;r+=s;g+=s;bb+=s;}
  px(fb[y][x],r,g,bb,a);}}
/* ---- saw ---- */
static float satr(float t){t-=floorf(t);return t;}
static void saw(float X,float Y,float R,float ang,int dir,C hub,int clipin,float spin){
 int y0=cl(Y-R-3,0,H),y1=cl(Y+R+4,0,H),x0=cl(X-R-3,0,W),x1=cl(X+R+4,0,W);int NT=R>90?26:22;float td=R*.10f;
 #define TS 5
 for(int y=y0;y<y1;y++)for(int x=x0;x<x1;x++){float dx=(x+.5f-X)*dir,dy=y+.5f-Y;float d=hypotf(dx,dy);if(d>R+2)continue;float ci=1;if(clipin){ci=cl(.5f-inner[y][x],0,1);if(ci<=0)continue;}
  float th=atan2f(dy,dx);float cov=0,hole=0,tip=0;
  if(d>R-td-3||(d>R*.28f&&d<R-td)){for(int s=0;s<TS;s++){float a=(th-ang+spin*(s-TS/2)/TS)/6.2831853f;float t=satr(a*NT);float ro=R-td+td*(t<.86f?powf(t/.86f,1.5f):(1-t)/.14f);cov+=cl(ro-d+.5f,0,1);tip+=cl(1-(R-td-d+9)/9,0,1)>0?t:0;
     float h=satr(a*5);float ha=(h-.5f)*6.2831853f/5;float hd=hypotf(d*cosf(ha)-R*.60f,d*sinf(ha))-R*.085f; float sl=fabsf((h-.02f>.5f?h-1.02f:h-.02f)+ (d-R*.75f)/R*.10f)*6.2831853f/5*d-1.7f;if(d<R*.70f)sl=5;hole+=cl(.5f-(hd<sl?hd:sl),0,1);}cov/=TS;hole/=TS;tip/=TS;}else cov=1;
  if(cov<=0)continue;float phi=atan2f(dy,(x+.5f-X));
  float a1=cosf(phi+.95f),a2=cosf(phi-.55f);float an=.34f+.62f*powf(fabsf(a1),14)+.20f*powf(fabsf(a2),18)+.10f*sinf(phi*2+1);
  an*=1+.035f*sinf(d*1.9f)+.025f*sinf(d*.73f+1);float r=an*.93f,g=an*.97f,b=an*1.04f;
  float rim=sm(R-td-7,R-td-3,d);r=mix(r,r*1.25f+.10f,rim);g=mix(g,g*1.25f+.10f,rim);b=mix(b,b*1.25f+.12f,rim);
  float gr=1-fabsf(d-(R-td-8))/1.6f;if(gr>0){r*=1-.45f*gr;g*=1-.45f*gr;b*=1-.45f*gr;}
  float hr=R*.40f;if(d<hr+2){float a=cl(hr-d+.5f,0,1);float bev=(d-hr*.93f)/(hr*.07f);float l=.80f+.22f*(-.45f*dx*dir-.62f*dy)/hr+(bev>0?.45f*(-.45f*dx*dir-.62f*dy)/d*bev:0);r=mix(r,hub.r*l,a);g=mix(g,hub.g*l,a);b=mix(b,hub.b*l,a);
   float h2=R*.15f;float a3=cl(h2-d+.5f,0,1);float l2=.55f+.4f*(-.45f*dx*dir-.62f*dy)/h2+.25f*powf(fabsf(a1),6);r=mix(r,l2,a3);g=mix(g,l2,a3);b=mix(b,l2*1.03f,a3);
   float qx=dx*cosf(ang)+dy*sinf(ang),qy=-dx*sinf(ang)+dy*cosf(ang);float hxd=fmaxf(fabsf(qx)*.866f+fabsf(qy)*.5f,fabsf(qy))-R*.065f;float a4=cl(.5f-hxd,0,1);r=mix(r,.05f,a4);g=mix(g,.045f,a4);b=mix(b,.06f,a4);}
  px(fb[y][x],r,g,b,cov*ci*(1-hole*.93f));}}
/* ---- pistons ---- */
static float cyl(float u){/* u -1..1 chrome */float v=.30f+.75f*expf(-powf((u+.38f)/.20f,2))+.28f*expf(-powf((u-.62f)/.12f,2))+.10f*(1-u*u);return v*(.55f+.45f*sqrtf(fmaxf(0,1-u*u)));}
static void piston(int k,float s){float x0=XL+320*k,x1=x0+320,yt=1450-225*s;C cap=k==1?hx(0x14B5A8):hx(0xFF5B4D);
 for(int y=yt-2;y<YB+2&&y<H;y++)for(int x=x0-1;x<x1+1;x++){if(x<0||x>=W)continue;float ci=cl(.5f-inner[y][x],0,1);if(ci<=0)continue;float X=x+.5f,Y=y+.5f;float*d=fb[y][x];
  float hd=rr(X,Y,(x0+x1)/2,yt+31,157.5f,31,11);
  if(Y>yt+34&&X>=x0&&X<x1){float r=.055f,g=.035f,b=.06f;float sh=1-.6f*sm(110,62,Y-yt);
   /* bellows */float by=satr((Y-yt)/ (15+7*s));float bw=126-7*by;if(fabsf(X-(x0+160))<bw){float l=.05f+.15f*by+.05f*(1-fabsf(X-x0-160)/bw);r=l*1.15f;g=l*.85f;b=l*1.1f;}
   float cs[3]={x0+34,x0+160,x0+286},ws[3]={11,46,11};for(int i=0;i<3;i++){float u=(X-cs[i])/ws[i];if(fabsf(u)<1.02f){float v=cyl(cl(u,-1,1));float a=cl((1-fabsf(u))*ws[i]+.5f,0,1);r=mix(r,v*.97f,a);g=mix(g,v*.96f,a);b=mix(b,v,a);}}
   px(d,r*sh,g*sh,b*sh,ci);}
  float a=cl(.5f-hd,0,1)*ci;if(a>0){float t=Y-yt;float r,g,b;if(t<21){float l=.80f+.42f*sm(8,1,t)-.30f*sm(12,21,t);r=cap.r*l+.14f*sm(6,2,t);g=cap.g*l+.14f*sm(6,2,t);b=cap.b*l+.12f*sm(6,2,t);}
    else{float l=.86f-.34f*sm(26,62,t)+.12f*sm(25,21.5f,t);r=l;g=l*.93f;b=l*.86f;float bx=fmodf(X-x0+20,56)-28;float bd=hypotf(bx,t-41);if(bd<8){float q=.62f+.3f*(-bx-(t-41))/8*.7f;float aa=cl(7.5f-bd,0,1);r=mix(r,q,aa);g=mix(g,q*.93f,aa);b=mix(b,q*.88f,aa);if(bd<3.4f){r*=.35f;g*=.3f;b*=.35f;}}}
    float e=sm(5,0,x1-2.5f-X)+sm(4,0,X-x0-2.5f)*.4f;r*=1-.35f*e;g*=1-.35f*e;b*=1-.35f*e;px(d,r,g,b,a);}}}
/* ---- knives ---- */
static void knives(float s){if(s<=.005f)return;float L=440*s,yk=625;for(int k=0;k<2;k++){for(int y=yk-26;y<yk+27;y++)for(int i=-2;i<L+14;i++){float x=k?XR-i-1:XL+i;int xi=x;if(xi<0||xi>=W)continue;float ci=cl(.5f-inner[y][xi],0,1);if(ci<=0)continue;
   float u=L+12-i-.5f,t=y+.5f-yk;/* t from -17..17; tip slanted */float top=-15,bot=15;float dt=t-top,db=bot-t;float tipd=(u-(bot-t)*1.15f)*.656f;float q=fminf(fminf(dt,db),tipd);float a=cl(q+.5f,0,1)*ci;if(a<=0)continue;
   float ed=fminf(db,tipd);float bev=1-sm(7,8.2f,ed);float gl=expf(-powf((i-L*.35f+t*1.2f)/60,2))+.6f*expf(-powf((i-L*.75f+t*1.2f)/28,2));
   float v=mix(.46f+.36f*gl+.02f*sinf(y*2.1f),.88f+.25f*gl,bev);v*=1-.3f*sm(3,0,dt)*.5f;px(fb[y][xi],v*.96f,v*.98f,v*1.03f,a);}}}
static C lc(float f){C a=hx(0x1CCFB4),b=hx(0xFFC02E),c=hx(0xFF3B3B);C r;if(f<.55f){float t=sm(.15f,.55f,f);r=(C){mix(a.r,b.r,t),mix(a.g,b.g,t),mix(a.b,b.b,t)};}else{float t=sm(.55f,.9f,f);r=(C){mix(b.r,c.r,t),mix(b.g,c.g,t),mix(b.b,c.b,t)};}return r;}
static void frame(float fill,float side,float pulse){C lcx=lc(fill);
 for(int y=YT-64;y<YB+66;y++)for(int x=0;x<W;x++){float s=inner[y][x];if(s<-9){if(x<XR-120&&x>XL+120&&s<-9&&y>YT+20&&y<YB-20)x=XR-121;continue;}if(s>42)continue;float X=x+.5f,Y=y+.5f;
  if(s<0){float a=.30f*sm(-9,0,s);px(fb[y][x],.25f,.10f,.10f,a);}
  float a=cl(s+.5f,0,1)*cl(37.5f-s,0,1);if(a<=0)continue;
  float gx=(x>0&&x<W-1)?(inner[y][x+1]-inner[y][x-1])*.5f:0,gy=(inner[y+1][x]-inner[y-1][x])*.5f;float m=(s-18.5f)/18.5f;float bev=m*m*m*(fabsf(m)>.0f?1:0);float nl=(-.5f*gx-.75f*gy)*bev;
  float v=.86f+.40f*nl;v=cl(v,.2f,1.15f);float r=v,g=v*.925f,b=v*.86f;
  /* led groove */float gd=fabsf(s-18.5f);if(gd<9){float ga=cl(8-gd,0,1);r=mix(r,.10f,ga);g=mix(g,.065f,ga);b=mix(b,.09f,ga);
    float h=(YB+18-Y)/(YB-YT+36);float on=sm(h-.004f,h+.004f,fill*1.01f);float cor=cl(5.2f-gd,0,1);float hot=.55f+.45f*cl(1-gd/5,0,1);float pw=1+.35f*pulse;
    r=mix(r,mix(.17f,lcx.r*hot*pw+.06f*hot,on),cor);g=mix(g,mix(.12f,lcx.g*hot*pw+.05f*hot,on),cor);b=mix(b,mix(.15f,lcx.b*hot*pw+.05f*hot,on),cor);}
  else {float h=(YB+18-Y)/(YB-YT+36);if(h<fill*1.01f){float q=expf(-(gd-9)/4.5f)*.35f*(1+pulse);r+=lcx.r*q;g+=lcx.g*q*.8f;b+=lcx.b*q*.8f;}}
  px(fb[y][x],r,g,b,a);}
 /* motor housings: knives y=625, saws y=1010, central none */
 for(int k=0;k<2;k++)for(int j=0;j<2;j++){float cy=j?1010:625,hh=j?78:42;float cx=k?XR+22:XL-22;for(int y=cy-hh-6;y<cy+hh+6;y++)for(int x=cx-40;x<cx+40;x++){if(x<0||x>=W)continue;float d=rr(x+.5f,y+.5f,cx,cy,27,hh,12);float a=cl(.5f-d,0,1);if(a<=0)continue;float e=sm(-7,0,d);float ny_=(y+.5f-cy)/hh;float v=.20f-.05f*ny_+e*(-.12f*ny_)+.04f;float r=v*1.05f,g=v*.72f,b=v*1.12f;
   for(int q=-1;q<=1;q+=2){float bd=hypotf(x+.5f-cx,y+.5f-cy-q*(hh-17))-7;float ba=cl(.5f-bd,0,1);float bv=.62f+.25f*(-(x+.5f-cx)-(y+.5f-cy-q*(hh-17)))/7;r=mix(r,bv,ba);g=mix(g,bv*.93f,ba);b=mix(b,bv*.88f,ba);}
   px(fb[y][x],r,g,b,a);}}}
static void back(float fill){C a=hx(0xFFF4E8),b=hx(0xF6DCCB);C l=lc(fill);
 for(int y=YT;y<YB;y++)for(int x=XL;x<XR;x++){float s=inner[y][x];if(s>1)continue;float k=cl(.5f-s,0,1);float t=(y-YT)/(YB-YT);float sh=1-.20f*expf(s/26.f)-.10f*expf(-(y-YT)/70.f)*(s<0);
  /* embossed dots */float gx=fmodf(x+.5f-540+6000,48)-24,gy=fmodf(y+.5f-1010+6000,48)-24;float d=hypotf(gx,gy);float e=0;if(d<6.5f)e=(gx*.5f+gy*.75f)/6.5f*.05f*cl(6.5f-d,0,1)-.035f*cl(6-d,0,1);
  float gw=expf(s/60.f)*.10f*(fill>.0f);float h=(YB+18-y)/(YB-YT+36);gw*=sm(h-.1f,h+.02f,fill);
  float q=smp(occ2,x-11,y-20);float so=1-.46f*q;
  px(fb[y][x],(mix(a.r,b.r,t)*(sh+e)+l.r*gw)*mix(1,so,.88f),(mix(a.g,b.g,t)*(sh+e)+l.g*gw)*so,(mix(a.b,b.b,t)*(sh+e)+l.b*gw)*mix(1,so,.95f),k);}}
static void outshadow(){for(int y=YT-80;y<H;y++)for(int x=0;x<W;x++){int yy=y-26<0?0:y-26,xx=x-8<0?0:x-8;float s=inner[yy][xx]-37;float a=.34f*expf(-fmaxf(s,0)/26.f);if(a<.004f||inner[y][x]<30)continue;px(fb[y][x],.45f,.14f,.12f,a);}}
static void out(uint8_t*o){for(int i=0;i<W*H;i++){float*f=&fb[0][0][0]+i*3;for(int c=0;c<3;c++){float v=f[c];/*soft shoulder*/if(v>.8f)v=.8f+.2f*(1-expf(-(v-.8f)/.2f));o[i*3+c]=lut[(int)(cl(v,0,1)*4096)];}}}
/* machine image for shattering */
static float mach[H][W][3];
static void machine(float t,const float*pi,float kn,float sd,float fill,float pulse,int blades){
 back(fill);C coral=hx(0xFF5B4D),teal=hx(0x14B5A8),yel=hx(0xFFC01A);
 if(blades){if(sd>.001f){saw(60-120+sd*120,1010,100,t*8.5f,1,yel,1,.07f);saw(1020+120-sd*120,1010,100,t*8.5f,-1,yel,1,.07f);}
  saw(540,850,120,t*8,1,teal,0,.066f);}
 for(int k=0;k<3;k++)piston(k,pi[k]);knives(kn);}
static void occl(const float*b,int n,const float*pi,float kn,float sd){memset(occ,0,sizeof occ);for(int i=0;i<n;i++)if(b[i*8+4]>90)od(b[i*8],b[i*8+1],b[i*8+2]);else{float s=b[i*8+4]/b[i*8+2];od(b[i*8]+b[i*8+5]*b[i*8+2]*.4f*(1-s),b[i*8+1]+b[i*8+6]*b[i*8+2]*.4f*(1-s),b[i*8+2]*(.7f+.3f*s));}
 for(int k=0;k<3;k++)orc(XL+320*k+4,1450-225*pi[k],XL+320*k+316,YB);if(kn>.01f){orc(XL,613,XL+440*kn,637);orc(XR-440*kn,613,XR,637);}od(540,850,116);if(sd>0){od(-60+sd*120,1010,97);od(1140-sd*120,1010,97);}
 blur(occ,bo,1,2);blur(occ,occ2,3,2);}
void render(uint8_t*o,const float*b,int n,const float*m,float fill,float pulse){init();
 float t=m[0],kn=m[7],sd=m[8];const float*pi=m+4;memcpy(fb,bg0,sizeof fb);occl(b,m[11]>0?0:n,pi,kn,sd);outshadow();machine(t,pi,kn,sd,fill,pulse,1);
 if(!(m[11]>0))for(int i=0;i<n;i++)ball(b+i*8,m[9]==1?1:0);
 frame(fill,sd,pulse);
 if(m[11]>0){/*intro ball*/float q=m[11];float R=88*powf(1900/88.f,q*q*(.35f+.65f*q));float B[8]={540+28*(1-q),560+(960-560)*sm(0,1,q),R,0,99,1,0,0};ball(B,2);}
 out(o);}
typedef struct{float x,y,cx,cy,vx,vy,vz,w,a;int x0,x1,y0,y1;}S;
void prep(const float*m,float fill){init();static float z[8];occl(z,0,m+4,m[7],m[8]);memcpy(fb,bg0,sizeof fb);machine(m[0],m+4,m[7],m[8],fill,1,0);frame(fill,1,1);memcpy(mach,fb,sizeof fb);}
/* shards: arr ns*8 : cx,cy(source), X,Y,scale,ang,alpha,shade */
void render_boom(uint8_t*o,const float*b,int n,const float*sh,const int*box,int ns,const float*bl,float flash,float ring,float t,float hero){init();memcpy(fb,bg0,sizeof fb);
 /* soft shock ring */
 for(int i=0;i<ns;i++){const float*s=sh+i*8;if(s[6]<=0)continue;float sc=s[4],ca=cosf(s[5]),sa=sinf(s[5]);const int*B=box+i*4;float ext=0;for(int q=0;q<4;q++){float ex=B[q&1]-s[0],ey=B[2+(q>>1)]-s[1];ext=fmaxf(ext,hypotf(ex,ey));}ext*=sc;
  int y0=cl(s[3]-ext-2,0,H),y1=cl(s[3]+ext+2,0,H),x0=cl(s[2]-ext-2,0,W),x1=cl(s[2]+ext+2,0,W);
  for(int y=y0;y<y1;y++)for(int x=x0;x<x1;x++){float dx=(x+.5f-s[2])/sc,dy=(y+.5f-s[3])/sc;float u=dx*ca+dy*sa+s[0]-.5f,v=-dx*sa+dy*ca+s[1]-.5f;if(u<B[0]-1||u>B[1]+1||v<B[2]-1||v>B[3]+1)continue;int iu=floorf(u),iv=floorf(v);if(iu<0||iv<0||iu>=W-1||iv>=H-1)continue;float fu=u-iu,fv=v-iv;
   float w[4]={(1-fu)*(1-fv),fu*(1-fv),(1-fu)*fv,fu*fv};float a=0,c[3]={0,0,0};float e=0;for(int q=0;q<4;q++){int X=iu+(q&1),Y=iv+(q>>1);if(lab[Y*W+X]==i+1&&inner[Y][X]<37){a+=w[q];for(int j=0;j<3;j++)c[j]+=mach[Y][X][j]*w[q];e+=edge[Y*W+X]*w[q];}}
   if(a<=.01f)continue;float k=s[7]/a;float ew=e/a/255*.5f;px(fb[y][x],mix(c[0]*k,1,ew),mix(c[1]*k,1,ew),mix(c[2]*k,1,ew),a*s[6]);}}
 C teal=hx(0x14B5A8),yel=hx(0xFFC01A);
 for(int i=0;i<3;i++){const float*q=bl+i*4;if(q[2]>1)saw(q[0],q[1],q[2],q[3],i==2?-1:1,i?yel:teal,0,.03f);}
 for(int i=0;i<n;i++)ball(b+i*8,2);
 if(ring>0){float R=ring*1500,wd=50+R*.22f,al=.55f*(1-ring);for(int y=0;y<H;y++)for(int x=0;x<W;x++){float d=(hypotf(x-540,y-1000)-R)/wd;if(d>1.f||d<-1.6f)continue;float a=al*expf(-d*d*4);px(fb[y][x],1,.97f,.9f,a);}}
 if(flash>0)for(int i=0;i<W*H;i++)px(&fb[0][0][0]+i*3,1.f,.97f,.92f,flash);
 if(hero>0){float R=16*powf(1900/16.f,hero*(.45f+.55f*hero));float B[8]={540+20*(1-hero),1000-40*hero,R,0,99,1,0,0};ball(B,2);}
 out(o);}
void crack(uint8_t*o,float t){/* t 0..1; radial fronts from 3 points */
 float P[4][4]={{250,760,.03f,1},{850,1200,.32f,1},{430,1330,.55f,1},{700,640,.70f,1}};
 for(int y=YT-40;y<YB+38;y++)for(int x=22;x<1058;x++){int e=edge[y*W+x];if(!e||inner[y][x]>36)continue;float a=0;for(int i=0;i<4;i++){float k=t-P[i][2];if(k<=0)continue;float R=130+ (i<3?230:330)*floorf(k/.24f+1)*.62f+40*sm(0,.05f,k);float d=hypotf(x-P[i][0],y-P[i][1])+35*sinf(x*.031f+i)*cosf(y*.027f);float q=cl((R-d)/12,0,1);if(q>a)a=q;}
  a*=e/255.f;if(a<=0)continue;uint8_t*p=o+(y*W+x)*3;for(int c=0;c<3;c++)p[c]+=(255-p[c])*a*.92f;
  uint8_t*p2=o+((y+2)*W+x+2)*3;for(int c=0;c<3;c++)p2[c]-=p2[c]*a*.30f;}}
