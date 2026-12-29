
// Known-truth binary simulation of sign-aware pooling with a full-pipeline bootstrap.
// Same data-generating process and estimator as run_binary_validation.py (two-fold logistic AIPW, n=2000, K=6).
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <stdint.h>
#define N 2000
#define K 6
#define Q 7
#define P 3
static uint64_t s[4];
static inline uint64_t rotl(uint64_t x,int k){return (x<<k)|(x>>(64-k));}
static uint64_t nx(void){uint64_t r=rotl(s[1]*5,7)*9,t=s[1]<<17;s[2]^=s[0];s[3]^=s[1];s[1]^=s[2];s[0]^=s[3];s[2]^=t;s[3]=rotl(s[3],45);return r;}
static void seed(uint64_t z){for(int i=0;i<4;i++){z+=0x9e3779b97f4a7c15ULL;uint64_t x=z;x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;x=(x^(x>>27))*0x94d049bb133111ebULL;s[i]=x^(x>>31);}}
static double un(void){return ((nx()>>11)+0.5)*0x1.0p-53;}
static double rn(void){static int h=0;static double v;if(h){h=0;return v;}double r=sqrt(-2*log(un())),a=2*M_PI*un();v=r*sin(a);h=1;return r*cos(a);}
static double ex(double x){return 1/(1+exp(-x));}
typedef struct{int n;double x[N][P];double y[N];}Dat;
static int fit(int n,const double*restrict x1,const double*restrict x2,const double*restrict y,double*b){
  static double p[N],w[N];
  for(int it=0;it<40;it++){
    double b0=b[0],b1=b[1],b2=b[2];
    for(int i=0;i<n;i++){double q=1/(1+exp(-(b0+b1*x1[i]+b2*x2[i])));p[i]=y[i]-q;w[i]=q*(1-q);}
    double g0=0,g1=0,g2=0,a00=0,a01=0,a02=0,a11=0,a12=0,a22=0;
    for(int i=0;i<n;i++){g0+=p[i];g1+=p[i]*x1[i];g2+=p[i]*x2[i];a00+=w[i];a01+=w[i]*x1[i];a02+=w[i]*x2[i];a11+=w[i]*x1[i]*x1[i];a12+=w[i]*x1[i]*x2[i];a22+=w[i]*x2[i]*x2[i];}
    g0-=1e-8*b0;g1-=1e-6*b1;g2-=1e-6*b2;a00+=1e-8;a11+=1e-6;a22+=1e-6;
    double c00=a11*a22-a12*a12,c01=a02*a12-a01*a22,c02=a01*a12-a02*a11,det=a00*c00+a01*c01+a02*c02;
    double c11=a00*a22-a02*a02,c12=a01*a02-a00*a12,c22=a00*a11-a01*a01;
    double d0=(c00*g0+c01*g1+c02*g2)/det,d1=(c01*g0+c11*g1+c12*g2)/det,d2=(c02*g0+c12*g1+c22*g2)/det;
    b[0]+=d0;b[1]+=d1;b[2]+=d2;
    if(fabs(d0)<1e-8&&fabs(d1)<1e-8&&fabs(d2)<1e-8)return it;
  }
  return -1;
}
// data (columns)
static double X[N],G[N],A[N],V[Q][N];static int F[N];
static double W[2][1+2*Q][3]; // warm starts
static double psi[Q][N];
static int nonconv=0;
static void aipw(const double*x,const double*g,const double*a,double v[Q][N],const int*f,double*est){
  static double t1[N],t2[N],ty[N],h1[2][N],h2[2][N];static int id[2][N];
  for(int k=0;k<2;k++){
    int m=0;for(int i=0;i<N;i++)if(f[i]!=k){t1[m]=x[i];t2[m]=g[i];ty[m++]=a[i];}
    double be[3];memcpy(be,W[k][0],24);if(fit(m,t1,t2,ty,be)<0)nonconv++;
    int c[2]={0,0};
    for(int i=0;i<N;i++)if(f[i]!=k){int u=a[i]>.5;h1[u][c[u]]=x[i];h2[u][c[u]]=g[i];id[u][c[u]++]=i;}
    static double e[N];
    for(int i=0;i<N;i++)if(f[i]==k){double q=ex(be[0]+be[1]*x[i]+be[2]*g[i]);e[i]=q<.02?.02:q>.98?.98:q;}
    for(int j=0;j<Q;j++){
      double bb[2][3];
      for(int u=0;u<2;u++){for(int r=0;r<c[u];r++)ty[r]=v[j][id[u][r]];memcpy(bb[u],W[k][1+2*j+u],24);if(fit(c[u],h1[u],h2[u],ty,bb[u])<0)nonconv++;}
      for(int i=0;i<N;i++)if(f[i]==k){
        double m0=ex(bb[0][0]+bb[0][1]*x[i]+bb[0][2]*g[i]),m1=ex(bb[1][0]+bb[1][1]*x[i]+bb[1][2]*g[i]);
        psi[j][i]=m1-m0+a[i]*(v[j][i]-m1)/e[i]-(1-a[i])*(v[j][i]-m0)/(1-e[i]);}
    }
  }
  for(int j=0;j<Q;j++){double t=0;for(int i=0;i<N;i++)t+=psi[j][i];est[j]=t/N;}
}
static void setwarm(void){ // fit from zero on the original data and store
  memset(W,0,sizeof W);
  static double t1[N],t2[N],ty[N];
  for(int k=0;k<2;k++){int m=0;for(int i=0;i<N;i++)if(F[i]!=k){t1[m]=X[i];t2[m]=G[i];ty[m++]=A[i];}fit(m,t1,t2,ty,W[k][0]);
    for(int j=0;j<Q;j++)for(int u=0;u<2;u++){m=0;for(int i=0;i<N;i++)if(F[i]!=k&&(A[i]>.5)==u){t1[m]=X[i];t2[m]=G[i];ty[m++]=V[j][i];}fit(m,t1,t2,ty,W[k][1+2*j+u]);}}
}
static void corr(const double*g,double v[Q][N],double*r){
  double mg=0;for(int i=0;i<N;i++)mg+=g[i];mg/=N;double sg=0;for(int i=0;i<N;i++)sg+=(g[i]-mg)*(g[i]-mg);
  for(int j=0;j<Q;j++){double m=0,c=0,sv=0;for(int i=0;i<N;i++)m+=v[j][i];m/=N;for(int i=0;i<N;i++){c+=(v[j][i]-m)*(g[i]-mg);sv+=(v[j][i]-m)*(v[j][i]-m);}r[j]=c/sqrt(sg*sv+1e-300);}
}
static int cmp(const void*a,const void*b){double x=*(double*)a,y=*(double*)b;return (x>y)-(x<y);}
static double quant(double*z,int n,double p){double h=(n-1)*p;int l=(int)h;return l+1<n?z[l]+(h-l)*(z[l+1]-z[l]):z[l];}
int main(int c,char**v){
  // args: seed R B alpha proxy_sd w1 w2 ly1 ly2 then K pairs lc1 lc2 ; optional env DUMP
  uint64_t sd=strtoull(v[1],0,10);int R=atoi(v[2]),B=atoi(v[3]);double al=atof(v[4]),ps=atof(v[5]),w1=atof(v[6]),w2=atof(v[7]),y1=atof(v[8]),y2=atof(v[9]);
  double lc[K][2];for(int j=0;j<K;j++){lc[j][0]=atof(v[10+2*j]);lc[j][1]=atof(v[11+2*j]);}
  const double S[K]={1,-1,1,-1,1,-1};
  double*bc=malloc(sizeof(double)*(B+1)),*bf=malloc(sizeof(double)*(B+1));
  static double Xb[N],Gb[N],Ab[N],Vb[Q][N];static int Fb[N];
  printf("rep,raw,seY,corr,se_cov,spread,mu,loco_raw,loco_cor,n_wrong,target_wrong,boot_lo,boot_hi,boot_sd,bfix_lo,bfix_hi,bfix_sd,flip_any,b1,b2,b3,b4,b5,b6,maxloco,mean_se2\n");
  for(int r=0;r<R;r++){
    seed(sd*1000003ULL+r);rn();rn();
    for(int i=0;i<N;i++){double u1=rn(),u2=rn();X[i]=rn();A[i]=w1*u1+w2*u2+.5*X[i]+rn()>0;G[i]=u1+ps*rn();
      V[0][i]=un()<ex(al*A[i]+y1*u1+y2*u2+.4*X[i]);
      for(int j=0;j<K;j++)V[j+1][i]=un()<ex(S[j]*(lc[j][0]*u1+lc[j][1]*u2+.4*X[i]));F[i]=0;}
    int pm[N];for(int i=0;i<N;i++)pm[i]=i;for(int i=N-1;i>0;i--){int j=un()*(i+1);int t=pm[i];pm[i]=pm[j];pm[j]=t;}for(int i=0;i<N/2;i++)F[pm[i]]=1;
    double gs=1;if(ps>1){gs=1/sqrt(1+ps*ps);for(int i=0;i<N;i++)G[i]*=gs;} // rescale proxy only (invariant)
    setwarm();double e[Q],rho[Q],o[K];aipw(X,G,A,V,F,e);corr(G,V,rho);
    if(getenv("DUMP")&&r==0){FILE*f=fopen(getenv("DUMP"),"w");for(int i=0;i<N;i++){fprintf(f,"%.17g %.17g %g %d",X[i],G[i],A[i],F[i]);for(int j=0;j<Q;j++)fprintf(f," %g",V[j][i]);fprintf(f,"\n");}fclose(f);}
    int nw=0,tw=rho[0]<0;for(int k=0;k<K;k++){o[k]=(rho[k+1]>=0?1:-1)*(rho[0]>=0?1:-1);nw+=(o[k]!=S[k]);}
    double cv[Q];double vY=0,mse=0;for(int j=0;j<Q;j++){double t=0;for(int i=0;i<N;i++)t+=(psi[j][i]-e[j])*(psi[j][i]-e[j]);cv[j]=t/(N-1)/N;if(j)mse+=cv[j]/K;}vY=cv[0];
    double mu=0,t[K];for(int k=0;k<K;k++){t[k]=o[k]*e[k+1];mu+=t[k]/K;}double vt=0;for(int k=0;k<K;k++)vt+=(t[k]-mu)*(t[k]-mu)/(K-1);double h2=vt-mse;if(h2<0)h2=0;
    double ic=0;for(int i=0;i<N;i++){double q=psi[0][i]-e[0];for(int k=0;k<K;k++)q-=o[k]*(psi[k+1][i]-e[k+1])/K;ic+=q*q;}ic=ic/(N-1)/N;
    double lr=0,l2=0,ml=0;for(int k=0;k<K;k++){lr+=e[k+1]*e[k+1]/K;double d=(t[k]-mu)*K/(K-1.);l2+=d*d/K;if(fabs(d)>ml)ml=fabs(d);}
    double cr=e[0]-mu;int fa=0;double m1=0,m2=0,q1=0,q2=0;
    for(int b=0;b<B;b++){
      for(int i=0;i<N;i++){int q=nx()%N;Xb[i]=X[q];Gb[i]=G[q];Ab[i]=A[q];Fb[i]=F[q];for(int j=0;j<Q;j++)Vb[j][i]=V[j][q];}
      double eb[Q],rb[Q];aipw(Xb,Gb,Ab,Vb,Fb,eb);corr(Gb,Vb,rb);double mb=0,mf=0;int fl=0;
      for(int k=0;k<K;k++){double ob=(rb[k+1]>=0?1:-1)*(rb[0]>=0?1:-1);mb+=ob*eb[k+1]/K;mf+=o[k]*eb[k+1]/K;fl|=ob!=o[k];}
      fa+=fl;bc[b]=eb[0]-mb;bf[b]=eb[0]-mf;m1+=bc[b];m2+=bc[b]*bc[b];q1+=bf[b];q2+=bf[b]*bf[b];}
    double bl=0,bh=0,fl=0,fh=0,sb=0,sf=0;if(B){qsort(bc,B,8,cmp);qsort(bf,B,8,cmp);bl=quant(bc,B,.025);bh=quant(bc,B,.975);fl=quant(bf,B,.025);fh=quant(bf,B,.975);sb=sqrt((m2-m1*m1/B)/(B-1));sf=sqrt((q2-q1*q1/B)/(B-1));}
    printf("%d,%.8f,%.8f,%.8f,%.8f,%.8f,%.8f,%.8f,%.8f,%d,%d,%.8f,%.8f,%.8f,%.8f,%.8f,%.8f,%.5f",r,e[0],sqrt(vY),cr,sqrt(ic),sqrt(h2),mu,sqrt(lr),sqrt(l2),nw,tw,bl,bh,sb,fl,fh,sf,B?(double)fa/B:0);
    for(int k=0;k<K;k++)printf(",%.8f",S[k]*e[k+1]);printf(",%.8f,%.10f\n",ml,mse);
    if(r%50==0)fflush(stdout);
  }
  fprintf(stderr,"nonconverged fits %d\n",nonconv);return 0;}
