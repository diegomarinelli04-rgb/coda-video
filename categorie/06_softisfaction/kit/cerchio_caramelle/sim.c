/* cerchio_caramelle: quattro forbici avvitate al tavolo tengono teso un elastico; dentro, una caramella che rimbalza. Ogni taglio la divide.
   L'elastico e' vero (240 nodi, tensione, rimbalzi): si gonfia tra una vite e l'altra finche' si spezza e le caramelle schizzano via.
   Poi ne arriva una nuova scivolando dal basso e un elastico nuovo cade sulle viti: il video si riaggancia da solo.
   ./sim cerca A B     ./sim SEME -> balls.bin meta.bin band.bin ev.bin */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include "geo.h"
#define MAXB 1300
#define FPS 60
#define SUB 12
#define R0 78.f
#define SP0 610.f
typedef struct{float x,y,vx,vy,r,rc,Rb,age,s,nx,ny,snd,a,w;int col,gen;}B;
typedef struct{float x,y,vx,vy,r,a,w,life,l0;int col;}P;
static B b[MAXB];static P p[3000];static int n,np_;static double T;static unsigned long long sd;static int quiet;static FILE*fe,*fb,*fm,*fd;
static float rf(){sd^=sd<<13;sd^=sd>>7;sd^=sd<<17;return (sd%1000003)/1000003.f;}static float sm(float x){x=x<0?0:x>1?1:x;return x*x*(3-2*x);}
static void ev(int ty,float x,float r,float v){if(quiet)return;float e[5]={(float)T,(float)ty,x,r,v};fwrite(e,4,5,fe);}
/*0 caramella-caramella 1 elastico 2 taglio 3 forbice chiude 4 forbice riapre 5 contro la lama 7 mancata 8 trema 9 si spezza 10 elastico nuovo 11 a vuoto/presa 12 entra*/
static float U[ND],V[ND],LO[ND];static int pin[ND];static float th[NS],tv[NS],tp[NS],rest[NS];static int st[NS],hit[NS];static float hold[NS],t1_[NS];static int miss,strikes,fase;
static float RMIN=17.f,Q=.865f,FILL=.90f,UMAX=58;
static float fill(){float a=0;for(int i=0;i<n;i++)a+=b[i].rc*b[i].rc;return a/((RR-BW)*(RR-BW));}
static float FL;
static float ritmo(){float k=sm((T-4.0f)/4.5f);return (.25f+1.35f*rf())*(1-.95f*k)+.01f;}
static void sprizza(B*o,float nx,float ny){int k=o->r>50?34:o->r>28?15:o->r>18?6:2;for(int i=0;i<k&&np_<2990;i++){float t=(rf()-.5f)*1.9f*o->r,s=rf()<.5f?-1:1,v=60+rf()*rf()*620;p[np_++]=(P){o->x-ny*t,o->y+nx*t,s*nx*v*.55f-ny*(rf()-.5f)*v*1.3f+o->vx*.3f,s*ny*v*.55f+nx*(rf()-.5f)*v*1.3f+o->vy*.3f,1.5f+rf()*rf()*(1.5f+o->r*.085f),rf()*6.28f,(rf()-.5f)*22,0,.30f+rf()*.55f,rf()<.5f?-1:o->col};}}
static int cut(int i,int k){if(n>=MAXB-1)return 0;B o=b[i];if(o.age<.15f)return 0;float ux=-cosf(AN[k]),uy=-sinf(AN[k]),nx=-uy,ny=ux;float rc=o.rc*Q;if(rc<RMIN)rc=RMIN*(.93f+.14f*rf());float R=o.r;
 for(int c=0;c<2;c++){B q=o;float s=c?-1:1;q.nx=s*nx;q.ny=s*ny;q.Rb=R;q.rc=rc;q.s=0;q.age=-rf()*.08f;q.gen=o.gen+1;if(c)q.col=(o.col+1+(int)(rf()*5.99f))%7;q.r=fminf(.45f*R,rc);q.x=o.x+q.nx*.45f*R;q.y=o.y+q.ny*.45f*R;float kk=120+R*2.6f;q.vx=o.vx*.35f+q.nx*kk-ux*40;q.vy=o.vy*.35f+q.ny*kk-uy*40;q.w=o.w*.5f+s*(1.5f+rf()*4);if(c)b[n++]=q;else b[i]=q;}
 sprizza(&o,nx,ny);ev(2,o.x,R,n);hit[k]++;return 1;}
static float bandr(float a){float q=(a/6.2831853f+1)*ND;int i=floorf(q);float u=q-i;i%=ND;return RR+U[i]*(1-u)+U[(i+1)%ND]*u;}
static void band(float dt){float g=UMAX*sm((FL-.10f)/.80f)*(fase==1?1.10f:1);float ten=34000,kr=520;for(int i=0;i<ND;i++){if(pin[i]){U[i]=V[i]=0;continue;}float l=U[(i+ND-1)%ND],r=U[(i+1)%ND];float tgt=g*LO[i];float a=ten*(l+r-2*U[i])-kr*(U[i]-tgt)-7.5f*V[i];if(fase==1)a+=(rf()-.5f)*24000*sm((T-0)/1);V[i]+=a*dt;}for(int i=0;i<ND;i++)if(!pin[i]){U[i]+=V[i]*dt;if(U[i]<-16)U[i]=-16;if(U[i]>92)U[i]=92;}}
static double TR;static void forbici(float dt){for(int k=0;k<NS;k++){float t0=th[k];tp[k]+=dt;
  if(fase>=1){/* piena: provano a chiudersi e non ce la fanno */float w=tp[k];float x=SHUT_+.15f*sm((T-TR)/.4f)*(.55f+.45f*sinf(w*(5.1f+k)*3))+.012f*sinf(w*97+k);if(fase>=2)x=SHUT_;th[k]+=(x-th[k])*fminf(1,(fase>=2?7:26)*dt);tv[k]=(th[k]-t0)/dt;st[k]=0;continue;}
  float kk=sm((T-4.0f)/4.5f);
  /* 0 chiusa, aspetta  4 si apre piano  5 aperta un attimo  1 scatta  2 chiusa, appena tagliato */
  if(st[k]==0){th[k]=SHUT_;if(tp[k]>=rest[k]){st[k]=4;tp[k]=0;ev(4,CX+300*cosf(AN[k]),k,1);}}
  else if(st[k]==4){float D=.44f-.27f*kk,u=tp[k]/D;th[k]=SHUT_+(OPEN_-SHUT_)*sm(u);if(u>=1){st[k]=5;tp[k]=0;hold[k]=(.06f+.34f*rf())*(1-.85f*kk);}}
  else if(st[k]==5){th[k]=OPEN_+.03f*sm(tp[k]/.1f);int go=tp[k]>=hold[k];if(go){st[k]=1;tp[k]=0;hit[k]=0;t1_[k]=th[k];ev(3,CX+300*cosf(AN[k]),k,1);}}
  else if(st[k]==1){float D=.125f-.03f*kk,u=tp[k]/D;th[k]=t1_[k]+(SHUT_-t1_[k])*powf(fminf(u,1),1.9f);if(u>=1){st[k]=2;tp[k]=0;strikes++;ev(11,CX+300*cosf(AN[k]),k,hit[k]);
    float ux=-cosf(AN[k]),uy=-sinf(AN[k]);if(!hit[k])for(int i=0;i<n;i++){B*q=b+i;if(q->r<34)continue;float X=q->x-CX+ux*RR,Y=q->y-CY+uy*RR,t=X*ux+Y*uy,tc=t<0?0:t>LB?LB:t;float g=hypotf(X-ux*tc,Y-uy*tc)-q->r;if(g<60&&t>60){miss++;ev(7,q->x,q->r,g);}}}}
  else{th[k]=SHUT_;if(tp[k]>.10f-.06f*kk){st[k]=0;tp[k]=0;rest[k]=ritmo();}}
  tv[k]=(th[k]-t0)/dt;}}
static int pa[90000],pb[90000],npr;static int head[64*64],nxt[MAXB];
static void pairs(){float rm=0;for(int i=0;i<n;i++)if(b[i].r>rm)rm=b[i].r;npr=0;if(n<50){for(int i=0;i<n;i++)for(int j=0;j<i;j++){float dx=b[i].x-b[j].x,dy=b[i].y-b[j].y,r=b[i].r+b[j].r+3;if(dx*dx+dy*dy<r*r){pa[npr]=i;pb[npr++]=j;}}return;}float c=fmaxf(2*rm+3,1040.f/60);int WW=1040/c+3;if(WW>64)WW=64;for(int i=0;i<WW*WW;i++)head[i]=-1;for(int i=0;i<n;i++){int x=(b[i].x-CX+520)/c+1,y=(b[i].y-CY+520)/c+1;x=x<0?0:x>=WW?WW-1:x;y=y<0?0:y>=WW?WW-1:y;for(int Y=y-1;Y<=y+1;Y++)for(int X=x-1;X<=x+1;X++)if(X>=0&&Y>=0&&X<WW&&Y<WW)for(int j=head[Y*WW+X];j>=0;j=nxt[j]){float dx=b[i].x-b[j].x,dy=b[i].y-b[j].y,r=b[i].r+b[j].r+2.5f;if(dx*dx+dy*dy<r*r&&npr<89999){pa[npr]=i;pb[npr++]=j;}}nxt[i]=head[y*WW+x];head[y*WW+x]=i;}}
static void step(float dt){float SP=SP0*(n<12?1:n<60?.88f:n<250?.72f:.50f);if(fase==1)SP=90;
 for(int i=0;i<n;i++){B*q=b+i;q->age+=dt;if(fase<2){float v=hypotf(q->vx,q->vy)+1e-3f;float k=1+(SP/v-1)*(v<SP?1.7f:1.5f)*dt;q->vx*=k;q->vy*=k;if(v>1300){q->vx*=1300/v;q->vy*=1300/v;}}q->x+=q->vx*dt;q->y+=q->vy*dt;q->a+=q->w*dt;q->w*=1-.25f*dt;if(q->s<1){q->s+=dt/.30f;if(q->s>1)q->s=1;float a=fminf(.45f*q->Rb,q->rc);q->r=a+(q->rc-a)*sm(q->s);}}
 pairs();
 for(int it=0;it<3;it++){
  for(int k=0;k<npr;k++){B*u=b+pa[k],*w=b+pb[k];float dx=u->x-w->x,dy=u->y-w->y,d2=dx*dx+dy*dy,rr=u->r+w->r;if(d2>=rr*rr)continue;float d=sqrtf(d2)+1e-5f;dx/=d;dy/=d;float mu=u->r*u->r,mw=w->r*w->r,iu=mw/(mu+mw),iw=1-iu,pen=(rr-d)*.38f;if(pen>1.6f)pen=1.6f;u->x+=dx*pen*iu;u->y+=dy*pen*iu;w->x-=dx*pen*iw;w->y-=dy*pen*iw;
   float vn=(u->vx-w->vx)*dx+(u->vy-w->vy)*dy;if(vn<0){float J=-(n<300?1.92f:1.6f)*vn;u->vx+=dx*J*iu;u->vy+=dy*J*iu;w->vx-=dx*J*iw;w->vy-=dy*J*iw;float vt=-(u->vx-w->vx)*dy+(u->vy-w->vy)*dx-u->w*u->r-w->w*w->r;float jt=-vt*.10f;u->vx-=dy*jt*iu;u->vy+=dx*jt*iu;w->vx+=dy*jt*iw;w->vy-=dx*jt*iw;u->w-=jt*iu*1.6f/u->r;w->w-=jt*iw*1.6f/w->r;if(-vn>90&&T-u->snd>.07&&T-w->snd>.07){u->snd=w->snd=T;ev(0,(u->x+w->x)/2,fminf(u->rc,w->rc),-vn);}}}
  if(fase>=2)continue;
  int m=n;for(int i=0;i<m;i++){B*q=b+i;
   for(int k=0;k<NS;k++){float ux=-cosf(AN[k]),uy=-sinf(AN[k]),px=CX-ux*RR,py=CY-uy*RR,X=q->x-px,Y=q->y-py,r=q->r;if(X*X+Y*Y>(LB+r+30)*(LB+r+30))continue;float t=X*ux+Y*uy,lat=-X*uy+Y*ux;
     if(st[k]==1&&fase==0){/* si sta chiudendo: tra le lame? */float hg=t*tanf(th[k]);if(t>20&&t<LB+r*(r>50?.10f:.30f)&&fabsf(lat)<hg+r*(r>50?.15f:.40f)){/* le lame la raccolgono verso l'asse, poi tagliano */float lm_=fmaxf(hg-r*.40f,0);if(fabsf(lat)>lm_){float dl=fabsf(lat)-lm_;if(dl>5)dl=5;float sg=lat>0?-1:1;q->x+=-uy*sg*dl;q->y+=ux*sg*dl;float vl=-q->vx*uy+q->vy*ux;if(vl*sg<0){q->vx+=uy*vl;q->vy-=ux*vl;}}if(hg<r*.58f&&q->s>.5f){cut(i,k);q=b+i;}continue;}}
     for(int h=-1;h<=1;h+=2){float a=h*th[k],c=cosf(a),s=sinf(a),dx_=ux*c-uy*s,dy_=ux*s+uy*c,ox=-dy_*h,oy=dx_*h;float tt=X*dx_+Y*dy_,l=tt<0?0:tt>LB?LB:tt,hw=1.5f+14.f*powf(fmaxf(0,1-l/LB),.75f);float cx=px+dx_*l+ox*hw,cy=py+dy_*l+oy*hw,ex=q->x-cx,ey=q->y-cy,d=sqrtf(ex*ex+ey*ey)+1e-5f,pen=hw+r-d;if(pen<=0)continue;ex/=d;ey/=d;float w=tv[k]*h,sx=-(cy-py)*w,sy=(cx-px)*w;float pp=pen>3?3:pen;if(n>200)pp*=.6f;q->x+=ex*pp;q->y+=ey*pp;float vn=(q->vx-sx)*ex+(q->vy-sy)*ey;if(vn<0){q->vx-=1.8f*vn*ex;q->vy-=1.8f*vn*ey;if(-vn>120&&T-q->snd>.08){q->snd=T;ev(5,q->x,q->rc,-vn);}}}}
   /* elastico: cede sotto la caramella e la rilancia */
   float dx=q->x-CX,dy=q->y-CY,d=sqrtf(dx*dx+dy*dy)+1e-4f,a=atan2f(dy,dx);if(d+q->r>RR-40){float R=RR-BW;{float g=UMAX*sm((FL-.10f)/.80f);int ii=(int)((a/6.2831853f+1)*ND)%ND;R+=g*LO[ii]*.9f;}float pen=d+q->r-R;if(pen>0){dx/=d;dy/=d;float vn=q->vx*dx+q->vy*dy;float lim=n<40?26:n<150?10:3;float ks=n<40?900:3000;if(it==0){q->vx-=dx*pen*ks*dt*(1);q->vy-=dy*pen*ks*dt;if(vn>100&&T-q->snd>.15){q->snd=T;ev(1,q->x,q->rc,vn);q->w+=((-dy*q->vx+dx*q->vy)/q->r-q->w)*.35f;float j=(rf()-.5f)*(n<30?260:60);q->vx-=dy*j;q->vy+=dx*j;}}if(pen>lim){q->x-=dx*(pen-lim);q->y-=dy*(pen-lim);if(vn>0){q->vx-=1.9f*vn*dx;q->vy-=1.9f*vn*dy;}}
     if(it==0&&pen>.5f){float sp=asinf(fminf(.95f,q->r/d));int w=(int)(sp/6.2831853f*ND)+1,i0=(int)roundf((a/6.2831853f+1)*ND);for(int j=-w;j<=w;j++){int ii=(i0+j)%ND;if(pin[ii])continue;float da=(i0+j)*6.2831853f/ND-a-6.2831853f,sn=sinf(da),q2=q->r*q->r-d*d*sn*sn;if(q2<=0)continue;float e=d*cosf(da)+sqrtf(q2)+BW-RR;if(U[ii]<e){U[ii]=e;if(V[ii]<vn*.8f)V[ii]=fmaxf(0,vn*.8f);}}}}}
   }}
 for(int i=0;i<np_;){P*q=p+i;float f=1-3.2f*dt;q->vx*=f;q->vy*=f;q->x+=q->vx*dt;q->y+=q->vy*dt;q->a+=q->w*dt;q->life+=dt;if(q->life>q->l0)p[i]=p[--np_];else i++;}}
#define NC 11
static int nf,cnt_;static float RX[ND+1],RY[ND+1],RVX[ND+1],RVY[ND+1];static float bsc,bal;static B nu;static int hasnu;
static void w1(float x,float y,float r,float col,float a,float nx,float ny,float clp,float kind,float al,float v){float o[NC]={x,y,r,col,a,nx,ny,clp,kind,al,v};fwrite(o,4,NC,fb);cnt_++;}
static void dump(float show,int bandmode){nf++;if(quiet)return;cnt_=0;for(int i=0;i<np_;i++){float k=1-p[i].life/p[i].l0;w1(p[i].x,p[i].y,p[i].r*(.6f+.4f*k),p[i].col,p[i].a,0,0,99,1,fminf(1,k*2.5f),0);}
 for(int i=0;i<n;i++){B*q=b+i;if(q->x<-140||q->x>1220||q->y<-140||q->y>2060)continue;if(q->s<1){float s=sm(q->s),R=q->Rb+(q->rc-q->Rb)*s,o=.45f*q->Rb*(1-s);w1(q->x-q->nx*o,q->y-q->ny*o,R,q->col,q->a,q->nx,q->ny,(R+2)*s+(1-s),0,1,0);}else w1(q->x,q->y,q->r,q->col,q->a,0,0,99,0,1,0);}
 if(hasnu)w1(nu.x,nu.y,nu.r,nu.col,nu.a,0,0,99,0,1,0);
 float m[16]={(float)T,show,(float)cnt_,(float)bandmode,bsc,(float)fase,(float)(fase==1?T-TR:0)};for(int k=0;k<NS;k++)m[8+k]=th[k];fwrite(m,4,16,fm);float us[ND],ut[ND];memcpy(us,U,sizeof us);for(int q=0;q<5;q++){for(int i=0;i<ND;i++)ut[i]=pin[i]?0:.25f*us[(i+ND-1)%ND]+.5f*us[i]+.25f*us[(i+1)%ND];memcpy(us,ut,sizeof us);}/* si disegna liscio */float o[ND+1][2];for(int i=0;i<=ND;i++){if(bandmode==1){o[i][0]=RX[i];o[i][1]=RY[i];}else{float a=(i%ND)*6.2831853f/ND,R=(RR+us[i%ND]);o[i][0]=CX+cosf(a)*R;o[i][1]=CY+sinf(a)*R;}}fwrite(o,4,(ND+1)*2,fd);}
static float X0,Y0,VX0,VY0,W0;
static void start(long s){sd=88172645463325252ULL+s*7919ULL*104729ULL;for(int i=0;i<30;i++)rf();n=1;np_=0;fase=0;hasnu=0;memset(b,0,sizeof b);X0=CX-1+(rf()-.5f)*18;Y0=CY+15+rf()*95;float a=-1.5708f+(rf()-.5f)*.07f;VX0=cosf(a)*SP0;VY0=sinf(a)*SP0;W0=(rf()<.5f?-1:1)*(1.2f+rf()*1.5f);b[0]=(B){.x=X0,.y=Y0,.vx=VX0,.vy=VY0,.r=R0,.rc=R0,.Rb=R0,.age=9,.s=1,.snd=-1,.w=W0};T=0;nf=0;FL=0;miss=strikes=0;
 memset(U,0,sizeof U);memset(V,0,sizeof V);for(int i=0;i<ND;i++){pin[i]=0;float a_=i*6.2831853f/ND,best=9,w2=0;/* lobo tra due viti */for(int k=0;k<NS;k++){float d=fabsf(remainderf(a_-AN[k],6.2831853f));if(d<best)best=d;}w2=best/.785f;LO[i]=sm(fminf(1,w2*1.1f));if(best<6.2831853f/ND*.75f)pin[i]=1;}
 int f=rf()*3.99f;for(int k=0;k<NS;k++){st[k]=0;tp[k]=0;th[k]=SHUT_;tv[k]=0;rest[k]=k==f?.05f:.4f+1.9f*rf();}}
int main(int ac,char**av){if(getenv("RMIN"))RMIN=atof(getenv("RMIN"));if(getenv("Q"))Q=atof(getenv("Q"));if(getenv("FILL"))FILL=atof(getenv("FILL"));const float dt=1.f/(FPS*SUB);long A,Z;int cerca=!strcmp(av[1],"cerca");if(cerca){A=atol(av[2]);Z=atol(av[3]);quiet=1;}else{A=Z=atol(av[1]);fe=fopen("ev.bin","wb");fb=fopen("balls.bin","wb");fm=fopen("meta.bin","wb");fd=fopen("band.bin","wb");}
 for(long s=A;s<=Z;s++){start(s);double tc=0,big=0,t10=0,t60=0;int ms=0,mm=0,ok=1;double lm=0,gap=0;int m0=0,cor=0,pz=-1,c1=0;
  while(T<20){dump(n,0);FL=fill();for(int k=0;k<SUB;k++){forbici(dt);step(dt);band(dt);T+=dt;}if(!tc&&strikes>m0){if(T-lm>gap)gap=T-lm;lm=T;m0=strikes;}if(n>1&&!tc){tc=T;ms=strikes;mm=miss;}if(tc){for(int i=0;i<n;i++)if(b[i].gen<=1)big=T;}{B*g=b;for(int i=1;i<n;i++)if(b[i].rc>g->rc)g=b+i;if(g->rc>50){float a_=atan2f(g->y-CY,g->x-CX),d_=hypotf(g->x-CX,g->y-CY);int z=d_<170?4:((int)floorf((a_+.785f)/1.5708f)+4)%4;if(z!=pz){cor++;pz=z;}}if(!tc)c1=cor;}if(n>=10&&!t10)t10=T;if(n>=60&&!t60)t60=T;
   if(cerca&&((n==1&&T>6.2)||(tc&&(tc<3.8||mm<4||ms<5||gap>1.1))||(T>tc+4.5&&tc&&n<10)||(tc&&T>tc+3.2&&big<tc+2.6)||(T>11.8&&n<60))){ok=0;break;}
   if(FL>=FILL)break;}
  if(!ok||FL<FILL){if(!cerca)printf("non si riempie n %d fill %.2f\n",n,FL);else continue;}
  int N0=n;double tz=T;if(cerca){printf("%.2f seme %ld primo %.2f colpi a vuoto %d vicini %d | grossa fino a %.1f n10 %.1f n60 %.1f fine %.2f n %d giri %d %d\n",-(big-tc),s,tc,ms,mm,big,t10,t60,tz,n,c1,cor);fflush(stdout);continue;}
  fase=1;TR=T;ev(8,540,n,0);while(T-TR<1.25){dump(n,0);FL=fill()*(1+.04f*sm((T-TR)/1.2f));for(int k=0;k<SUB;k++){forbici(dt);step(dt);band(dt);T+=dt;}}
  /* si spezza nel lobo piu' gonfio */
  int bi=0;for(int i=0;i<ND;i++)if(U[i]>U[bi])bi=i;float ba=bi*6.2831853f/ND;fase=2;ev(9,CX+cosf(ba)*400,n,0);double ts=T;for(int i=0;i<=ND;i++){int j=(bi+i)%ND;float a=j*6.2831853f/ND,R=RR+U[j];RX[i]=CX+cosf(a)*R;RY[i]=CY+sinf(a)*R;float e=fminf(i,ND-i)/(float)(ND/2);float out=330;float tg=(i<ND/2?1:-1)*powf(fmaxf(0,1-e),1.5f)*1700;RVX[i]=cosf(a)*out-sinf(a)*tg-cosf(ba)*(350+1000*e);RVY[i]=sinf(a)*out+cosf(a)*tg-sinf(ba)*(350+1000*e);}
  float L0=6.2831853f*(RR+30)/ND;for(int i=0;i<n;i++){B*q=b+i;float dx=q->x-CX,dy=q->y-CY,d=hypotf(dx,dy)+6;float a=atan2f(dy,dx)+(rf()-.5f)*.45f;float v=760+1050*powf(d/RR,1.2f)+rf()*520;q->vx=cosf(a)*v;q->vy=sinf(a)*v*1.25f;q->w=(rf()-.5f)*16;q->s=1;q->r=q->rc;}
  const float TF=2.20f,TL=TF-.30f;/* durata e quando l'elastico nuovo tocca le viti */int NE=TF*FPS;nu=(B){.r=R0,.col=0};double pt=T;
  for(int f=0;f<NE;f++){double t=f/(double)FPS,rem=TF-t;hasnu=1;nu.x=X0-VX0*rem;nu.y=Y0-VY0*rem;nu.a=-W0*rem;if(nu.y>2020)hasnu=0;
   float slow=t<.38?.34f:.34f+.74f*sm((t-.38f)/.28f);int mode=t<TL-.42f?1:2;if(t>=TL-.42f){if(fase==2)for(int i=0;i<ND;i++)U[i]=V[i]=0;float u=(t-(TL-.42f))/.42f;bsc=u<1?1+1.9f*(1-powf(u,1.7f)):1;if(u>=1)mode=0;}
   if(mode==0&&fase==2){fase=3;ev(10,540,0,0);for(int i=0;i<ND;i++){U[i]=0;V[i]=pin[i]?0:260*LO[i]*(.8f+.4f*rf());}FL=0;n=0;}
   int vis=0;for(int i=0;i<n;i++)if(b[i].x>-30&&b[i].x<1110&&b[i].y>-30&&b[i].y<1950)vis++;dump(t<1.25?N0:1,mode);(void)vis;
   for(int k=0;k<SUB;k++){float h=dt*(fase==2?slow:1);forbici(dt);if(fase==2){step(h);/* fune: verlet, la gomma si accorcia e si porta via tutto */static float ox_[ND+1],oy_[ND+1];for(int i=0;i<=ND;i++){ox_[i]=RX[i];oy_[i]=RY[i];RX[i]+=RVX[i]*h;RY[i]+=RVY[i]*h;}float lt=L0*(1-.42f*sm(t/.5f));for(int it=0;it<8;it++)for(int j=0;j<ND;j++){int i=(it&1)?ND-1-j:j;float dx=RX[i+1]-RX[i],dy=RY[i+1]-RY[i],d=hypotf(dx,dy)+1e-4f,e=(d-lt)/d*.45f;RX[i]+=dx*e;RY[i]+=dy*e;RX[i+1]-=dx*e;RY[i+1]-=dy*e;}
     for(int it=0;it<4;it++)for(int i=3;i<ND-2;i++){float ax=(RX[i-3]+RX[i+3])*.5f-RX[i],ay=(RY[i-3]+RY[i+3])*.5f-RY[i];RX[i]+=ax*.12f;RY[i]+=ay*.12f;}for(int i=0;i<=ND;i++){float vx=(RX[i]-ox_[i])/h,vy=(RY[i]-oy_[i])/h,v=hypotf(vx,vy),c=v>3200?3200/v:1;RVX[i]=vx*c;RVY[i]=vy*c;}}else{for(int i=0;i<np_;i++)p[i].life+=dt;band(dt);for(int i=0;i<ND;i++)V[i]*=1-15*dt;}T+=dt;}
   if(n){int o=0;for(int i=0;i<n;i++)if(b[i].x>-100&&b[i].x<1180&&b[i].y>-100&&b[i].y<2020)o=1;if(!o)n=0;}
   if(f==(int)((TF-1.5)*FPS))ev(12,540,0,0);}
  float mu=0,mt=0;for(int i=0;i<ND;i++)if(fabsf(U[i])>mu)mu=fabsf(U[i]);for(int k=0;k<NS;k++)if(fabsf(th[k]-SHUT_)>mt)mt=fabsf(th[k]-SHUT_);(void)pt;(void)ts;
  printf("seme %ld primo %.2f colpi a vuoto %d vicini %d | grossa fino a %.1f n10 %.1f n60 %.1f pieno %.2f n %d, resto elastico %.2f forbici %.4f durata %.2f\n",s,tc,ms,mm,big,t10,t60,tz,N0,mu,mt,nf/60.);}
}
