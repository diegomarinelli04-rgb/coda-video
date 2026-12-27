/* pioggia di biglie in un solo strato. ./sim seme n durata R out.bin ev.bin */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define MX 900
static float x[MX],y[MX],px[MX],py[MX],vx[MX],vy[MX],an[MX],w[MX],qx[MX],qy[MX];static double sn[MX];static int on[MX];static unsigned z_;static float rf(){z_^=z_<<13;z_^=z_>>17;z_^=z_<<5;return (z_&0xffffff)/16777216.f;}
static double T;static FILE*fe;static void ev(int ty,int i,float v){if(T-sn[i]<.06)return;sn[i]=T;float e[6]={T,ty,i,x[i],y[i],v};fwrite(e,4,6,fe);}
int main(int c,char**a){int seed=atoi(a[1]),N=atoi(a[2]);float DUR=atof(a[3]),R=atof(a[4]);z_=seed*2654435761u|1;for(int i=0;i<9;i++)rf();FILE*f=fopen("pegs.bin","rb");float P[256][3];int np;fread(&np,4,1,f);fread(P,12,np,f);float B[4];fread(B,4,4,f);fclose(f);/* x0 x1 y0 top */
 FILE*o=fopen(a[5],"wb");fe=fopen(a[6],"wb");int SUB=16;float dt=1.f/60/SUB,G=9.5f;int n=0,FR=(DUR+2.2f)*60;static int gh[64][128][8],gc[64][128];
 for(int i=0;i<N;i++){sn[i]=-9;x[i]=-99;y[i]=-99;}
 for(int fr=0;fr<FR;fr++){
  for(int s=0;s<SUB;s++){T=(fr*SUB+s)*(double)dt;float k=T/DUR;float want=k<1?N*(k*k*.25f+k*.75f)+6:N;while(n<N&&n<want){int ok=0;float X;for(int t=0;t<30&&!ok;t++){float g=(rf()+rf()+rf())/3;g=rf()<.62f?g:rf();X=B[0]+.25f+g*(B[1]-B[0]-.5f);ok=1;for(int j=n-1;j>=0&&j>n-40;j--)if(hypotf(x[j]-X,y[j]-9.3f)<2.1f*R)ok=0;}if(!ok)break;x[n]=X;y[n]=T<.01?7.6f+rf()*1.5f:9.3f;vx[n]=(rf()-.5f)*.6f;vy[n]=-2.2f;an[n]=rf()*6;n++;}
   for(int i=0;i<n;i++){vy[i]-=G*dt;float sp=hypotf(vx[i],vy[i]);if(sp>5.2f){vx[i]*=5.2f/sp;vy[i]*=5.2f/sp;}px[i]=x[i];py[i]=y[i];qx[i]=vx[i];qy[i]=vy[i];x[i]+=vx[i]*dt;y[i]+=vy[i]*dt;on[i]=0;}
   memset(gc,0,sizeof gc);float cs=2.02f*R;for(int i=0;i<n;i++){int I=(x[i]+3)/cs,J=(y[i]+.2f)/cs;if(I<0||J<0||I>=64||J>=128)continue;if(gc[I][J]<8)gh[I][J][gc[I][J]++]=i;}
   for(int it=0;it<3;it++){for(int I=1;I<63;I++)for(int J=0;J<127;J++)for(int u=0;u<gc[I][J];u++){int i=gh[I][J][u];for(int d=0;d<5;d++){int di=d==0?0:d==1?1:d==2?-1:d==3?0:1,dj=d==0?0:d==4?0:1;for(int v=d==0?u+1:0;v<gc[I+di][J+dj];v++){int j=gh[I+di][J+dj][v];float X=x[i]-x[j],Y=y[i]-y[j],l=sqrtf(X*X+Y*Y)+1e-9f;if(l>2*R)continue;float p=(2*R-l)*.5f;X/=l;Y/=l;x[i]+=X*p;y[i]+=Y*p;x[j]-=X*p;y[j]-=Y*p;on[i]=on[j]=1;
       if(it==0){float vn=(qx[i]-qx[j])*X+(qy[i]-qy[j])*Y;if(vn<-1.2f)ev(2,vy[i]<vy[j]?i:j,-vn);
        /* attrito tangenziale */float tx=-Y,ty=X;float r=((x[i]-px[i])-(x[j]-px[j]))*tx+((y[i]-py[i])-(y[j]-py[j]))*ty;float m=.10f*r;x[i]-=tx*m;y[i]-=ty*m;x[j]+=tx*m;y[j]+=ty*m;}}}}
    for(int i=0;i<n;i++){if(x[i]<B[0]+R){x[i]=B[0]+R;}if(x[i]>B[1]-R)x[i]=B[1]-R;if(y[i]<B[2]+R){y[i]=B[2]+R;on[i]=1;if(!it&&qy[i]<-1)ev(3,i,-qy[i]);}if(y[i]>5.5f)for(int k=0;k<np;k++){float X=x[i]-P[k][0],Y=y[i]-P[k][1],l=sqrtf(X*X+Y*Y)+1e-9f,m=R+P[k][2];if(l<m){x[i]+=X/l*(m-l);y[i]+=Y/l*(m-l);if(it==0)on[i]=2+k;}}}}
   for(int i=0;i<n;i++){vx[i]=(x[i]-px[i])/dt;vy[i]=(y[i]-py[i])/dt;if(on[i]>=2){int k=on[i]-2;float X=x[i]-P[k][0],Y=y[i]-P[k][1],l=sqrtf(X*X+Y*Y);X/=l;Y/=l;float vn=qx[i]*X+qy[i]*Y;if(vn<-.3f){float r=.42f*-vn;vx[i]+=X*r;vy[i]+=Y*r;ev(1,i,-vn);}}
    if(on[i]){float d=1-.55f*dt;vx[i]*=d;vy[i]*=d;float s2=hypotf(vx[i],vy[i]);if(s2<.035f){x[i]=px[i]+(x[i]-px[i])*.25f;y[i]=py[i]+(y[i]-py[i])*.25f;vx[i]*=.5f;vy[i]*=.5f;}w[i]+=(-vx[i]/R-w[i])*(s2>.12f?.12f:.02f);if(s2<.12f)w[i]*=.985f;}an[i]+=w[i]*dt;}}
  for(int i=0;i<N;i++){float q[3]={i<n?x[i]:-99,i<n?y[i]:-99,an[i]};fwrite(q,4,3,o);}}
 float m=0,top=0;for(int i=0;i<n;i++){m=fmaxf(m,hypotf(vx[i],vy[i]));top=fmaxf(top,y[i]);}printf("frames %d n %d vmax %.3f top %.2f\n",FR,n,m,top);}
