/* sabbia: campo di altezze scavato da una sfera d'acciaio, strato arcobaleno sotto, rastrello che cancella */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include "cfg.h"
#define NN (GX*GY)
typedef struct{float x,y,z;}V;static inline V v3(float x,float y,float z){return (V){x,y,z};}static inline V add(V a,V b){return v3(a.x+b.x,a.y+b.y,a.z+b.z);}static inline V sub(V a,V b){return v3(a.x-b.x,a.y-b.y,a.z-b.z);}static inline V mul(V a,float k){return v3(a.x*k,a.y*k,a.z*k);}static inline V mm(V a,V b){return v3(a.x*b.x,a.y*b.y,a.z*b.z);}static inline float dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}static inline V crs(V a,V b){return v3(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}static inline V nrm(V a){return mul(a,1/sqrtf(dot(a,a)+1e-20f));}static inline V mx(V a,V b,float t){return add(mul(a,1-t),mul(b,t));}
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}static inline float sm(float a,float b,float x){x=cl((x-a)/(b-a),0,1);return x*x*(3-2*x);}
static float Hh[NN],Cc[NN],BH[NN],Hd[NN],Cd[NN];static uint8_t Gn[NN];static const float*Hr,*N1,*N2,*N3,*N4,*COL;/* rastrellata; rumore albedo; pendenze dx,dy; lucciole; colore sotto (3) */
static uint32_t rs=12345;static inline float rnd(){rs^=rs<<13;rs^=rs>>17;rs^=rs<<5;return (rs&0xffffff)/16777216.f;}
static V eye,cx,cy,cz;static float foc;static float (*MP)[4];static uint8_t lut[4097];
#define I2X(i) (((i)-GX*.5f)*CELL)
#define J2Y(j) (((j)-GY*.5f)*CELL)
/* mondo: x destra, y lontano (alto schermo), z su */
void setup(const float*hr,const float*n1,const float*n2,const float*n3,const float*n4,const float*col){Hr=hr;N1=n1;N2=n2;N3=n3;N4=n4;COL=col;memcpy(Hh,hr,sizeof Hh);memset(Cc,0,sizeof Cc);memset(Gn,0,sizeof Gn);
 for(int i=0;i<=4096;i++){float v=i/4096.f;v=v<=.0031308f?v*12.92f:1.055f*powf(v,1/2.4f)-.055f;lut[i]=v*255+.5f;}
 float D=16;eye=v3(0,-D*sinf(TILT),D*cosf(TILT));cz=nrm(mul(eye,-1));cx=v3(1,0,0);cy=crs(cx,cz);foc=W/WID*D;MP=malloc(W*H*16);
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){V d=add(add(cz,mul(cx,(x+.5f-W*.5f)/foc)),mul(cy,-(y+.5f-H*.5f)/foc));float t=-eye.z/d.z;V p=add(eye,mul(d,t));float*m=MP[y*W+x];m[0]=p.x/CELL+GX*.5f;m[1]=p.y/CELL+GY*.5f;m[2]=d.x/d.z/CELL;m[3]=d.y/d.z/CELL;}}
static inline V proj(V p){V d=sub(p,eye);float z=dot(d,cz);return v3(W*.5f+foc*dot(d,cx)/z,H*.5f-foc*dot(d,cy)/z,z);}
static inline float bl(const float*a,float x,float y){x=cl(x,0,GX-1.01f);y=cl(y,0,GY-1.01f);int i=x,j=y;float u=x-i,v=y-j;const float*p=a+j*GX+i;return (p[0]*(1-u)+p[1]*u)*(1-v)+(p[GX]*(1-u)+p[GX+1]*u)*v;}
static void relax(int i0,int i1,int j0,int j1,int it){const float T=.60f*CELL;i0=i0<1?1:i0;j0=j0<1?1:j0;i1=i1>GX-2?GX-2:i1;j1=j1>GY-2?GY-2:j1;
 static const int di[4]={1,0,1,-1},dj[4]={0,1,1,1};static const float dl[4]={1,1,1.4142f,1.4142f};
 for(int k=0;k<it;k++){for(int jj=j0;jj<=j1;jj++){int j=k&1?j1+j0-jj:jj;for(int ii=i0;ii<=i1;ii++){int i=k&1?i1+i0-ii:ii;int a=j*GX+i;for(int q=0;q<4;q++){int b=a+dj[q]*GX+di[q];float d=Hh[a]-Hh[b],t=T*dl[q]*(.90f+.2f*N1[a]);float e=fabsf(d)-t;if(e<=0)continue;e*=.24f;int s=d>0?a:b,r=d>0?b:a;Hh[s]-=e;Hh[r]+=e;Cc[r]=(Cc[r]*.006f+Cc[s]*e)/(.006f+e);if(e>2e-4f)Gn[r]+=7;}}}}}
/* sfera in (x,y), centro a quota z */
void ball(float x,float y,float z,float R,float dx,float dy,int it){float ci=x/CELL+GX*.5f,cj=y/CELL+GY*.5f;int r=R/CELL+2;float vol=0,cv=0;int I=ci,J=cj;
 for(int j=J-r;j<=J+r;j++)for(int i=I-r;i<=I+r;i++){if(i<1||j<1||i>=GX-1||j>=GY-1)continue;float X=(i-ci)*CELL,Y=(j-cj)*CELL,d2=X*X+Y*Y;if(d2>=R*R)continue;float b=z-sqrtf(R*R-d2);int a=j*GX+i;if(Hh[a]>b){float q=Hh[a]-b;vol+=q;float ce=Cc[a];float nc=sm(LAY+.012f,LAY-.012f,b+.006f*(N1[a]-.5f));cv+=q*fmaxf(ce*.92f,nc*.55f);Hh[a]=b;if(nc>Cc[a])Cc[a]=nc;Gn[a]+=13;}}
 if(vol>0){cv/=vol;float w=0;static float wt[400][400];int q=(R*1.55f)/CELL;if(q>199)q=199;float rc=sqrtf(fmaxf(R*R-z*z,1e-6f));
  for(int p=0;p<2;p++)for(int j=-q;j<=q;j++)for(int i=-q;i<=q;i++){int A=I+i,B=J+j;if(A<1||B<1||A>=GX-1||B>=GY-1)continue;if(!p){float X=(A-ci)*CELL,Y=(B-cj)*CELL,d=sqrtf(X*X+Y*Y);float g=0;if(d>rc){float u=(d-rc)/(.30f*R);g=expf(-u*u);float c=(X*dx+Y*dy)/(d+1e-6f);g*=(dx==0&&dy==0)?1:fmaxf(0,.75f+.55f*c-.9f*fmaxf(-c-.2f,0));g*=.6f+.8f*N1[B*GX+A];}wt[j+q][i+q]=g;w+=g;}
   else if(wt[j+q][i+q]>1e-4f){int a=B*GX+A;float e=vol*wt[j+q][i+q]/w;Hh[a]+=e;Cc[a]=(Cc[a]*.010f+cv*e)/(.010f+e);if(e>1e-4f)Gn[a]+=5;}}}
 int k=(R*2.1f)/CELL;relax(I-k,I+k,J-k,J+k,it);
 /* la sfera resta padrona del suo spazio */for(int j=J-r;j<=J+r;j++)for(int i=I-r;i<=I+r;i++){if(i<1||j<1||i>=GX-1||j>=GY-1)continue;float X=(i-ci)*CELL,Y=(j-cj)*CELL,d2=X*X+Y*Y;if(d2>=R*R)continue;float b=z-sqrtf(R*R-d2);int a=j*GX+i;if(Hh[a]>b)Hh[a]=b;}}
/* rastrello: tutto cio che sta sopra y torna liscio */
void rake(float y0,float y1){int a=cl(y1/CELL+GY*.5f,0,GY),b=cl(y0/CELL+GY*.5f,0,GY);for(int j=a;j<b;j++)for(int i=0;i<GX;i++){int k=j*GX+i;Hh[k]=Hr[k];Cc[k]=0;Gn[k]=0;}}
static V sky(V d,V L){/* studio caldo: finestra grande + pannello */float u=d.z;V c=mx(v3(.10f,.09f,.09f),mx(v3(.85f,.88f,.95f),v3(.13f,.14f,.17f),sm(.45f,.80f,u)),sm(-.05f,.35f,u));float s=dot(d,nrm(v3(L.x,L.y,L.z+.35f)));c=add(c,mul(v3(3.4f,3.1f,2.7f),sm(.86f,.93f,s)));V q=nrm(v3(.75f,-.45f,.55f));float p=dot(d,q);c=add(c,mul(v3(.9f,1.05f,1.35f),sm(.88f,.96f,p)));return c;}
static float FB[H][W][3];
/* L: sole; b: sfera x y z R (R<=0 niente); rk: y del rastrello o 99; sp: spruzzi n*[x y z r c] */
void frame(uint8_t*o,const float*Lv,const float*b,float rk,const float*sp,int ns){V L=nrm(v3(Lv[0],Lv[1],Lv[2]));float tl=L.z/sqrtf(L.x*L.x+L.y*L.y);float lx=L.x/sqrtf(L.x*L.x+L.y*L.y),ly=L.y/sqrtf(L.x*L.x+L.y*L.y);
 memcpy(Hd,Hh,sizeof Hd);memcpy(Cd,Cc,sizeof Cd);
 if(rk<50){/* onda di sabbia davanti al rastrello */int j1=(rk)/CELL+GY*.5f,q=.50f/CELL;for(int j=j1-q;j<j1;j++){if(j<0||j>=GY)continue;float u=(j1-j)/(float)q;float m=.115f*sm(1,.45f,u)*sm(-.12f,.12f,u);for(int i=0;i<GX;i++){int k=j*GX+i;float x=I2X(i);float w=.85f+.30f*sinf(x*3.1f+rk*2.3f)*sinf(x*1.3f-rk*1.1f)+.25f*(N3[((j+(int)(rk*170))&1023)*GX+i]);float h=m*fmaxf(w,.1f);if(h>.002f){float t=sm(0,.02f,h);Hd[k]=Hd[k]*(1-t*.8f)+h;Cd[k]=Cd[k]*(1-t)+t*(.22f+.35f*(N1[((j*3+(int)(rk*331))%GY+GY)%GY*GX+i]>.62f));}}}}
 /* occlusione larga */{const int S=4;static float sd[(GY/4)*(GX/4)],t[(GY/4)*(GX/4)];int w=GX/S,h=GY/S;for(int j=0;j<h;j++)for(int i=0;i<w;i++)sd[j*w+i]=Hd[j*S*GX+i*S];for(int p=0;p<2;p++){for(int j=0;j<h;j++)for(int i=0;i<w;i++){float s=0;for(int k=-5;k<=5;k++)s+=sd[j*w+(int)cl(i+k,0,w-1)];t[j*w+i]=s/11;}for(int j=0;j<h;j++)for(int i=0;i<w;i++){float s=0;for(int k=-5;k<=5;k++)s+=t[(int)cl(j+k,0,h-1)*w+i];sd[j*w+i]=s/11;}}
  for(int j=0;j<GY;j++)for(int i=0;i<GX;i++){float x=cl(i/(float)S,0,w-1.01f),y=cl(j/(float)S,0,h-1.01f);int a=x,c=y;float u=x-a,v=y-c;BH[j*GX+i]=(sd[c*w+a]*(1-u)+sd[c*w+a+1]*u)*(1-v)+(sd[(c+1)*w+a]*(1-u)+sd[(c+1)*w+a+1]*u)*v;}}
 V SUN=v3(3.15f,2.80f,2.35f),SKY=v3(.50f,.57f,.70f);V bc=v3(b[0],b[1],b[2]);float R=b[3];
 float ry0=rk+.02f,ry1=rk+.34f,rz0=.10f,rz1=.42f;/* corpo del rastrello */
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){const float*m=MP[y*W+x];float gx=m[0],gy=m[1],h=0;for(int k=0;k<4;k++){h=bl(Hd,gx+m[2]*h,gy+m[3]*h);}gx+=m[2]*h;gy+=m[3]*h;
   float hx=(bl(Hd,gx+1,gy)-bl(Hd,gx-1,gy))/(2*CELL),hy=(bl(Hd,gx,gy+1)-bl(Hd,gx,gy-1))/(2*CELL);int gi=cl(gx,2,GX-3),gj=cl(gy,2,GY-3);int ix=gj*GX+gi;int sh_=Gn[ix]*1237;int nx=(ix+sh_)%NN;
   float a1=N1[nx],sx=N2[nx],sy=N3[nx];V N=nrm(v3(-hx+sx*.26f,-hy+sy*.26f,1));float c=bl(Cd,gx,gy);float cc=cl((c-.5f)*1.5f+.5f+(N1[(nx+991)%NN]-.5f)*.9f*(c>.02f&&c<.98f),0,1);cc=cc*.6f+c*.4f;
   V top=mul(TOPC,.88f+.24f*a1);if(a1<.05f)top=mul(top,.62f);else if(a1>.965f)top=mul(top,1.25f);const float*q=COL+ix*3;V und=mul(v3(q[0],q[1],q[2]),.70f+.55f*a1);V al=mx(top,und,cc);
   /* ombra del rilievo */float s=1;{float best=0;for(int k=1;k<=18;k++){float d=k*(1.2f+k*.16f);float hh=bl(Hd,gx+lx*d,gy+ly*d)-h-d*CELL*tl;float e=hh/(d*CELL)*9.f;if(e>best)best=e;}s=1-cl(best+.0f,0,1);}
   V P=v3((gx-GX*.5f)*CELL,(gy-GY*.5f)*CELL,h);float ao=cl(1-7.5f*(BH[ix]-h),.45f,1.12f);
   if(R>0){V d=sub(bc,P);float t=dot(d,L);float d2=dot(d,d);if(t>0){V w=sub(d,mul(L,t));float r=sqrtf(dot(w,w))/R;float pn=.05f+.05f*t/R;s*=sm(1-pn,1+pn,r);}float k=R*R/fmaxf(d2,R*R);ao*=1-.75f*k*cl(d.z/sqrtf(d2)*.6f+.45f,0,1);}
   if(rk<50){/* ombra del rastrello */float t=(.26f-h)/L.z;float py=P.y+L.y*t,pq=fabsf(py-(rk+.18f))-.17f;s*=sm(-.05f,.06f,pq);ao*=1-.5f*sm(.45f,.0f,fabsf(P.y-(rk+.18f)));}
   float nl=fmaxf(dot(N,L),0);V I=add(mul(SUN,nl*s),mul(SKY,ao*(.75f+.25f*N.z)));I=add(I,mul(mm(al,SUN),.10f*s*ao));V col=mm(al,I);
   float g=N4[nx];if(g>.9974f){V gn=nrm(v3(N2[(nx+77)%NN]*1.6f-hx,N3[(nx+77)%NN]*1.6f-hy,1));V vv=nrm(sub(eye,P));V hv=nrm(add(L,vv));float f=powf(fmaxf(dot(gn,hv),0),60)*7.f*s;col=add(col,mul(mx(v3(1,.97f,.92f),und,.35f*cc),f*GLIT));}
   FB[y][x][0]=col.x;FB[y][x][1]=col.y;FB[y][x][2]=col.z;}
 /* granelli che volano */
 for(int i=0;i<ns;i++){const float*q=sp+i*5;if(q[3]<=0)continue;V P=v3(q[0],q[1],q[2]);V s=proj(P);float r=q[3]*foc/s.z;int gi=cl(q[0]/CELL+GX*.5f,0,GX-1),gj=cl(q[1]/CELL+GY*.5f,0,GY-1);const float*u=COL+(gj*GX+gi)*3;V c=mul(mx(TOPC,v3(u[0],u[1],u[2]),q[4]),1.9f);for(int y=s.y-r-1;y<=s.y+r+1;y++)for(int x=s.x-r-1;x<=s.x+r+1;x++){if(x<0||y<0||x>=W||y>=H)continue;float d=hypotf(x+.5f-s.x,y+.5f-s.y);float a=cl(r-d+.5f,0,1);if(a<=0)continue;float sh=.55f+.6f*cl(-(y+.5f-s.y)/r*.5f+.5f,0,1);FB[y][x][0]+=(c.x*sh-FB[y][x][0])*a;FB[y][x][1]+=(c.y*sh-FB[y][x][1])*a;FB[y][x][2]+=(c.z*sh-FB[y][x][2])*a;}}
 if(R>0){V s=proj(bc);float ex=foc/s.z*R*1.02f+2;static float tmp[400][400][4];int x0=cl(s.x-ex,0,W-1),x1=cl(s.x+ex,0,W-1),y0=cl(s.y-ex,0,H-1),y1=cl(s.y+ex,0,H-1);if(x1-x0<399&&y1-y0<399&&x1>x0&&y1>y0){V eo=sub(eye,bc);float cc=dot(eo,eo)-R*R,pix=s.z/foc;
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float*T=tmp[y-y0][x-x0];T[3]=0;V acc={0,0,0};float A=0;for(int k=0;k<4;k++){float px=x+.25f+.5f*(k&1),py=y+.25f+.5f*(k>>1);V d=nrm(add(add(cz,mul(cx,(px-W*.5f)/foc)),mul(cy,-(py-H*.5f)/foc)));float B=dot(eo,d);V pc=sub(eo,mul(d,B));float ds=sqrtf(dot(pc,pc));float cov=cl((R-ds)/pix*1.4f+.5f,0,1);if(cov<=0)continue;float disc=fmaxf(B*B-cc,0);float t=-B-sqrtf(disc);V p=add(eo,mul(d,t));V N=nrm(p);V P=add(bc,p);
    float hh=bl(Hd,P.x/CELL+GX*.5f,P.y/CELL+GY*.5f);if(P.z<hh-.004f)continue;
    V r=sub(d,mul(N,2*dot(N,d)));V rf=sky(r,L);if(r.z<.06f){float tt=(P.z-.0f)/fmaxf(-r.z,.02f);V hp=proj(add(P,mul(r,fminf(tt,3.f))));if(hp.x>1&&hp.x<W-1&&hp.y>1&&hp.y<H-1){float*f=FB[(int)hp.y][(int)hp.x];V fl=v3(f[0],f[1],f[2]);rf=mx(rf,fl,sm(.06f,-.05f,r.z));}}
    float cs=fmaxf(-dot(N,d),0),k5=powf(1-cs,5);V f0=v3(.80f,.79f,.78f);V fr=mx(f0,v3(1,1,1),k5);V hv=nrm(sub(L,d));float nh=fmaxf(dot(N,hv),0);float spc=fminf(powf(nh,1400)*40,9.f)+powf(nh,70)*.35f;float occ=1-.55f*sm(R*.5f,-R*.6f,p.z);V e=add(mul(mm(rf,fr),occ),mul(v3(1,.95f,.88f),spc));acc=add(acc,mul(e,cov));A+=cov;}
   if(A>0){T[0]=acc.x/A;T[1]=acc.y/A;T[2]=acc.z/A;T[3]=A*.25f;}}
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float*T=tmp[y-y0][x-x0];if(T[3]>0)for(int k=0;k<3;k++)FB[y][x][k]+=(T[k]-FB[y][x][k])*T[3];}}}
 if(rk<50){float cyy=rk+.18f;/* denti */for(int y=0;y<H;y++){V d0=nrm(add(cz,mul(cy,-(y+.5f-H*.5f)/foc)));float t=(cyy-eye.y)/d0.y;if(t<=0||t>40)continue;float z=eye.z+d0.z*t;if(z<-.03f||z>.235f)continue;for(int k=-9;k<=9;k++){float X=k*.30f,sc=foc/t;float xc=W*.5f+X*sc,r=.036f*sc*(z<.05f?.75f+z*5:1);for(int x=cl(xc-r-1,0,W-1);x<=cl(xc+r+1,0,W-1);x++){float u=(x+.5f-xc)/r;float a=cl((1-fabsf(u))*r+.5f,0,1);if(a<=0)continue;V N=v3(cl(u,-1,1),-sqrtf(fmaxf(1-u*u,0)),.1f);float nl=fmaxf(dot(nrm(N),L),0);V w=mul(v3(.30f,.16f,.075f),.8f+.5f*N1[((y*3+k*57)%GY)*GX+(x&511)]);float dk=.45f+.55f*sm(.25f,.02f,z);V c=mm(w,add(mul(SUN,nl*dk),mul(SKY,.45f*dk)));c=add(c,mul(v3(1,.9f,.8f),.10f*expf(-(u+.45f)*(u+.45f)*22)));float*f=FB[y][x];f[0]+=(c.x-f[0])*a;f[1]+=(c.y-f[1])*a;f[2]+=(c.z-f[2])*a;}}}}
 if(rk<50){/* rastrello di legno: barra tonda lunga quanto lo schermo + denti */float rc=.15f;float cyy=rk+.18f,czz=.34f;
  for(int y=0;y<H;y++){/* riga: quasi costante lungo x */V d=nrm(add(cz,mul(cy,-(y+.5f-H*.5f)/foc)));/* cilindro lungo x */float oy=eye.y-cyy,oz=eye.z-czz;float a=d.y*d.y+d.z*d.z,bq=oy*d.y+oz*d.z,cq=oy*oy+oz*oz-rc*rc;float disc=bq*bq-a*cq;float edge=disc/(a*rc*2)/(16/foc)*.03f;
   if(disc<=0){continue;}float t=(-bq-sqrtf(disc))/a;float py=eye.y+d.y*t,pz=eye.z+d.z*t;float ny=(py-cyy)/rc,nz=(pz-czz)/rc;float al=cl(sqrtf(disc/a)/ (16/foc)*.12f,0,1);
   for(int x=0;x<W;x++){float X=(x+.5f-W*.5f)/foc*t;float ph=atan2f(ny,nz);float g=N1[((int)(ph*260+900)%GY)*GX+(int)cl((X*.16f+1.f)*380+20,0,GX-1)];float r=sinf(ph*7+X*.9f+1.6f*sinf(X*.7f+ph*2))*.5f+.5f;float fb=0;{float q=ph*46+2*sinf(X*1.1f+ph*3);fb=.5f+.5f*sinf(q+3*N1[((int)(ph*90+700)%GY)*GX+(int)cl((X*.10f+1.f)*380+20,0,GX-1)]);}V w=mx(v3(.30f,.150f,.066f),v3(.115f,.048f,.020f),r*.7f+.25f*fb*fb);w=mul(w,.80f+.40f*g);V N=v3(0,ny,nz);float nl=fmaxf(dot(N,L),0);V hv=nrm(sub(L,d));float sq=powf(fmaxf(dot(N,hv),0),30)*.30f;V c=add(mm(w,add(mul(SUN,nl),mul(SKY,.55f+.45f*nz))),mul(v3(1,.95f,.9f),sq+.03f));float*f=FB[y][x];f[0]+=(c.x-f[0])*al;f[1]+=(c.y-f[1])*al;f[2]+=(c.z-f[2])*al;}}}
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){float vx=(x+.5f)/W-.5f,vy=(y+.5f)/H-.47f;float vg=1-.75f*(vx*vx*.9f+vy*vy*1.0f);uint32_t hs=(x*1973u+y*9277u+x*y*31u)*26699u;float di=((hs>>12&255)/255.f-.5f)*1.4f;for(int k=0;k<3;k++){float t=FB[y][x][k]*vg*EXPO;t=t*(1+t*.12f)/(1+t*.62f);t=t*1.06f-.004f;o[(y*W+x)*3+k]=cl(lut[(int)(cl(t,0,1)*4096)]+di,0,255);}}}
