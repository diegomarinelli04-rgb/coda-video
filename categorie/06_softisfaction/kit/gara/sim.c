/* gara: 3 biglie contro la griglia di distanze. ./sim seed gate_t out.bin ev.bin  -> stampa riassunto */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
static float*D;static int N[3];static float LO[3],HH;static double T=0;static FILE*fe;
static float smp(const float*p,float*g){float q[3];int i[3];for(int k=0;k<3;k++){q[k]=(p[k]-LO[k])/HH;if(q[k]<1)q[k]=1;if(q[k]>N[k]-3)q[k]=N[k]-3;i[k]=q[k];q[k]-=i[k];}
#define A(a,b,c) D[((long)(i[0]+(a))*N[1]+i[1]+(b))*N[2]+i[2]+(c)]
 float c[8];for(int k=0;k<8;k++)c[k]=A(k&1,k>>1&1,k>>2);float x=q[0],y=q[1],z=q[2];
#define L(a,b,t) ((a)+((b)-(a))*(t))
 float v=L(L(L(c[0],c[1],x),L(c[2],c[3],x),y),L(L(c[4],c[5],x),L(c[6],c[7],x),y),z);
 if(g){g[0]=L(L(c[1]-c[0],c[3]-c[2],y),L(c[5]-c[4],c[7]-c[6],y),z);g[1]=L(L(c[2]-c[0],c[3]-c[1],x),L(c[6]-c[4],c[7]-c[5],x),z);g[2]=L(L(c[4]-c[0],c[5]-c[1],x),L(c[6]-c[2],c[7]-c[3],x),y);float l=sqrtf(g[0]*g[0]+g[1]*g[1]+g[2]*g[2])+1e-9f;for(int k=0;k<3;k++)g[k]/=l;}return v;}
typedef struct{float x[3],v[3],w[3],q[4];double snd,fin;}B;static B b[8];static unsigned z_;static float rf(){z_^=z_<<13;z_^=z_>>17;z_^=z_<<5;return (z_&0xffffff)/16777216.f;}
static void ev(int ty,int i,float v){float e[6]={(float)T,(float)ty,(float)i,b[i].x[0],b[i].x[1],v};if(fe)fwrite(e,4,6,fe);}
int main(int ac,char**av){int seed=atoi(av[1]);float gate=atof(av[2]);z_=seed*2654435761u|1;for(int i=0;i<9;i++)rf();FILE*f=fopen("grid.bin","rb");float h[8];int n_[3];fread(n_,4,3,f);fread(h,4,8,f);memcpy(N,n_,12);memcpy(LO,h,12);HH=h[3];float R=h[4],sx=h[5],sy=h[6],G=h[7];long sz=(long)N[0]*N[1]*N[2];D=malloc(sz*4);fread(D,4,sz,f);
 float pinx,piny,fx,fy;int nb;fread(&pinx,4,1,f);fread(&piny,4,1,f);fread(&fx,4,1,f);fread(&fy,4,1,f);fread(&nb,4,1,f);fclose(f);
 FILE*fo=ac>3?fopen(av[3],"wb"):0;fe=ac>4?fopen(av[4],"wb"):0;int ord[8];for(int i=0;i<nb;i++)ord[i]=i;for(int i=nb-1;i>0;i--){int j=rf()*(i+1);int t=ord[i];ord[i]=ord[j];ord[j]=t;}
 float dir=pinx>sx?1:-1;for(int i=0;i<nb;i++){B*q=b+ord[i];q->x[0]=sx-dir*i*(2.02f*R);q->x[1]=sy+R+.10f+i*.05f;q->x[2]=.33f+(rf()-.5f)*.12f;float a=rf()*6,c=rf()*3;q->q[0]=cosf(a);q->q[1]=sinf(a)*cosf(c);q->q[2]=sinf(a)*sinf(c);q->snd=-1;q->fin=-1;}
 int SUB=24;float dt=1.f/60/SUB;int done=0,place[8],np=0,lead=-1,chg=0;double tl=0;int FMAX=60*70;int fr;
 for(fr=-90;fr<FMAX;fr++){if(fr>=0&&fo)for(int i=0;i<nb;i++){B*q=b+i;float o[8]={q->x[0],q->x[1],q->x[2],q->q[0],q->q[1],q->q[2],q->q[3],sqrtf(q->v[0]*q->v[0]+q->v[1]*q->v[1]+q->v[2]*q->v[2])};fwrite(o,4,8,fo);}
  for(int s=0;s<SUB;s++){T=(fr*SUB+s)*(double)dt;int cl=T<gate;
   for(int i=0;i<nb;i++){B*q=b+i;q->v[1]-=G*dt;float sp=sqrtf(q->v[0]*q->v[0]+q->v[1]*q->v[1]+q->v[2]*q->v[2]);if(sp>7)for(int k=0;k<3;k++)q->v[k]*=7/sp;for(int k=0;k<3;k++)q->x[k]+=q->v[k]*dt;
    float n[3];for(int c=0;c<4;c++){float d;float nn[3];if(c==0){d=smp(q->x,nn);}else if(c==1){d=q->x[2];nn[0]=nn[1]=0;nn[2]=1;}else if(c==2){d=.625f-q->x[2];nn[0]=nn[1]=0;nn[2]=-1;}else{if(!cl)continue;float ax=q->x[0]-pinx,ay=q->x[1]-piny,l=sqrtf(ax*ax+ay*ay)+1e-6f;d=l-.045f;nn[0]=ax/l;nn[1]=ay/l;nn[2]=0;}
     float pen=R-d;if(pen<=-.0015f)continue;if(pen>0)for(int k=0;k<3;k++)q->x[k]+=nn[k]*pen;float vn=q->v[0]*nn[0]+q->v[1]*nn[1]+q->v[2]*nn[2];
     if(vn<0){float e=-vn>.45f?.42f:0;if(-vn>.40f&&T-q->snd>.05){q->snd=T;ev(c==0?(fabsf(nn[1])>.8f?1:2):4,i,-vn);}for(int k=0;k<3;k++)q->v[k]-=(1+e)*vn*nn[k];}
     if(c==0||c==3){/* rotolamento senza strisciare */float gn=-G*nn[1];float gt[3]={0,-G,0};for(int k=0;k<3;k++)q->v[k]-=(gt[k]-gn*nn[k])*(2.f/7)*dt;float s2=sqrtf(q->v[0]*q->v[0]+q->v[1]*q->v[1]+q->v[2]*q->v[2])+1e-6f;float dr=(.20f*s2+.10f)*dt;float k_=1-dr/s2;if(k_<0)k_=0;for(int k=0;k<3;k++)q->v[k]*=k_;
      float w[3]={(nn[1]*q->v[2]-nn[2]*q->v[1])/R,(nn[2]*q->v[0]-nn[0]*q->v[2])/R,(nn[0]*q->v[1]-nn[1]*q->v[0])/R};for(int k=0;k<3;k++)q->w[k]+=(w[k]-q->w[k])*.06f;}}
    float*Q=q->q,*w=q->w;float d[4]={-.5f*(w[0]*Q[1]+w[1]*Q[2]+w[2]*Q[3]),.5f*(w[0]*Q[0]+w[1]*Q[3]-w[2]*Q[2]),.5f*(w[1]*Q[0]+w[2]*Q[1]-w[0]*Q[3]),.5f*(w[2]*Q[0]+w[0]*Q[2]-w[1]*Q[1])};float l=0;for(int k=0;k<4;k++){Q[k]+=d[k]*dt;l+=Q[k]*Q[k];}l=1/sqrtf(l);for(int k=0;k<4;k++)Q[k]*=l;
    if(q->fin<0&&fabsf(q->x[0]-fx)<R*1.15f&&fabsf(q->x[1]-fy)<.35f){q->fin=T;place[np++]=i;ev(9,i,np);}}
   for(int i=0;i<nb;i++)for(int j=0;j<i;j++){B*p=b+i,*q=b+j;float d[3],l=0;for(int k=0;k<3;k++){d[k]=p->x[k]-q->x[k];l+=d[k]*d[k];}if(l>4*R*R)continue;l=sqrtf(l)+1e-6f;float vn=0;for(int k=0;k<3;k++){d[k]/=l;p->x[k]+=d[k]*(2*R-l)*.5f;q->x[k]-=d[k]*(2*R-l)*.5f;vn+=(p->v[k]-q->v[k])*d[k];}if(vn<0){float J=-.93f*vn;for(int k=0;k<3;k++){p->v[k]+=d[k]*J;q->v[k]-=d[k]*J;}if(-vn>.15f&&T-p->snd>.05){p->snd=T;ev(3,i,-vn);}}}}
  int ld=0;for(int i=1;i<nb;i++)if(b[i].x[1]<b[ld].x[1]-.02f)ld=i;if(ld!=lead&&np==0){if(lead>=0&&T>gate+1&&T-tl>.6){chg++;}if(T-tl>.6||lead<0){lead=ld;tl=T;}}
  for(int i=0;i<nb;i++)if(b[i].x[1]<-.6f){printf("%d fuori %d t=%.1f\n",seed,i,T);return 0;}
  if(np==1&&!done)done=fr;if(np==nb&&fr>done+60*3)break;if(np>=1&&fr>done+60*7)break;}
 if(np<1){int s=0;for(int i=1;i<nb;i++)if(b[i].x[1]>b[s].x[1])s=i;printf("%d bloccata x=%.2f y=%.2f\n",seed,b[s].x[0],b[s].x[1]);return 0;}
 printf("%d vince %d t=%.1f arrivi",seed,place[0],b[place[0]].fin);for(int i=0;i<np;i++)printf(" %d:%.2f",place[i],b[place[i]].fin);printf(" sorpassi %d frames %d\n",chg,fr);}
