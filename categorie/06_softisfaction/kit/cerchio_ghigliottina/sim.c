/* cerchio_ghigliottina: tre lame pesanti cadono nelle loro scanalature, ognuna col suo ritmo; le biglie toccate dal filo si dividono.
   La biglia d'oro non deve mai essere presa: si cerca la partita, non la si pilota. Se l'oro viene tagliato si torna indietro di 1-3 s
   e si ritira a sorte il ritmo delle lame (stessa fisica, altra partita).      ./sim SEME -> balls.bin meta.bin ev.bin */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define MAXB 700
#define FPS 60
#define SUB 10
#define CX 540.f
#define CY 1120.f
#define RR 440.f
#define NL 3
#define UP 666.f        /* filo a riposo, appena sopra il cerchio */
#define DOWN 1549.f
#define HW 23.f
#define TAP 84.f        /* tratto affilato */
#define BL 178.f        /* lunghezza lama */
#define BHW 36.f        /* mezzo blocco */
#define BH 124.f
typedef struct{float x,y,vx,vy,r,rc,R0,age,s,nx,ny,snd,wz;float q[4];int col,gold,id,gen;}B;
typedef struct{int st;float t,rest,tip,v;int nm;}LM;
typedef struct{B b[MAXB];int n,ids;LM L[NL];unsigned long long sd;double T;int drops,miss,ne;double t1;float last;int fin;double tf;}S;
static S A;static float XL[NL]={CX-234,CX,CX+234};
static float RMIN=23.f,Q=.87f,PACK=.80f;static int NEND=170;
static float rf(){A.sd^=A.sd<<13;A.sd^=A.sd>>7;A.sd^=A.sd<<17;return (A.sd%1000003)/1000003.f;}
static float ev_[400000][5];static int quiet;
static void ev(int ty,float x,float r,float v){if(A.ne<399999){float*e=ev_[A.ne++];e[0]=A.T;e[1]=ty;e[2]=x;e[3]=r;e[4]=v;}}
/*0 biglia-biglia 1 anello 2 taglio 3 scatto (lama libera) 4 botta in fondo 5 risale 6 arrivata su 7 mancata per poco 8 contro la lama*/
static float sm(float x){x=x<0?0:x>1?1:x;return x*x*(3-2*x);}
static float ritmo(){float k=sm((A.T-4.f)/2.6f);return (.45f+1.15f*rf())*(1-.80f*k)+.04f;}
static float hwf(float Y){/* Y<=0 sopra il filo */if(Y>-TAP)return 1+(HW-1)*(-Y/TAP);if(Y>-BL)return HW;return BHW;}
static void rot(B*q,float dt){float r=fmaxf(q->r,16);float wx=-q->vy/r*.8f,wy=q->vx/r*.8f,wz=q->wz;float h=.5f*dt;float a=q->q[0],b=q->q[1],c=q->q[2],d=q->q[3];
 q->q[0]=a-h*(wx*b+wy*c+wz*d);q->q[1]=b+h*(wx*a+wy*d-wz*c);q->q[2]=c+h*(wy*a+wz*b-wx*d);q->q[3]=d+h*(wz*a+wx*c-wy*b);float l=0;for(int i=0;i<4;i++)l+=q->q[i]*q->q[i];l=1/sqrtf(l);for(int i=0;i<4;i++)q->q[i]*=l;}
static int cut(int i,int k){B o=A.b[i];if(o.age<.22f||A.n>=MAXB-1)return 0;if(o.gold)return -1;float rc=o.rc*Q;if(rc<RMIN)rc=RMIN*(.94f+.12f*rf());float R=o.r,dx=o.x-XL[k];(void)dx;
 for(int c=0;c<2;c++){B q=o;float s=c?1:-1;q.nx=s;q.ny=0;q.R0=R;q.rc=rc;q.s=0;q.age=0;q.gen=o.gen+1;q.id=c?A.ids++:o.id;if(c)q.col=1+(o.col-1+1+(int)(rf()*4))%6;q.r=fminf(.5f*R,rc);q.x=XL[k]+s*(.5f*R+3);q.y=o.y;float kk=70+R*1.5f;q.vx=o.vx*.25f+s*kk;q.vy=o.vy*.6f+(rf()-.5f)*60;q.wz=(rf()-.5f)*4;if(c)A.b[A.n++]=q;else A.b[i]=q;}
 ev(2,o.x,R,A.n);return 1;}
static int pa[40000],pb[40000],np,head[40*40],nxt[MAXB];
static void pairs(){float rm=0;for(int i=0;i<A.n;i++)if(A.b[i].r>rm)rm=A.b[i].r;float c=2*rm+3;/* due livelli non servono: poche centinaia */if(A.n<60){np=0;for(int i=0;i<A.n;i++)for(int j=0;j<i;j++){float dx=A.b[i].x-A.b[j].x,dy=A.b[i].y-A.b[j].y,r=A.b[i].r+A.b[j].r+3;if(dx*dx+dy*dy<r*r){pa[np]=i;pb[np++]=j;}}return;}
 /* griglia sulle piccole, le grosse a mano */float cs=2*32+3;int W=14;for(int i=0;i<W*W;i++)head[i]=-1;np=0;for(int i=0;i<A.n;i++){B*u=A.b+i;for(int j=0;j<i;j++)if(A.b[j].r>32||u->r>32){float dx=u->x-A.b[j].x,dy=u->y-A.b[j].y,r=u->r+A.b[j].r+3;if(dx*dx+dy*dy<r*r&&np<39999){pa[np]=i;pb[np++]=j;}}if(u->r>32)continue;int x=(u->x-CX+450)/cs,y=(u->y-CY+450)/cs;x=x<0?0:x>=W?W-1:x;y=y<0?0:y>=W?W-1:y;for(int Y=y-1;Y<=y+1;Y++)for(int X=x-1;X<=x+1;X++)if(X>=0&&Y>=0&&X<W&&Y<W)for(int j=head[Y*W+X];j>=0;j=nxt[j]){float dx=u->x-A.b[j].x,dy=u->y-A.b[j].y,r=u->r+A.b[j].r+3;if(dx*dx+dy*dy<r*r&&np<39999){pa[np]=i;pb[np++]=j;}}nxt[i]=head[y*W+x];head[y*W+x]=i;}(void)c;}
static float fill(){float a=0;for(int i=0;i<A.n;i++)a+=A.b[i].rc*A.b[i].rc;return a/((RR-12)*(RR-12));}
/* 0 riposo 1 caduta 2 fondo 3 risalita. ritorna -1 se l'oro e' stato tagliato */
static int lame(float dt){for(int k=0;k<NL;k++){LM*l=A.L+k;float t0=l->tip;l->t+=dt;
  if(l->st==0){l->tip=UP;if(l->t>=l->rest){l->st=1;l->t=0;ev(3,XL[k],k,0);l->nm=0;}}
  else if(l->st==1){float u=l->t-.09f;/* un respiro dopo lo scatto */if(u>0){l->tip=UP+.5f*13200*u*u;}if(l->tip>=DOWN){l->tip=DOWN;l->st=2;l->t=0;ev(4,XL[k],k,1);A.drops++;}
    for(int i=0;i<A.n;i++){B*q=A.b+i;float dx=fabsf(q->x-XL[k]);float yc=q->y-.25f*q->r;if(t0<yc&&l->tip>=yc){if(dx<q->r*.90f){int c=cut(i,k);if(c<0)return -1;}else if(dx<q->r+HW+46&&q->r>40){A.miss++;l->nm=1;ev(7,q->x,q->gold,dx-q->r);}}}}
  else if(l->st==2){float h=.30f-.16f*sm((A.T-4.f)/3.2f);l->tip=DOWN-7*expf(-l->t*18)*fabsf(sinf(l->t*38));if(A.fin)continue;if(l->t>h){l->st=3;l->t=0;ev(5,XL[k],k,0);}}
  else{float D=1.02f-.47f*sm((A.T-4.f)/3.2f);float u=l->t/D;l->tip=DOWN+(UP-DOWN)*sm(u);if(u>=1){l->tip=UP;l->st=0;l->t=0;l->rest=ritmo();ev(6,XL[k],k,0);}}
  l->v=(l->tip-t0)/dt;}return 0;}
static void step(float dt){int n=A.n;float SP=n<10?345:n<30?300:n<90?235:n<180?175:120;if(A.fin)SP=40;
 for(int i=0;i<n;i++){B*q=A.b+i;q->age+=dt;float v=hypotf(q->vx,q->vy)+1e-3f;float sp=SP;float k=1+(sp/v-1)*(v<sp?1.1f:1.7f)*dt;q->vx*=k;q->vy*=k;if(v>850){q->vx*=850/v;q->vy*=850/v;}q->x+=q->vx*dt;q->y+=q->vy*dt;rot(q,dt);
  if(q->s<1){q->s+=dt/.34f;if(q->s>1)q->s=1;float a=fminf(.5f*q->R0,q->rc);q->r=a+(q->rc-a)*sm(q->s);}}
 pairs();
 for(int it=0;it<4;it++){for(int k=0;k<np;k++){B*u=A.b+pa[k],*w=A.b+pb[k];float dx=u->x-w->x,dy=u->y-w->y,d2=dx*dx+dy*dy,rr=u->r+w->r;if(d2>=rr*rr)continue;float d=sqrtf(d2)+1e-5f;dx/=d;dy/=d;float mu=u->r*u->r,mw=w->r*w->r,iu=mw/(mu+mw),iw=1-iu,pen=(rr-d)*.42f;if(pen>1.6f)pen=1.6f;u->x+=dx*pen*iu;u->y+=dy*pen*iu;w->x-=dx*pen*iw;w->y-=dy*pen*iw;
   float vn=(u->vx-w->vx)*dx+(u->vy-w->vy)*dy;if(vn<0){float J=-(n<200?1.88f:1.6f)*vn;u->vx+=dx*J*iu;u->vy+=dy*J*iu;w->vx-=dx*J*iw;w->vy-=dy*J*iw;if(-vn>60&&A.T-u->snd>.08&&A.T-w->snd>.08){u->snd=w->snd=A.T;ev(0,(u->x+w->x)/2,fminf(u->rc,w->rc),-vn);}}}
  for(int i=0;i<n;i++){B*q=A.b+i;
   for(int k=0;k<NL;k++){LM*l=A.L+k;float dx=q->x-XL[k],Y=q->y-l->tip;if(fabsf(dx)>BHW+q->r||Y>q->r||Y<-BL-BH-q->r)continue;float s=dx>=0?1:-1,ax=fabsf(dx);float nx=s,ny=0,pen=0;
    float top=-BL-BH+BHW;/* cupola */
    if(Y<top){float dd=hypotf(dx,Y-top);pen=BHW+q->r-dd;if(pen>0){nx=dx/(dd+1e-4f);ny=(Y-top)/(dd+1e-4f);}}
    else if(Y>0){float dd=hypotf(dx,Y);pen=q->r+1-dd;if(l->v>300&&ax<.9f*q->r)pen=0;if(pen>0){nx=dx/(dd+1e-4f);ny=Y/(dd+1e-4f);}}
    else{float h=hwf(Y);if(Y<-BL||Y>=-BL)pen=h+q->r-ax;if(l->v>300&&Y>-q->r*1.3f&&ax<.9f*q->r)pen=0;if(Y>-BL&&Y-q->r*.7f<-BL&&BHW+q->r*.7f>ax&&BHW+q->r*.7f-ax<30&&0)pen=0;}
    if(pen<=0)continue;float c=fminf(pen,l->v>300?6:3.2f);q->x+=nx*c;q->y+=ny*c;float vs=l->v*ny;if(vs>0)vs*=.25f;float vn=q->vx*nx+q->vy*ny-(ny<0?l->v*ny*-1*-1:0)*0;if(ny<-.05f)vn=q->vx*nx+(q->vy-l->v)*ny;if(vn<0){q->vx-=1.8f*vn*nx;q->vy-=1.8f*vn*ny;if(it==0&&-vn>90&&A.T-q->snd>.09){q->snd=A.T;ev(8,q->x,q->rc,-vn);}}}
   float dx=q->x-CX,dy=q->y-CY,d=hypotf(dx,dy),L=RR-13-q->r;if(d>L){dx/=d;dy/=d;q->x-=dx*(d-L);q->y-=dy*(d-L);float vn=q->vx*dx+q->vy*dy;if(vn>0){q->vx-=1.95f*vn*dx;q->vy-=1.95f*vn*dy;float j=(rf()-.5f)*46;q->vx-=dy*j;q->vy+=dx*j;if(vn>60&&A.T-q->snd>.09){q->snd=A.T;ev(1,q->x,q->rc,vn);}}}}}}
/* --- fotogrammi in memoria: si accorciano quando si torna indietro --- */
#define NFM 1800
typedef struct{float*b;int n;float m[12];}FR;static FR F[NFM];static S SN[NFM/6+2];static int nf;
#define NC 14
static void dump(){FR*f=F+nf++;f->n=A.n;f->b=realloc(f->b,A.n*NC*4);for(int i=0;i<A.n;i++){B*q=A.b+i;float*o=f->b+i*NC;float s=sm(q->s),R=q->r,x=q->x,y=q->y,clp=99;if(q->s<1){R=q->R0+(q->rc-q->R0)*s;float off=fminf(.5f*q->R0,q->rc)*(1-s);(void)off;x=q->x-q->nx*(q->r-(R*s+0*(1-s)))*1;x=q->x-q->nx*(.5f*q->R0)*(1-s);clp=(R+2)*s;}
  o[0]=x;o[1]=y;o[2]=R;o[3]=q->col;memcpy(o+4,q->q,16);o[8]=q->nx;o[9]=q->ny;o[10]=clp;o[11]=q->gold;o[12]=q->vx;o[13]=q->vy;}
 float*m=f->m;m[0]=A.T;m[1]=A.n;for(int k=0;k<3;k++){m[2+k]=A.L[k].tip;m[5+k]=A.L[k].st;m[8+k]=A.L[k].t;}m[11]=A.fin;}
static void start(long seed){memset(&A,0,sizeof A);A.sd=88172645463325252ULL+seed*7919ULL*104729ULL;for(int i=0;i<30;i++)rf();A.n=2;A.ids=2;for(int i=0;i<2;i++){float a=rf()*6.283f;B*q=A.b+i;*q=(B){.r=i?90:78,.age=9,.s=1,.snd=-1,.col=i?1:0,.gold=!i,.id=i};q->rc=q->R0=q->r;q->x=CX+(i?-1:1)*(150+rf()*60);q->y=CY+(rf()-.5f)*380;q->vx=cosf(a)*345;q->vy=sinf(a)*345;for(int j=0;j<4;j++)q->q[j]=rf()-.5f;q->wz=(rf()-.5f)*2;}
 for(int k=0;k<NL;k++){A.L[k].tip=UP;A.L[k].rest=.12f+(k==1?0:.35f+rf()*1.2f);A.L[k].rest=.1f+1.3f*rf();}A.L[(int)(rf()*2.99f)].rest=.10f+.12f*rf();nf=0;}
int main(int ac,char**av){long s0=atol(av[1]);const float dt=1.f/(FPS*SUB);if(getenv("NEND"))NEND=atoi(getenv("NEND"));if(getenv("RMIN"))RMIN=atof(getenv("RMIN"));if(getenv("PACK"))PACK=atof(getenv("PACK"));
 for(long s=s0*1000003;;s++){/* 1: apertura, da 3,4 a 5,2 s senza prese e con almeno 3 mancate di poco */start(s);int ok=1;double lastm=0,gap=0;int m0=0;while(A.T<5.6){for(int k=0;k<SUB;k++){if(lame(dt)<0){ok=0;break;}step(dt);A.T+=dt;}if(A.miss>m0){m0=A.miss;if(A.T-lastm>gap)gap=A.T-lastm;lastm=A.T;}if(!ok||A.n>2)break;}
  if(!ok||A.n<3||A.T<3.5||A.miss<4||gap>1.35)continue;double tc=A.T;int mi=A.miss;
  /* rigioca da capo uguale, registrando */start(s);int tries=0;double best=0;
  while(1){if(nf%6==0)SN[nf/6]=A;dump();int bad=0;for(int k=0;k<SUB;k++){if(lame(dt)<0){bad=1;break;}step(dt);A.T+=dt;}
   if(!A.fin&&(A.n>=NEND||(fill()>PACK&&A.n>110))){A.fin=1;A.tf=A.T;for(int k=0;k<NL;k++){LM*l=A.L+k;if(l->st==0){l->rest=l->t+.10f+.22f*k*0+.18f*rf();}}}
   if(A.fin==1){/* ultima caduta: ognuna scende un'ultima volta e resta giu */int g=1;for(int k=0;k<NL;k++){LM*l=A.L+k;if(l->st!=2)g=0;}if(g&&A.T-A.tf>.4){A.fin=2;A.tf=A.T;}}
   if(A.fin==2&&A.T-A.tf>.9)break;
   if(!bad&&A.T>21.6||(A.T>10.&&A.n<13)||(A.T>13.5&&A.n<34)){bad=1;}
   if(bad){if(++tries>6000){fprintf(stderr,"seme %ld: niente, meglio %.1f\n",s,best);break;}if(A.T>best)best=A.T;static unsigned long long z=1234567;double back=.5+rf()*2.2+(tries%40==0?3:0)+(tries%400==0?6:0);int f=(int)((A.T-back)*FPS/6);int f0=(int)((tc+.15)*FPS/6)+1;if(f<f0)f=f0;if(f>(nf-1)/6)f=(nf-1)/6;A=SN[f];nf=f*6;z=z*6364136223846793005ULL+1442695040888963407ULL;A.sd^=z|1;for(int i=0;i<9;i++)rf();for(int k=0;k<NL;k++)if(A.L[k].st==0)A.L[k].rest=A.L[k].t+.04f+ritmo()*rf();}
  }
  if(A.fin!=2)continue;
  FILE*fb=fopen("balls.bin","wb"),*fm=fopen("meta.bin","wb"),*fe=fopen("ev.bin","wb");for(int i=0;i<nf;i++){fwrite(F[i].b,4*NC,F[i].n,fb);fwrite(F[i].m,4,12,fm);}fwrite(ev_,20,A.ne,fe);
  int gm=0,late=0,cor=0,pz=-1;for(int i=240;i<nf;i++)for(int j=0;j<F[i].n;j++){float*o=F[i].b+j*NC;if(o[11]<.5f)continue;int z=o[0]<XL[0]?0:o[0]<XL[1]?1:o[0]<XL[2]?2:3;if(z!=pz){cor++;pz=z;}}for(int i=0;i<A.ne;i++)if(ev_[i][1]==7&&ev_[i][3]==1){gm++;if(ev_[i][0]>nf/60.-6)late++;}
  printf("seme %ld primo taglio %.2f mancate prima %d | n %d fill %.2f cadute %d oro sfiorato %d (ultimi 6 s: %d) corsie %d ritorni %d durata %.2f\n",s,tc,mi,A.n,fill(),A.drops,gm,late,cor,tries,nf/60.);return 0;}}
