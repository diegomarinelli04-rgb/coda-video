/* resa dall'alto: palline di gelatina lucida, pistoni cromati con ganascia concava, anello d'ottone, intonaco chiaro */
#include <math.h>
#include <string.h>
#include <stdlib.h>
#include <stdint.h>
#define W 1080
#define H 1920
#define HX 540
#define HYY 960
#define CX 540.f
#define CY 1030.f
#define RR 430.f
#define HW 140.f
#define CUP 34.f
#define LP 12.f
typedef struct{float r,g,b;}C;
static float fb[H][W][3],st[H][W][3];static float dep[HYY][HX][3],cau[HYY][HX][3],gl[480][270][3],tm_[480][270][3];
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}static inline float sm(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}static inline float mix(float a,float b,float t){return a+(b-a)*t;}
static C mx(C a,C b,float t){return (C){mix(a.r,b.r,t),mix(a.g,b.g,t),mix(a.b,b.b,t)};}
static float s2l(int v){float c=v/255.f;return c<=.04045f?c/12.92f:powf((c+.055f)/1.055f,2.4f);}static C hx(int h){return (C){s2l(h>>16&255),s2l(h>>8&255),s2l(h&255)};}
static uint32_t hs(int x,int y){uint32_t h=x*374761393u+y*668265263u;h=(h^(h>>13))*1274126177u;return h^(h>>16);}
static float vn(float x,float y){int i=floorf(x),j=floorf(y);float u=x-i,v=y-j;u=u*u*(3-2*u);v=v*v*(3-2*v);
#define Q_(a,b) ((hs(a,b)&0xffff)/65535.f)
 return mix(mix(Q_(i,j),Q_(i+1,j),u),mix(Q_(i,j+1),Q_(i+1,j+1),u),v);}
static float fbm(float x,float y,int o){float s=0,a=.5f;for(;o--;){s+=a*vn(x,y);x=x*2.03f+17;y=y*2.03f+31;a*=.5f;}return s;}
static inline void px(float*d,C c,float a){d[0]+=(c.r-d[0])*a;d[1]+=(c.g-d[1])*a;d[2]+=(c.b-d[2])*a;}
/* studio: due softbox, pannello di riempimento, stanza calda */
static float WIN=1;
static C env(float x,float y,float z){float up=sm(-.2f,1,z);C c={.10f+.30f*up,.10f+.295f*up,.105f+.29f*up};float t=sm(.35f,-.9f,y);c.r+=.12f*t;c.g+=.125f*t;c.b+=.14f*t;
 if(z>-.35f){float u=x*.86f-y*-.50f,v=-x*.50f+y*.86f;/* finestra principale in alto a sinistra */u=(x+.52f)*.8f-(y+.60f)*.6f;v=(x+.52f)*.6f+(y+.60f)*.8f;float k=(1-sm(.23f,.27f,fabsf(u)))*(1-sm(.155f,.19f,fabsf(v)));k*=1-.75f*(1-sm(.008f,.018f,fabsf(u)));k*=WIN;c.r+=5.2f*k;c.g+=5.1f*k;c.b+=4.9f*k;
  u=(x-.72f)*.88f+(y-.30f)*.47f;v=-(x-.72f)*.47f+(y-.30f)*.88f;k=(1-sm(.035f,.075f,fabsf(u)))*(1-sm(.30f,.42f,fabsf(v)));c.r+=1.5f*k;c.g+=1.55f*k;c.b+=1.65f*k;}
 return c;}
static C cylenv(float t,float s){/* t: attraverso il cilindro (-1..1 da sinistra/alto), riflessi lunghi */float a=asinf(cl(t,-1,1));float v=.16f+.20f*sm(-1.5f,.2f,a)*(1-sm(.5f,1.5f,a));v+=2.3f*expf(-powf((a+.62f)/.17f,2))+.55f*expf(-powf((a+.12f)/.09f,2))+.75f*expf(-powf((a-.98f)/.12f,2));v*=1-.72f*expf(-powf((a-.38f)/.20f,2));v*=1-.6f*expf(-powf((a+1.12f)/.16f,2));v*=1-.45f*sm(.90f,1,fabsf(t));return (C){v,v*1.0f,v*1.03f};}
static C pal[6];static int ini;static uint8_t lut[4097];
static float ringd(float x,float y){return hypotf(x-CX,y-CY);}
/* corpo cilindrico fisso attorno al pistone. X attraverso, Y distanza dal centro lungo l'asse */
static void barrel(float*f,float X,float Y,int hor,float tex){float w=164;float ax=fabsf(X);
 float y0=RR-4,y1=RR+148;if(Y<y0-2||ax>w+22)return;
 struct{float a,b,w;int m;}P[5]={{y0,y0+26,172,1},{y0+26,y1-22,158,0},{y1-22,y1,172,1},{y1,y1+16,120,2},{0,0,0,0}};
 for(int i=0;i<4;i++){if(Y<P[i].a-1||Y>P[i].b+1)continue;float d=fmaxf(ax-P[i].w,fmaxf(P[i].a-Y,Y-P[i].b));float a=cl(.5f-d,0,1);if(a<=0)continue;float t=X/P[i].w;C e=cylenv(t,Y);C col=P[i].m==0?(C){.10f,.115f,.14f}:P[i].m==1?hx(0xD9A441):(C){.6f,.62f,.66f};float edge=fminf(Y-P[i].a,P[i].b-Y);float k=1;k*=mix(.55f,1,sm(0,3.5f,edge));if(P[i].m==0){e.r=.35f+e.r*.62f;e.g=.35f+e.g*.62f;e.b=.36f+e.b*.64f;k*=.90f+.2f*tex;float q=fmodf(Y-P[i].a,18);k*=1-.28f*sm(3.2f,1.2f,fabsf(q-9));}
  px(f,(C){col.r*e.r*k*1.25f,col.g*e.g*k*1.25f,col.b*e.b*k*1.25f},a);}}
void init(){if(ini)return;ini=1;int P[6]={0xFF4B55,0xFFAE1A,0x16C48E,0x1E9BF0,0x8A55F0,0xFF62AE};for(int i=0;i<6;i++)pal[i]=hx(P[i]);for(int i=0;i<=4096;i++){float v=i/4096.f;v=v<=.0031308f?v*12.92f:1.055f*powf(v,1/2.4f)-.055f;lut[i]=v*255+.5f;}
 C wall=hx(0xC9B7A4),flo=hx(0xEDE6DB),br=hx(0xE0AC4A);
 #pragma omp parallel for
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){float X=x+.5f-CX,Y=y+.5f-CY,d=hypotf(X,Y);float n=fbm(x*.006f,y*.006f,5),ra=x*.8f+y*.6f,rb=-x*.6f+y*.8f,f2=fbm(ra*.05f+7,rb*.13f,4),e=(fbm(ra*.05f+7.2f,rb*.13f+.45f,4)-f2)*.5f+(fbm(rb*.4f,ra*.4f+.5f,2)-fbm(rb*.4f,ra*.4f,2))*.12f;/* intonaco spatolato con rilievo */
  float k=.86f+.28f*n+e*.9f;float vg=1-.30f*powf(hypotf((x-540)/760.f,(y-820)/1250.f),2);float lit=1.05f-.16f*(X*.5f+Y*.6f)/960;C c={wall.r*k*vg*lit,wall.g*k*vg*lit,wall.b*k*vg*lit};
  /* ombra dell'anello e dei cilindri sul muro */
  {float X2=X-22,Y2=Y-32,d2=hypotf(X2,Y2);float s=sm(RR+44,RR-4,d2);float bx=fabsf(X2),by=fabsf(Y2);float s2=sm(196,142,bx)*sm(RR+186,RR+132,by),s3=sm(196,142,by);s=fmaxf(s,fmaxf(s2,s3));s*=.58f;c.r*=1-s;c.g*=1-s*.97f;c.b*=1-s*.92f;}
  float in=cl(RR-d+.5f,0,1);if(in>0){float g=fbm(x*.5f,y*.5f,3);float kk=.955f+.05f*g+.05f*n;float dx=X+17,dy=Y+25;float sh=sm(RR-44,RR+2,hypotf(dx,dy)+13);/*ombra interna del bordo*/float ao=.16f*sm(RR-80,RR-10,d);float q=(1-.52f*sh)*(1-ao)*(1.03f-.10f*(X*.4f+Y*.5f)/RR);C fc={flo.r*kk*q,flo.g*kk*q*(1-.02f*sh),flo.b*kk*q*(1-.05f*sh)};c=mx(c,fc,in);}
  {float e2=d-RR,w=15;if(fabsf(e2)<w+1){float t=cl(e2/w,-1,1),nz=sqrtf(1-t*t),nx=X/d*t,ny=Y/d*t;float a=cl(w-fabsf(e2)+.5f,0,1);float rx=2*nz*nx,ry=2*nz*ny,rz=2*nz*nz-1;C v=env(rx,ry,rz);float bz=.96f+.05f*vn(atan2f(Y,X)*220,e2*1.4f);C o={br.r*(v.r*1.25f+.10f)*bz,br.g*(v.g*1.25f+.10f)*bz,br.b*(v.b*1.25f+.08f)*bz};c=mx(c,o,a);}}
  float*o=st[y][x];o[0]=c.r;o[1]=c.g;o[2]=c.b;float tx=vn(x*.7f,y*.7f);barrel(o,X,fabsf(Y),0,tx);barrel(o,Y,fabsf(X),1,tx);}}
/* distanza (negativa dentro) dalla ganascia: X attraverso, s lungo l'asse dal centro */
static inline float jaw(float X,float s,float D){float ax=fabsf(X);float dx=ax-(HW-LP),dy=D+LP-s;if(dx>0)return dy>0?hypotf(dx,dy)-LP:dx-LP;float q=ax/(HW-LP),q3=q*q*q,F=D+CUP*(1-q3*q),dF=4*CUP*q3/(HW-LP);float d=(F-s)/sqrtf(1+dF*dF);if(dy>0){float l=hypotf(dx,dy)-LP;if(l<d)d=l;}return d;}
static const float HD=86;/* spessore della testa */
static void rams(const float*D,const float*sk,C hv,C hh){
 #pragma omp parallel for
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){float X0=x+.5f-CX,Y0=y+.5f-CY;for(int a=1;a>=0;a--){float X=(a?Y0:X0)-sk[a*2],S=a?X0-0:Y0;float s=fabsf(S)+sk[a*2+1]*0;if(fabsf(X)>HW+1||s>RR+24+2)continue;float d0=D[a];if(s<d0-1)continue;
  float d=jaw(X,s,d0);float al=cl(.5f-d,0,1)*cl(RR+22-s,0,1);if(al<=0)continue;float*f=fb[y][x];C c;float body=s-(d0+HD);C g=(C){gl[y>>2][x>>2][0],gl[y>>2][x>>2][1],gl[y>>2][x>>2][2]};
  if(body>0){/* stelo cromato */float w=126;float t=X/w;float a2=cl(w-fabsf(X)+.5f,0,1)*al;C e=cylenv(t,s);float br=.96f+.07f*vn(X*1.9f,s*.03f);float sh=mix(.45f,1,sm(0,26,body))*mix(.55f,1,sm(0,40,RR+22-s));e.r=e.r*br*sh*.86f+g.r*.10f;e.g=e.g*br*sh*.87f+g.g*.10f;e.b=e.b*br*sh*.90f+g.b*.10f;px(f,e,a2);continue;}
  /* testa: metallo anodizzato, bordo smussato, imbottitura chiara nella conca */
  C h=a?hh:hv;float t=X/HW;float b=cl(1+d/11.f,0,1);/* 0 interno .. 1 bordo */float e=1.2f;float gx=(jaw(X+e,s,d0)-jaw(X-e,s,d0))/(2*e),gs=(jaw(X,s+e,d0)-jaw(X,s-e,d0))/(2*e)*(S<0?-1:1);float nx=a?gs:gx,ny=a?gx:gs;float bb=b*b*.80f;float cyl=t*.80f*(1-b);nx=nx*bb+(a?0:cyl);ny=ny*bb+(a?cyl:0);float nz=sqrtf(fmaxf(.05f,1-nx*nx-ny*ny));
  float rx=2*nz*nx,ry=2*nz*ny,rz=2*nz*nz-1;C v=env(rx,ry,rz);float lam=.42f+.62f*cl(-.40f*nx-.58f*ny+.70f*nz,0,1);float ce=cylenv(t*.985f,s).r;float fr=.06f+.5f*powf(1-nz,3);
  c=(C){h.r*(lam+.30f*ce)+fr*v.r*.8f+g.r*.12f*b,h.g*(lam+.30f*ce)+fr*v.g*.8f+g.g*.12f*b,h.b*(lam+.30f*ce)+fr*v.b*.8f+g.b*.12f*b};
  float gr=fabsf(s-(d0+HD-15));if(fabsf(X)<HW&&gr<3.5f){float k=sm(3.5f,1.5f,gr);C k1={.05f,.05f,.055f};c=mx(c,k1,k*.75f);}if(s-(d0+HD)>-3)c=mx(c,(C){h.r*.35f,h.g*.35f,h.b*.35f},.6f);
  if(d>-17&&s<d0+CUP+20&&(fabsf(X)<HW-LP||(s<d0+LP&&(d0+LP-s)>(fabsf(X)-(HW-LP))*.9f))){float k=sm(-17,-15,d);C pad={.80f*lam*1.1f+fr*v.r*.4f,.78f*lam*1.1f+fr*v.g*.4f,.74f*lam*1.1f+fr*v.b*.4f};pad.r*=mix(.74f,1,sm(-15.5f,-11,d));pad.g*=mix(.74f,1,sm(-15.5f,-11,d));pad.b*=mix(.74f,1,sm(-15.5f,-11,d));pad.r+=g.r*.25f;pad.g+=g.g*.25f;pad.b+=g.b*.25f;c=mx(c,pad,k);}
  px(f,c,al);}}}
static void splat(float (*buf)[HX][3],float x,float y,float a,float b,float an,C c,float k,float lo,float hi){x*=.5f;y*=.5f;a*=.5f;b*=.5f;float m=fmaxf(a,b)*hi+1;int x0=cl(x-m,0,HX-1),x1=cl(x+m+1,0,HX-1),y0=cl(y-m,0,HYY-1),y1=cl(y+m+1,0,HYY-1);float co=cosf(an),s=sinf(an);for(int j=y0;j<=y1;j++)for(int i=x0;i<=x1;i++){float dx=i+.5f-x,dy=j+.5f-y,u=(dx*co+dy*s)/b,v=(-dx*s+dy*co)/a,d=sqrtf(u*u+v*v);float w=sm(hi,lo,d)*k;if(w<=0)continue;buf[j][i][0]+=c.r*w;buf[j][i][1]+=c.g*w;buf[j][i][2]+=c.b*w;}}
static void blurq(int r){for(int k=0;k<2;k++){for(int y=0;y<480;y++)for(int c=0;c<3;c++){float a=0;for(int x=-r;x<=r;x++)a+=gl[y][x<0?0:x][c];for(int x=0;x<270;x++){tm_[y][x][c]=a/(2*r+1);a+=gl[y][x+r+1>269?269:x+r+1][c]-gl[y][x-r<0?0:x-r][c];}}
  for(int x=0;x<270;x++)for(int c=0;c<3;c++){float a=0;for(int y=-r;y<=r;y++)a+=tm_[y<0?0:y][x][c];for(int y=0;y<480;y++){gl[y][x][c]=a/(2*r+1);a+=tm_[y+r+1>479?479:y+r+1][x][c]-tm_[y-r<0?0:y-r][x][c];}}}}
static inline C sh(float (*b)[HX][3],float x,float y){x=cl(x*.5f-.5f,0,HX-1.01f);y=cl(y*.5f-.5f,0,HYY-1.01f);int i=x,j=y;float u=x-i,v=y-j;C c;float*o=&c.r;for(int k=0;k<3;k++)o[k]=(b[j][i][k]*(1-u)+b[j][i+1][k]*u)*(1-v)+(b[j+1][i][k]*(1-u)+b[j+1][i+1][k]*u)*v;return c;}
static void ball(const float*q){WIN=.10f;float x0=q[0],y0=q[1],a=q[2],b=q[3],an=q[4];if(a<1)return;C c=pal[(int)q[5]];float co=cosf(an),s=sinf(an);float m=fmaxf(a,b)+1.5f,mn=fminf(a,b);float asp=sqrtf(a*b);
 for(int y=cl(y0-m,0,H);y<cl(y0+m+1,0,H);y++)for(int x=cl(x0-m,0,W);x<cl(x0+m+1,0,W);x++){float dx=x+.5f-x0,dy=y+.5f-y0,u=(dx*co+dy*s)/b,v=(-dx*s+dy*co)/a,r2=u*u+v*v;float d=sqrtf(r2);float gg=hypotf(u/b,v/a)/(d+1e-6f);float al=cl((1-d)/gg+.5f,0,1);if(al<=0)continue;if(d>1){u/=d;v/=d;r2=1;}float nz=sqrtf(1-r2);
  /* normale dell'ellissoide */float nu=u/b,nv=v/a,nw=nz/asp,l=1/sqrtf(nu*nu+nv*nv+nw*nw+1e-12f);nu*=l;nv*=l;nw*=l;float nx=nu*co-nv*s,ny=nu*s+nv*co;
  float ndl=-.46f*nx-.62f*ny+.63f*nw;float th=nz;/* spessore */C S=sh(dep,x+.5f-asp*.10f,y+.5f-asp*.15f);
  float dif=.40f+.60f*powf(cl(.5f+.5f*ndl,0,1),1.35f);float tr=cl(.52f*nx+.70f*ny,0,1);tr=tr*tr*(1-.35f*nz)*.95f;/* luce che attraversa e si raccoglie sotto */
  float ex=.72f+.62f*th;C k={powf(c.r,ex),powf(c.g,ex),powf(c.b,ex)};float in=.90f*dif+.95f*tr-.05f;C o={k.r*in,k.g*in,k.b*in};
  float rim=powf(1-nw,2.4f);C G={gl[y>>2][x>>2][0],gl[y>>2][x>>2][1],gl[y>>2][x>>2][2]};o.r+=rim*(.10f+.30f*G.r)*(.5f+.5f*c.r);o.g+=rim*(.10f+.30f*G.g)*(.5f+.5f*c.g);o.b+=rim*(.10f+.30f*G.b)*(.5f+.5f*c.b);
  /* bordo in basso appoggiato: leggera occlusione */float oc=1-.30f*rim*sm(-.2f,.9f,-(-.4f*nx-.6f*ny));o.r*=oc;o.g*=oc;o.b*=oc;(void)S;
  float rx=2*nw*nx,ry=2*nw*ny,rz=2*nw*nw-1;C e=env(rx,ry,rz);float F=.045f+.955f*powf(1-nw,5)*.55f;float w=F+.03f;o.r+=e.r*w*1.6f;o.g+=e.g*w*1.6f;o.b+=e.b*w*1.6f;
  float hl=1.0f;if(mn<9)hl=.8f;{float hu=(nx+.30f)*.8f-(ny+.36f)*.6f,hv=(nx+.30f)*.6f+(ny+.36f)*.8f,ww=1.3f/mn+.018f;float qx=cl(fabsf(hu)-.085f,0,1),qy=cl(fabsf(hv)-.045f,0,1);float t=1-sm(.045f-ww,.045f+ww,hypotf(qx,qy));t*=(.80f-.9f*hv)*hl;if(t>.95f)t=.95f;o.r+=(1.25f-o.r)*t;o.g+=(1.24f-o.g)*t;o.b+=(1.22f-o.b)*t;}
  px(fb[y][x],o,al);}}
/* b: n*8 (x,y,semiasse perp, semiasse lungo ang, ang, colore..), D: facce, sk: vibrazione */
void render(uint8_t*o,const float*b,int n,const float*D,const float*sk){init();memcpy(fb,st,sizeof fb);memset(dep,0,sizeof dep);memset(cau,0,sizeof cau);memset(gl,0,sizeof gl);
 for(int i=0;i<n;i++){const float*q=b+i*8;if(q[2]<1)continue;C c=pal[(int)q[5]];float r=sqrtf(q[2]*q[3]);C ab={1.05f-.75f*c.r,1.05f-.75f*c.g,1.05f-.75f*c.b};splat(dep,q[0]+r*.30f,q[1]+r*.42f,q[2],q[3],q[4],ab,.95f,.62f,1.20f);splat(dep,q[0]+r*.06f,q[1]+r*.09f,q[2],q[3],q[4],(C){1,1,1},.35f,.80f,1.12f);C cc={c.r*.9f+.05f,c.g*.9f+.05f,c.b*.9f+.05f};splat(cau,q[0]+r*.62f,q[1]+r*.86f,q[2]*.46f,q[3]*.46f,q[4],cc,.50f,.0f,1.15f);
  int x0=cl((q[0]-r)/4,0,269),x1=cl((q[0]+r)/4,0,269),y0=cl((q[1]-r)/4,0,479),y1=cl((q[1]+r)/4,0,479);for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++)if(hypotf(x*4+2-q[0],y*4+2-q[1])<r){gl[y][x][0]=c.r;gl[y][x][1]=c.g;gl[y][x][2]=c.b;}}
 blurq(5);
 /* ombre su piatto */
 for(int y=(int)(CY-RR);y<(int)(CY+RR);y++)for(int x=(int)(CX-RR);x<(int)(CX+RR);x++){float X=x+.5f-CX,Y=y+.5f-CY,d=hypotf(X,Y);if(d>RR-14)continue;float*f=fb[y][x];C s=sh(dep,x+.5f,y+.5f),k=sh(cau,x+.5f,y+.5f);float rs=0;for(int a=0;a<2;a++){float U=(a?Y-34:X-24),V=(a?X-24:Y-34);float q=sm(HW+24,HW-22,fabsf(U))*sm(D[a]-26,D[a]+22,fabsf(V));if(q>rs)rs=q;}rs=1-.60f*rs;f[0]=f[0]*expf(-s.r)*rs+k.r*.42f*(1-.6f*(1-rs))+gl[y>>2][x>>2][0]*.03f;f[1]=f[1]*expf(-s.g)*rs+k.g*.42f*(1-.6f*(1-rs))+gl[y>>2][x>>2][1]*.03f;f[2]=f[2]*expf(-s.b)*rs+k.b*.42f*(1-.6f*(1-rs))+gl[y>>2][x>>2][2]*.03f;}
 for(int i=0;i<n;i++)ball(b+i*8);
 WIN=1;rams(D,sk,hx(0x24455F),hx(0x24455F));
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){float di=((hs(x,y)>>8&255)/255.f-.5f)*1.6f;for(int c=0;c<3;c++){float v=fb[y][x][c]*1.02f;if(v>.62f)v=.62f+.38f*(1-expf(-(v-.62f)/.38f));o[(y*W+x)*3+c]=cl(lut[(int)(cl(v,0,1)*4096)]+di+.5f,0,255);}}}
