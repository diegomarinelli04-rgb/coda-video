/* cerchio_tagliauova: due tagliauova a fili si chiudono sul piatto, ognuno col suo ritmo; la goccia di metallo liquido presa sotto i fili
   diventa tante fette, e ogni fetta si richiude in una goccia. Il VOLUME e' conservato davvero: r = cbrt(3V/4pi). Quando le gocce sono
   piu piccole dello spazio tra due fili passano in mezzo e il tagliauova non serve piu; poi si toccano e tornano una sola (loop).
   ./sim cerca A B     ./sim SEME -> balls.bin meta.bin ev.bin */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define MAXB 900
#define FPS 60
#define SUB 10
#define CX 540.f
#define CY 1080.f
#define RR 430.f
#define NW 8
#define GAP 38.f
#define ZX 171.f       /* meta larghezza fino al centro della barra */
#define BARW 9.f
#define LEN 610.f      /* dal perno alla barra in fondo */
#define TH0 1.36f
#define R0 128.f
typedef struct{float x,y,vx,vy,r,rc,rs,e,ev,ax,age,snd,V,tr,tg,tb,gl,gr;int held,id;}B;
static B b[MAXB];static int n;static double T;static unsigned long long sd;static int quiet;static FILE*fe,*fb,*fm;
static float XH[2]={CX-183,CX+183},YH[2]={CY-RR-34,CY+RR+34},SG[2]={1,-1};/* perno e verso */
static float TI[7][3]={{1.f,.44f,.30f},{1.f,.70f,.22f},{.26f,.62f,1.f},{.60f,.40f,1.f},{.16f,.84f,.66f},{1.f,.34f,.58f},{.93f,.95f,.98f}};
static const float T0[3]={.93f,.95f,.98f};
static float rf(){sd^=sd<<13;sd^=sd>>7;sd^=sd<<17;return (sd%1000003)/1000003.f;}static float sm(float x){x=x<0?0:x>1?1:x;return x*x*(3-2*x);}
static void ev(int ty,float x,float r,float v){if(quiet)return;float e[5]={(float)T,(float)ty,x,r,v};fwrite(e,4,5,fe);}
/*0 goccia-goccia 1 bordo 2 fetta 3 parte 4 clac 5 si riapre 6 aperto 7 mancata 8 inizio fusione 9 fusione 10 una sola*/
static int st[2];static float tp[2],rest[2],th[2];static int miss,strikes,cuts,cutk[2],zero,lastid;
static float vol(float r){return 4.18879f*r*r*r;}static float rad(float V){return cbrtf(V/4.18879f);}
static float ritmo(){float k=sm((T-4.5f)/4);return (.35f+1.0f*rf())*(1-.92f*k)+.02f;}
static float seg(float r,float a,float c){/* volume tra due piani a,c dal centro */if(a<-r)a=-r;if(c>r)c=r;if(c<=a)return 0;return 3.14159265f*(r*r*(c-a)-(c*c*c-a*a*a)/3);}
static float RCUT=21.5f,RMIN=13.5f;static int NEND=360;
static void tint(B*q){int k=(int)(rf()*6.99f);q->tr=TI[k][0];q->tg=TI[k][1];q->tb=TI[k][2];}
/* il tagliauova h si chiude */
static void chiudi(int h){int m=n;cutk[h]=0;float yh=YH[h],s=SG[h];
 for(int i=0;i<m;i++){B*q=b+i;if(q->held)continue;float X=q->x-XH[h],Y=(q->y-yh)*s;float r=q->r;
  if(q->age<.12f&&r>RCUT&&0)continue;
  if(Y>LEN+r*.55f||fabsf(X)>ZX+r*.55f){if(n<40&&r>34&&(Y<LEN+r+70&&fabsf(X)<ZX+r+70)){miss++;ev(7,q->x,r,0);}continue;}
  /* parte oltre la barra in fondo */
  if(Y>LEN-r*.55f&&r>RCUT&&n<MAXB-12){float d=LEN-Y;/* piano a distanza d dal centro */float Vi=seg(r,-r,d)*q->V/vol(r),Vo=q->V-Vi;if(rad(Vo)>RMIN&&rad(Vi)>RMIN){B o=*q;o.id=++lastid;o.V=Vo;o.rc=rad(Vo);o.y=yh+s*(LEN+BARW+o.rc*.7f);o.rs=o.rc;o.r=o.rc*.75f;o.e=-.35f;o.ax=0;o.ev=0;o.vy=s*(120+r);o.vx=q->vx*.3f;o.age=0;tint(&o);b[n++]=o;q=b+i;q->V=Vi;q->rc=rad(Vi);q->r=q->rs=q->rc;q->y=yh+s*(LEN-BARW-q->rc*.8f);cutk[h]++;ev(2,q->x,r,n);r=q->r;Y=(q->y-yh)*s;}}
  float L[NW+2];int nl=0;L[nl++]=-ZX;for(int k=0;k<NW;k++)L[nl++]=(k-(NW-1)*.5f)*GAP;L[nl++]=ZX;
  float cu[NW+2];int nc=0;for(int k=0;k<nl;k++)if(fabsf(L[k]-X)<r*.93f)cu[nc++]=L[k]-X;
  if(r<=RCUT){nc=0;}
  /* togli i tagli che darebbero briciole */
  for(int again=1;again&&nc;){again=0;float a=-r;for(int k=0;k<=nc;k++){float c=k<nc?cu[k]:r;if(rad(seg(r,a,c))<RMIN){int d=k<nc?k:k-1;if(k>0&&k<nc&&seg(r,cu[k-1]-1,cu[k-1]+1)>0&&fabsf(cu[k-1])>fabsf(cu[k]))d=k-1;for(int j=d;j<nc-1;j++)cu[j]=cu[j+1];nc--;again=1;break;}a=c;}}
  if(n+nc>=MAXB-2)nc=0;B o=*q;float a=-r;
  for(int k=0;k<=nc;k++){float c=k<nc?cu[k]:r;B p=o;p.V=nc?seg(r,a,c)*o.V/vol(r):o.V;p.rc=rad(p.V);float mid=.5f*(a+c);if(nc==0)mid=0;float w=.5f*(c-a),ch=sqrtf(fmaxf(1,r*r-mid*mid));p.x=o.x+mid;if(nc){p.rs=sqrtf(w*ch);p.e=.5f*logf(ch/w);p.ax=0;p.ev=0;p.age=0;p.vx=mid*1.5f;p.vy=o.vy*.2f;if(k){p.id=++lastid;tint(&p);}}
   /* in quale spazio finisce */float xc=p.x-XH[h];int g=-1;for(int j=0;j<nl-1;j++)if(xc>=L[j]&&xc<L[j+1])g=j;p.held=h+1;if(g>=0){p.gl=XH[h]+L[g]+(g==0?BARW:1.5f);p.gr=XH[h]+L[g+1]-(g==nl-2?BARW:1.5f);}else{p.held=0;if(nc)p.vx=(xc>0?1:-1)*(150+r);}
   p.r=fminf(p.rs*expf(-fabsf(p.e)),p.rc);if(k)b[n++]=p;else b[i]=p;a=c;}
  if(nc){cutk[h]+=nc;ev(2,o.x,r,n);}q=b+i;}
 strikes++;cuts+=cutk[h];zero=cutk[h]<=4?zero+1:0;}
static void arpe(float dt,int fin){for(int h=0;h<2;h++){tp[h]+=dt;if(st[h]==0){th[h]=TH0;if(tp[h]>=rest[h]&&!fin){st[h]=1;tp[h]=0;ev(3,XH[h],h,0);}}
  else if(st[h]==1){float D=.44f-.08f*sm((T-4.5f)/4),u=tp[h]/D;th[h]=TH0*(1-powf(u,2.3f));if(th[h]<.16f&&th[h]+0>-1&&cutk[h]==-1)chiudi(h);if(u>=1){th[h]=0;st[h]=2;tp[h]=0;ev(4,XH[h],h,cutk[h]);}}
  else if(st[h]==2){float H=.34f-.12f*sm((T-4.5f)/4);th[h]=.022f*expf(-tp[h]*16)*fabsf(sinf(tp[h]*42));if(tp[h]>H){st[h]=3;tp[h]=0;ev(5,XH[h],h,0);for(int i=0;i<n;i++)if(b[i].held==h+1){b[i].held=0;b[i].age=0;}}}
  else{float D=.80f-.34f*sm((T-4.5f)/4),u=tp[h]/D;th[h]=TH0*sm(u);if(u>=1){st[h]=0;tp[h]=0;rest[h]=ritmo();cutk[h]=-1;ev(6,XH[h],h,0);}}}}
static int pa[60000],pb[60000],np,head[26*26],nxt[MAXB];
static void pairs(){np=0;float cs=2*30+3;int WW=16;for(int i=0;i<WW*WW;i++)head[i]=-1;for(int i=0;i<n;i++){B*u=b+i;for(int j=0;j<i;j++)if(b[j].r>30||u->r>30){float dx=u->x-b[j].x,dy=u->y-b[j].y,r=u->r+b[j].r+3;if(dx*dx+dy*dy<r*r&&np<59999){pa[np]=i;pb[np++]=j;}}if(u->r>30)continue;int x=(u->x-CX+450)/cs,y=(u->y-CY+450)/cs;x=x<0?0:x>=WW?WW-1:x;y=y<0?0:y>=WW?WW-1:y;for(int Y=y-1;Y<=y+1;Y++)for(int X=x-1;X<=x+1;X++)if(X>=0&&Y>=0&&X<WW&&Y<WW)for(int j=head[Y*WW+X];j>=0;j=nxt[j]){float dx=u->x-b[j].x,dy=u->y-b[j].y,r=u->r+b[j].r+3;if(dx*dx+dy*dy<r*r&&np<59999){pa[np]=i;pb[np++]=j;}}nxt[i]=head[y*WW+x];head[y*WW+x]=i;}}
static void kick(B*q,float nx,float ny,float v){if(v<50)return;if(fabsf(q->e)<.07f)q->ax=atan2f(ny,nx);float t=fminf(v*.0085f,3.2f)*(q->r>40?1:q->r>24?.75f:.5f);if(q->ev<t)q->ev=t;}
static float SP_;
static void step(float dt,int ph,float tf){float SP=n<8?325:n<40?285:n<120?225:170;if(ph)SP=0;SP_=SP;
 for(int i=0;i<n;i++){B*q=b+i;q->age+=dt;float v=hypotf(q->vx,q->vy)+1e-3f;
  if(q->held){q->vx*=1-9*dt;q->vy*=1-6*dt;float w=.5f*(q->gr-q->gl)-1;float want=logf(fmaxf(1,q->rs/fminf(w,q->rs)));q->ax=0;q->e+=(want-q->e)*16*dt;q->ev=0;float ax_=q->rs*expf(-q->e);if(q->x<q->gl+ax_)q->x+=(q->gl+ax_-q->x)*fminf(1,40*dt);if(q->x>q->gr-ax_)q->x+=(q->gr-ax_-q->x)*fminf(1,40*dt);q->r=fminf(ax_,q->rc);q->x+=q->vx*dt*.2f;q->y+=q->vy*dt;continue;}
  if(!ph){float k=1+(SP/v-1)*(v<SP?1.4f:2.2f)*dt;q->vx*=k;q->vy*=k;}else{float dx=CX-q->x,dy=CY-q->y,d=hypotf(dx,dy)+1;float a=(140+800*sm(tf/2.4f));float sw=.35f;q->vx+=(dx/d*a-dy/d*a*sw)*dt;q->vy+=(dy/d*a+dx/d*a*sw)*dt;float dr=1-(1.4f+(n<4?2.5f:0))*dt;q->vx*=dr;q->vy*=dr;}
  if(v>800){q->vx*=800/v;q->vy*=800/v;}q->x+=q->vx*dt;q->y+=q->vy*dt;q->rs+=(q->rc-q->rs)*9*dt;float w=q->rc>60?21:q->rc>30?30:44;float ze=.17f+.62f*expf(-q->age*2.6f);if(q->age<.9f&&q->rc>26)w*=.72f;q->ev+=(-w*w*q->e-2*ze*w*q->ev)*dt;q->e+=q->ev*dt;if(q->e>.95f)q->e=.95f;if(q->e<-.55f)q->e=-.55f;float t=q->rs*expf(-.55f*fabsf(q->e));if(t>q->rc)t=q->rc;q->r+=(t-q->r)*fminf(1,(t>q->r?10:40)*dt);}
 pairs();
 for(int it=0;it<4;it++){for(int k=0;k<np;k++){B*u=b+pa[k],*w=b+pb[k];if(u->V<=0||w->V<=0)continue;float dx=u->x-w->x,dy=u->y-w->y,d2=dx*dx+dy*dy,rr=u->r+w->r;if(u->held&&w->held&&(u->held!=w->held||fabsf(u->gl-w->gl)>2))continue;if(d2>=rr*rr)continue;float d=sqrtf(d2)+1e-5f;dx/=d;dy/=d;
   if(ph&&it==0&&rf()<.012f+.30f*sm(tf/2.2f)){/* si toccano: diventano una */B*A=u->V>w->V?u:w,*Z=A==u?w:u;float S=A->V+Z->V,k_=Z->V/S;A->x+=(Z->x-A->x)*k_;A->y+=(Z->y-A->y)*k_;A->vx+=(Z->vx-A->vx)*k_;A->vy+=(Z->vy-A->vy)*k_;A->tr+=(Z->tr-A->tr)*k_;A->tg+=(Z->tg-A->tg)*k_;A->tb+=(Z->tb-A->tb)*k_;float am=k_*2;A->ax=atan2f(dy,dx);A->e=-(.42f*fminf(1,am+.10f));A->ev=0;A->rs=sqrtf(A->rs*A->rs+Z->rs*Z->rs);A->V=S;A->rc=rad(S);if(A->rs<A->rc*.8f)A->rs=A->rc*.8f;A->held=0;ev(9,A->x,Z->rc,A->rc);Z->V=0;continue;}
   float mu=u->V,mw=w->V,iu=mw/(mu+mw),iw=1-iu;if(u->held)iu*=.3f;if(w->held)iw*=.3f;float pen=(rr-d)*.42f;if(pen>1.5f)pen=1.5f;u->x+=dx*pen*iu;u->y+=dy*pen*iu;w->x-=dx*pen*iw;w->y-=dy*pen*iw;float vn=(u->vx-w->vx)*dx+(u->vy-w->vy)*dy;if(vn<0){float J=-(ph?1.2f:1.85f)*vn;u->vx+=dx*J*iu;u->vy+=dy*J*iu;w->vx-=dx*J*iw;w->vy-=dy*J*iw;if(it==0&&!ph){kick(u,dx,dy,-vn*iu*1.7f);kick(w,dx,dy,-vn*iw*1.7f);}if(!ph&&-vn>60&&T-u->snd>.09&&T-w->snd>.09){u->snd=w->snd=T;ev(0,(u->x+w->x)/2,fminf(u->rc,w->rc),-vn);}}}
  int j=0;if(it==0){for(int i=0;i<n;i++)if(b[i].V>0){if(i!=j)b[j]=b[i];j++;}if(j!=n){n=j;np=0;}}
  for(int i=0;i<n;i++){B*q=b+i;for(int h=0;h<2;h++)if(!q->held&&th[h]<.17f&&(st[h]==2||(st[h]==1&&cutk[h]>=0))){/* cornice chiusa: un muro */float X=q->x-XH[h],Y=(q->y-YH[h])*SG[h];float dx=fabsf(X)-ZX,dy=Y-LEN;float nx=0,ny=0,pen=0;if(dx>-q->r-30&&dy<0&&dx>dy){pen=BARW+q->r-dx;nx=X>0?1:-1;}else if(dy>-q->r-30&&dx<0){pen=BARW+q->r-dy;ny=SG[h];}else if(dx>0&&dy>0){float d=hypotf(dx,dy);pen=BARW+q->r-d;nx=(X>0?1:-1)*dx/(d+.01f);ny=SG[h]*dy/(d+.01f);}if(pen<=0)continue;float c=fminf(pen,2.f);q->x+=nx*c;q->y+=ny*c;float vn=q->vx*nx+q->vy*ny;if(vn<0){q->vx-=1.8f*vn*nx;q->vy-=1.8f*vn*ny;if(it==0)kick(q,nx,ny,-vn);}}
   float dx=q->x-CX,dy=q->y-CY,d=hypotf(dx,dy),L=RR-14-q->r;if(d>L){dx/=d;dy/=d;q->x-=dx*(d-L);q->y-=dy*(d-L);float vn=q->vx*dx+q->vy*dy;if(vn>0){q->vx-=1.95f*vn*dx;q->vy-=1.95f*vn*dy;float jj=(rf()-.5f)*46;q->vx-=dy*jj;q->vy+=dx*jj;if(it==0)kick(q,dx,dy,vn);if(vn>60&&T-q->snd>.09){q->snd=T;ev(1,q->x,q->rc,vn);}}}}}}
#define NC 9
static int nf;static void dump(int ph,float cnt){nf++;if(quiet)return;for(int i=0;i<n;i++){B*q=b+i;float o[NC]={q->x,q->y,q->rs*expf(q->e),q->rs*expf(-q->e),q->ax,q->tr,q->tg,q->tb,q->rc};fwrite(o,4,NC,fb);}float m[12]={(float)T,(float)n,th[0],th[1],(float)ph,cnt,(float)st[0],(float)st[1],tp[0],tp[1]};fwrite(m,4,12,fm);}
static float X0,Y0,VX0,VY0;
static void start(long s){sd=88172645463325252ULL+s*7919ULL*104729ULL;for(int i=0;i<30;i++)rf();n=1;memset(b,0,sizeof b);float a=rf()*6.283f;X0=CX+(rf()-.5f)*340;Y0=CY+(rf()-.5f)*340;VX0=cosf(a)*325;VY0=sinf(a)*325;b[0]=(B){.x=X0,.y=Y0,.vx=VX0,.vy=VY0,.r=R0,.rc=R0,.rs=R0,.age=9,.snd=-1,.V=vol(R0),.tr=T0[0],.tg=T0[1],.tb=T0[2]};T=0;nf=0;int f=rf()<.5f;for(int h=0;h<2;h++){st[h]=0;tp[h]=0;th[h]=TH0;cutk[h]=-1;rest[h]=h==f?.08f+.1f*rf():.55f+.9f*rf();}miss=strikes=cuts=zero=0;lastid=0;}
int main(int ac,char**av){if(getenv("NEND"))NEND=atoi(getenv("NEND"));if(getenv("RCUT"))RCUT=atof(getenv("RCUT"));const float dt=1.f/(FPS*SUB);long A,Z;int cerca=!strcmp(av[1],"cerca");if(cerca){A=atol(av[2]);Z=atol(av[3]);quiet=1;}else{A=Z=atol(av[1]);fe=fopen("ev.bin","wb");fb=fopen("balls.bin","wb");fm=fopen("meta.bin","wb");}
 for(long s=A;s<=Z;s++){start(s);double tc=0,tz=-1,t50=0;int bad=0,mi=0,gz=0;double lastc=0,buco=0;int n0=1;
  while(T<21){dump(0,n);for(int k=0;k<SUB;k++){arpe(dt,0);step(dt,0,0);T+=dt;}if(n>1&&!tc){tc=T;mi=strikes;lastc=T;}if(n>n0){if(tc&&T-lastc>buco)buco=T-lastc;lastc=T;n0=n;}if(n>=50&&!t50)t50=T;if(cerca&&((n==1&&T>5.2)||(tc&&tc<3.2)||(T>12&&n<50))){bad=1;break;}
   if(n>=NEND||(n>165&&zero>=2)){if(st[0]!=1&&st[1]!=1&&st[0]!=2&&st[1]!=2){tz=T;break;}gz++;}}
  if(tc<3.2||mi<4)bad=1;if((bad||tz<0)&&cerca)continue;if(cerca){printf("%ld primo %.2f colpi a vuoto %d vicini %d n50 %.1f fine %.2f n %d zero %d buco %.2f\n",s,tc,mi-1,miss,t50,tz,n,zero,buco);fflush(stdout);continue;}
  int N0=n;ev(8,540,n,0);double t0=T;for(int i=0;i<n;i++)b[i].held=0;while((n>1||T-t0<1.2)&&T-t0<5){dump(1,n);for(int k=0;k<SUB;k++){arpe(dt,1);step(dt,1,T-t0);T+=dt;}}
  double tu=T-t0;ev(10,b[0].x,R0,0);/* la goccia sola torna al punto di partenza, con la stessa velocita */B*q=b;float px=q->x,py=q->y,pvx=q->vx,pvy=q->vy;int NM=1.15*FPS;float D=NM/(float)FPS;float c0[3]={q->tr,q->tg,q->tb};for(int f=0;f<NM;f++){float u=f/(float)NM,u2=u*u,u3=u2*u,h0=2*u3-3*u2+1,h1=u3-2*u2+u,h2=-2*u3+3*u2,h3=u3-u2;dump(2,1);for(int k=0;k<SUB;k++){arpe(dt,1);float w=21;q->ev+=(-w*w*q->e-2*.17f*w*q->ev)*dt;q->e+=q->ev*dt;q->rs+=(q->rc-q->rs)*9*dt;T+=dt;}float v=(f+1)/(float)NM;(void)h0;u=v;u2=u*u;u3=u2*u;h0=2*u3-3*u2+1;h1=u3-2*u2+u;h2=-2*u3+3*u2;h3=u3-u2;q->x=h0*px+h1*D*pvx+h2*X0+h3*D*VX0;q->y=h0*py+h1*D*pvy+h2*Y0+h3*D*VY0;q->e*=1-.12f*u2;float g=sm(u);q->tr=c0[0]+(T0[0]-c0[0])*g;q->tg=c0[1]+(T0[1]-c0[1])*g;q->tb=c0[2]+(T0[2]-c0[2])*g;}
  printf("%ld primo taglio %.2f, colpi a vuoto %d, n %d, fusione %.2f s, e finale %.4f rc %.2f, durata %.2f\n",s,tc,mi-1,N0,tu,q->e,q->rc,nf/60.);}
}
