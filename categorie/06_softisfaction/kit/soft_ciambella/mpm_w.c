#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <stdint.h>
#include "n.h"
typedef float v4 __attribute__((vector_size(16)));
#define NB 1
#define NP1 NP
#define IDX (1/DX)
#define NX 88
#define NY 124
#define NZ 88
#define OX (-NX*DX*.5f+.5f*DX)
#define OY (.06f)
static v4 g[NX*NY*NZ];static float sd[NX*NY*NZ],snx[NX*NY*NZ],sny[NX*NY*NZ],snz[NX*NY*NZ];static float*LU;
static float sdf3(float x,float y,float z,float*n){float r=sqrtf(x*x+z*z)+1e-6f;float a=r*100,b=(y+.2f)*100;a=a<0?0:a>298?298:a;b=b<0?0:b>618?618:b;int i=a,j=b;float u=a-i,v=b-j;float o[3];for(int k=0;k<3;k++){float*q=LU+(i*620+j)*3+k;o[k]=(q[0]*(1-v)+q[3]*v)*(1-u)+(q[1860]*(1-v)+q[1863]*v)*u;}float l=1/sqrtf(o[1]*o[1]+o[2]*o[2]+1e-9f);n[0]=o[1]*l*x/r;n[1]=o[2]*l;n[2]=o[1]*l*z/r;return o[0];}
typedef struct{v4 x,v;v4 F[3],C[3];float J;int l;}P;
static float*rd(const char*f){FILE*q=fopen(f,"rb");fseek(q,0,2);long s=ftell(q);rewind(q);void*b=malloc(s);if(fread(b,1,s,q)!=s)exit(1);fclose(q);return b;}
int main(int c,char**a){int water=atoi(a[1]);float E=atof(a[2]),nu=atof(a[3]),dt=atof(a[4]),damp=atof(a[5]),STF=atof(a[6]),CAP=atof(a[7]);float dur=atof(a[8]);const char*out=a[9];float fr=atof(a[10]);float creep=atof(a[11]),yield=atof(a[12]);
 float *PP=rd("P.bin");long np=(long)NB*NP1;P*p=aligned_alloc(16,np*sizeof(P));
 float gr=16;float t0[NB]={.40f};float y0=4.62f;float ox[NB]={.0f},oz[NB]={.0f};int act[NB]={0};
 LU=rd("sdf.bin");
 for(int i=0;i<NX;i++)for(int j=0;j<NY;j++)for(int k=0;k<NZ;k++){float x=OX+i*DX,y=OY+j*DX,z=OX+k*DX,nn[3];int q=(i*NY+j)*NZ+k;sd[q]=sdf3(x,y,z,nn);snx[q]=nn[0];sny[q]=nn[1];snz[q]=nn[2];}
 for(long i=0;i<np;i++){P*q=p+i;memset(q,0,sizeof*q);int l=q->l=i/NP1;long m=i%NP1;q->x=(v4){PP[m*3]+ox[l],PP[m*3+1]+y0,PP[m*3+2]+oz[l],0};q->F[0][0]=q->F[1][1]=q->F[2][2]=1;q->J=1;}
 float fall[NB]={0};FILE*fo=fopen(out,"wb"),*fk;char nm[99];sprintf(nm,"%s.k",out);fk=fopen(nm,"wb");long no=np;int16_t*o=malloc(no*6);double T=0;int fr_=0,NF=dur*60;long ss=0;float m0=PVOL;
 while(fr_<NF){
  if(T>=fr_/60.0-1e-9){float k[8]={0};for(int l=0;l<NB;l++){float s=0,vy=0,my=0;for(long i=l*(long)NP1;i<(l+1)*(long)NP1;i+=5){v4 w=p[i].v*p[i].v;s+=w[0]+w[1]+w[2];vy+=p[i].v[1];my+=p[i].x[1];}float n=NP1/5.f;k[l]=act[l]?sqrtf(s/n):0;k[3+l]=act[l]?vy/n:-gr*fmax(0,T-t0[l]);}
   fwrite(k,4,8,fk);
   for(long i=0;i<np;i++){float f=act[0]?0:fall[0];for(int d=0;d<3;d++)o[i*3+d]=lrintf(fmaxf(-32000,fminf(32000,(p[i].x[d]-(d==1?f+3:0))*9000)));}
   fwrite(o,2,no*3,fo);fr_++;}
  for(int l=0;l<NB;l++)if(!act[l]&&T>t0[l]){float u=T-t0[l];fall[l]=.5f*gr*u*u;act[l]=1;for(long i=l*(long)NP1;i<(l+1)*(long)NP1;i++){p[i].x[1]-=fall[l];p[i].v[1]=-gr*u;}}
  if(!act[0]){T+=dt;continue;}
  memset(g,0,sizeof g);
  for(long i=0;i<np;i++){P*q=p+i;if(!act[q->l])continue;v4 S0,S1,S2;float k=-dt*PVOL*4*IDX*IDX;
   if(water){float J=1;float pr=q->J>1?-E*(q->J-1):0;float mv=nu;S0=(v4){k*(pr+mv*2*q->C[0][0]),k*mv*(q->C[0][1]+q->C[1][0]),k*mv*(q->C[0][2]+q->C[2][0]),0};S1=(v4){k*mv*(q->C[0][1]+q->C[1][0]),k*(pr+mv*2*q->C[1][1]),k*mv*(q->C[1][2]+q->C[2][1]),0};S2=(v4){k*mv*(q->C[0][2]+q->C[2][0]),k*mv*(q->C[1][2]+q->C[2][1]),k*(pr+mv*2*q->C[2][2]),0};}
   else{v4*F=q->F;float a00=F[0][0],a01=F[0][1],a02=F[0][2],a10=F[1][0],a11=F[1][1],a12=F[1][2],a20=F[2][0],a21=F[2][1],a22=F[2][2];float J=a00*(a11*a22-a12*a21)-a01*(a10*a22-a12*a20)+a02*(a10*a21-a11*a20);if(J<.08f)J=.08f;float mu=E/(2*(1+nu)),la=E*nu/((1+nu)*(1-2*nu));float j23=cbrtf(1/(J*J));float b00=a00*a00+a01*a01+a02*a02,b01=a00*a10+a01*a11+a02*a12,b02=a00*a20+a01*a21+a02*a22,b11=a10*a10+a11*a11+a12*a12,b12=a10*a20+a11*a21+a12*a22,b22=a20*a20+a21*a21+a22*a22,tr=(b00+b11+b22)/3,K=la+2*mu/3,pr=K*.5f*(J*J-1);float mm=mu*j23;{float ib=j23*tr-1,f=1+STF*ib*ib;mm*=f>CAP?CAP:f;}
    S0=(v4){k*(mm*(b00-tr)+pr),k*mm*b01,k*mm*b02,0};S1=(v4){k*mm*b01,k*(mm*(b11-tr)+pr),k*mm*b12,0};S2=(v4){k*mm*b02,k*mm*b12,k*(mm*(b22-tr)+pr),0};}
   v4 A0=S0+m0*q->C[0],A1=S1+m0*q->C[1],A2=S2+m0*q->C[2];
   float px=(q->x[0]-OX)*IDX,py=(q->x[1]-OY)*IDX,pz=(q->x[2]-OX)*IDX;int bx=px-.5f,by=py-.5f,bz=pz-.5f;float fx=px-bx,fy=py-by,fz=pz-bz;
   float wx[3]={.5f*(1.5f-fx)*(1.5f-fx),.75f-(fx-1)*(fx-1),.5f*(fx-.5f)*(fx-.5f)},wy[3]={.5f*(1.5f-fy)*(1.5f-fy),.75f-(fy-1)*(fy-1),.5f*(fy-.5f)*(fy-.5f)},wz[3]={.5f*(1.5f-fz)*(1.5f-fz),.75f-(fz-1)*(fz-1),.5f*(fz-.5f)*(fz-.5f)};
   v4 mv=q->v*m0;mv[3]=m0;v4 c0={A0[0],A1[0],A2[0],0},c1={A0[1],A1[1],A2[1],0},c2={A0[2],A1[2],A2[2],0};c0*=DX;c1*=DX;c2*=DX;
   for(int ii=0;ii<3;ii++){v4 q0=mv+c0*(ii-fx);for(int jj=0;jj<3;jj++){v4 q1=q0+c1*(jj-fy);float w=wx[ii]*wy[jj];v4*G=g+((bx+ii)*NY+by+jj)*NZ+bz;for(int kk=0;kk<3;kk++)G[kk]+=(w*wz[kk])*(q1+c2*(kk-fz));}}}
  for(int q=0;q<NX*NY*NZ;q++)if(g[q][3]>0){float m=g[q][3];v4 v=g[q]/m;v[1]-=gr*dt;v*=1-damp*dt;if(sd[q]<0){float vn=v[0]*snx[q]+v[1]*sny[q]+v[2]*snz[q];if(vn<0){v[0]-=vn*snx[q];v[1]-=vn*sny[q];v[2]-=vn*snz[q];float vt=sqrtf(v[0]*v[0]+v[1]*v[1]+v[2]*v[2])+1e-6f;float s=1-fr*(-vn)/vt;v*=s>0?s:0;}}
    int k=q%NZ,j=(q/NZ)%NY,i=q/NZ/NY;if(water){float X=OX+i*DX,Z=OX+k*DX,Y=OY+j*DX,r=sqrtf(X*X+Z*Z);if(r>1.57f&&Y>1.0f){float vr=(v[0]*X+v[2]*Z)/r;if(vr>0){v[0]-=vr*X/r;v[2]-=vr*Z/r;if(v[1]>0)v[1]*=.96f;}}}if(j<2&&v[1]<0)v*=0;if(i<3&&v[0]<0||i>NX-4&&v[0]>0)v[0]=0;if(k<3&&v[2]<0||k>NZ-4&&v[2]>0)v[2]=0;if(j>NY-4&&v[1]>0)v[1]=0;v[3]=m;g[q]=v;}
  for(long i=0;i<np;i++){P*q=p+i;if(!act[q->l])continue;float px=(q->x[0]-OX)*IDX,py=(q->x[1]-OY)*IDX,pz=(q->x[2]-OX)*IDX;int bx=px-.5f,by=py-.5f,bz=pz-.5f;float fx=px-bx,fy=py-by,fz=pz-bz;
   float wx[3]={.5f*(1.5f-fx)*(1.5f-fx),.75f-(fx-1)*(fx-1),.5f*(fx-.5f)*(fx-.5f)},wy[3]={.5f*(1.5f-fy)*(1.5f-fy),.75f-(fy-1)*(fy-1),.5f*(fy-.5f)*(fy-.5f)},wz[3]={.5f*(1.5f-fz)*(1.5f-fz),.75f-(fz-1)*(fz-1),.5f*(fz-.5f)*(fz-.5f)};
   v4 nv_={0},c0={0},c1={0},c2={0};for(int ii=0;ii<3;ii++)for(int jj=0;jj<3;jj++){float w=wx[ii]*wy[jj];v4*G=g+((bx+ii)*NY+by+jj)*NZ+bz;v4 s=wz[0]*G[0]+wz[1]*G[1]+wz[2]*G[2];s*=w;nv_+=s;c0+=s*(ii-fx);c1+=s*(jj-fy);c2+=w*(wz[0]*(0-fz)*G[0]+wz[1]*(1-fz)*G[1]+wz[2]*(2-fz)*G[2]);}
   float k=4*IDX;c0*=k;c1*=k;c2*=k;nv_[3]=0;q->v=nv_;q->x+=nv_*dt;q->x[3]=0;
   {float nn[3];float d=sdf3(q->x[0],q->x[1],q->x[2],nn);if(d<0){for(int e=0;e<3;e++)q->x[e]-=d*nn[e];}}
   for(int d=0;d<3;d++){float lo=d==1?OY+2*DX:OX+2*DX,hi=d==1?OY+(NY-3)*DX:OX+(NX-3)*DX;if(q->x[d]<lo)q->x[d]=lo;if(q->x[d]>hi)q->x[d]=hi;}
   q->C[0]=(v4){c0[0],c1[0],c2[0],0};q->C[1]=(v4){c0[1],c1[1],c2[1],0};q->C[2]=(v4){c0[2],c1[2],c2[2],0};
   if(water){/* densita dalla griglia, corretta per i vetri */float mm=0,ff=0;for(int ii=0;ii<3;ii++)for(int jj=0;jj<3;jj++)for(int kk=0;kk<3;kk++){int id=((bx+ii)*NY+by+jj)*NZ+bz+kk;float w=wx[ii]*wy[jj]*wz[kk];if(sd[id]>-.35f*DX){mm+=w*g[id][3];ff+=w;}}float rh=ff>.15f?mm/ff/(DX*DX*DX):0;q->J=rh>1.6f?1.6f:rh;for(int d=0;d<3;d++)q->C[d]*=.985f;}
   else{v4 f0=q->F[0],f1=q->F[1],f2=q->F[2];for(int d=0;d<3;d++)q->F[d]+=dt*(q->C[d][0]*f0+q->C[d][1]*f1+q->C[d][2]*f2);
   if(creep>0){/* rilassamento viscoso: la forma dimentica lentamente l'elasticita, volume conservato */
    v4*F=q->F;float a00=F[0][0],a01=F[0][1],a02=F[0][2],a10=F[1][0],a11=F[1][1],a12=F[1][2],a20=F[2][0],a21=F[2][1],a22=F[2][2];float J=a00*(a11*a22-a12*a21)-a01*(a10*a22-a12*a20)+a02*(a10*a21-a11*a20);
    float n2=0;for(int d=0;d<3;d++)for(int e=0;e<3;e++)n2+=F[d][e]*F[d][e];float ex=n2/3/cbrtf(J*J)-1;float al=creep*dt*(ex>yield?1:ex/yield);if(al>.2f)al=.2f;
    /* F <- F*( (1-al)I + al*C^-1/2 approx ) : usa C = F^T F normalizzato */
    float j=cbrtf(J*J);float C_[3][3];for(int d=0;d<3;d++)for(int e=0;e<3;e++)C_[d][e]=(F[0][d]*F[0][e]+F[1][d]*F[1][e]+F[2][d]*F[2][e])/j;
    float nn=0;for(int d=0;d<3;d++)for(int e=0;e<3;e++){float z=C_[d][e]-(d==e);nn+=z*z;}float sc=1/(1+.5f*sqrtf(nn));
    float M[3][3];for(int d=0;d<3;d++)for(int e=0;e<3;e++)M[d][e]=(d==e)-al*.5f*sc*(C_[d][e]-(d==e));
    v4 N[3];for(int d=0;d<3;d++){N[d]=(v4){0};for(int e=0;e<3;e++)N[d][e]=F[d][0]*M[0][e]+F[d][1]*M[1][e]+F[d][2]*M[2][e];}
    float J2=N[0][0]*(N[1][1]*N[2][2]-N[1][2]*N[2][1])-N[0][1]*(N[1][0]*N[2][2]-N[1][2]*N[2][0])+N[0][2]*(N[1][0]*N[2][1]-N[1][1]*N[2][0]);float s=J2>1e-4f&&J>1e-4f?cbrtf(J/J2):1;for(int d=0;d<3;d++)q->F[d]=N[d]*s;}
}}
  T+=dt;ss++;}
 fclose(fo);fclose(fk);fprintf(stderr,"%s %ld passi\n",out,ss);}
