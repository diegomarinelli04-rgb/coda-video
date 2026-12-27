#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define MAXB 1400
#define FPS 60
#define SUB 10
#define G 2600.f
#define XL 60.f
#define XR 1020.f
#define YT 440.f
#define PR 1450.f
#define CR 90.f
typedef struct{float x,y,vx,vy,r,rc,R0,age,s,nx,ny,snd;int col,gen;float z,vz;}B;
B b[MAXB];int n=0;
typedef struct{float x,y,vx,vy,r,life,l0;int col;}P;P p[3000];int np=0;
unsigned long long sd=88172645463325252ULL;
float rf(){sd^=sd<<13;sd^=sd>>7;sd^=sd<<17;return (sd%1000003)/1000003.f;}
FILE*fe,*fb,*fm;double T=0;
void ev(int ty,float x,float r,float v){float e[5]={(float)T,(float)ty,x,r,v};fwrite(e,4,5,fe);}
/* ty:0 ball-ball 1 wall 2 cut 3 piston up 4 piston down 5 knife 6 sides in 7 crack 8 boom 9 knife arrive 10 piston-ball*/
float RMIN=14.5f,COOL=.55f;int NMAX=1000;
float pist[3],pv[3];float knife,kv;float side=0;
float BX=540,BY=850,BR=120;float SY=1010,SR=100;
float sm(float x){x=x<0?0:x>1?1:x;return x*x*(3-2*x);}
float pf(double t,int k){double a=t-1.75-k*.55;if(a<0)return 0;a=fmod(a,1.65);
 if(a<.13)return a/.13; if(a<.26)return 1; if(a<1.0)return 1-sm((a-.26)/.74);return 0;}
double TS=11.0,TK=19.0;
float kf(double t){double a=t-TK;if(a<0)return 0;a=fmod(a,1.65);if(a<.12)return a/.12;if(a<.4)return 1;if(a<1.0)return 1-sm((a-.4)/.6);return 0;}
void drops(float x,float y,float R,int col,float nx,float ny){int k=R>40?26:R>25?14:R>18?7:4;
 for(int i=0;i<k&&np<2900;i++){float a=rf()*6.283f,v=120+rf()*520;p[np++]=(P){x+nx*0,y,cosf(a)*v-ny*0,sinf(a)*v-260,2.f+rf()*rf()*(R*.1f+2.5f),0,.45f+rf()*.5f,col};}}
int cut(int i,float nx,float ny,float kx,float ky){
 if(n>=NMAX||b[i].age<COOL)return 0;B o=b[i];float rc=o.rc*.82f;if(rc<RMIN)rc=RMIN;float R=o.r;
 for(int c=0;c<2;c++){B q=o;float s=c?-1:1;q.nx=s*nx;q.ny=s*ny;q.R0=R;q.rc=rc;q.s=0;q.age=-rf()*.25f;q.gen=o.gen+1;
  q.col=c?(o.col+1)%9:(o.col+1+(o.gen>2?(int)(rf()*3):0))%9;q.r=.45f*R;if(q.r>rc)q.r=rc;
  q.x=o.x+q.nx*.45f*R;q.y=o.y+q.ny*.45f*R;float k=140+R*2.2f;q.vx=o.vx*.5f+q.nx*k+kx;q.vy=o.vy*.5f+q.ny*k+ky;
  if(c)b[n++]=q;else b[i]=q;}
 drops(o.x,o.y,R,o.col,nx,ny);ev(2,o.x,R,n);return 1;}
void hitk(B*q,float nx,float ny,float pen,float sx,float sy,float e,int ty,float mu){
 q->x+=nx*pen;q->y+=ny*pen;float rx=q->vx-sx,ry=q->vy-sy;float vn=rx*nx+ry*ny;
 if(vn<0){float ee=-vn>130?e:0;q->vx-=(1+ee)*vn*nx;q->vy-=(1+ee)*vn*ny;float tx=-ny,ty_=nx,vt=rx*tx+ry*ty_;q->vx-=mu*vt*tx;q->vy-=mu*vt*ty_;
  if(-vn>110&&T-q->snd>.06){q->snd=T;ev(ty,q->x,q->rc,-vn);}}}
int pa[60000],pb_[60000],npair;
static int head[64*64],nxt[MAXB];
void pairs(){float rm=0;for(int i=0;i<n;i++)if(b[i].r>rm)rm=b[i].r;float c=2*rm+4;int W=1100/c+3,H=2200/c+3;if(W>64)W=64;if(H>64)H=64;
 for(int i=0;i<W*H;i++)head[i]=-1;npair=0;
 for(int i=0;i<n;i++){int cx=b[i].x/c+1,cy=b[i].y/c+1;cx=cx<0?0:cx>=W?W-1:cx;cy=cy<0?0:cy>=H?H-1:cy;
  for(int Y=cy-1;Y<=cy+1;Y++)for(int X=cx-1;X<=cx+1;X++)if(X>=0&&Y>=0&&X<W&&Y<H)for(int j=head[Y*W+X];j>=0;j=nxt[j]){float dx=b[i].x-b[j].x,dy=b[i].y-b[j].y,rr=b[i].r+b[j].r+3;if(dx*dx+dy*dy<rr*rr&&npair<59999){pa[npair]=i;pb_[npair++]=j;}}
  nxt[i]=head[cy*W+cx];head[cy*W+cx]=i;}}
void step(float dt,float jit){
 for(int i=0;i<n;i++){B*q=b+i;q->age+=dt;q->vy+=G*dt;if(jit>0){q->vx+=(rf()-.5f)*jit;q->vy+=(rf()-.5f)*jit;}
  float v=hypotf(q->vx,q->vy);if(v>2300){q->vx*=2300/v;q->vy*=2300/v;}q->x+=q->vx*dt;q->y+=q->vy*dt;
  if(q->s<1){q->s+=dt/.26f;if(q->s>1)q->s=1;float a=.45f*q->R0;if(a>q->rc)a=q->rc;q->r=a+(q->rc-a)*sm(q->s);}}
 pairs();
 for(int it=0;it<3;it++){
  for(int k=0;k<npair;k++){B*u=b+pa[k],*w=b+pb_[k];float dx=u->x-w->x,dy=u->y-w->y,d2=dx*dx+dy*dy,rr=u->r+w->r;if(d2>=rr*rr)continue;float d=sqrtf(d2)+1e-5f;dx/=d;dy/=d;
   float mu=u->r*u->r,mw=w->r*w->r,iu=mw/(mu+mw),iw=1-iu,pen=(rr-d)*.35f;if(pen>1.6f)pen=1.6f;u->x+=dx*pen*iu;u->y+=dy*pen*iu;w->x-=dx*pen*iw;w->y-=dy*pen*iw;
   float vn=(u->vx-w->vx)*dx+(u->vy-w->vy)*dy;if(vn<0){float e=-vn>120?.6f:0;float J=-(1+e)*vn;u->vx+=dx*J*iu;u->vy+=dy*J*iu;w->vx-=dx*J*iw;w->vy-=dy*J*iw;
    if(-vn>90&&T-u->snd>.06&&T-w->snd>.06){u->snd=w->snd=T;ev(0,(u->x+w->x)/2,u->r<w->r?u->rc:w->rc,-vn);}}}
  int m=n;for(int i=0;i<m;i++){B*q=b+i;float r=q->r;
   if(it==0){ /* saws */
    float cs[3][3]={{BX,BY,BR},{XL-SR-20+side*(SR+20),SY,SR},{XR+SR+20-side*(SR+20),SY,SR}};
    for(int k=0;k<3;k++){if(k&&side<=0)continue;float dx=q->x-cs[k][0],dy=q->y-cs[k][1],d=hypotf(dx,dy)+1e-5f,pen=cs[k][2]+r-d;if(pen<=0)continue;dx/=d;dy/=d;float w=k==2?-1:1;
     float sx=-dy*w*420,sy=dx*w*420;
     hitk(q,dx,dy,pen>6?6:pen,sx,sy,.45f,1,.12f);
     cut(i,-dy,dx,dx*150,dy*150);q=b+i;}}
   if(knife>0.01f&&it==0){float L=440*knife,yk=625;for(int k=0;k<2;k++){float tx=k?XR-L:XL+L;float cx=k?(q->x<tx?tx:q->x):(q->x>tx?tx:q->x);float dx=q->x-cx,dy=q->y-yk,d=hypotf(dx,dy)+1e-5f,pen=13+r-d;if(pen<=0)continue;dx/=d;dy/=d;float sv=(k?-1:1)*kv*440;
      hitk(q,dx,dy,pen>8?8:pen,fabsf(dx)>.7f?sv*.5f:0,0,.4f,1,0);if(kv>0||1)cut(i,0,1,0,0);q=b+i;}}
   /* pistons */
   for(int k=0;k<3;k++){float x0=XL+320*k,x1=x0+320,yt=PR-225*pist[k];float cx=q->x<x0?x0:q->x>x1?x1:q->x,cy=q->y<yt?yt:q->y;float dx=q->x-cx,dy=q->y-cy,d2=dx*dx+dy*dy;
    if(d2<1e-6f){/*inside*/ float ut=q->y-yt; hitk(q,0,-1,fminf(ut+r,14),0,-225*pv[k],.2f,1,.05f);continue;}
    if(d2<r*r){float d=sqrtf(d2);hitk(q,dx/d,dy/d,fminf(r-d,14),0,-225*pv[k],.35f,1,.04f);}}
   /* walls */
   if(q->x<XL+r)hitk(q,1,0,XL+r-q->x,0,0,.6f,1,0);if(q->x>XR-r)hitk(q,-1,0,q->x-XR+r,0,0,.6f,1,0);if(q->y<YT+r)hitk(q,0,1,YT+r-q->y,0,0,.4f,1,0);
   if(q->y<YT+CR){float cx=q->x<XL+CR?XL+CR:q->x>XR-CR?XR-CR:q->x;if(cx!=q->x&&r<CR){float dx=q->x-cx,dy=q->y-YT-CR,d=hypotf(dx,dy);if(d>CR-r)hitk(q,-dx/d,-dy/d,d-CR+r,0,0,.5f,1,0);}}
  }}
 for(int i=0;i<np;){p[i].vy+=G*.7f*dt;p[i].x+=p[i].vx*dt;p[i].y+=p[i].vy*dt;p[i].life+=dt;if(p[i].life>p[i].l0||p[i].x<XL+3||p[i].x>XR-3||p[i].y<YT+3)p[i]=p[--np];else i++;}
}
int nf=0;
void wr(float x,float y,float r,float col,float cl,float nx,float ny,float z){float o[8]={x,y,r,col,cl,nx,ny,z};fwrite(o,4,8,fb);}
void dump(int phase,double te,double hero){int c=0;long pos=ftell(fb);
 for(int i=0;i<np;i++){float k=1-p[i].life/p[i].l0;if(phase<2){wr(p[i].x,p[i].y,p[i].r*sqrtf(k),p[i].col,99,1,0,-1);c++;}}
 for(int i=0;i<n;i++){B*q=b+i;float F=1400;
  if(phase==2){if(q->z>F*.93f)continue;float s=F/(F-q->z);float X=540+(q->x-540)*s,Y=1000+(q->y-1000)*s,R=q->r*s;if(X+R<-60||X-R>1140||Y+R<-60||Y-R>1980)continue;wr(X,Y,R,q->col,99,1,0,q->z);c++;continue;}
  if(q->s<1){float s=sm(q->s),R=q->R0+(q->rc-q->R0)*s,o=.45f*q->R0*(1-s);wr(q->x-q->nx*o,q->y-q->ny*o,R,q->col,(R+2)*s+1*(1-s),q->nx,q->ny,0);}
  else wr(q->x,q->y,q->r,q->col,99,1,0,0);c++;}
 float m[16]={(float)T,(float)n,(float)c,(float)(pos/32),pist[0],pist[1],pist[2],knife,side,(float)phase,(float)te,(float)hero,0};fwrite(m,4,16,fm);nf++;}
int cz(const void*a,const void*c){float d=((B*)a)->z-((B*)c)->z;return d<0?-1:d>0;}
int main(int ac,char**av){if(ac>1)sd+=atoll(av[1])*7919;if(ac>2)COOL=atof(av[2]);if(ac>3)TS=atof(av[3]);if(ac>4)TK=atof(av[4]);
 fe=fopen("ev.bin","wb");fb=fopen("balls.bin","wb");fm=fopen("meta.bin","wb");
 b[n++]=(B){.x=568,.y=560,.r=88,.rc=88,.R0=88,.age=9,.s=1,.nx=1,.snd=-1};
 float dt=1.f/(FPS*SUB);int hot=0;double t1=-1;float ps[3]={0},ks=0;
 int next=1;
 for(;;){
  if(T<.38){dump(0,0,1-T/.38);T+=1./FPS;continue;}
  dump(t1>=0?1:0,t1>=0?T-t1:0,0);
  float jit=0;if(t1>=0){float a=(T-t1)/1.75f;if(a>=1)break;jit=22*a*a;}
  for(int s=0;s<SUB;s++){T+=dt;for(int k=0;k<3;k++){float v=t1>=0?fmaxf(0,pist[k]-dt*2):pf(T,k);pv[k]=(v-pist[k])/dt;if(v>.03f&&pist[k]<=.03f&&pv[k]>0)ev(3,XL+160+320*k,0,1);if(v<.98f&&pist[k]>=.98f&&pv[k]<0)ev(4,XL+160+320*k,0,1);pist[k]=v;}
   float v=t1>=0?fmaxf(0,knife-dt*2):kf(T);kv=(v-knife)/dt;if(v>.03f&&knife<=.03f&&kv>0)ev(5,540,0,1);if(v>=1&&knife<1)ev(9,540,0,1);knife=v;
   float s0=side;side=sm((T-TS)/.9);if(s0==0&&side>0)ev(6,540,0,1);
   step(dt,jit);}
  if(n>=NMAX&&t1<0){t1=T;for(int i=0;i<5;i++){double q=T;T=t1+(double[]){0.05,.55,.95,1.2,1.38}[i];ev(7,540,0,i);T=q;}}
  if(n>=next){fprintf(stderr,"n=%d t=%.2f\n",n,T);next*=2;}
  if(T>75){fprintf(stderr,"timeout n=%d\n",n);break;}
 }
 ev(8,540,0,1);
 for(int i=0;i<n;i++){float dx=b[i].x-540,dy=b[i].y-1000,d=hypotf(dx,dy)+20;float a=atan2f(dy,dx)+(rf()-.5f)*.9f;float v=350+rf()*1500+400*(1-d/700);b[i].vx=cosf(a)*v;b[i].vy=sinf(a)*v*1.25f;b[i].z=0;b[i].vz=-500+rf()*2300;b[i].r=b[i].rc;}
 double t2=T,E=0;for(int f=0;f<2.75*FPS;f++){double u=f/(double)FPS;double ts=u<.1?1.1:u<1.55?.13+.97*exp(-(u-.1)*14):.13+1.5*sm((u-1.55)/.7);
  double ho=u<1.75?0:(u-1.75)/.98;if(ho>1)ho=1;qsort(b,n,sizeof(B),cz);dump(2,E,ho);
  double d=ts/FPS;E+=d;T+=1./FPS;for(int i=0;i<n;i++){b[i].x+=b[i].vx*d;b[i].y+=b[i].vy*d;b[i].z+=b[i].vz*d;b[i].vy+=500*d;}}
 fprintf(stderr,"frames %d dur %.2f boom %.2f\n",nf,nf/60.,t2);}
