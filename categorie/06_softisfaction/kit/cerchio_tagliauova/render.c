/* metallo liquido a specchio, piatto smaltato bianco col bordo blu, piastrelle menta, tagliauova rosso con fili d'acciaio */
#define CX 540.f
#define CY 1080.f
#define RR 430.f
#include "../cerchio_base/rb.h"
#define NC 9
#define NW 8
#define GAP 38.f
#define ZX 171.f
#define LEN 610.f
#define HC 2700.f
static const float XH[2]={CX-183,CX+183},YH[2]={CY-RR-34,CY+RR+34},SG[2]={1,-1};static int ini;static float shm[HYY][HX];
static C encol(C base,float k,C v,float F){return (C){base.r*k+v.r*F,base.g*k+v.g*F,base.b*k+v.b*F};}
void init(){if(ini)return;ini=1;initlut();C t1=hx(0x9FD8C6),gr=hx(0xE9E6DC),en=hx(0xF4F1EA),blu=hx(0x1F4FA8),red=hx(0xD8342C);
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){float X=x+.5f-CX,Y=y+.5f-CY,d=hypotf(X,Y);C c;
  {/* piastrelle lucide 120 px, ognuna appena storta */const float P=120;float gx=x+.5f+0,gy=y+.5f+20;int i=floorf(gx/P),j=floorf(gy/P);float u=gx-i*P-P/2,v=gy-j*P-P/2;float h=P/2-3.2f,R=7;float qx=fabsf(u)-h+R,qy=fabsf(v)-h+R;float dd=(qx>0&&qy>0?hypotf(qx,qy):fmaxf(qx,qy))-R;float al=cl(.5f-dd,0,1);float rnd=(hs(i,j)&255)/255.f,r2=(hs(i+50,j)&255)/255.f-.5f,r3=(hs(i,j+50)&255)/255.f-.5f;C tc=mul(t1,.86f+.18f*rnd);float b=cl(1+dd/9,0,1);b*=b;float nx=0,ny=0;if(qx>0&&qy>0){float l=hypotf(qx,qy);nx=(u>0?1:-1)*qx/l;ny=(v>0?1:-1)*qy/l;}else if(qx>qy)nx=u>0?1:-1;else ny=v>0?1:-1;float wx=.035f*(fbm(x*.02f,y*.02f,2)-.5f)+r2*.05f,wy=.035f*(fbm(x*.02f+9,y*.02f,2)-.5f)+r3*.05f;nx=nx*b*.75f+wx;ny=ny*b*.75f+wy;float nz=sqrtf(1-nx*nx-ny*ny);float lit=.80f+.55f*(-.46f*nx-.62f*ny)+.0f;/* riflesso largo della finestra sulla smaltatura */float gu=(x-330)*.0021f+nx*2.6f,gv=(y-330)*.0021f+ny*2.6f;float g=expf(-(gu*gu+gv*gv)*1.7f);c=(C){tc.r*lit+.20f*g,tc.g*lit+.20f*g,tc.b*lit+.19f*g};C jo=mul(gr,.62f+.10f*vn(x*.6f,y*.6f));c=mx(jo,c,al);float vg=1.04f-.34f*powf(hypotf((x-460)/820.f,(y-720)/1300.f),2);c=mul(c,vg);}
  {float s=sm(RR+66,RR+2,hypotf(X-28,Y-42))*.60f;for(int h=0;h<2;h++){float q=.6f*shad(x-22,y-32,XH[h]-200,YH[h]-26,XH[h]+200,YH[h]+26,20);if(q>s)s=q;}c.r*=1-s;c.g*=1-s*.97f;c.b*=1-s*.93f;}
  float in=cl(RR+14-d,0,1);if(in>0){float n=fbm(x*.01f,y*.01f,3);float sh_=sm(RR-60,RR+2,hypotf(X+18,Y+27)+16),ao=.12f*sm(RR-90,RR-12,d);float k=(1.0f-.10f*(X*.4f+Y*.5f)/RR)*(1-.44f*sh_)*(1-ao)*(.985f+.03f*n);float gx=(x-420)*.0033f,gy=(y-820)*.0033f;float g=.10f*expf(-(gx*gx+gy*gy)*2);C f={en.r*k*.90f+g,en.g*k*.90f+g,en.b*k*.91f+g};
   /* scanalature dove battono i fili */for(int h=0;h<2;h++){float u=x+.5f-XH[h],v=(y+.5f-YH[h])*SG[h];float e=0,li=0;if(v<LEN+4&&fabsf(u)<ZX+7){for(int w=0;w<NW;w++){float q=u-(w-(NW-1)*.5f)*GAP;float a=sm(3.4f,2.0f,fabsf(q))*sm(LEN+2,LEN-4,v);e=fmaxf(e,a*(q<0?1:.55f));li=fmaxf(li,sm(1.6f,.4f,fabsf(q-3.6f))*sm(LEN+2,LEN-4,v));}for(int s=-1;s<=1;s+=2){float q=u-s*ZX;float a=sm(9,7,fabsf(q))*sm(LEN+9,LEN+7,v);e=fmaxf(e,.55f*a*(q<0?1:.6f));}float q=v-LEN;float a=sm(9,7,fabsf(q))*sm(ZX+9,ZX+7,fabsf(u));e=fmaxf(e,.55f*a);}f=mul(f,1-.34f*e);f.r+=li*.05f*f.r;f.g+=li*.05f*f.g;f.b+=li*.05f*f.b;}
   c=mx(c,f,in);}
  {/* bordo smaltato blu */float e2=d-RR-2,w=17;if(fabsf(e2)<w+1){float t=cl(e2/w,-1,1),nz=sqrtf(1-t*t),nx=X/d*t,ny=Y/d*t;float a=cl(w-fabsf(e2)+.5f,0,1);C v=env(2*nz*nx,2*nz*ny,2*nz*nz-1);float lam=.42f+.75f*cl(-.46f*nx-.62f*ny+.62f*nz,0,1);float F=.05f+.6f*powf(1-nz,3);C o=encol(blu,lam,v,F*.9f+.03f);c=mx(c,o,a);}}
  /* base del perno: blocchetto rosso e cilindro */
  for(int h=0;h<2;h++){float k;float al=slab(x+.5f,y+.5f,XH[h]-206,YH[h]-25,XH[h]+206,YH[h]+25,12,13,&k);if(al>0){float g=.14f*expf(-powf((y-YH[h]+13)/5,2));C o=mul(red,k*.95f);o.r+=g;o.g+=g;o.b+=g;c=mx(c,o,al);}}
  float*o=st[y][x];o[0]=c.r;o[1]=c.g;o[2]=c.b;}}
static void drop(const float*q){float x0=q[0],y0=q[1],a=q[2],b=q[3],an=q[4];C t={q[5],q[6],q[7]};if(a<1||b<1)return;float co=cosf(an),s=sinf(an),m=fmaxf(a,b)+1.5f,R=sqrtf(a*b),mn=fminf(a,b);float iz=1/fmaxf(mn,R*.7f);
 for(int y=cl(y0-m,0,H);y<cl(y0+m+1,0,H);y++)for(int x=cl(x0-m,0,W);x<cl(x0+m+1,0,W);x++){float dx=x+.5f-x0,dy=y+.5f-y0,u=(dx*co+dy*s)/b,v=(-dx*s+dy*co)/a,r2=u*u+v*v,d=sqrtf(r2);float gg=hypotf(u/b,v/a)/(d+1e-6f);float al=cl((1-d)/gg+.5f,0,1);if(al<=0)continue;if(d>.999f){u*=.999f/d;v*=.999f/d;r2=.998f;}float nz=sqrtf(1-r2);
  float nu=u/b,nv=v/a,nw=nz*iz,l=1/sqrtf(nu*nu+nv*nv+nw*nw);nu*=l;nv*=l;nw*=l;float nx=nu*co-nv*s,ny=nu*s+nv*co;float rx=2*nw*nx,ry=2*nw*ny,rz=2*nw*nw-1;
  /* stanza sopra, piatto e vicine sotto */
  C up;{float h=cl(rz,0,1);float g=.20f+.95f*powf(h,1.15f);float t2=.5f+.5f*(rx*.45f+ry*.62f);g*=1.30f-.78f*t2;up=(C){g*.98f,g,g*1.05f};float hz=expf(-powf((rz-.20f)/.15f,2));up=mul(up,1-.80f*hz);/* finestra */float U=(rx+.50f)*.8f-(ry+.62f)*.6f,V=(rx+.50f)*.6f+(ry+.62f)*.8f;float w=.02f+1.6f/R;float k=(1-sm(.24f-w,.24f+w,fabsf(U)))*(1-sm(.15f-w,.15f+w,fabsf(V)));k*=1-.8f*(1-sm(.006f,.016f+w*.3f,fabsf(U)))*(R>30);up=mx(up,(C){2.6f,2.55f,2.45f},k);U=(rx-.70f)*.86f+(ry-.34f)*.5f;V=-(rx-.70f)*.5f+(ry-.34f)*.86f;k=(1-sm(.03f,.09f,fabsf(U)))*(1-sm(.26f,.42f,fabsf(V)));up=mx(up,(C){1.3f,1.36f,1.5f},k*.8f);}
  C dn;{float hgt=R*(1+nw)*.9f;float tt=hgt/fmaxf(.10f,-rz);float px_=x+rx*tt,py=y+ry*tt;float dd=hypotf(px_-CX,py-CY);dn=glq(px_,py);float ct=sm(.0f,.35f,-rz);dn=mul(dn,.55f+.45f*ct);if(dd>RR+150)dn=mul(dn,.8f);float k=sm(-.55f,-1.f,rz);dn=mul(dn,1.10f-.55f*k);}
  C e=mx(dn,up,sm(-.10f,.08f,rz));float F=.90f+.10f*powf(1-nw,5);float wt=.55f*powf(1-nw,4);C tn={mix(t.r,1,wt),mix(t.g,1,wt),mix(t.b,1,wt)};C o={e.r*F*tn.r,e.g*F*tn.g,e.b*F*tn.b};o.r+=t.r*.03f;o.g+=t.g*.03f;o.b+=t.b*.03f;px(fb[y][x],o,al);}}
/* tratto prospettico con larghezza variabile. kind 0 filo 1 barra rossa */
static void bar(float ax,float ay,float wa,float bx,float by,float wb,int kind){float vx=bx-ax,vy=by-ay,L2=vx*vx+vy*vy+1e-4f,L=sqrtf(L2),m=fmaxf(wa,wb)+2;C red=hx(0xD8342C);for(int y=cl(fminf(ay,by)-m,0,H);y<cl(fmaxf(ay,by)+m+1,0,H);y++)for(int x=cl(fminf(ax,bx)-m,0,W);x<cl(fmaxf(ax,bx)+m+1,0,W);x++){float qx=x+.5f-ax,qy=y+.5f-ay;float t=cl((qx*vx+qy*vy)/L2,0,1);float w=mix(wa,wb,t);float ex=qx-vx*t,ey=qy-vy*t,d=hypotf(ex,ey);float al=cl(w-d+.5f,0,1);if(al<=0)continue;float nx,ny;if(d>.01f){nx=ex/w;ny=ey/w;}else nx=ny=0;float n2=nx*nx+ny*ny;if(n2>.98f){float q=sqrtf(.98f/n2);nx*=q;ny*=q;n2=.98f;}float nz=sqrtf(1-n2);C v=env(2*nz*nx,2*nz*ny,2*nz*nz-1);C o;if(kind){float lam=.38f+.80f*cl(-.46f*nx-.62f*ny+.62f*nz,0,1);float F=.04f+.5f*powf(1-nz,3);o=encol(red,lam,v,F);float hl=expf(-powf((nx*.6f+ny*.8f+.52f)/.13f,2));o.r+=.45f*hl;o.g+=.42f*hl;o.b+=.40f*hl;}else{float k=.30f+.9f*expf(-powf((nx*.6f+ny*.8f+.35f)/.35f,2))-.18f*(nx*.6f+ny*.8f);o=(C){k*.95f,k*.98f,k*1.04f};}(void)L;px(fb[y][x],o,al);}}
static void sbar(float ax,float ay,float sa,float ka,float bx,float by,float sb,float kb,float w){/* ombra a mezza risoluzione, sfocata con l'altezza */ax/=2;ay/=2;bx/=2;by/=2;sa/=2;sb/=2;w/=2;float vx=bx-ax,vy=by-ay,L2=vx*vx+vy*vy+1e-4f,m=fmaxf(sa,sb)+w+1;for(int y=cl(fminf(ay,by)-m,0,HYY);y<cl(fmaxf(ay,by)+m+1,0,HYY);y++)for(int x=cl(fminf(ax,bx)-m,0,HX);x<cl(fmaxf(ax,bx)+m+1,0,HX);x++){float qx=x+.5f-ax,qy=y+.5f-ay,t=cl((qx*vx+qy*vy)/L2,0,1);float s=mix(sa,sb,t),d=hypotf(qx-vx*t,qy-vy*t);float k=mix(ka,kb,t)*sm(w+s,w-s*.8f,d)*fminf(1,2*w/(s+w));shm[y][x]=1-(1-shm[y][x])*(1-k);}}
static inline void P3(int h,float u,float s,float th,float lift,float*X,float*Y,float*K){float yy=YH[h]+SG[h]*s*cosf(th),z=s*sinf(th)+lift;float k=HC/(HC-z);*X=540+(XH[h]+u-540)*k;*Y=960+(yy-960)*k;*K=k;}
static void harpsh(int h,float th){float c=cosf(th),s_=sinf(th);
#define SHP(u,s,X,Y,S,K) float X=XH[h]+(u)+.34f*(s)*s_*.62f,Y=YH[h]+SG[h]*(s)*c+.46f*(s)*s_*.62f,S=2.2f+(s)*s_*.075f,K=.62f/(1+(s)*s_/260.f);
 for(int w=0;w<NW;w++){float u=(w-(NW-1)*.5f)*GAP;SHP(u,18,a,b,s0,k0)SHP(u,LEN,a2,b2,s1,k1)sbar(a,b,s0,k0,a2,b2,s1,k1,2.6f);}
 for(int j=-1;j<=1;j+=2){SHP(j*ZX,0,a,b,s0,k0)SHP(j*ZX,LEN,a2,b2,s1,k1)sbar(a,b,s0,k0,a2,b2,s1,k1,10);}
 {SHP(-ZX,LEN,a,b,s0,k0)SHP(ZX,LEN,a2,b2,s1,k1)sbar(a,b,s0,k0,a2,b2,s1,k1,10);}{SHP(-34,LEN+24,a,b,s0,k0)SHP(34,LEN+24,a2,b2,s1,k1)sbar(a,b,s0,k0,a2,b2,s1,k1,16);}}
static void harp(int h,float th){float X,Y,K,X2,Y2,K2;for(int w=0;w<NW;w++){float u=(w-(NW-1)*.5f)*GAP;P3(h,u,14,th,4,&X,&Y,&K);P3(h,u,LEN,th,4,&X2,&Y2,&K2);bar(X,Y,2.3f*K,X2,Y2,2.3f*K2,0);}
 P3(h,-26,LEN+26,th,8,&X,&Y,&K);P3(h,26,LEN+26,th,8,&X2,&Y2,&K2);bar(X,Y,17*K,X2,Y2,17*K2,1);
 for(int j=-1;j<=1;j+=2){P3(h,j*ZX,0,th,6,&X,&Y,&K);P3(h,j*ZX,LEN,th,6,&X2,&Y2,&K2);bar(X,Y,9.5f*K,X2,Y2,9.5f*K2,1);}
 P3(h,-ZX,LEN,th,6,&X,&Y,&K);P3(h,ZX,LEN,th,6,&X2,&Y2,&K2);bar(X,Y,9.5f*K,X2,Y2,9.5f*K2,1);
 /* cilindro del perno */bar(XH[h]-165,YH[h],10,XH[h]+165,YH[h],10,0);}
void render(uint8_t*o,const float*b,int n,const float*th){init();memcpy(fb,st,sizeof fb);memset(dep,0,sizeof dep);memset(cau,0,sizeof cau);memset(shm,0,sizeof shm);for(int h=0;h<2;h++)harpsh(h,th[h]);
 for(int i=0;i<n;i++){const float*q=b+i*NC;float r=sqrtf(q[2]*q[3]);C t={q[5],q[6],q[7]};C ab={1.05f-.25f*t.r,1.05f-.25f*t.g,1.05f-.25f*t.b};splat(dep,q[0]+r*.32f,q[1]+r*.45f,q[2],q[3],q[4],ab,.85f,.58f,1.20f);splat(dep,q[0]+r*.05f,q[1]+r*.08f,q[2],q[3],q[4],(C){1,1,1},.55f,.80f,1.10f);/* luce rimandata sul piatto, verso la finestra */splat(cau,q[0]-r*.55f,q[1]-r*.74f,q[2]*.62f,q[3]*.62f,q[4],t,.20f,.0f,1.3f);}
 for(int y=(int)(CY-RR);y<(int)(CY+RR);y++)for(int x=(int)(CX-RR);x<(int)(CX+RR);x++){float X=x+.5f-CX,Y=y+.5f-CY;if(X*X+Y*Y>(RR-13)*(RR-13))continue;float*f=fb[y][x];C s=sh(dep,x+.5f,y+.5f),k=sh(cau,x+.5f,y+.5f);f[0]*=expf(-s.r)+k.r*.5f;f[1]*=expf(-s.g)+k.g*.5f;f[2]*=expf(-s.b)+k.b*.5f;}
 #define SHD(x,y,k) {float w=shm[(y)>>1][(x)>>1]*(k);f[0]*=1-w;f[1]*=1-w*.97f;f[2]*=1-w*.92f;}
 for(int y=540;y<1700;y++)for(int x=0;x<W;x++){float*f=fb[y][x];SHD(x,y,.85f)}
 /* mappa bassa del piatto con le gocce sopra: e' quello che si specchia */for(int y=0;y<480;y++)for(int x=0;x<270;x++)for(int c=0;c<3;c++)gl[y][x][c]=(fb[y*4][x*4][c]+fb[y*4+2][x*4+2][c])*.5f;
 for(int i=0;i<n;i++){const float*q=b+i*NC;float m=fmaxf(q[2],q[3]),co=cosf(q[4]),s=sinf(q[4]);for(int y=cl((q[1]-m)/4,0,479);y<=cl((q[1]+m)/4,0,479);y++)for(int x=cl((q[0]-m)/4,0,269);x<=cl((q[0]+m)/4,0,269);x++){float dx=x*4+2-q[0],dy=y*4+2-q[1],u=(dx*co+dy*s)/q[3],v=(-dx*s+dy*co)/q[2],r2=u*u+v*v;if(r2>1)continue;float g=.22f+.5f*r2+.5f*cl(-(dx*.6f+dy*.8f)/m,0,1);gl[y][x][0]=q[5]*g;gl[y][x][1]=q[6]*g;gl[y][x][2]=q[7]*g;}}
 blurq(1);
 for(int i=0;i<n;i++)drop(b+i*NC);
 for(int h=0;h<2;h++)harp(h,th[h]);out(o);}
