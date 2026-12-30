/* cerchio_pistoni: due coppie di pistoni schiacciano palline morbide; schiacciata oltre meta -> si divide in due.
   ./sim cerca A B   -> elenco semi buoni      ./sim SEME -> balls.bin meta.bin ev.bin */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define MAXB 1600
#define FPS 60
#define SUB 10
#define CX 540.f
#define CY 1030.f
#define RR 430.f
#define HW 140.f     /* mezza larghezza del pistone */
#define D0 392.f     /* faccia a riposo */
#define DM 5.f      /* faccia tutta avanti */
#define R1 98.f
#define CUP 34.f    /* conca della ganascia */
#define LP 12.f
typedef struct{float x,y,vx,vy,r,rc,age,e,ev,ax,snd,pr,hot,sx,sy,sr,del;int col,gen,trap,held;}B;
static B b[MAXB];static int n;static unsigned long long sd;static float rf(){sd^=sd<<13;sd^=sd>>7;sd^=sd<<17;return (sd%1000003)/1000003.f;}
static float RMIN=14.6f,Q=.86f;static double T;static int quiet;static FILE*fe,*fb,*fm;
static void ev(int ty,float x,float r,float v){if(quiet)return;float e[5]={(float)T,(float)ty,x,r,v};fwrite(e,4,5,fe);}
/* 0 palla-palla 1 anello 2 divisione 3 pistone parte 4 contatto 5 chiusura 6 ritorno 7 blocco 8 fusione 9 fusione finita */
static float sm(float x){x=x<0?0:x>1?1:x;return x*x*(3-2*x);}
static float D[2],VD[2],Pp[2];static int st[2];static double tp[2];static int cur,presses,dry,maxdry,drynow,jam;static float slow,Dbest,CAPF=30,JD=60;static int NJ=230;static float PRT=.05f,AGT=.10f,PM=1.10f;static int touched;
static float per(){return PM*(1.f-.22f*sm((presses-6)/12.f))*(1+.85f*(1-sm((presses-1)/4.5f)));}
static void split(int i,float nx,float ny){B o=b[i];float rc=o.rc*Q;if(rc<RMIN)rc=RMIN*(.94f+.12f*rf());float R=o.r;
 for(int c=0;c<2;c++){B q=o;float s=c?-1:1;q.rc=rc;q.r=R*.72f;if(q.r>rc)q.r=rc;q.age=0;q.e=.42f;q.ev=-1.5f;q.ax=atan2f(nx,-ny)*1.f;/*schiacciata lungo la normale del pistone*/q.gen=o.gen+1;q.col=c?(o.col+1+(int)(rf()*2))%6:o.col;
  float j=(rf()-.5f)*.5f;q.x=o.x+s*nx*.78f*R;q.y=o.y+s*ny*.78f*R;float k=60+R*1.1f;q.vx=o.vx*.3f+s*nx*k-ny*k*j;q.vy=o.vy*.3f+s*ny*k+nx*k*j;q.pr=0;q.hot=1;if(c)b[n++]=q;else b[i]=q;}
 ev(2,o.x,R,n);drynow=0;}
static int pa[60000],pb[60000],np;static int head[64*64],nxt[MAXB];
static void pairs(){float rm=0;for(int i=0;i<n;i++)if(b[i].r>rm)rm=b[i].r;float c=2*rm+3;int W=900/c+3;if(W>64)W=64;c=fmaxf(c,900.f/61);for(int i=0;i<W*W;i++)head[i]=-1;np=0;for(int i=0;i<n;i++){int x=(b[i].x-CX+450)/c+1,y=(b[i].y-CY+450)/c+1;x=x<0?0:x>=W?W-1:x;y=y<0?0:y>=W?W-1:y;for(int Y=y-1;Y<=y+1;Y++)for(int X=x-1;X<=x+1;X++)if(X>=0&&Y>=0&&X<W&&Y<W)for(int j=head[Y*W+X];j>=0;j=nxt[j]){float dx=b[i].x-b[j].x,dy=b[i].y-b[j].y,r=b[i].r+b[j].r+2;if(dx*dx+dy*dy<r*r&&np<59999){pa[np]=i;pb[np++]=j;}}nxt[i]=head[y*W+x];head[y*W+x]=i;}}
static inline float cup(float X,float*dF){float w=HW-LP,q=fabsf(X)/w;if(q>1)q=1;float q3=q*q*q;*dF=-(X>0?1:-1)*4*CUP*q3/w;return CUP*(1-q3*q);}
static void kick(B*q,float nx,float ny,float v){/* botta: schiacciamento lungo la normale */if(v<70||n>110||q->snd>T-.05&&0)return;float a=atan2f(ny,nx);if(fabsf(q->e)<.08f)q->ax=a;float t=fminf(v*.0075f,3.f)*(q->r>30?1:q->r>20?.6f:.35f);if(q->ev<t)q->ev=t;}
static void step(float dt,int phase){
 float SP=n<12?330:n<60?270:n<200?210:n<420?150:100;if(phase)SP=60;
 for(int i=0;i<n;i++){B*q=b+i;q->age+=dt;q->hot*=1-3*dt;float v=hypotf(q->vx,q->vy)+1e-3f;float k=1+(SP/v-1)*(v<SP?1.3f:1.5f)*dt;q->vx*=k;q->vy*=k;if(v>900){q->vx*=900/v;q->vy*=900/v;}
  q->x+=q->vx*dt;q->y+=q->vy*dt;q->r+=(q->rc-q->r)*(q->r>q->rc?9:q->trap?.6f:5.f)*dt;q->trap=0;q->pr*=1-14*dt;
  float w=q->r>45?26:q->r>24?36:50;q->ev+=(-w*w*q->e-2*.16f*w*q->ev)*dt;q->e+=q->ev*dt;float em=q->held?.8f:q->r>40?.20f:.13f;if(q->e>em)q->e+=(em-q->e)*fminf(1,14*dt);if(q->e<-.2f)q->e=-.2f;q->held=0;}
 pairs();float P[2]={0,0};
 for(int it=0;it<4;it++){
  for(int k=0;k<np;k++){B*u=b+pa[k],*w=b+pb[k];float dx=u->x-w->x,dy=u->y-w->y,d2=dx*dx+dy*dy,rr=u->r+w->r;if(d2>=rr*rr)continue;float d=sqrtf(d2)+1e-5f;dx/=d;dy/=d;float mu=u->r*u->r,mw=w->r*w->r,iu=mw/(mu+mw),iw=1-iu,pen=rr-d;float pm=fminf(u->r,w->r);u->pr+=pen/pm*dt*30;w->pr+=pen/pm*dt*30;float c=pen*.42f;if(c>1.5f)c=1.5f;u->x+=dx*c*iu;u->y+=dy*c*iu;w->x-=dx*c*iw;w->y-=dy*c*iw;
   float vn=(u->vx-w->vx)*dx+(u->vy-w->vy)*dy;if(vn<0){float J=-(n<300?1.86f:1.5f)*vn;u->vx+=dx*J*iu;u->vy+=dy*J*iu;w->vx-=dx*J*iw;w->vy-=dy*J*iw;if(it==0){kick(u,dx,dy,-vn*iu*1.6f);kick(w,dx,dy,-vn*iw*1.6f);}if(-vn>70&&T-u->snd>.09&&T-w->snd>.09){u->snd=w->snd=T;ev(0,(u->x+w->x)/2,pm,-vn);}}}
  int m=n;for(int i=0;i<m;i++){B*q=b+i;
   for(int a=0;a<2;a++){/* a=0 verticali, 1 orizzontali */float X=a?q->y-CY:q->x-CX,Y=a?q->x-CX:q->y-CY;float r=q->r;
    float dF;float F=D[a]+cup(X,&dF),hi=F-Y,lo=Y+F;/* distanza dalle due conche */
    int in=fabsf(X)<HW-LP;if(in&&D[a]<150&&hi<r+40&&lo<r+40)q->trap=1;
    if(in&&hi<r&&lo<r&&phase==0){/* presa tra le due conche */
     float c=-Y*.5f;if(a)q->x+=c;else q->y+=c;float h=F;float e=logf(r/fmaxf(h,3))*.92f;if(it==0){if(!touched){touched=1;ev(4,q->x,r,0);}P[a]+=r*.5f;q->e=e;q->ev=0;q->held=1;q->ax=a?0:1.5707963f;if(a)q->vx*=.8f;else q->vy*=.8f;
      if(h<.56f*r&&q->age>.10f&&n<MAXB-2){split(i,a?0:1,a?1:0);break;}}
     if(a)q->vy+=dF*30;else q->vx+=dF*30;continue;}
    for(int s=-1;s<=1;s+=2){float ys=Y*s;float d,nx,ny;{float dx=fabsf(X)-(HW-LP),dy=(D[a]+LP)-ys;if(dx>0){if(dy>0){float l=hypotf(dx,dy)+1e-5f;d=l-LP;nx=(X>0?1:-1)*dx/l;ny=-s*dy/l;}else{d=dx-LP;nx=X>0?1:-1;ny=0;}}else{float l=1/sqrtf(1+dF*dF);d=(F-ys)*l;nx=dF*l;ny=-s*l;float ex=dx,ey=dy,l2=hypotf(ex,ey)+1e-5f;if(dy>0&&l2-LP<d){d=l2-LP;nx=(X>0?1:-1)*ex/l2;ny=-s*ey/l2;}}}
     float pen=r-d;if(pen<=0)continue;float c=pen>5?5:pen;if(n>150)c*=.6f;float px=a?ny:nx,py=a?nx:ny;q->x+=px*c;q->y+=py*c;float vs=(ny*s<0)?VD[a]:0;/* velocita della faccia verso il centro */float vn=q->vx*px+q->vy*py-vs*fabsf(ny);if(vn<0){q->vx-=1.5f*vn*px;q->vy-=1.5f*vn*py;if(it==0)kick(q,px,py,-vn);if(-vn>120&&T-q->snd>.1){q->snd=T;ev(1,q->x,q->rc,-vn);}}
     if(VD[a]>20&&fabsf(ny)>.7f){float fr=.955f;if(a)q->vy*=fr;else q->vx*=fr;P[a]+=pen*(r/20)*.55f;if(it==0&&n>=5&&q->trap&&D[a]<75&&q->pr>PRT&&q->age>AGT&&n<MAXB-2&&phase==0&&rf()<.10f){split(i,a?0:1,a?1:0);break;}}}}
   float dx=q->x-CX,dy=q->y-CY,d=hypotf(dx,dy),L=RR-13-q->r;if(d>L){dx/=d;dy/=d;q->x-=dx*(d-L);q->y-=dy*(d-L);float vn=q->vx*dx+q->vy*dy;if(vn>0){q->vx-=1.95f*vn*dx;q->vy-=1.95f*vn*dy;float j=(rf()-.5f)*50;q->vx-=dy*j;q->vy+=dx*j;if(it==0)kick(q,dx,dy,vn);if(vn>70&&T-q->snd>.09){q->snd=T;ev(1,q->x,q->rc,vn);}}}
  }}
 for(int a=0;a<2;a++)Pp[a]+=(P[a]/4-Pp[a])*.12f;}
/* pistoni: 0 fermi 1 avanti 2 tenuta 3 indietro. mai due coppie in mezzo insieme */
static double t2;static void ram(float dt,int phase){for(int a=0;a<2;a++){float d0=D[a];if(st[a]==1){tp[a]+=dt;float u=tp[a]/(.62f*per());float v=(D0-DM)/(.62f*per())*(u<.22f?sm(u/.22f)*1.05f+.12f:1.10f);float cap=n<24?170:n<150?150:n<NJ?90:CAPF;float res=1-Pp[a]/cap;if(n<24&&res<.42f)res=.42f;if(res<0)res=0;if(D[1-a]<HW+16&&D[a]<HW+40)v=0;v*=res;if(n<=2&&touched)v*=.48f;if(D[a]<DM+30)v*=.35f+.65f*(D[a]-DM)/30;D[a]-=v*dt;if(D[a]<Dbest)Dbest=D[a];
   int stuck=tp[a]>.62f*per()*1.75f&&v<140;if(D[a]<DM+1.5f||stuck){if(stuck&&D[a]>DM+20){if(D[a]>JD)jam++;ev(7,540,a,D[a]);}else ev(5,540,a,D[a]);st[a]=2;tp[a]=0;}}
  else if(st[a]==2){tp[a]+=dt;if(tp[a]>.09f*per()&&jam<2){st[a]=3;tp[a]=0;ev(6,540,a,1);}}
  else if(st[a]==3){tp[a]+=dt;float pr_=fminf(per(),1.45f);float u=tp[a]/(.46f*pr_);float v=(D0-DM)/(.46f*pr_)*(.25f+1.0f*sm(u/.3f));float left=(D0-D[a])/70;if(left<1)v*=.15f+.85f*left;D[a]+=v*dt;if(D[a]>=D0-.5f){D[a]=D0;st[a]=0;}
   if(st[1-a]==0&&D[a]>HW+70&&!phase){st[1-a]=1;tp[1-a]=0;Dbest=D0;touched=0;presses++;drynow++;if(drynow-1>maxdry)maxdry=drynow-1;ev(3,540,1-a,1);}}
  VD[a]=(d0-D[a])/dt;}}
static long nf;static float mm_[16];
static void dump(int phase,float u,float cr){nf++;if(quiet)return;for(int i=0;i<n;i++){B*q=b+i;float k=expf(q->e*.5f*1.0f);float o[8]={q->x,q->y,q->r*k,q->r/k,q->ax,q->col,q->hot,q->gen};/* asse corto lungo ax: a=perp */o[2]=q->r*exp(q->e);o[3]=q->r*exp(-q->e);if(q->r<.6f)o[2]=0;fwrite(o,4,8,fb);}
 float m[12]={(float)T,(float)n,D[0],D[1],(float)phase,u,cr,Pp[0],Pp[1],(float)st[0],(float)st[1],(float)jam};fwrite(m,4,12,fm);}
static void reset(long s){sd=88172645463325252ULL+s*7919ULL;for(int i=0;i<25;i++)rf();n=1;memset(b,0,sizeof b);b[0]=(B){.x=CX,.y=CY,.vx=(rf()-.5f)*8,.vy=0,.r=R1,.rc=R1,.age=9,.snd=-1,.ax=1.57f};D[0]=165;D[1]=D0;st[0]=1;st[1]=0;tp[0]=.30;tp[1]=0;VD[0]=VD[1]=Pp[0]=Pp[1]=0;T=0;nf=0;presses=1;maxdry=drynow=0;jam=0;touched=0;Dbest=D0;}
static float LG[400];static int nl;
static void preroll(){/* il primo avvicinamento, dal riposo: lo stesso si rivede alla fine, cosi il video si riaggancia senza stacco */D[0]=D0;tp[0]=0;nl=0;while(D[0]>165&&nl<399){LG[nl++]=D[0];for(int k=0;k<SUB;k++)ram(1.f/(FPS*SUB),0);}T=0;}
static int cmp(const void*a,const void*c){float d=((B*)a)->sr-((B*)c)->sr;return d<0?-1:d>0;}
int main(int ac,char**av){if(getenv("PRT"))PRT=atof(getenv("PRT"));if(getenv("AGT"))AGT=atof(getenv("AGT"));if(getenv("RMIN"))RMIN=atof(getenv("RMIN"));if(getenv("Q"))Q=atof(getenv("Q"));if(getenv("CAPF"))CAPF=atof(getenv("CAPF"));if(getenv("NJ"))NJ=atoi(getenv("NJ"));if(getenv("PM"))PM=atof(getenv("PM"));const float dt=1.f/(FPS*SUB);long A,Z;int cerca=!strcmp(av[1],"cerca");if(cerca){A=atol(av[2]);Z=atol(av[3]);quiet=1;}else{A=Z=atol(av[1]);fe=fopen("ev.bin","wb");fb=fopen("balls.bin","wb");fm=fopen("meta.bin","wb");}
 for(long s=A;s<=Z;s++){reset(s);preroll();double t8=0,t64=0,t256=0;int bad=0;double tj=-1;
  while(T<27){dump(0,0,0);for(int k=0;k<SUB;k++){ram(dt,0);step(dt,0);T+=dt;}if(!t8&&n>=8)t8=T;if(!t64&&n>=64)t64=T;if(!t256&&n>=256)t256=T;if(cerca&&((T>7&&!t8)||(T>13&&!t64))){bad=1;break;}if(jam>=2&&tj<0)tj=T;if(tj>0&&T>tj+.75)break;}
  if(bad||tj<0){if(!cerca)printf("niente blocco n=%d\n",n);else continue;}
  if(cerca){printf("%ld t8 %.2f t64 %.2f t256 %.2f blocco %.2f n %d vuote %d presse %d\n",s,t8,t64,t256,tj,n,maxdry,presses);fflush(stdout);continue;}
  /* fusione: tutto scivola verso il centro e torna una pallina sola */
  double t0=T;int N0=n;ev(8,540,n,0);for(int i=0;i<n;i++){B*q=b+i;q->sx=q->x;q->sy=q->y;q->sr=hypotf(q->x-CX,q->y-CY);}qsort(b,n,sizeof(B),cmp);for(int i=0;i<n;i++)b[i].del=.10+.95*powf(b[i].sr/RR,1.15)+.05*rf();
  float cr=0,cv=0;float DS[2]={D[0],D[1]};int alive=n;int NM=FPS*1.80+nl;double Tm=NM/(double)FPS;float fine=0;B c0;memset(&c0,0,sizeof c0);
  for(int f=0;f<NM;f++){double t=f/(double)FPS;int k=0;float mass=0;for(int i=0;i<N0;i++){B*q=b+i;float u=(t-q->del)/.62;if(u<0){q->r+=(q->rc-q->r)*.1f;k++;continue;}if(u>=1){q->r=0;mass+=1;continue;}float g=1-powf(u,2.3f);float an=1.5f*u*u;float c=cosf(an),s=sinf(an),X=(q->sx-CX)*g,Y=(q->sy-CY)*g;q->x=CX+X*c-Y*s;q->y=CY+X*s+Y*c;q->e=.30f*u*(1-u)*2;q->ax=atan2f(Y*c+X*s,X*c-Y*s)+1.5708f;k++;}
   float tgt=mass>0?R1*sqrtf(.10f+.90f*mass/N0):0;for(int j=0;j<10;j++){cv+=((tgt-cr)*260-cv*13)*(1/600.f);cr+=cv/600;}
   n=N0;/* pistoni: tutti indietro, poi i verticali ripartono come all'inizio */
   float a=sm(t/.75);D[0]=DS[0]+(D0-DS[0])*a;D[1]=DS[1]+(D0-DS[1])*a;{int j=f-(NM-nl);if(j>=0)D[0]=LG[j];if(j==0)ev(3,540,0,1);}
   st[0]=st[1]=0;B sv=b[0];/* la pallina al centro va in coda */
   if(n<MAXB-1){memset(b+n,0,sizeof(B));b[n]=(B){.x=CX,.y=CY,.r=cr,.rc=R1,.e=(float)(-.10*cv/400),.ax=1.57f,.col=0};n++;}
   int cnt=k+(mass>0);dump(1,t/Tm,cnt);(void)sv;T+=1./FPS;if(alive>1&&k==0){alive=1;ev(9,540,R1,0);} n=N0;}
  printf("%ld n=%d blocco %.2f presse %d vuote %d durata %.2f\n",s,N0,tj,presses,maxdry,nf/60.);}
}
