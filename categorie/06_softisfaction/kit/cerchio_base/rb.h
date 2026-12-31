/* base comune di resa per i cerchi: colori, rumore, luce da studio, ombre, uscita. Definire CX CY RR prima di includere */
#include <math.h>
#include <string.h>
#include <stdlib.h>
#include <stdint.h>
#define W 1080
#define H 1920
#define HX 540
#define HYY 960
typedef struct{float r,g,b;}C;
static float fb[H][W][3],st[H][W][3];static float dep[HYY][HX][3],cau[HYY][HX][3],gl[480][270][3],tm_[480][270][3];static uint8_t lut[4097];
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}static inline float sm(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}static inline float mix(float a,float b,float t){return a+(b-a)*t;}
static inline C mx(C a,C b,float t){return (C){mix(a.r,b.r,t),mix(a.g,b.g,t),mix(a.b,b.b,t)};}static inline C mul(C a,float k){return (C){a.r*k,a.g*k,a.b*k};}
static float s2l(int v){float c=v/255.f;return c<=.04045f?c/12.92f:powf((c+.055f)/1.055f,2.4f);}static C hx(int h){return (C){s2l(h>>16&255),s2l(h>>8&255),s2l(h&255)};}
static inline uint32_t hs(int x,int y){uint32_t h=x*374761393u+y*668265263u;h=(h^(h>>13))*1274126177u;return h^(h>>16);}
static float vn(float x,float y){int i=floorf(x),j=floorf(y);float u=x-i,v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);
#define Q_(a,b) ((hs(a,b)&0xffff)/65535.f)
 return mix(mix(Q_(i,j),Q_(i+1,j),u),mix(Q_(i,j+1),Q_(i+1,j+1),u),v);}
static float fbm(float x,float y,int o){float s=0,a=.5f;for(;o--;){s+=a*vn(x,y);x=x*2.03f+17;y=y*2.03f+31;a*=.5f;}return s;}
static inline void px(float*d,C c,float a){d[0]+=(c.r-d[0])*a;d[1]+=(c.g-d[1])*a;d[2]+=(c.b-d[2])*a;}
static float WIN=1;
static C env(float x,float y,float z){float up=sm(-.2f,1,z);C c={.10f+.30f*up,.10f+.295f*up,.105f+.29f*up};float t=sm(.35f,-.9f,y);c.r+=.12f*t;c.g+=.125f*t;c.b+=.14f*t;
 if(z>-.35f){float u=(x+.52f)*.8f-(y+.60f)*.6f,v=(x+.52f)*.6f+(y+.60f)*.8f;float k=(1-sm(.23f,.27f,fabsf(u)))*(1-sm(.155f,.19f,fabsf(v)));k*=1-.75f*(1-sm(.008f,.018f,fabsf(u)));k*=WIN;c.r+=5.2f*k;c.g+=5.1f*k;c.b+=4.9f*k;
  u=(x-.72f)*.88f+(y-.30f)*.47f;v=-(x-.72f)*.47f+(y-.30f)*.88f;k=(1-sm(.035f,.075f,fabsf(u)))*(1-sm(.30f,.42f,fabsf(v)));c.r+=1.5f*k;c.g+=1.55f*k;c.b+=1.65f*k;}
 return c;}
/* legno: g = coordinata lungo la vena, t = attraverso */
static C wood(float g,float t,C a,C b,int seed){float w=fbm(g*.004f+seed*7.3f,t*.03f+seed,3);float r=t*.085f+w*7+.4f*fbm(g*.02f,t*.2f+seed,2);float s=.5f+.5f*sinf(r*6.283f*.55f);s=powf(s,1.6f);float f=fbm(g*.018f+seed,t*.9f,3);float p=vn(g*.05f,t*1.7f+seed*3);float k=cl(.22f+.55f*s+.45f*(f-.45f),0,1);C c=mx(a,b,k);float q=1-.30f*sm(.80f,.97f,p);return mul(c,q*(.92f+.16f*f));}
/* tavola smussata: rettangolo con luce sugli spigoli. ritorna copertura, scrive il fattore luce */
static float slab(float x,float y,float x0,float y0,float x1,float y1,float rad,float bev,float*k){float cx=(x0+x1)/2,cy=(y0+y1)/2,hx_=(x1-x0)/2-rad,hy=(y1-y0)/2-rad;float dx=x-cx,dy=y-cy,qx=fabsf(dx)-hx_,qy=fabsf(dy)-hy;float d;float nx=0,ny=0;if(qx>0&&qy>0){float l=hypotf(qx,qy);d=l-rad;nx=(dx>0?1:-1)*qx/l;ny=(dy>0?1:-1)*qy/l;}else if(qx>qy){d=qx-rad;nx=dx>0?1:-1;}else{d=qy-rad;ny=dy>0?1:-1;}
 float b=cl(1+d/bev,0,1);b*=b;*k=1+b*(-.46f*nx-.62f*ny)*.85f-.10f*b;return cl(.5f-d,0,1);}
static float shad(float x,float y,float x0,float y0,float x1,float y1,float s){return sm(x0-s,x0+s,x)*sm(x1+s,x1-s,x)*sm(y0-s,y0+s,y)*sm(y1+s,y1-s,y);}
static void splat(float (*buf)[HX][3],float x,float y,float a,float b,float an,C c,float k,float lo,float hi){x*=.5f;y*=.5f;a*=.5f;b*=.5f;float m=fmaxf(a,b)*hi+1;int x0=cl(x-m,0,HX-1),x1=cl(x+m+1,0,HX-1),y0=cl(y-m,0,HYY-1),y1=cl(y+m+1,0,HYY-1);float co=cosf(an),s=sinf(an);for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){float dx=i+.5f-x,dy=j+.5f-y,u=(dx*co+dy*s)/b,v=(-dx*s+dy*co)/a,d=sqrtf(u*u+v*v);float w=sm(hi,lo,d)*k;if(w<=0)continue;buf[j][i][0]+=c.r*w;buf[j][i][1]+=c.g*w;buf[j][i][2]+=c.b*w;}}
static void blurq(int r){for(int k=0;k<2;k++){for(int y=0;y<480;y++)for(int c=0;c<3;c++){float a=0;for(int x=-r;x<=r;x++)a+=gl[y][x<0?0:x][c];for(int x=0;x<270;x++){tm_[y][x][c]=a/(2*r+1);a+=gl[y][x+r+1>269?269:x+r+1][c]-gl[y][x-r<0?0:x-r][c];}}
  for(int x=0;x<270;x++)for(int c=0;c<3;c++){float a=0;for(int y=-r;y<=r;y++)a+=tm_[y<0?0:y][x][c];for(int y=0;y<480;y++){gl[y][x][c]=a/(2*r+1);a+=tm_[y+r+1>479?479:y+r+1][x][c]-tm_[y-r<0?0:y-r][x][c];}}}}
static inline C sh(float (*b)[HX][3],float x,float y){x=cl(x*.5f-.5f,0,HX-1.01f);y=cl(y*.5f-.5f,0,HYY-1.01f);int i=x,j=y;float u=x-i,v=y-j;C c;float*o=&c.r;for(int k=0;k<3;k++)o[k]=(b[j][i][k]*(1-u)+b[j][i+1][k]*u)*(1-v)+(b[j+1][i][k]*(1-u)+b[j+1][i+1][k]*u)*v;return c;}
static inline C glq(float x,float y){x=cl(x*.25f-.5f,0,268.9f);y=cl(y*.25f-.5f,0,478.9f);int i=x,j=y;float u=x-i,v=y-j;C c;float*o=&c.r;for(int k=0;k<3;k++)o[k]=(gl[j][i][k]*(1-u)+gl[j][i+1][k]*u)*(1-v)+(gl[j+1][i][k]*(1-u)+gl[j+1][i+1][k]*u)*v;return c;}
static void initlut(){for(int i=0;i<=4096;i++){float v=i/4096.f;v=v<=.0031308f?v*12.92f:1.055f*powf(v,1/2.4f)-.055f;lut[i]=v*255+.5f;}}
static void out(uint8_t*o){for(int y=0;y<H;y++)for(int x=0;x<W;x++){float di=((hs(x,y)>>8&255)/255.f-.5f)*1.6f;for(int c=0;c<3;c++){float v=fb[y][x][c]*1.02f;if(v>.62f)v=.62f+.38f*(1-expf(-(v-.62f)/.38f));o[(y*W+x)*3+c]=cl(lut[(int)(cl(v,0,1)*4096)]+di+.5f,0,255);}}}
