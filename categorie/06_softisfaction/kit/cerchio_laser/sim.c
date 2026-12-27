#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define MAXB 2600
#define FPS 60
#define SUB 12
#define CX 540.f
#define CY 1010.f
#define RR 430.f
#define LB 292.f
typedef struct{float x,y,vx,vy,r,rc,R0,age,s,nx,ny,snd;int col,gen;float z,vz;}B;
B b[MAXB];int n=0;typedef struct{float x,y,vx,vy,r,life,l0;int col;}P;P p[4000];int np=0;
unsigned long long sd=88172645463325252ULL;float rf(){sd^=sd<<13;sd^=sd>>7;sd^=sd<<17;return (sd%1000003)/1000003.f;}
FILE*fe,*fb,*fm;double T=0;int quiet=0;
void ev(int ty,float x,float r,float v){if(quiet)return;float e[5]={(float)T,(float)ty,x,r,v};fwrite(e,4,5,fe);}
/*0 palla-palla 1 anello 2 taglio 3 forbice chiude 4 riapre 7 crepitio 8 boom*/
float RMIN=8.3f,COOL=.30f,Q=.845f;int NMAX=2000;float SP=760;
float th[3]={.52f,.52f,.52f},tv[3];double ph[3]={0,-.33,-.66};
float arm[4]={1,0,0,0},OFF[4]={0,3.1415927f,1.5707963f,-1.5707963f},beam=2.6f,OM=2.2f,on=1;int suck=0;
#define HUB 34.f
float ANG[3]={-1.5707963f,.5235988f,2.6179939f};
float sm(float x){x=x<0?0:x>1?1:x;return x*x*(3-2*x);}
#define OPEN .52f
#define SHUT .035f
float tf(double a){/* fase 0..1 */if(a<0)return OPEN;if(a<.075)return OPEN+(SHUT-OPEN)*(a/.075)*(a/.075);if(a<.17)return SHUT;if(a<.52)return SHUT+(OPEN-SHUT)*sm((a-.17)/.35);return OPEN;}
void drops(float x,float y,float R,int col,float vx,float vy){int k=R>35?26:R>20?12:R>12?5:2;for(int i=0;i<k&&np<3900;i++){float a=rf()*6.283f,v=80+rf()*620;p[np++]=(P){x,y,cosf(a)*v+vx*.3f,sinf(a)*v+vy*.3f,1.6f+rf()*rf()*(R*.09f+1.8f),0,.35f+rf()*.45f,col};}}
int cut(int i,float nx,float ny){if(n>=NMAX||b[i].age<COOL)return 0;B o=b[i];float rc=o.rc*Q;if(rc<RMIN)rc=RMIN;float R=o.r;
 for(int c=0;c<2;c++){B q=o;float s=c?-1:1;q.nx=s*nx;q.ny=s*ny;q.R0=R;q.rc=rc;q.s=0;q.age=-rf()*.15f;q.gen=o.gen+1;q.col=c?(o.col+1)%9:(o.col+1+(o.gen>2?(int)(rf()*3):0))%9;q.r=.45f*R;if(q.r>rc)q.r=rc;q.x=o.x+q.nx*.45f*R;q.y=o.y+q.ny*.45f*R;float k=230+R*3;q.vx=o.vx*.4f+q.nx*k;q.vy=o.vy*.4f+q.ny*k;if(c)b[n++]=q;else b[i]=q;}
 drops(o.x,o.y,R,o.col,o.vx,o.vy);ev(2,o.x,R,n);return 1;}
int pa[90000],pb_[90000],npair;static int head[90*90],nxt[MAXB];
void pairs(){float rm=0;for(int i=0;i<n;i++)if(b[i].r>rm)rm=b[i].r;float c=2*rm+3;int W=900/c+3;if(W>90)W=90;float X0=CX-450,Y0=CY-450;for(int i=0;i<W*W;i++)head[i]=-1;npair=0;
 for(int i=0;i<n;i++){int cx=(b[i].x-X0)/c+1,cy=(b[i].y-Y0)/c+1;cx=cx<0?0:cx>=W?W-1:cx;cy=cy<0?0:cy>=W?W-1:cy;for(int Y=cy-1;Y<=cy+1;Y++)for(int X=cx-1;X<=cx+1;X++)if(X>=0&&Y>=0&&X<W&&Y<W)for(int j=head[Y*W+X];j>=0;j=nxt[j]){float dx=b[i].x-b[j].x,dy=b[i].y-b[j].y,rr=b[i].r+b[j].r+2.5f;if(dx*dx+dy*dy<rr*rr&&npair<89999){pa[npair]=i;pb_[npair++]=j;}}nxt[i]=head[cy*W+cx];head[cy*W+cx]=i;}}
void step(float dt,float jit,int cutting){
 for(int i=0;i<n;i++){B*q=b+i;q->age+=dt;if(jit>0){q->vx+=(rf()-.5f)*jit;q->vy+=(rf()-.5f)*jit;}
  float v=hypotf(q->vx,q->vy)+1e-3f;/* energia mantenuta */float t=SP*(n<60?1:n<600?.85f:.7f);float k=1+(t/v-1)*(v<t?1.6f:.9f)*dt;q->vx*=k;q->vy*=k;if(v>1700){q->vx*=1700/v;q->vy*=1700/v;}
  q->x+=q->vx*dt;q->y+=q->vy*dt;if(q->s<1){q->s+=dt/.24f;if(q->s>1)q->s=1;float a=.45f*q->R0;if(a>q->rc)a=q->rc;q->r=a+(q->rc-a)*sm(q->s);}}
 pairs();
 for(int it=0;it<3;it++){
  for(int k=0;k<npair;k++){B*u=b+pa[k],*w=b+pb_[k];float dx=u->x-w->x,dy=u->y-w->y,d2=dx*dx+dy*dy,rr=u->r+w->r;if(d2>=rr*rr)continue;float d=sqrtf(d2)+1e-5f;dx/=d;dy/=d;float mu=u->r*u->r,mw=w->r*w->r,iu=mw/(mu+mw),iw=1-iu,pen=(rr-d)*.35f;if(pen>1.4f)pen=1.4f;u->x+=dx*pen*iu;u->y+=dy*pen*iu;w->x-=dx*pen*iw;w->y-=dy*pen*iw;
   float vn=(u->vx-w->vx)*dx+(u->vy-w->vy)*dy;if(vn<0){float J=-(n<300?1.95f:1.7f)*vn;u->vx+=dx*J*iu;u->vy+=dy*J*iu;w->vx-=dx*J*iw;w->vy-=dy*J*iw;if(-vn>110&&T-u->snd>.07&&T-w->snd>.07){u->snd=w->snd=T;ev(0,(u->x+w->x)/2,u->r<w->r?u->rc:w->rc,-vn);}}}
  int m=n;for(int i=0;i<m;i++){B*q=b+i;float r=q->r;
   if(it==0&&cutting)for(int k=0;k<4;k++){if(arm[k]<.6f)continue;float A=beam+OFF[k],ca=cosf(A),sa=sinf(A),dx=q->x-CX,dy=q->y-CY;float al=dx*ca+dy*sa;if(al<20)continue;float pe=dy*ca-dx*sa;if(fabsf(pe)<OM*al*dt*1.1f+fabsf(q->vy*ca-q->vx*sa)*dt+.4f){if(cut(i,-sa,ca)){q=b+i;break;}}}
   if(!suck){float dx=q->x-CX,dy=q->y-CY,d=sqrtf(dx*dx+dy*dy)+1e-5f;if(d<HUB+r){dx/=d;dy/=d;float pen=HUB+r-d;if(pen>7)pen=7;q->x+=dx*pen;q->y+=dy*pen;float vn=q->vx*dx+q->vy*dy;if(vn<0){q->vx-=1.95f*vn*dx;q->vy-=1.95f*vn*dy;}}}
   float dx=q->x-CX,dy=q->y-CY,d=sqrtf(dx*dx+dy*dy);if(d>RR-6-r){dx/=d;dy/=d;float pen=d-(RR-6-r);q->x-=dx*pen;q->y-=dy*pen;float vn=q->vx*dx+q->vy*dy;if(vn>0){q->vx-=1.98f*vn*dx;q->vy-=1.98f*vn*dy;/*piccola deviazione*/float tx=-dy,ty=dx,j=(rf()-.5f)*60;q->vx+=tx*j;q->vy+=ty*j;if(vn>110&&T-q->snd>.06){q->snd=T;ev(1,q->x,q->rc,vn);}}}
  }}
 for(int i=0;i<np;){P*q=p+i;q->vx*=1-2.2f*dt;q->vy*=1-2.2f*dt;q->x+=q->vx*dt;q->y+=q->vy*dt;q->life+=dt;if(q->life>q->l0||hypotf(q->x-CX,q->y-CY)>RR-8)p[i]=p[--np];else i++;}}
int nf=0;long tot=0;
void wr(float x,float y,float r,float col,float cl,float nx,float ny,float z,float vx,float vy){float o[10]={x,y,r,col,cl,nx,ny,z,vx,vy};fwrite(o,4,10,fb);}
void dump(int phase,double te,double hero){nf++;if(quiet)return;int c=0;
 if(phase<2)for(int i=0;i<np;i++){float k=1-p[i].life/p[i].l0;wr(p[i].x,p[i].y,p[i].r*sqrtf(k),p[i].col,99,1,0,-1,0,0);c++;}
 for(int i=0;i<n;i++){B*q=b+i;float F=1400;if(phase==2){if(q->z>F*.9f)continue;float s=F/(F-q->z);float X=CX+(q->x-CX)*s,Y=CY+(q->y-CY)*s,R=q->r*s;if(X+R<-90||X-R>1170||Y+R<-90||Y-R>2010)continue;wr(X,Y,R,q->col,99,1,0,q->z,(q->vx+(q->x-CX)*q->vz*s/F)*s,(q->vy+(q->y-CY)*q->vz*s/F)*s);c++;continue;}
  if(q->s<1){float s=sm(q->s),R=q->R0+(q->rc-q->R0)*s,o=.45f*q->R0*(1-s);wr(q->x-q->nx*o,q->y-q->ny*o,R,q->col,(R+2)*s+(1-s),q->nx,q->ny,0,0,0);}else wr(q->x,q->y,q->r,q->col,99,1,0,0,q->vx,q->vy);c++;}
 float m[16]={(float)T,(float)n,(float)c,beam,arm[1],arm[2],on,0,0,(float)phase,(float)te,(float)hero};fwrite(m,4,16,fm);}
int cz(const void*a,const void*c){float d=((B*)a)->z-((B*)c)->z;return d<0?-1:d>0;}
int main(int ac,char**av){sd+=atoll(av[1])*7919;for(int i=0;i<20;i++)rf();quiet=ac>2;if(!quiet){fe=fopen("ev.bin","wb");fb=fopen("balls.bin","wb");fm=fopen("meta.bin","wb");}
 float a0=rf()*6.28f;b[n++]=(B){.x=CX,.y=CY-130,.vx=cosf(a0)*SP,.vy=sinf(a0)*SP,.r=62,.rc=62,.R0=62,.age=9,.s=1,.nx=1,.snd=-1};
 float dt=1.f/(FPS*SUB);double t1=-1,tc=-1,t100=0;double TA=4.6,TB=9.6;int e2=0,e4=0;
 for(;;){if(T<.38){dump(0,0,1-T/.38);T+=1./FPS;continue;}dump(t1>=0,t1>=0?T-t1:0,0);if(t1>=0&&T-t1>1.95)break;
  if(t1<0)for(int s=0;s<SUB;s++){T+=dt;OM=2.5f-.5f*sm((T-4.)/1.2)+.35f*sm((T-12)/5.);beam+=OM*dt;arm[1]=sm((T-TA)/.5);arm[2]=arm[3]=sm((T-TB)/.5);if(!e2&&T>TA){e2=1;ev(3,540,0,1);}if(!e4&&T>TB){e4=1;ev(3,540,0,2);}int n0=n;step(dt,0,1);if(n0==1&&n>1)tc=T;if(n>=100&&t100==0)t100=T;}
  else{float u=(T-t1);on=1-sm(u/.35);beam+=2.f*on/FPS;T+=1./FPS;float w=(u-.30f)/1.55f;w=w<0?0:w>1?1:w;float w2=(u+1.f/FPS-.30f)/1.55f;w2=w2<0?0:w2>1?1:w2;
   for(int i=0;i<n;i++){B*q=b+i;float dx=q->x-CX,dy=q->y-CY;float k0=1-w*w*w*.985f,k1=1-w2*w2*w2*.985f;float k=k1/k0;float ro=(.5f+5.5f*w*w)/FPS;float c=cosf(ro),s=sinf(ro);float ox=q->x,oy=q->y;float jx=(rf()-.5f)*2.4f*(1-w),jy=(rf()-.5f)*2.4f*(1-w);q->x=CX+(dx*c-dy*s)*k+jx*(u<.6f);q->y=CY+(dx*s+dy*c)*k+jy*(u<.6f);q->vx=(q->x-ox)*FPS;q->vy=(q->y-oy)*FPS;q->s=1;q->r=q->rc;}np=0;}
  if(n>=NMAX&&t1<0){t1=T;suck=1;ev(7,540,0,0);}if(T>48){printf("%s timeout n=%d\n",av[1],n);return 0;}}
 double t2=T;ev(8,540,0,1);
 for(int i=0;i<n;i++){float a=rf()*6.2831853f;float v=200+rf()*2100;b[i].vx=cosf(a)*v;b[i].vy=sinf(a)*v*1.25f;b[i].z=0;b[i].vz=-700+rf()*2100;}
 double E=0;for(int f=0;f<2.7*FPS;f++){double u=f/(double)FPS;double ts=u<.12?1.2:u<1.5?.17+1.03*exp(-(u-.12)*11):.17+1.5*sm((u-1.5)/.7);double ho=u<1.70?0:(u-1.70)/.98;if(ho>1)ho=1;qsort(b,n,sizeof(B),cz);dump(2,E,ho);double d=ts/FPS;E+=d;T+=1./FPS;for(int i=0;i<n;i++){b[i].x+=b[i].vx*d;b[i].y+=b[i].vy*d;b[i].z+=b[i].vz*d;}}
 printf("%s first %.2f n100 %.1f max %.1f dur %.1f\n",av[1],tc,t100,t1,nf/60.);}
