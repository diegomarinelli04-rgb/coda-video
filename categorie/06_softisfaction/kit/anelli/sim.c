/* fuga dagli anelli di perline. ./sim seme out.bin ev.bin  (geometria in geo.bin). senza file: solo tempi di fuga */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define MX 1400
#define PI 3.14159265f
static float x[MX],y[MX],z[MX],px[MX],py[MX],pz[MX],vx[MX],vy[MX],vz[MX],qx[MX],qy[MX],qz[MX];static int on[MX],rg[MX],ix_[MX];static double sn[MX];static unsigned s_;
static float rf(){s_^=s_<<13;s_^=s_>>17;s_^=s_<<5;return (s_&0xffffff)/16777216.f;}static float rs(){return rf()*2-1;}
static FILE*fe;static double T;static void ev(int ty,int i,float X,float Y,float v){if(!fe)return;float e[6]={T,ty,i,X,Y,v};fwrite(e,4,6,fe);}
int main(int c,char**a){s_=atoi(a[1])*2654435761u|1;for(int i=0;i<9;i++)rf();FILE*f=fopen("geo.bin","rb");float G[16];fread(G,4,16,f);fclose(f);
 int NR=G[0];float R0=G[1],DR=G[2],RB=G[3],Rb=G[4],CX=0,CY=G[5],X1=G[6],Y0=G[7],ZF=G[8],ZR=G[9],g=G[10],GAP=G[11];int full=c>2;FILE*o=full?fopen(a[2],"wb"):0;fe=full?fopen(a[3],"wb"):0;
 float r[32],w[32],ph[32],hg[32];int nb[32],st[32],n=0,cur=0;float te[33];
 for(int k=0;k<NR;k++){r[k]=R0+DR*k;w[k]=(k%2?-1:1)*(1.15f-.45f*k/NR)*(.85f+.3f*rf());ph[k]=rf()*2*PI;hg[k]=GAP/r[k]*(1.f+.0f*k);float da=2*asinf(RB*1.012f/r[k]);nb[k]=(2*PI-2*hg[k])/da;hg[k]=PI-nb[k]*da/2;st[k]=n;for(int i=0;i<nb[k];i++){rg[n]=k;ix_[n]=i;sn[n]=-9;n++;}}
 float bx=.02f+.1f*rs(),by=CY+.15f,bvx=1.3f*(rf()<.5?-1:1)*(.7f+.6f*rf()),bvy=.6f+rf(),bz=ZR;int SUB=16,fr=0,FR=60*60;float dt=1.f/60/SUB;float lastb=-1;int free_=0;float fx_=0,fy_=0,fv_=0;double tend=1e9;
 for(;fr<FR&&T<tend;fr++){for(int s=0;s<SUB;s++){T=(fr*SUB+s)*(double)dt;
   bvy-=g*dt;float bpx=bx,bpy=by;bx+=bvx*dt;by+=bvy*dt;
   if(cur<NR){float X=bx-CX,Y=by-CY,d=hypotf(X,Y)+1e-9f,L=r[cur]-RB-Rb;
    if(d>L){float an=atan2f(Y,X),u=an-(ph[cur]+w[cur]*T);u-=2*PI*floorf(u/(2*PI)+.5f);int hit=0;float nx,ny;/* varco centrato in u=0 */
     float slack=Rb/r[cur];if(fabsf(u)>=hg[cur]){hit=1;nx=-X/d;ny=-Y/d;}
     else for(int q=-1;q<=1&&!hit;q+=2){float A=ph[cur]+w[cur]*T+q*(hg[cur]+asinf(RB*1.012f/r[cur]));float ex=CX+r[cur]*cosf(A),ey=CY+r[cur]*sinf(A);float DX=bx-ex,DY=by-ey,l=hypotf(DX,DY);if(l<RB+Rb){hit=2;nx=DX/l;ny=DY/l;bx=ex+nx*(RB+Rb);by=ey+ny*(RB+Rb);}}
     if(hit==1){bx=CX-nx*L;by=CY-ny*L;}
     if(hit){float vn=bvx*nx+bvy*ny;if(vn<0){float tx=-ny,ty=nx,vt=bvx*tx+bvy*ty;float wall=w[cur]*r[cur]*(tx*-(Y/d)+ty*(X/d));vt+=(wall-vt)*.10f;float v0=-vn;vn=fmaxf(-vn*.96f,1.1f);if(hit==1)vt+=rs()*.25f;bvx=nx*vn+tx*vt;bvy=ny*vn+ty*vt;
       /* energia: la pallina resta viva */float E=.5f*(bvx*bvx+bvy*bvy)+g*(by-CY),Et=g*r[cur]*.85f+1.2f;float v2=bvx*bvx+bvy*bvy,vv=2*(E+(Et-E)*.35f-g*(by-CY));if(vv<1.5f)vv=1.5f;float k=sqrtf(vv/v2);bvx*=k;bvy*=k;
       if(T-lastb>.05){ev(1,cur,bx-nx*Rb,by-ny*Rb,v0);lastb=T;}}}
     if(!hit&&d>r[cur]+.02f){/* fuori: l'anello si scioglie */te[cur]=T;ev(4,cur,bx,by,0);for(int i=st[cur];i<st[cur]+nb[cur];i++){float da=2*asinf(RB*1.012f/r[cur]),A=ph[cur]+w[cur]*T+hg[cur]+(ix_[i]+.5f)*da;float C=cosf(A),S=sinf(A);x[i]=CX+r[cur]*C;y[i]=CY+r[cur]*S;z[i]=ZR;float vt=w[cur]*r[cur];float near=expf(-powf(hypotf(x[i]-bx,y[i]-by)/.5f,2));vx[i]=-S*vt+C*(.15f+.5f*rf()+near*1.2f)+.15f*rs();vy[i]=C*vt+S*(.15f+.5f*rf()+near*1.2f)+.15f*rs()+.5f;vz[i]=1.2f+.5f*rf();float kk=cur/(float)NR;vx[i]-=C*r[cur]*kk*(.25f+.95f*rf());}
      cur++;if(cur==NR){free_=1;tend=T+4.6;fx_=bx;fy_=by-CY;fv_=bvy;float v=hypotf(bvx,bvy);if(v<4.6f){bvx*=4.6f/v;bvy*=4.6f/v;}bvx*=.6f;}if(!full&&T>40)goto done;}}
    }else{/* libera: cade sulle perline */
     if(bx<-X1+Rb){bx=-X1+Rb;bvx=fabsf(bvx)*.4f;}if(bx>X1-Rb){bx=X1-Rb;bvx=-fabsf(bvx)*.4f;}if(by<Y0+Rb){by=Y0+Rb;if(bvy<-.5f)ev(5,0,bx,by,-bvy);bvy=fabsf(bvy)*.3f;}if(bz<ZF*.5f)bz+=.6f*dt;}
   if(!full){if(T>45)goto done;continue;}
   int m=cur?st[cur-1]+nb[cur-1]:0;float Rmax=cur<NR?r[NR-1]+.1f:0;
   for(int i=0;i<m;i++){vy[i]-=9.f*dt;float zl=ZR+2.05f*RB;float rr=hypotf(x[i]-CX,y[i]-CY);if(rr<Rmax&&z[i]<zl)vz[i]=fmaxf(vz[i],1.2f);else if(rr<Rmax&&vz[i]>0)vz[i]*=1-20*dt;float sp=sqrtf(vx[i]*vx[i]+vy[i]*vy[i]);if(sp>6.5f){vx[i]*=6.5f/sp;vy[i]*=6.5f/sp;}
     px[i]=x[i];py[i]=y[i];pz[i]=z[i];qx[i]=vx[i];qy[i]=vy[i];qz[i]=vz[i];x[i]+=vx[i]*dt;y[i]+=vy[i]*dt;z[i]+=vz[i]*dt;on[i]=0;}
   static int gh[96][96][24],gc[96][96];memset(gc,0,sizeof gc);float cs=2.02f*RB;for(int i=0;i<m;i++){int I=(x[i]+3.f)/cs,J=(y[i])/cs;if(I<1||J<0||I>=95||J>=95)continue;if(gc[I][J]<24)gh[I][J][gc[I][J]++]=i;}
   for(int it=0;it<3;it++){for(int I=1;I<95;I++)for(int J=0;J<94;J++)for(int u=0;u<gc[I][J];u++){int i=gh[I][J][u];for(int d=0;d<5;d++){int di=d==0?0:d==1?1:d==2?-1:d==3?0:1,dj=d==0?0:d==4?0:1;for(int v=d==0?u+1:0;v<gc[I+di][J+dj];v++){int j=gh[I+di][J+dj][v];float X=x[i]-x[j],Y=y[i]-y[j],Z=z[i]-z[j],l2=X*X+Y*Y+Z*Z;if(l2>4*RB*RB)continue;float l=sqrtf(l2)+1e-9f,p=(2*RB-l)*.5f;X/=l;Y/=l;Z/=l;x[i]+=X*p;y[i]+=Y*p;z[i]+=Z*p;x[j]-=X*p;y[j]-=Y*p;z[j]-=Z*p;on[i]=on[j]=1;
        if(!it){float vn=(qx[i]-qx[j])*X+(qy[i]-qy[j])*Y+(qz[i]-qz[j])*Z;int k=vy[i]<vy[j]?i:j;if(vn<-1.6f&&T-sn[k]>.09){sn[k]=T;ev(2,k,x[k],y[k],-vn);}
         float RX=(x[i]-px[i])-(x[j]-px[j]),RY=(y[i]-py[i])-(y[j]-py[j]),RZ=(z[i]-pz[i])-(z[j]-pz[j]);float rn=RX*X+RY*Y+RZ*Z;RX=(RX-rn*X)*.12f;RY=(RY-rn*Y)*.12f;RZ=(RZ-rn*Z)*.12f;x[i]-=RX;y[i]-=RY;z[i]-=RZ;x[j]+=RX;y[j]+=RY;z[j]+=RZ;}}}}
    for(int i=0;i<m;i++){if(x[i]<-X1+RB)x[i]=-X1+RB;if(x[i]>X1-RB)x[i]=X1-RB;if(y[i]<Y0+RB){y[i]=Y0+RB;on[i]=1;if(!it&&qy[i]<-1&&T-sn[i]>.09){sn[i]=T;ev(3,i,x[i],y[i],-qy[i]);}}if(z[i]<RB)z[i]=RB;if(z[i]>ZF-RB)z[i]=ZF-RB;
     if(free_||T-te[cur?cur-1:0]<.5){float X=x[i]-bx,Y=y[i]-by,Z=z[i]-bz,l=sqrtf(X*X+Y*Y+Z*Z)+1e-9f;if(l<RB+Rb){float p=RB+Rb-l;X/=l;Y/=l;Z/=l;float m=free_?.42f:.8f;x[i]+=X*p*m;y[i]+=Y*p*m;z[i]+=Z*p*m;if(free_){bx-=X*p*.5f;by-=Y*p*.58f;}}}}}
   if(free_&&by<Y0+1.6f){float nvx=(bx-bpx)/dt,nvy=(by-bpy)/dt;if(nvy>bvy+.02f){if(bvy<-1.f)ev(5,0,bx,by,-bvy);float k=nvy>.8f?.8f/nvy:1;bvy=nvy*k*.6f;bvx=nvx*.985f;}}
   for(int i=0;i<m;i++){vx[i]=(x[i]-px[i])/dt;vy[i]=(y[i]-py[i])/dt;vz[i]=(z[i]-pz[i])/dt;if(on[i]){float d=1-1.4f*dt;float vn=qy[i]<-1.2f&&vy[i]>-.2f?.22f*-qy[i]:0;vy[i]+=vn;vx[i]*=d;vz[i]*=d;if(vy[i]>2.2f)vy[i]=2.2f;float s2=sqrtf(vx[i]*vx[i]+vy[i]*vy[i]+vz[i]*vz[i]);if(s2<.045f){x[i]=px[i]+(x[i]-px[i])*.25f;y[i]=py[i]+(y[i]-py[i])*.25f;z[i]=pz[i]+(z[i]-pz[i])*.25f;vx[i]*=.5f;vy[i]*=.5f;vz[i]*=.5f;}}}
  }
  if(full){double Tf=(fr+1)/60.;for(int i=0;i<n;i++){float q[3];int k=rg[i];if(k<cur){q[0]=x[i];q[1]=y[i];q[2]=z[i];}else{float da=2*asinf(RB*1.012f/r[k]),A=ph[k]+w[k]*Tf+hg[k]+(ix_[i]+.5f)*da;q[0]=CX+r[k]*cosf(A);q[1]=CY+r[k]*sinf(A);q[2]=ZR;}fwrite(q,4,3,o);}float q[3]={bx,by,bz};fwrite(q,4,3,o);}
 }
done: printf("%d %d",cur,n);for(int k=0;k<cur;k++)printf(" %.2f",te[k]);printf(" %.2f %.2f %.2f",fx_,fy_,fv_);printf("\n");
 if(full){FILE*h=fopen("ring.bin","wb");fwrite(rg,4,n,h);fclose(h);}}
