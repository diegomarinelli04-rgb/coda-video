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
FILE*fe,*fb,*fm;double T=0,TV=0;/* T = tempo fisico, TV = tempo del video */int quiet=0;
void ev(int ty,float x,float r,float v){if(quiet)return;float e[5]={(float)TV,(float)ty,x,r,v};fwrite(e,4,5,fe);}
/*0 palla-palla 1 anello 2 taglio 3 forbice chiude 4 riapre 7 crepitio 8 boom*/
float RMIN=8.3f,COOL=.17f,Q=.845f;int NMAX=2000;float SP=760;
float th[3]={.52f,.52f,.52f},tv[3];double ph[3]={0,-.33,-.66};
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
   for(int k=0;k<3;k++){float ux=-cosf(ANG[k]),uy=-sinf(ANG[k]);float px=CX-ux*RR,py=CY-uy*RR;float dx0=q->x-px,dy0=q->y-py;if(dx0*dx0+dy0*dy0>(LB+r+30)*(LB+r+30))continue;
    for(int h=-1;h<=1;h+=2){/* semilama: bordo interno lungo la direzione ruotata di h*th */float a=h*th[k],c=cosf(a),s=sinf(a);float dx_=ux*c-uy*s,dy_=ux*s+uy*c;float ox=-dy_*h,oy=dx_*h;/*verso l'esterno*/
     float t=(q->x-px)*dx_+(q->y-py)*dy_;float l=t<0?0:t>LB?LB:t;float hw=1.5f+15.f*powf(1-l/LB,.75f);float cx=px+dx_*l+ox*hw,cy=py+dy_*l+oy*hw;float ex=q->x-cx,ey=q->y-cy,d=sqrtf(ex*ex+ey*ey)+1e-5f,pen=hw+r-d;if(pen<=0)continue;ex/=d;ey/=d;
     float inner=-(ex*ox+ey*oy);float w=tv[k]*h;float sx=-(cy-py)*w,sy=(cx-px)*w;
     if(it==0&&inner>.2f&&tv[k]<-1&&cutting){if(cut(i,ox*h,oy*h)){q=b+i;break;}}
     float pp=pen>7?7:pen;q->x+=ex*pp;q->y+=ey*pp;float vn=(q->vx-sx)*ex+(q->vy-sy)*ey;if(vn<0){q->vx-=1.8f*vn*ex;q->vy-=1.8f*vn*ey;if(-vn>150&&T-q->snd>.08){q->snd=T;ev(5,q->x,q->rc,-vn);}}}}
   float dx=q->x-CX,dy=q->y-CY,d=sqrtf(dx*dx+dy*dy);if(d>RR-6-r){dx/=d;dy/=d;float pen=d-(RR-6-r);q->x-=dx*pen;q->y-=dy*pen;float vn=q->vx*dx+q->vy*dy;if(vn>0){q->vx-=1.98f*vn*dx;q->vy-=1.98f*vn*dy;/*piccola deviazione*/float tx=-dy,ty=dx,j=(rf()-.5f)*60;q->vx+=tx*j;q->vy+=ty*j;if(vn>110&&T-q->snd>.06){q->snd=T;ev(1,q->x,q->rc,vn);}}}
  }}
 for(int i=0;i<np;){P*q=p+i;q->vx*=1-2.2f*dt;q->vy*=1-2.2f*dt;q->x+=q->vx*dt;q->y+=q->vy*dt;q->life+=dt;if(q->life>q->l0||hypotf(q->x-CX,q->y-CY)>RR-8)p[i]=p[--np];else i++;}}
int nf=0;long tot=0;float mM[4];/* mancate, rallentatore, x, y */
void wr(float x,float y,float r,float col,float cl,float nx,float ny,float z,float vx,float vy){float o[10]={x,y,r,col,cl,nx,ny,z,vx,vy};fwrite(o,4,10,fb);}
void dump(int phase,double te,double hero){nf++;if(quiet)return;int c=0;
 if(phase<2)for(int i=0;i<np;i++){float k=1-p[i].life/p[i].l0;wr(p[i].x,p[i].y,p[i].r*sqrtf(k),p[i].col,99,1,0,-1,0,0);c++;}
 for(int i=0;i<n;i++){B*q=b+i;float F=1400;if(phase==2){if(q->z>F*.9f)continue;float s=F/(F-q->z);float X=CX+(q->x-CX)*s,Y=CY+(q->y-CY)*s,R=q->r*s;if(X+R<-90||X-R>1170||Y+R<-90||Y-R>2010)continue;wr(X,Y,R,q->col,99,1,0,q->z,(q->vx+(q->x-CX)*q->vz*s/F)*s,(q->vy+(q->y-CY)*q->vz*s/F)*s);c++;continue;}
  if(q->s<1){float s=sm(q->s),R=q->R0+(q->rc-q->R0)*s,o=.45f*q->R0*(1-s);wr(q->x-q->nx*o,q->y-q->ny*o,R,q->col,(R+2)*s+(1-s),q->nx,q->ny,0,0,0);}else wr(q->x,q->y,q->r,q->col,99,1,0,0,q->vx,q->vy);c++;}
 float m[16]={(float)TV,(float)n,(float)c,th[0],th[1],th[2],mM[0],mM[1],mM[2],(float)phase,(float)te,(float)hero,mM[3]};fwrite(m,4,16,fm);}

static unsigned long long SD0=88172645463325252ULL;static float dt=1.f/(FPS*SUB);
void reset(long seed){sd=SD0+(unsigned long long)seed*7919;for(int i=0;i<20;i++)rf();n=0;np=0;T=TV=0;nf=0;for(int k=0;k<3;k++){ph[k]=.55;th[k]=OPEN;tv[k]=0;}
 float a0=rf()*6.2831853f;b[n++]=(B){.x=CX,.y=CY,.vx=cosf(a0)*SP,.vy=sinf(a0)*SP,.r=62,.rc=62,.R0=62,.age=9,.s=1,.nx=1,.snd=-1};}
int att=1,trg=-1;/* att: all'inizio le forbici aspettano la palla e scattano quando trg le chiama */
int shutk;/* forbice che si e chiusa in questo passo */
void adv(int closing,float jit,int cutting){double per=.82-.34*sm((T-5)/7);shutk=-1;for(int k=0;k<3;k++){float v;if(closing){v=th[k]+dt*2;if(v>OPEN)v=OPEN;}else{double o=ph[k];ph[k]+=dt;if(att){if(ph[k]>=.55)ph[k]=.55;if(trg==k){ph[k]=0;o=per;}}else{if(n<400&&ph[k]>.44&&ph[k]<per)for(int i=0;i<n;i++){B*q=b+i;if(q->age<COOL)continue;float ux=-cosf(ANG[k]),uy=-sinf(ANG[k]),X=q->x-CX+ux*RR,Y=q->y-CY+uy*RR,t=(X*ux+Y*uy)/LB,d=fabsf(X*uy-Y*ux)/LB;if(t>.45f&&t<.95f&&d<t*.34f){ph[k]=per;break;}}if(ph[k]>=per)ph[k]-=per;}v=tf(ph[k]);if(ph[k]>=0&&(o<0||o>ph[k]))ev(3,540+300*cosf(ANG[k]),k,1);if(o<.075&&ph[k]>=.075)shutk=k;if(o<.17&&ph[k]>=.17)ev(4,540+300*cosf(ANG[k]),k,1);}tv[k]=(v-th[k])/dt;th[k]=v;}step(dt,jit,cutting);T+=dt;}
/* distanza bordo palla - lame, e posizione lungo la lama */
float gap(int k,B*q,float*tl){float ux=-cosf(ANG[k]),uy=-sinf(ANG[k]);float px=CX-ux*RR,py=CY-uy*RR;float t=(q->x-px)*ux+(q->y-py)*uy;*tl=t/LB;float tc=t<0?0:t>LB?LB:t;return hypotf(q->x-px-ux*tc,q->y-py-uy*tc)-q->r-16*powf(1-tc/LB,.75f);}
#define NMX 32
double nt[NMX];float ng[NMX],nx_[NMX],ny_[NMX];int nm;long tst[NMX+2];int tk[NMX+2],ntr;
typedef struct{B b0;int n,np;double ph[3];float th[3],tv[3];unsigned long long sd;double T;}St;
void save(St*s){s->b0=b[0];s->n=n;s->np=np;memcpy(s->ph,ph,sizeof ph);memcpy(s->th,th,sizeof th);memcpy(s->tv,tv,sizeof tv);s->sd=sd;s->T=T;}
void load(St*s){b[0]=s->b0;n=s->n;np=s->np;memcpy(ph,s->ph,sizeof ph);memcpy(th,s->th,sizeof th);memcpy(tv,s->tv,sizeof tv);sd=s->sd;T=s->T;}
/* prova: se la forbice k scatta adesso, la palla si salva? restituisce la distanza alla chiusura, -1 se viene tagliata, 999 se troppo lontana */
float prova(int k){St s;save(&s);float r=999;int pre=0;{float t;gap(k,b,&t);}for(int i=0;i<(int)(.12*FPS*SUB);i++){trg=i?-1:k;adv(0,0,1);if(n>1){r=-1;break;}if(shutk==k){float t;float g=gap(k,b,&t);r=t>.35f&&t<1.42f?g:999;}}trg=-1;load(&s);return r;}
double teaser(long seed,double lim){reset(seed);quiet=1;att=1;nm=ntr=0;unsigned long long h=seed*2654435761ULL;
#define HR (h^=h<<13,h^=h>>7,h^=h<<17,(h%10007)/10007.f)
 for(int i=0;i<5;i++)(void)HR;double nxt=.10;float want=6+20*HR;int lastk=-1;long st=0;while(T<lim+4&&nm<NMX-1){trg=-1;int fin=T>lim;
  if(T>=nxt&&st%4==0)for(int k=0;k<3;k++){if(ph[k]<.5499)continue;float t,g=gap(k,b,&t);if(g>230||t<.3f||t>1.75f)continue;if(!fin&&k==lastk&&HR<.6f)continue;float r=prova(k);if(fin?r==-1:(r>1.5f&&r<want)){trg=k;tst[ntr]=st;tk[ntr++]=k;lastk=k;nxt=T+.42+.50*HR;want=5+22*HR;break;}}
  adv(0,0,1);st++;if(n>1)return T;if(shutk>=0){float t;nt[nm]=T;ng[nm]=gap(shutk,b,&t);nx_[nm]=(CX+cosf(ANG[shutk])*(RR-LB))*.86f+.14f*b[0].x;ny_[nm]=(CY+sinf(ANG[shutk])*(RR-LB))*.86f+.14f*b[0].y;nm++;}}return -1;}
int cz(const void*a,const void*c){float d=((B*)a)->z-((B*)c)->z;return d<0?-1:d>0;}
int main(int ac,char**av){
 if(!strcmp(av[1],"cerca")){long N=atol(av[2]);for(long s=1;s<=N;s++){double tc=teaser(s,3.4);if(tc<3.3||tc>4.2||nm<4)continue;double g=nt[0];int m=nm;for(int i=1;i<m;i++)if(nt[i]-nt[i-1]>g)g=nt[i]-nt[i-1];if(tc-nt[m-1]>g)g=tc-nt[m-1];int u=0;float q=0;for(int i=0;i<m;i++){u|=1<<tk[i];q+=ng[i];}if(u!=7||nt[0]>.75)continue;printf("%ld %.2f %d %.2f %.1f\n",s,tc,m,g,q/m);}return 0;}
 long seed=atol(av[1]);int solo=ac>2;double tcut=teaser(seed,3.4);int M_=nm;reset(seed);quiet=solo;att=1;long st=0;int it_=0;if(!quiet){fe=fopen("ev.bin","wb");fb=fopen("balls.bin","wb");fm=fopen("meta.bin","wb");}
 double t1=-1,tc=-1,t100=0;float slow=0,acc=0;int miss=0;
 for(;;){dump(t1>=0,t1>=0?TV-t1:0,0);float jit=0;if(t1>=0){float a=(TV-t1)/1.5f;if(a>=1)break;jit=40*a;}
  float want=0;int nn=-1;if(n==1)for(int i=0;i<M_;i++)if(T>nt[i]-.13&&T<nt[i]+.07){want=1;nn=i;}
  if(n==1&&T>tcut-.12){want=1;nn=-2;}
  slow+=(want-slow)*(want?.45f:.16f);mM[1]=slow;if(nn>=0){mM[2]+=(nx_[nn]-mM[2])*(slow<.5?1:.3f);mM[3]+=(ny_[nn]-mM[3])*(slow<.5?1:.3f);}else if(nn==-2){mM[2]+=(b[0].x-mM[2])*.3f;mM[3]+=(b[0].y-mM[3])*.3f;}
  float sp=n==1?1-.74f*slow:n<30?1.35f:1.25f;acc+=SUB*sp;int S=acc;acc-=S;
  for(int s=0;s<S;s++){TV+=1./FPS/S;int n0=n;trg=-1;if(att&&it_<ntr&&tst[it_]==st)trg=tk[it_++];adv(t1>=0,jit,t1<0);st++;if(n0==1&&n>1){att=0;for(int k=0;k<3;k++)if(ph[k]>=.5499)ph[k]=.55+.14*((k+tk[ntr-1])%3);tc=TV;ev(10,b[0].x,miss,1);}if(miss<M_&&T>=nt[miss]-1e-6&&n==1){ev(9,nx_[miss],miss,ng[miss]);miss++;mM[0]=miss;}if(n>=100&&t100==0)t100=TV;}
  if(n>=NMAX&&t1<0){t1=TV;for(int i=0;i<6;i++){double q=TV;TV=t1+(double[]){0.02,.38,.70,.95,1.14,1.30}[i];ev(7,540,0,i);TV=q;}}if(TV>40){printf("%ld timeout n=%d\n",seed,n);return 0;}}
 ev(8,540,0,1);double t2=TV;
 for(int i=0;i<n;i++){float dx=b[i].x-CX,dy=b[i].y-CY,d=hypotf(dx,dy)+8;float a=atan2f(dy,dx)+(rf()-.5f)*.5f;float v=260+rf()*1500+d*1.5f;b[i].vx=cosf(a)*v;b[i].vy=sinf(a)*v*1.2f;b[i].z=0;b[i].vz=-700+rf()*2100;b[i].r=b[i].rc;b[i].nx=b[i].x;b[i].ny=b[i].y;}
 /* esplosione al rallentatore, sospensione, poi il tempo torna indietro e tutto rientra in una pallina */
 double E=0,EM=0;int NA_=.98*FPS,NB=1.06*FPS;ev(11,540,0,1);for(int f=0;f<NA_+NB;f++){double u=f/(double)FPS;double g=1,Ep=E;if(f<NA_){double ts=u<.09?1.1:.02+1.08*exp(-(u-.09)*8);E+=ts/FPS;EM=E;}else{double w=fmin(1,(f-NA_+1)/(.88*NB));E=EM*(1-w*w*w);g=1-pow(w,2.6);}
  double sw=2.4*(1-g);double c=cos(sw),s=sin(sw);for(int i=0;i<n;i++){float X=(b[i].nx-CX+b[i].vx*E)*g,Y=(b[i].ny-CY+b[i].vy*E)*g;float ox=b[i].x,oy=b[i].y;b[i].x=CX+X*c-Y*s;b[i].y=CY+X*s+Y*c;b[i].z=b[i].vz*E*g;b[i].age=0;(void)ox;(void)oy;}
  B*sv=malloc(sizeof(B)*n);memcpy(sv,b,sizeof(B)*n);double de=(E-Ep)*FPS;for(int i=0;i<n;i++){b[i].vx*=de;b[i].vy*=de;b[i].vz*=de;}qsort(b,n,sizeof(B),cz);dump(2,E,f<NA_?0:(f-NA_+1)/(double)NB);memcpy(b,sv,sizeof(B)*n);free(sv);TV+=1./FPS;}
 printf("%ld mancate %d primo taglio %.2f n100 %.1f max %.1f boom %.1f dur %.1f\n",seed,miss,tc,t100,t1,t2,nf/60.);}
