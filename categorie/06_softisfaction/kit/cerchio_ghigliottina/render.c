/* biglie di vetro con la spirale dentro, tre lame d'acciaio in un telaio di noce, muro verde petrolio, fondo di betulla */
#define CX 540.f
#define CY 1120.f
#define RR 440.f
#include "../cerchio_base/rb.h"
#define NC 14
#define UP 666.f
#define HW 23.f
#define TAP 84.f
#define BL 178.f
#define BHW 36.f
#define BH 124.f
static const float XL[3]={CX-234,CX,CX+234};static int ini;
static C VA[7],VB[7],TI[7];
static float ass(float X,float Y){/* sagoma lama+blocco, Y=0 al filo */X=fabsf(X);float d1;{float h=Y>-TAP?HW*cl(-Y/TAP,0,1):HW;float a=(X-h)*(Y>-TAP?.984f:1);d1=fmaxf(a,fmaxf(Y,-BL-4-Y));}
 float cy=-BL-BH*.5f+14,hy=BH*.5f-14-10;float qx=X-(BHW-10),qy=fabsf(Y-cy-0)-hy;float d2=(qx>0&&qy>0?hypotf(qx,qy):fmaxf(qx,qy))-10;return fminf(d1,d2);}
void init(){if(ini)return;ini=1;initlut();
 int a[7]={0xFFB21E,0x1E63FF,0x10B8C4,0x18B45A,0x8A3CF0,0xE8265A,0xF2F4F8},b[7]={0xFFE9A8,0xF4F8FF,0xF6FFFF,0xE9FFD8,0xFFB3EC,0xFFE8E0,0x2FA8FF},t[7]={0xFFE3A6,0xCFE2FF,0xC8F3F2,0xCDF3D6,0xE2D0FF,0xFFD0D8,0xF1F6FA};for(int i=0;i<7;i++){VA[i]=hx(a[i]);VB[i]=hx(b[i]);TI[i]=hx(t[i]);}
 C wall=hx(0x2C6460),w1=hx(0x4A2A17),w2=hx(0x9A6338),b1=hx(0xCDA878),b2=hx(0xEFD9B4),br=hx(0xE2AE4C);
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){float X=x+.5f-CX,Y=y+.5f-CY,d=hypotf(X,Y);C c;float n=fbm(x*.005f,y*.005f,5);{float ra=x*.7f+y*.7f,rb=-x*.7f+y*.7f;float f2=fbm(ra*.04f+7,rb*.10f,4),e=(fbm(ra*.04f+7.2f,rb*.10f+.4f,4)-f2)*.45f+(fbm(rb*.4f,ra*.4f+.5f,2)-fbm(rb*.4f,ra*.4f,2))*.10f;float k=.84f+.32f*n+e*.9f;float vg=1-.38f*powf(hypotf((x-480)/800.f,(y-760)/1300.f),2);float lit=1.10f-.20f*(X*.5f+Y*.6f)/960;c=mul(wall,k*vg*lit*1.05f);}
  /* ombre del telaio e del disco sul muro */{float s=sm(RR+52,RR-4,hypotf(X-26,Y-38));float q=shad(x-26,y-38,28,322,84,1650,24);if(q>s)s=q;q=shad(x-26,y-38,996,322,1052,1650,24);if(q>s)s=q;q=shad(x-24,y-34,18,322,1062,366,22);if(q>s)s=q;q=shad(x-26,y-38,10,1584,1070,1650,24);if(q>s)s=q;s*=.62f;c=mul(c,1-s);}
  float k,al;
  al=slab(x+.5f,y+.5f,28,340,84,1610,7,9,&k);if(al>0){float sh2=1-.45f*shad(x-10,y-16,18,322,1062,366,18);c=mx(c,mul(wood(y,x+300,w1,w2,3),k*1.12f*sh2),al);}
  al=slab(x+.5f,y+.5f,996,340,1052,1610,7,9,&k);if(al>0){float sh2=1-.45f*shad(x-10,y-16,18,322,1062,366,18);c=mx(c,mul(wood(y+900,x-300,w1,w2,5),k*1.0f*sh2),al);}
  al=slab(x+.5f,y+.5f,14,318,1066,368,8,10,&k);if(al>0)c=mx(c,mul(wood(x,y,w1,w2,1),k*1.18f),al);
  al=slab(x+.5f,y+.5f,8,1584,1072,1650,10,12,&k);if(al>0)c=mx(c,mul(wood(x+700,y,w1,w2,8),k*1.02f),al);
  /* bulloni d'ottone */{float bx[8]={56,1024,56,1024,300,780,300,780},by[8]={343,343,1617,1617,1617,1617,-99,-99};for(int i=0;i<6;i++){float ex=x+.5f-bx[i],ey=y+.5f-by[i],r=hypotf(ex,ey);if(r>20)continue;float s=sm(19,10,hypotf(ex-3,ey-5));c=mul(c,1-.45f*s*(r>11.5f));float a=cl(12-r,0,1);if(a>0){float nx=ex/13,ny=ey/13,nz=sqrtf(fmaxf(.05f,1-nx*nx-ny*ny));C v=env(2*nz*nx,2*nz*ny,2*nz*nz-1);float g=fabsf(ex*.8f+ey*.6f)<1.6f?.35f:1;c=mx(c,(C){br.r*(v.r*1.1f+.1f)*g,br.g*(v.g*1.1f+.1f)*g,br.b*(v.b*1.1f+.1f)*g},a);}}}
  float in=cl(RR-d+.5f,0,1);if(in>0){int pl=(int)floorf((x+1000)/86.f);float px_=(x+1000)-pl*86.f;C f=wood(y+pl*431,x+pl*57,b1,b2,pl+11);f=mul(f,.95f+.09f*((hs(pl,3)&255)/255.f));f=mul(f,1-.42f*sm(1.7f,.4f,fminf(px_,86-px_)));
   float sh_=sm(RR-46,RR+2,hypotf(X+18,Y+26)+13),ao=.16f*sm(RR-80,RR-10,d);float q=(1-.56f*sh_)*(1-ao)*(1.06f-.12f*(X*.4f+Y*.5f)/RR);f=(C){f.r*q,f.g*q*(1-.02f*sh_),f.b*q*(1-.05f*sh_)};
   for(int i=0;i<3;i++){float e=x+.5f-XL[i],ae=fabsf(e);if(ae<16){float g=sm(6.2f,5.0f,ae);float m=sm(12.6f,11.6f,ae)*(1-g);float lx=e<0?1.25f:.80f;C bm=mul(br,.62f*lx*(.85f+.25f*vn(x*1.3f,y*.11f))*(1-.45f*sh_));f=mul(f,1-.35f*sm(16,12,ae)*(e>0));f=mx(f,bm,m);C dk={.018f,.014f,.012f};dk=mul(dk,1+2.2f*sm(1,6,e));f=mx(f,dk,g);}}
   c=mx(c,f,in);}
  {float e2=d-RR,w=15;if(fabsf(e2)<w+1){float t=cl(e2/w,-1,1),nz=sqrtf(1-t*t),nx=X/d*t,ny=Y/d*t;float a=cl(w-fabsf(e2)+.5f,0,1);C v=env(2*nz*nx,2*nz*ny,2*nz*nz-1);float bz=.96f+.05f*vn(atan2f(Y,X)*220,e2*1.4f);C o={br.r*(v.r*1.25f+.10f)*bz,br.g*(v.g*1.25f+.10f)*bz,br.b*(v.b*1.25f+.08f)*bz};c=mx(c,o,a);}}
  float*o=st[y][x];o[0]=c.r;o[1]=c.g;o[2]=c.b;}}
static void rotinv(const float*q,const float*v,float*o){/* mondo -> biglia */float w=q[0],x=-q[1],y=-q[2],z=-q[3];float tx=2*(y*v[2]-z*v[1]),ty=2*(z*v[0]-x*v[2]),tz=2*(x*v[1]-y*v[0]);o[0]=v[0]+w*tx+y*tz-z*ty;o[1]=v[1]+w*ty+z*tx-x*tz;o[2]=v[2]+w*tz+x*ty-y*tx;}
static void ball(const float*q){float x0=q[0],y0=q[1],R=q[2];if(R<1)return;int k=q[3],gold=q[11]>.5f;C va=VA[k],vb=VB[k],ti=TI[k];float nxc=q[8],nyc=q[9],clp=q[10];int cut=clp<90;int N=R>50?26:R>30?18:13;WIN=1;
 float iR=1/R;for(int y=cl(y0-R-1,0,H);y<cl(y0+R+2,0,H);y++)for(int x=cl(x0-R-1,0,W);x<cl(x0+R+2,0,W);x++){float dx=x+.5f-x0,dy=y+.5f-y0,r=hypotf(dx,dy);float al=cl(R-r+.5f,0,1);if(al<=0)continue;float face=0;if(cut){float g=dx*nxc+dy*nyc+clp;al*=cl(g+.5f,0,1);if(al<=0)continue;face=1-cl(g/(R*.10f+2.5f),0,1);}
  float u=dx*iR,v=dy*iR,r2=u*u+v*v;if(r2>.9999f){float s=sqrtf(.9999f/r2);u*=s;v*=s;r2=.9999f;}float nz=sqrtf(1-r2);
  /* rifrazione */const float et=1/1.5f;float c1=nz,c2=sqrtf(1-et*et*(1-c1*c1)),kk=et*c1-c2;float D[3]={kk*u,kk*v,-et+kk*nz};float P[3]={u,v,nz};float pd=P[0]*D[0]+P[1]*D[1]+P[2]*D[2],T=-2*pd;float E[3]={u+D[0]*T,v+D[1]*T,nz+D[2]*T};
  /* legno visto attraverso, capovolto e schiarito */float lx=x0+E[0]*R*1.12f,ly=y0+E[1]*R*1.12f;C bg=sh(cau,lx,ly);float focus=.80f+.50f*cl(.5f+.55f*(E[0]*.45f+E[1]*.62f),0,1);float ab=.55f+.45f*T*.5f;C o={bg.r*mix(1,ti.r,ab)*focus,bg.g*mix(1,ti.g,ab)*focus,bg.b*mix(1,ti.b,ab)*focus};
  /* vene colorate a spirale */float p[3],dd[3];rotinv(q+4,P,p);rotinv(q+4,D,dd);float tr=1;C ac={0,0,0};float dt=T/N;float jit=.25f+.5f*((hs(x,y)&255)/255.f);if(R<30)jit=.5f;
  for(int i=0;i<N&&tr>.03f;i++){float t=(i+.2f+.6f*jit)*dt;float a=p[0]+dd[0]*t,b=p[1]+dd[1]*t,c=p[2]+dd[2]*t;float rh=a*a+b*b;if(rh>.52f||fabsf(c)>.86f)continue;float an=(gold?3.3f:2.5f)*c;float cs=cosf(an),sn=sinf(an);float X=a*cs+b*sn,Y=-a*sn+b*cs;float lim=sm(.52f,.42f,rh)*sm(.86f,.74f,fabsf(c));
   float d1=fabsf(X),d2=fabsf(X*.5f+Y*.866f),d3=fabsf(X*.5f-Y*.866f);float th=.055f;float dm=d1;int w=0;if(d2<dm){dm=d2;w=1;}if(d3<dm){dm=d3;w=2;}float de=sm(th+.045f,th*.5f,dm)*lim;if(gold){float sp=vn(a*17+9,b*17+c*13);de=fmaxf(de*.95f,.75f*sm(.86f,.94f,sp)*lim);}
   if(de<=.01f)continue;float A_=1-powf(1-de*.93f,dt*13);float wx=P[0]+D[0]*t,wy=P[1]+D[1]*t,wz=P[2]+D[2]*t;float li=.62f+.55f*cl(.35f+(-.46f*wx-.62f*wy+.50f*wz),0,1.2f);C cc=w==1?vb:w==2&&!gold?mx(va,vb,.18f):va;if(gold){float g=vn(a*23,b*23+c*19);li*=.72f+.75f*g*g*1.6f;}ac.r+=cc.r*li*A_*tr;ac.g+=cc.g*li*A_*tr;ac.b+=cc.b*li*A_*tr;tr*=1-A_;}
  o.r=o.r*tr+ac.r;o.g=o.g*tr+ac.g;o.b=o.b*tr+ac.b;
  /* bordo: spessore del vetro, luce raccolta in basso a destra */float rim=1-nz;float ed=sm(.70f,1.0f,r2);float lo=cl(.55f*u+.74f*v,0,1);o=mul(o,1-.42f*ed*(1-.6f*lo));float cres=powf(cl(r2,0,1),5)*lo*lo*1.15f;o.r+=cres*ti.r*.85f;o.g+=cres*ti.g*.85f;o.b+=cres*ti.b*.85f;
  float n0=u,n1=v,n2=nz;if(face>0){float f2=face*face;n0=mix(u,nxc*-.9f,f2);n1=mix(v,nyc*-.9f,f2);float l=1/sqrtf(n0*n0+n1*n1+n2*n2);n0*=l;n1*=l;n2*=l;o=mx(o,(C){.85f+.1f*ti.r,.9f,.92f},.35f*f2);}
  float rx=2*n2*n0,ry=2*n2*n1,rz=2*n2*n2-1;C e=env(rx,ry,rz);C G=glq(x+rx*30,y+ry*30);float F=.04f+.96f*powf(1-n2,5);float up=sm(-.25f,.15f,rz);e=mx((C){G.r*.8f,G.g*.8f,G.b*.8f},e,up);F=fminf(F*.75f+.012f,.6f);o.r=o.r*(1-F)+e.r*F;o.g=o.g*(1-F)+e.g*F;o.b=o.b*(1-F)+e.b*F;
  /* finestra riflessa */{float hu=(n0+.30f)*.8f-(n1+.38f)*.6f,hv=(n0+.30f)*.6f+(n1+.38f)*.8f,ww=1.4f*iR+.012f;float qx=fabsf(hu),qy=fabsf(hv);float t=(1-sm(.115f-ww,.115f+ww,qx))*(1-sm(.075f-ww,.075f+ww,qy));if(R>34)t*=1-.75f*(1-sm(.004f,.010f+ww*.5f,qx));t*=.93f-1.6f*hv;t=cl(t,0,.96f);o.r+=(1.35f-o.r)*t;o.g+=(1.34f-o.g)*t;o.b+=(1.32f-o.b)*t;}
  (void)rim;px(fb[y][x],o,al);}}
static void shadeblade(int k,float tip,float ox,float oy,float s,float a){int x0=XL[k]+ox-BHW-s-2,x1=XL[k]+ox+BHW+s+2,y0=tip+oy-BL-BH-s,y1=tip+oy+s;for(int y=cl(y0,0,H);y<cl(y1,0,H);y++)for(int x=cl(x0,0,W);x<cl(x1,0,W);x++){float d=ass(x+.5f-XL[k]-ox,y+.5f-tip-oy);float w=sm(s,-s,d)*a;if(w<=0)continue;float*f=fb[y][x];f[0]*=1-w;f[1]*=1-w*.98f;f[2]*=1-w*.95f;}}
static void blade(int k,float tip,float vib){C br=hx(0xE2AE4C),ir=hx(0x3A4048);float xk=XL[k]+vib;
 /* corda e puleggia */{float a0=(tip-UP)/27.f;for(int y=300;y<390;y++)for(int x=xk-34;x<xk+44;x++){float ex=x+.5f-xk,ey=y+.5f-343,r=hypotf(ex,ey);float s=sm(34,24,hypotf(ex-6,ey-9));if(r>27)px(fb[y][x],(C){0,0,0},.45f*s);float a=cl(27.5f-r,0,1);if(a<=0)continue;float an=atan2f(ey,ex)-a0;float q=r>21?sm(21,27,r):r>18?.3f:0;float nx=ex/(r+.01f)*(r>21?(r-24)/3.4f:r<7?r/7:.15f),ny=ey/(r+.01f)*(r>21?(r-24)/3.4f:r<7?r/7:.15f);nx=cl(nx,-.9f,.9f);ny=cl(ny,-.9f,.9f);float nz=sqrtf(fmaxf(.05f,1-nx*nx-ny*ny));C v=env(2*nz*nx,2*nz*ny,2*nz*nz-1);float hole=r>7.5f&&r<18.5f?sm(.30f,.42f,fabsf(sinf(an*1.5f)))*.75f:0;(void)q;C o={br.r*(v.r+.12f),br.g*(v.g+.12f),br.b*(v.b+.12f)};o=mul(o,1-hole);px(fb[y][x],o,a);}
  float yt=tip-BL-BH+16;for(int y=350;y<yt;y++)for(int x=xk-8;x<xk+9;x++){float e=x+.5f-xk;float s=sm(9,2,fabsf(e-5));if(y>372)px(fb[y][x],(C){0,0,0},.28f*s);}
  for(int y=346;y<yt;y++)for(int x=xk-6;x<xk+7;x++){float e=(x+.5f-xk)/5.2f;float a=cl((1-fabsf(e))*5.2f+.5f,0,1);if(a<=0)continue;float t=fmodf(y-tip+4000+e*5,11)/11;float l=(1-e*e)*(.55f+.55f*sinf(t*3.1416f))*(1-.25f*e);C c=mul(hx(0xD8B98A),l);px(fb[y][x],c,a);}}
 for(int y=cl(tip-BL-BH-4,0,H);y<cl(tip+3,0,H);y++)for(int x=xk-BHW-3;x<xk+BHW+4;x++){float X=x+.5f-xk,Y=y+.5f-tip;float d=ass(X,Y);float al=cl(.5f-d,0,1);if(al<=0)continue;C g=glq(x,y),c;
  if(Y>-BL+2){float h=Y>-TAP?HW*(-Y/TAP):HW;float t=cl(X/(h+.01f),-1,1);float brs=.94f+.12f*vn(X*.7f,Y*.045f)+.05f*vn(X*2,Y*.6f);float k;if(Y>-TAP){/* due piani affilati */k=t<0?.98f+.25f*sm(-TAP,0,Y):.34f+.16f*sm(-TAP,-20,Y);k=mix(k,1.25f,sm(1.6f,.6f,fabsf(X))*.6f);}else{float b=sm(.62f,.95f,fabsf(t));k=.60f+.10f*sinf(Y*.021f+tip*.004f)+(t<0?.45f:-.30f)*b;float sw=expf(-powf((Y+136+X*1.2f)/18,2));k+=.35f*sw*(1-b);}
   k*=brs;if(Y<-BL+22)k*=.55f+.45f*sm(-BL+2,-BL+22,Y);c=(C){k*.90f+g.r*.10f,k*.94f+g.g*.10f,k*1.0f+g.b*.10f};if(fabsf(Y+TAP)<1.3f)c=mul(c,1.25f);}
  else{float cy=-BL-BH*.5f+14;float ex=X/BHW,ey=(Y-cy)/(BH*.5f-14);float b=cl(1+d/8.f,0,1);b*=b;float ax=fabsf(X)-(BHW-10),ay=fabsf(Y-cy)-(BH*.5f-24);float nx,ny;if(ax>0&&ay>0){float l=hypotf(ax,ay)+.01f;nx=(X>0?1:-1)*ax/l;ny=(Y>cy?1:-1)*ay/l;}else if(ax>ay){nx=X>0?1:-1;ny=0;}else{nx=0;ny=Y>cy?1:-1;}
   nx=nx*b*.8f+ex*.10f*(1-b);ny=ny*b*.8f+ey*.10f*(1-b);float nz=sqrtf(1-nx*nx-ny*ny);C v=env(2*nz*nx,2*nz*ny,2*nz*nz-1);float gr=.86f+.28f*fbm(x*.0f+X*.35f,Y*.35f,3);float lam=.55f+.75f*cl(-.46f*nx-.62f*ny+.55f*nz,0,1);C bs=ir;float sp=.16f;if(fabsf(Y-cy)<17){bs=br;sp=.75f;lam*=.55f;gr=1;if(fabsf(fabsf(Y-cy)-17)<1.6f)lam*=.45f;}
   c=(C){bs.r*(lam*gr+sp*v.r)+g.r*.05f,bs.g*(lam*gr+sp*v.g)+g.g*.05f,bs.b*(lam*gr+sp*v.b)+g.b*.05f};
   for(int s=-1;s<=1;s+=2){float e1=X-s*22,e2=Y-cy,r=hypotf(e1,e2);if(r<8){float k=r>7?.35f:(.62f-.05f*(e1*.5f+e2*.7f));if(fabsf(e1*.6f-e2*.8f)<1.3f&&r<6)k=.12f;c=(C){k*.9f,k*.85f,k*.75f};}}}
  px(fb[y][x],c,al);}}
/* b: n*NC ; m: meta (tip in 2..4) ; vib: tremolio orizzontale delle 3 lame */
void render(uint8_t*o,const float*b,int n,const float*m,const float*vib){init();memcpy(fb,st,sizeof fb);memset(dep,0,sizeof dep);memset(gl,0,sizeof gl);static float ca2[HYY][HX][3];memset(cau,0,sizeof cau);
 for(int y=0;y<480;y++)for(int x=0;x<270;x++)for(int c=0;c<3;c++)gl[y][x][c]=st[y*4+2][x*4+2][c]*.8f;
 for(int i=0;i<n;i++){const float*q=b+i*NC;C c=TI[(int)q[3]],v=VA[(int)q[3]];float r=q[2],x=q[0],y=q[1];if(q[10]<90){x+=q[8]*(r-q[10])*.5f;y+=q[9]*(r-q[10])*.5f;}float rs=q[10]<90?r*mix(.72f,1,q[10]/(r+2)):r;C ab={.80f-.45f*c.r,.80f-.45f*c.g,.80f-.45f*c.b};splat(dep,x+r*.34f,y+r*.48f,rs,rs,0,ab,1.f,.60f,1.16f);splat(dep,x+r*.05f,y+r*.08f,rs,rs,0,(C){1,1,1},.40f,.82f,1.10f);C cc={c.r*.75f+v.r*.45f,c.g*.75f+v.g*.45f,c.b*.75f+v.b*.45f};splat(cau,x+r*.70f,y+r*.98f,rs*.40f,rs*.40f,0,cc,.75f,.0f,1.2f);splat(cau,x+r*.66f,y+r*.93f,rs*.16f,rs*.16f,0,(C){1,1,.95f},.55f,.0f,1.2f);
  int x0=cl((x-r)/4,0,269),x1=cl((x+r)/4,0,269),y0=cl((y-r)/4,0,479),y1=cl((y+r)/4,0,479);for(int yy=y0;yy<=y1;yy++)for(int xx=x0;xx<=x1;xx++)if(hypotf(xx*4+2-x,yy*4+2-y)<r){gl[yy][xx][0]=v.r*.6f+.2f;gl[yy][xx][1]=v.g*.6f+.2f;gl[yy][xx][2]=v.b*.6f+.2f;}}
 blurq(3);(void)ca2;
 for(int y=(int)(CY-RR);y<(int)(CY+RR);y++)for(int x=(int)(CX-RR);x<(int)(CX+RR);x++){float X=x+.5f-CX,Y=y+.5f-CY;if(X*X+Y*Y>(RR-14)*(RR-14))continue;float*f=fb[y][x];C s=sh(dep,x+.5f,y+.5f),k=sh(cau,x+.5f,y+.5f);f[0]=f[0]*(expf(-s.r)+k.r*.75f)+k.r*.10f;f[1]=f[1]*(expf(-s.g)+k.g*.75f)+k.g*.10f;f[2]=f[2]*(expf(-s.b)+k.b*.75f)+k.b*.10f;}
 for(int k=0;k<3;k++)shadeblade(k,m[2+k],27,38,15,.55f);
 /* fondo a mezza risoluzione, per il vetro */for(int y=0;y<HYY;y++)for(int x=0;x<HX;x++)for(int c=0;c<3;c++)cau[y][x][c]=(fb[y*2][x*2][c]+fb[y*2+1][x*2+1][c])*.5f;
 for(int i=0;i<n;i++)ball(b+i*NC);
 for(int k=0;k<3;k++)shadeblade(k,m[2+k],11,16,7,.38f);for(int k=0;k<3;k++)blade(k,m[2+k],vib[k]);out(o);}
