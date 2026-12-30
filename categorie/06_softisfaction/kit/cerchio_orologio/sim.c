/* cerchio_orologio: le lancette sono lame, da mezzogiorno a mezzanotte (12 giri veri della lunga, 1 della corta). la pallina tagliata si divide in due.
   ./sim cerca A B -> semi buoni     ./sim SEME -> balls.bin meta.bin ev.bin */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define MAXB 3000
#define FPS 60
#define LM 432.f
#define LH 285.f
#define HUB 40.f
#define SX (CX+228.f)
#define SY CY
#define SUB 10
#define CX 540.f
#define CY 1030.f
#define RR 465.f
#define HW 140.f     /* mezza larghezza del pistone */
#define D0 392.f     /* faccia a riposo */
#define DM 5.f      /* faccia tutta avanti */
#define R1 98.f
#define CUP 34.f    /* conca della ganascia */
#define LP 12.f
typedef struct{float x,y,vx,vy,r,rc,age,e,ev,ax,snd,pr,hot,sx,sy,sr,del;int col,gen,trap,held,sd[2],tch;}B;
static B b[MAXB];static int n;static unsigned long long sd;static float rf(){sd^=sd<<13;sd^=sd>>7;sd^=sd<<17;return (sd%1000003)/1000003.f;}
static float RMIN=8.1f,Q=.80f;static double T;static int quiet;static FILE*fe,*fb,*fm;
static void ev(int ty,float x,float r,float v){if(quiet)return;float e[5]={(float)T,(float)ty,x,r,v};fwrite(e,4,5,fe);}
/* 0 palla-palla 1 anello 2 divisione 3 pistone parte 4 contatto 5 chiusura 6 ritorno 7 blocco 8 fusione 9 fusione finita */
static float sm(float x){x=x<0?0:x>1?1:x;return x*x*(3-2*x);}
static float TH[2],OM[2],TM=18.6f,PC=1.f,PD=.88f,AGT=.16f,SH;static double KW;static int RS;
static float prof(float t){return sm(t/.55f)*(1.45f+5.2f*powf(t/TM,1.35f))*(1-.93f*sm((t-TM+1.15f)/1.10f));}
static void calib(){double a=0;for(float t=0;t<TM;t+=1e-3f)a+=prof(t)*1e-3;KW=24*3.14159265358979/a;}
static void split(int i,float nx,float ny){B o=b[i];float rc=o.rc*Q;if(rc<RMIN)rc=RMIN*(.94f+.12f*rf());float R=o.r;
 for(int c=0;c<2;c++){B q=o;float s=c?-1:1;q.rc=rc;q.r=R*.72f;if(q.r>rc)q.r=rc;q.age=0;q.e=.42f;q.ev=-2.2f;q.ax=atan2f(nx,-ny)*1.f;/*schiacciata lungo la normale del pistone*/q.gen=o.gen+1;q.col=c?(o.col+1+(int)(rf()*2))%6:o.col;
  float j=(rf()-.5f)*.5f;q.x=o.x+s*nx*.78f*R;q.y=o.y+s*ny*.78f*R;float k=45+R*1.0f;q.vx=o.vx*.3f+s*nx*k-ny*k*j;q.vy=o.vy*.3f+s*ny*k+nx*k*j;q.pr=0;q.hot=1;if(c)b[n++]=q;else b[i]=q;}
 ev(2,o.x,R,n);}
static int pa[60000],pb[60000],np;static int head[64*64],nxt[MAXB];
static void pairs(){float rm=0;for(int i=0;i<n;i++)if(b[i].r>rm)rm=b[i].r;float c=2*rm+3;int W=960/c+3;if(W>64)W=64;c=fmaxf(c,960.f/61);for(int i=0;i<W*W;i++)head[i]=-1;np=0;for(int i=0;i<n;i++){int x=(b[i].x-CX+480)/c+1,y=(b[i].y-CY+480)/c+1;x=x<0?0:x>=W?W-1:x;y=y<0?0:y>=W?W-1:y;for(int Y=y-1;Y<=y+1;Y++)for(int X=x-1;X<=x+1;X++)if(X>=0&&Y>=0&&X<W&&Y<W)for(int j=head[Y*W+X];j>=0;j=nxt[j]){float dx=b[i].x-b[j].x,dy=b[i].y-b[j].y,r=b[i].r+b[j].r+2;if(dx*dx+dy*dy<r*r&&np<59999){pa[np]=i;pb[np++]=j;}}nxt[i]=head[y*W+x];head[y*W+x]=i;}}
static void kick(B*q,float nx,float ny,float v){/* botta: schiacciamento lungo la normale */if(v<70||n>110||q->snd>T-.05&&0)return;float a=atan2f(ny,nx);if(fabsf(q->e)<.08f)q->ax=a;float t=fminf(v*.0075f,3.f)*(q->r>30?1:q->r>20?.6f:.35f);if(q->ev<t)q->ev=t;}
static inline float spine(float p,float L){float q=p/L;q=q<0?0:q>1?1:q;return -(L>350?30.f:36.f)*(1-powf(q,2.4f));}
static void step(float dt,int phase){
 float SP=n<6?250:n<60?250:n<200?200:n<420?150:105;
 for(int i=0;i<n;i++){B*q=b+i;q->age+=dt;q->hot*=1-3*dt;float v=hypotf(q->vx,q->vy)+1e-3f;if(n>1||T>1.2){float k=1+(SP/v-1)*(v<SP?1.3f:1.5f)*dt;q->vx*=k;q->vy*=k;}if(v>900){q->vx*=900/v;q->vy*=900/v;}
  q->x+=q->vx*dt;q->y+=q->vy*dt;q->r+=(q->rc-q->r)*5.f*dt;
  float w=q->r>45?26:q->r>24?36:50;q->ev+=(-w*w*q->e-2*.16f*w*q->ev)*dt;q->e+=q->ev*dt;float em=q->held?.42f:q->r>40?.20f:.13f;if(q->e>em)q->e+=(em-q->e)*fminf(1,14*dt);if(q->e<-.2f)q->e=-.2f;q->held=0;}
 /* lame: il filo passa; superato il centro la pallina e' divisa */
 for(int a=0;a<2;a++){float L=a?LH:LM,ux=sinf(TH[a]),uy=-cosf(TH[a]),tx=-uy,ty=ux;int m=n;for(int i=0;i<m;i++){B*q=b+i;float X=q->x-CX,Y=q->y-CY,p=X*ux+Y*uy,h=X*tx+Y*ty-5;if(p<HUB*.6f||p>L+q->r*.35f){q->sd[a]=0;continue;}
   if(q->sd[a]==0){q->sd[a]=h>0?1:-1;}
   float vb=OM[a]*p,vr=q->vx*tx+q->vy*ty-vb;
   if(q->sd[a]>0){if(h<q->r&&h>-q->r*.2f){float e=.40f*(1-fmaxf(h,0)/q->r);if(q->age>.12f){q->ax=TH[a];if(q->e<e)q->e+=(e-q->e)*fminf(1,30*dt);q->held=1;}if(!q->tch&&q->r>16){q->tch=1;ev(4,q->x,q->r,vb-0);}
      /* trascinata appena */q->vx+=tx*(vb*.35f-(q->vx*tx+q->vy*ty))*2.5f*dt;q->vy+=ty*(vb*.35f-(q->vx*tx+q->vy*ty))*2.5f*dt;}else q->tch=0;
    if(h<=0){if(T<TM&&q->age>AGT&&n<MAXB-2&&(n<260||rf()<PC*(1-PD*sm((n-260)/1500.f)))){float r0=q->r;(void)r0;split(i,tx,ty);/* c=1 davanti, c=0 dietro */
       B*z[2]={b+i,b+n-1};for(int c=0;c<2;c++){float s=((z[c]->x-CX)*tx+(z[c]->y-CY)*ty-5)>0?1:-1;z[c]->sd[a]=s;z[c]->tch=0;float vt=s>0?vb*1.12f+70:-20;float cu=z[c]->vx*tx+z[c]->vy*ty;z[c]->vx+=tx*(vt-cu);z[c]->vy+=ty*(vt-cu);z[c]->ax=TH[a];}
      }else q->sd[a]=-1;}}
   else{float sp=spine(p,L);float pen=q->r-(sp-h);/* lato dorso: rimbalza */if(h>0){q->sd[a]=1;continue;}if(pen>0){float c=pen>1.2f?1.2f:pen;if(n>200)c*=.25f;q->x-=tx*c;q->y-=ty*c;if(vr>0){q->vx-=1.8f*vr*tx;q->vy-=1.8f*vr*ty;kick(q,tx,ty,vr);if(vr>90&&T-q->snd>.1){q->snd=T;ev(1,q->x,q->rc,vr);}}}}
  }}
 pairs();
 for(int it=0;it<4;it++){
  for(int k=0;k<np;k++){B*u=b+pa[k],*w=b+pb[k];float dx=u->x-w->x,dy=u->y-w->y,d2=dx*dx+dy*dy,rr=u->r+w->r;if(d2>=rr*rr)continue;float d=sqrtf(d2)+1e-5f;dx/=d;dy/=d;float mu=u->r*u->r,mw=w->r*w->r,iu=mw/(mu+mw),iw=1-iu,pen=rr-d;float pm=fminf(u->r,w->r);float c=pen*.42f;if(c>1.5f)c=1.5f;u->x+=dx*c*iu;u->y+=dy*c*iu;w->x-=dx*c*iw;w->y-=dy*c*iw;
   float vn=(u->vx-w->vx)*dx+(u->vy-w->vy)*dy;if(vn<0){float J=-(n<300?1.86f:1.5f)*vn;u->vx+=dx*J*iu;u->vy+=dy*J*iu;w->vx-=dx*J*iw;w->vy-=dy*J*iw;if(it==0){kick(u,dx,dy,-vn*iu*1.6f);kick(w,dx,dy,-vn*iw*1.6f);}if(-vn>70&&T-u->snd>.09&&T-w->snd>.09){u->snd=w->snd=T;ev(0,(u->x+w->x)/2,pm,-vn);}}}
  for(int i=0;i<n;i++){B*q=b+i;float dx=q->x-CX,dy=q->y-CY,d=hypotf(dx,dy)+1e-4f,L=RR-13-q->r;dx/=d;dy/=d;if(d>L){q->x-=dx*(d-L);q->y-=dy*(d-L);float vn=q->vx*dx+q->vy*dy;if(vn>0){q->vx-=1.95f*vn*dx;q->vy-=1.95f*vn*dy;float j=(rf()-.5f)*50;q->vx-=dy*j;q->vy+=dx*j;if(it==0)kick(q,dx,dy,vn);if(vn>70&&T-q->snd>.09){q->snd=T;ev(1,q->x,q->rc,vn);}}}
   else if(d<HUB+q->r){float c=HUB+q->r-d;if(c>3)c=3;q->x+=dx*c;q->y+=dy*c;float vn=q->vx*dx+q->vy*dy;if(vn<0){q->vx-=1.9f*vn*dx;q->vy-=1.9f*vn*dy;if(it==0)kick(q,dx,dy,-vn);}}}}}
static void hands(float dt){float w=T<TM?prof(T)*KW:0;OM[0]=w;OM[1]=w/12;TH[0]+=w*dt;TH[1]+=w/12*dt;}
static long nf;static float mm_[16];
static void dump(int phase,float u,float cr){nf++;if(quiet)return;for(int i=0;i<n;i++){B*q=b+i;float k=expf(q->e*.5f*1.0f);float o[8]={q->x,q->y,q->r*k,q->r/k,q->ax,q->col,q->hot,q->gen};/* asse corto lungo ax: a=perp */o[2]=q->r*exp(q->e);o[3]=q->r*exp(-q->e);if(q->r<.6f)o[2]=0;fwrite(o,4,8,fb);}
 float m[12]={(float)T,(float)n,TH[0],TH[1],(float)phase,u,cr,OM[0],OM[1],SH,0,0};fwrite(m,4,12,fm);}
static void reset(long s){sd=88172645463325252ULL+s*7919ULL;for(int i=0;i<25;i++)rf();n=1;memset(b,0,sizeof b);b[0]=(B){.x=SX,.y=SY,.r=R1,.rc=R1,.age=9,.snd=-1,.ax=1.57f};TH[0]=TH[1]=0;OM[0]=OM[1]=SH=0;T=0;nf=0;}
static int cmp(const void*a,const void*c){float d=((B*)a)->sr-((B*)c)->sr;return d<0?-1:d>0;}
int main(int ac,char**av){if(getenv("AGT"))AGT=atof(getenv("AGT"));if(getenv("RMIN"))RMIN=atof(getenv("RMIN"));if(getenv("Q"))Q=atof(getenv("Q"));if(getenv("TM"))TM=atof(getenv("TM"));if(getenv("PC"))PC=atof(getenv("PC"));if(getenv("PD"))PD=atof(getenv("PD"));if(getenv("RS"))RS=atoi(getenv("RS"));calib();
 const float dt=1.f/(FPS*SUB);long A,Z;int cerca=!strcmp(av[1],"cerca");if(cerca){A=atol(av[2]);Z=atol(av[3]);quiet=1;}else{A=Z=atol(av[1]);fe=fopen("ev.bin","wb");fb=fopen("balls.bin","wb");fm=fopen("meta.bin","wb");}
 for(long s=A;s<=Z;s++){reset(s);double t[6]={0};int tg[6]={2,8,32,128,512,1000};int tick=0;
  int F0=(int)((TM+.62f)*FPS);int hit=0;
  for(int f=0;f<F0;f++){dump(0,0,0);if(RS>0&&f==(int)(17.2*FPS))sd^=88172645463325252ULL*(unsigned)(RS*2+1);for(int k=0;k<SUB;k++){hands(dt);step(dt,0);T+=dt;}
   for(int k=0;k<6;k++)if(!t[k]&&n>=tg[k])t[k]=T;int tk=(int)(TH[0]/(3.14159265f/6)+.02f);if(tk>tick){tick=tk;ev(3,540,tk,OM[0]);}
   if(!hit&&T>=TM){hit=1;TH[0]=24*3.14159265358979;TH[1]=2*3.14159265358979;OM[0]=OM[1]=0;ev(7,540,n,0);SH=1;for(int i=0;i<n;i++){B*q=b+i;float dx=q->x-CX,dy=q->y-CY,d=hypotf(dx,dy)+1;q->vx+=dx/d*150;q->vy+=dy/d*150;q->ev+=2.4f*(.5f+rf());q->ax=atan2f(dy,dx);}}else SH*=.90f;}
  if(cerca){printf("%ld fine %d  t2 %.2f t8 %.2f t32 %.2f t128 %.2f t512 %.2f t1000 %.2f\n",s,n,t[0],t[1],t[2],t[3],t[4],t[5]);fflush(stdout);continue;}
  double t0=T;int N0=n;(void)t0;ev(8,540,n,0);for(int i=0;i<n;i++){B*q=b+i;q->sx=q->x;q->sy=q->y;q->sr=hypotf(q->x-SX,q->y-SY);}qsort(b,n,sizeof(B),cmp);for(int i=0;i<n;i++)b[i].del=.05+.95*powf(b[i].sr/680.f,1.1)+.05*rf();
  float cr=0,cv=0;int alive=1;int NM=FPS*2.25;double Tm=NM/(double)FPS;
  for(int f=0;f<NM;f++){double t=f/(double)FPS;int k=0;float mass=0;for(int i=0;i<N0;i++){B*q=b+i;float u=(t-q->del)/.66;if(u<0){q->x+=q->vx*.15f/FPS;q->y+=q->vy*.15f/FPS;q->vx*=.92f;q->vy*=.92f;q->sx=q->x;q->sy=q->y;q->e*=.9f;k++;continue;}if(u>=1){q->r=0;mass+=1;continue;}float g=1-powf(u,2.3f);float an=.9f*u*u;float c=cosf(an),sn=sinf(an),X=(q->sx-SX)*g,Y=(q->sy-SY)*g;q->x=SX+X*c-Y*sn;q->y=SY+X*sn+Y*c;q->e=.30f*u*(1-u)*2;q->ax=atan2f(Y*c+X*sn,X*c-Y*sn)+1.5708f;k++;}
   float tgt=mass>0?R1*sqrtf(.10f+.90f*mass/N0):0;for(int j=0;j<10;j++){cv+=((tgt-cr)*260-cv*13)*(1/600.f);cr+=cv/600;}if(f>NM-14){float w=(f-NM+14)/14.f;cr+=(R1-cr)*w*w;cv*=.8f;}
   n=N0;SH*=.90f;if(n<MAXB-1){memset(b+n,0,sizeof(B));b[n]=(B){.x=SX,.y=SY,.r=cr,.rc=R1,.e=(float)(-.10*cv/400*(1-(f>NM-14?(f-NM+14)/14.f:0))),.ax=1.57f,.col=0};n++;}
   dump(1,t/Tm,k+(mass>0));T+=1./FPS;if(alive&&k==0){alive=0;ev(9,SX,R1,0);}n=N0;}
  printf("%ld n=%d durata %.2f\n",s,N0,nf/60.);}
}
