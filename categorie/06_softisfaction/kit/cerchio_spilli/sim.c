/* cerchio_spilli: bolle di sapone in un telaio da ricamo; cinque aghi, ognuno col suo ritmo, arretrano un attimo e infilzano.
   La bolla toccata scoppia e ne nascono due. Alla fine la schiuma riempie tutto, gli aghi partono insieme e scoppia a onda: ne resta una (loop).
   ./sim cerca A B      ./sim SEME -> balls.bin meta.bin ev.bin */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include "geo.h"
#define MAXB 900
#define FPS 60
#define SUB 10
#define R0 116.f
typedef struct{float x,y,vx,vy,r,rc,e,ev,ax,age,snd,seed,ph,tp;int gen,id;}B;
static B b[MAXB];static int n;static double T;static unsigned long long sd;static int quiet;static FILE*fe,*fb,*fm;
static float rf(){sd^=sd<<13;sd^=sd>>7;sd^=sd<<17;return (sd%1000003)/1000003.f;}static float sm(float x){x=x<0?0:x>1?1:x;return x*x*(3-2*x);}
static void ev(int ty,float x,float r,float v){if(quiet)return;float e[5]={(float)T,(float)ty,x,r,v};fwrite(e,4,5,fe);}
/*0 bolla-bolla 1 telaio 2 scoppio in due 3 ago arretra 4 ago parte 5 ago fermo 6 ago torna 7 mancata 8 calma 9 scoppio finale 10 una sola 11 bolla contro ago*/
static int st[NN];static float tp[NN],rest[NN],tip[NN],dx_[NN],dy_[NN],ox[NN],oy[NN];static int miss,strikes,cuts,hit[NN];
static float RMIN=18.f,Q=.85f,FILL=.99f;static int fin;
static float K(){return sm((T-5.f)/5.5f);}
static float ritmo(){return (.55f+1.75f*rf())*(1-.90f*K())+.02f;}
static void nuova(B*q){q->seed=rf()*100;q->ph=rf()*20;}
static int cut(int i,int k){B o=b[i];if(o.age<.10f||n>=MAXB-1)return 0;float rc=o.rc*Q;if(rc<RMIN)rc=RMIN*(.92f+.16f*rf());float R=o.r,nx=-dy_[k],ny=dx_[k];
 for(int c=0;c<2;c++){B q=o;float s=c?1:-1;q.rc=rc;q.r=fminf(.50f*R,rc);q.age=0;q.gen=o.gen+1;q.e=.38f;q.ev=-2;q.ax=atan2f(ny,nx);q.x=o.x+s*nx*(.52f*R+2);q.y=o.y+s*ny*(.52f*R+2);float j=(rf()-.5f)*60,kk=50+R*1.15f;q.vx=o.vx*.35f+s*nx*kk+dx_[k]*(40+j);q.vy=o.vy*.35f+s*ny*kk+dy_[k]*(40+j);nuova(&q);q.id=c?n+1000:o.id;if(c)b[n++]=q;else b[i]=q;}
 ev(2,o.x,R,n);cuts++;hit[k]++;return 1;}
static void aghi(float dt){for(int k=0;k<NN;k++){float t0=tip[k];tp[k]+=dt;float kk=K();
  if(st[k]==0){tip[k]=S0;if(tp[k]>=rest[k]){st[k]=1;tp[k]=0;ev(3,ox[k]-dx_[k]*400,k,0);}}
  else if(st[k]==1){float D=(fin==2?.60f:.34f-.16f*kk),u=tp[k]/D;tip[k]=S0-46*sm(u);if(u>=1){st[k]=2;tp[k]=0;hit[k]=0;ev(4,ox[k]-dx_[k]*400,k,0);strikes++;}}
  else if(st[k]==2){float D=.155f-.03f*kk,u=tp[k]/D;if(u>1)u=1;tip[k]=S0-46+(S1-S0+46)*(u*u*(1.6f-.6f*u));int m=n;
   if(fin!=2)for(int i=0;i<m;i++){B*q=b+i;float X=q->x-ox[k],Y=q->y-oy[k],s=X*dx_[k]+Y*dy_[k],d=fabsf(-X*dy_[k]+Y*dx_[k]);float ss=s-q->r*.35f;if(t0<ss&&tip[k]>=ss&&s<S1+q->r*.5f){if(d<q->r*.90f)cut(i,k);else if(q->r>44&&d<q->r+72){miss++;ev(7,q->x,q->r,d-q->r);}}}
   if(u>=1){st[k]=3;tp[k]=0;ev(5,ox[k]+dx_[k]*300,k,hit[k]);}}
  else if(st[k]==3){float D=(fin==2?1.1f:.36f-.20f*kk);tip[k]=S1;if(tp[k]>D){st[k]=4;tp[k]=0;ev(6,ox[k],k,0);}}
  else{float D=(fin==2?1.0f:.86f-.42f*kk),u=tp[k]/D;tip[k]=S1+(S0-S1)*sm(u);if(u>=1){tip[k]=S0;st[k]=0;tp[k]=0;rest[k]=fin?99:ritmo();}}}}
static int pa[60000],pb[60000],np,head[24*24],nxt[MAXB];
static void pairs(){np=0;float cs=2*30+3;int WW=16;for(int i=0;i<WW*WW;i++)head[i]=-1;for(int i=0;i<n;i++){B*u=b+i;for(int j=0;j<i;j++)if(b[j].r>30||u->r>30){float dx=u->x-b[j].x,dy=u->y-b[j].y,r=u->r+b[j].r+3;if(dx*dx+dy*dy<r*r&&np<59999){pa[np]=i;pb[np++]=j;}}if(u->r>30)continue;int x=(u->x-CX+450)/cs,y=(u->y-CY+450)/cs;x=x<0?0:x>=WW?WW-1:x;y=y<0?0:y>=WW?WW-1:y;for(int Y=y-1;Y<=y+1;Y++)for(int X=x-1;X<=x+1;X++)if(X>=0&&Y>=0&&X<WW&&Y<WW)for(int j=head[Y*WW+X];j>=0;j=nxt[j]){float dx=u->x-b[j].x,dy=u->y-b[j].y,r=u->r+b[j].r+3;if(dx*dx+dy*dy<r*r&&np<59999){pa[np]=i;pb[np++]=j;}}nxt[i]=head[y*WW+x];head[y*WW+x]=i;}}
static void kick(B*q,float nx,float ny,float v){if(v<30)return;if(fabsf(q->e)<.06f)q->ax=atan2f(ny,nx);float t=fminf(v*.0075f,1.9f)*(q->r>40?1:q->r>26?.7f:.4f);if(q->ev<t)q->ev=t;}
static float fill(){float a=0;for(int i=0;i<n;i++)a+=b[i].rc*b[i].rc;return a/(RI*RI);}
static void step(float dt){float SP=n<6?300:n<30?255:n<100?190:120;if(fin)SP=14;float soft=.97f-.085f*sm((n-40)/160.f);
 for(int i=0;i<n;i++){B*q=b+i;q->age+=dt;q->ph+=dt;float v=hypotf(q->vx,q->vy)+1e-3f;float k=1+(SP/v-1)*(v<SP?1.2f:2.2f)*dt;q->vx*=k;q->vy*=k;if(v>700){q->vx*=700/v;q->vy*=700/v;}q->x+=q->vx*dt;q->y+=q->vy*dt;q->r+=(q->rc-q->r)*(q->age<1.5f?4.2f:8)*dt;
  float w=q->rc>70?13:q->rc>34?19:30;q->ev+=(-w*w*q->e-2*.13f*w*q->ev)*dt;q->e+=q->ev*dt;if(q->e>.4f)q->e=.4f;if(q->e<-.3f)q->e=-.3f;}
 pairs();
 for(int it=0;it<4;it++){for(int k=0;k<np;k++){B*u=b+pa[k],*w=b+pb[k];float dx=u->x-w->x,dy=u->y-w->y,d2=dx*dx+dy*dy,rr=(u->r+w->r)*soft;if(d2>=rr*rr)continue;float d=sqrtf(d2)+1e-5f;dx/=d;dy/=d;float mu=u->r*u->r,mw=w->r*w->r,iu=mw/(mu+mw),iw=1-iu,pen=(rr-d)*.35f;if(pen>1.3f)pen=1.3f;u->x+=dx*pen*iu;u->y+=dy*pen*iu;w->x-=dx*pen*iw;w->y-=dy*pen*iw;float vn=(u->vx-w->vx)*dx+(u->vy-w->vy)*dy;if(vn<0){float J=-(n<100?1.8f:1.4f)*vn;u->vx+=dx*J*iu;u->vy+=dy*J*iu;w->vx-=dx*J*iw;w->vy-=dy*J*iw;if(it==0&&n<160){kick(u,dx,dy,-vn*iu*1.5f);kick(w,dx,dy,-vn*iw*1.5f);}if(-vn>50&&T-u->snd>.12&&T-w->snd>.12){u->snd=w->snd=T;ev(0,(u->x+w->x)/2,fminf(u->rc,w->rc),-vn);}}}
  for(int i=0;i<n;i++){B*q=b+i;for(int k=0;k<NN;k++)if(tip[k]>-RR+4&&fin!=2){float X=q->x-ox[k],Y=q->y-oy[k],s=X*dx_[k]+Y*dy_[k];if(s>tip[k]+q->r)continue;float d=-X*dy_[k]+Y*dx_[k],a=fabsf(d),pen=0,nx,ny;if(s<=tip[k]){pen=q->r*.97f+NHW-a;nx=(d>0?-1:1)*dy_[k];ny=(d>0?1:-1)*dx_[k];}else{float l=hypotf(s-tip[k],d)+1e-4f;pen=q->r*.95f-l;float a1=(s-tip[k])/l,a2=d/l;nx=a1*dx_[k]-a2*dy_[k];ny=a1*dy_[k]+a2*dx_[k];}if(pen<=0)continue;float c=fminf(pen,1.8f);q->x+=nx*c;q->y+=ny*c;float vn=q->vx*nx+q->vy*ny;if(vn<0){q->vx-=1.75f*vn*nx;q->vy-=1.75f*vn*ny;if(it==0){kick(q,nx,ny,-vn);if(-vn>60&&T-q->snd>.12){q->snd=T;ev(11,q->x,q->rc,-vn);}}}}
   float dx=q->x-CX,dy=q->y-CY,d=hypotf(dx,dy),L=RI-q->r*(n>60?.95f:1);if(d>L){dx/=d;dy/=d;q->x-=dx*(d-L);q->y-=dy*(d-L);float vn=q->vx*dx+q->vy*dy;if(vn>0){q->vx-=1.9f*vn*dx;q->vy-=1.9f*vn*dy;float jj=(rf()-.5f)*50;q->vx-=dy*jj;q->vy+=dx*jj;if(it==0)kick(q,dx,dy,vn);if(vn>50&&T-q->snd>.12){q->snd=T;ev(1,q->x,q->rc,vn);}}}}}}
#define NC 12
static int nf;static float w2,ph2;static float seed0,ph0;static void dump(int ph){nf++;if(quiet)return;int c=0;for(int i=0;i<n;i++){B*q=b+i;float o[NC]={q->x,q->y,q->r*expf(-q->e),q->r*expf(q->e*.9f),q->ax,q->seed,q->ph,q->age,w2,seed0,ph2,(float)q->gen};/* 2: semiasse lungo ax 3: di traverso */fwrite(o,4,NC,fb);c++;}float m[16]={(float)T,(float)c,(float)ph,0};for(int k=0;k<NN;k++){m[4+k]=tip[k];m[9+k]=st[k]==3?tp[k]:-1;}fwrite(m,4,16,fm);}
static float X0,Y0,VX0,VY0;
static void start(long s){sd=88172645463325252ULL+s*7919ULL*104729ULL;for(int i=0;i<30;i++)rf();n=1;fin=0;memset(b,0,sizeof b);float a=rf()*6.283f,rr=rf()*180,ab=rf()*6.283f;X0=CX+cosf(ab)*rr;Y0=CY+sinf(ab)*rr;VX0=cosf(a)*300;VY0=sinf(a)*300;b[0]=(B){.x=X0,.y=Y0,.vx=VX0,.vy=VY0,.r=R0,.rc=R0,.age=9,.snd=-1};nuova(b);b[0].ph=30;seed0=b[0].seed;ph0=b[0].ph;w2=0;T=0;nf=0;int f=rf()*4.99f;for(int k=0;k<NN;k++){dx_[k]=cosf(FI[k]);dy_[k]=sinf(FI[k]);ox[k]=CX-dy_[k]*OF[k];oy[k]=CY+dx_[k]*OF[k];st[k]=0;tp[k]=0;tip[k]=S0;rest[k]=k==f?.06f:.45f+2.2f*rf();}miss=strikes=cuts=0;}
int main(int ac,char**av){if(getenv("RMIN"))RMIN=atof(getenv("RMIN"));if(getenv("Q"))Q=atof(getenv("Q"));const float dt=1.f/(FPS*SUB);long A,Z;int cerca=!strcmp(av[1],"cerca");if(cerca){A=atol(av[2]);Z=atol(av[3]);quiet=1;}else{A=Z=atol(av[1]);fe=fopen("ev.bin","wb");fb=fopen("balls.bin","wb");fm=fopen("meta.bin","wb");}
 for(long s=A;s<=Z;s++){start(s);double tc=0,big=0,t30=0,t10=0;int ms=0,mm=0,ok=1;
  while(T<20){dump(0);for(int k=0;k<SUB;k++){aghi(dt);step(dt);T+=dt;}if(n>1&&!tc){tc=T;ms=strikes;mm=miss;}if(tc){int g=0;for(int i=0;i<n;i++)if(b[i].gen<=1)g=1;if(g)big=T;}if(n>=30&&!t30)t30=T;if(n>=10&&!t10)t10=T;
   if(cerca&&((n==1&&T>6.4)||(tc&&(tc<3.9||mm<4||ms<6))||(tc&&T>tc+4.0&&big<tc+2.6)||(T>tc+4.6&&tc&&n<10)||(T>11.5&&n<30))){ok=0;break;}
   if(fill()>=FILL)break;}
  if(!ok||fill()<FILL){if(!cerca)printf("non si riempie n %d fill %.2f\n",n,fill());if(cerca)continue;}
  int N0=n;double tz=T;ev(8,540,n,0);fin=1;for(int k=0;k<NN;k++)if(st[k]==0)rest[k]=99;
  while(1){dump(1);for(int k=0;k<SUB;k++){aghi(dt);step(dt);T+=dt;}int a=1;for(int k=0;k<NN;k++)if(st[k])a=0;if(a&&T-tz>.9)break;if(T-tz>3)break;}
  double tq=T;if(cerca){printf("%.2f seme %ld primo %.2f colpi a vuoto %d vicini %d | grossa fino a %.1f n30 %.1f fine %.2f n %d t10 %.1f\n",-(big-tc),s,tc,ms-1,mm,big,t30,tz,n,t10);fflush(stdout);continue;}
  fin=2;for(int k=0;k<NN;k++){st[k]=1;tp[k]=-.045f*k;ev(3,ox[k]-dx_[k]*400,k,1);}
  /* chi resta: la bolla piu lontana da tutti gli aghi, vicino al centro */
  int sv=-1;float bs=-1;for(int i=0;i<n;i++){B*q=b+i;float dm=1e9,ta=0;for(int k=0;k<NN;k++){float X=q->x-ox[k],Y=q->y-oy[k],s_=X*dx_[k]+Y*dy_[k],d=fabsf(-X*dy_[k]+Y*dx_[k]);if(s_>S1)d=hypotf(d,s_-S1);float u_=(s_-S0+46)/(S1-S0+46);u_=u_<0?0:u_>1?1:u_;if(d<dm){dm=d;ta=.60f+.045f*k+.155f*sqrtf(u_)+.01f;}}q->tp=tq+ta+(dm<q->r?(rf()*.03f):dm/150.f+rf()*.10f);float c=hypotf(q->x-CX,q->y-CY);if(dm>bs&&c<230){bs=dm;sv=i;}}
  b[sv].tp=1e9;int sid=b[sv].id=-7;double tl=0;while(n>1){dump(2);for(int k=0;k<SUB;k++){aghi(dt);step(dt);T+=dt;for(int i=0;i<n;)if(T>=b[i].tp){ev(9,b[i].x,b[i].r,n);b[i]=b[--n];}else i++;}tl=T;if(T>tq+6)break;}(void)sid;
  ev(10,b[0].x,R0,0);
  while(1){int a=1;for(int k=0;k<NN;k++)if(st[k]==3||st[k]==2)a=0;if(a||T-tl>.5)break;dump(2);for(int k=0;k<SUB;k++){aghi(dt);step(dt);T+=dt;}}
  B*q=b;float px=q->x,py=q->y,pvx=q->vx,pvy=q->vy,r0=q->r;int NM=1.75*FPS;float D=NM/(float)FPS;for(int k=0;k<NN;k++)if(st[k]==3){st[k]=4;tp[k]=0;ev(6,ox[k],k,0);}
  for(int f=0;f<NM;f++){float u=f/(float)NM;w2=sm((u-.15f)/.6f);ph2=ph0-(D-f/(float)FPS);dump(3);for(int k=0;k<SUB;k++){aghi(dt);float w=14;q->ev+=(-w*w*q->e-2*.13f*w*q->ev)*dt;q->e+=q->ev*dt;q->ph+=dt;T+=dt;}float v=(f+1)/(float)NM,u2=v*v,u3=u2*v,h0=2*u3-3*u2+1,h1=u3-2*u2+v,h2=-2*u3+3*u2,h3=u3-u2;q->x=h0*px+h1*D*pvx+h2*X0+h3*D*VX0;q->y=h0*py+h1*D*pvy+h2*Y0+h3*D*VY0;q->age=9;float g=sm(v/.8f);q->r=r0+(R0-r0)*g;if(f==(int)(NM*.25)){q->ev+=1.6f;q->ax=atan2f(VY0,VX0);}q->e*=1-.16f*u2;}
  float mt=0;for(int k=0;k<NN;k++)if(fabsf(tip[k]-S0)>mt)mt=fabsf(tip[k]-S0);
  printf("seme %ld primo %.2f colpi a vuoto %d vicini %d | grossa fino a %.1f, piena %.2f n %d, onda %.2f, e finale %.4f aghi %.2f durata %.2f\n",s,tc,ms-1,mm,big,tz,N0,tl-tq,q->e,mt,nf/60.);}
}
