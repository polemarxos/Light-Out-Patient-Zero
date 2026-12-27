#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define W 3600
#define H 1800
#define N (W*H)
static float c[N];static float D[N];static int pr[N];static float cs[H];
typedef struct{float d;int i;}Q;static Q h[N*2];static int hn;
static void push(float d,int i){int k=hn++;while(k){int p=(k-1)>>1;if(h[p].d<=d)break;h[k]=h[p];k=p;}h[k].d=d;h[k].i=i;}
static Q pop(){Q r=h[0],l=h[--hn];int k=0;for(;;){int a=2*k+1;if(a>=hn)break;if(a+1<hn&&h[a+1].d<h[a].d)a++;if(h[a].d>=l.d)break;h[k]=h[a];k=a;}h[k]=l;return r;}
static int px[60000],py[60000];static float ac[60000];
// cost of the straight line between two points of the path, or -1 on land
static float line(int x0,int y0,int x1,int y1){int dx=x1-x0,dy=y1-y0,n=2*(abs(dx)>abs(dy)?abs(dx):abs(dy));if(!n)return 0;float s=0;for(int k=0;k<n;k++){float t=(k+.5f)/n;int x=(int)floorf(x0+dx*t+.5f),y=(int)floorf(y0+dy*t+.5f);x=((x%W)+W)%W;float v=c[y*W+x];if(v<=0)return -1;float l=hypotf(dx*cs[y],dy)/n;s+=v*l;}return s;}
int main(int ac_,char**av){int part=atoi(av[1]),of=atoi(av[2]);FILE*f=fopen("cost.bin","rb");if(fread(c,4,N,f)!=N)return 1;fclose(f);for(int y=0;y<H;y++)cs[y]=cosf((90-(y+.5f)/10)*M_PI/180);int n,X[400],Y[400];f=fopen("ports.txt","r");if(!fscanf(f,"%d",&n))return 1;for(int i=0;i<n;i++)if(fscanf(f,"%d %d",X+i,Y+i)!=2)return 1;fclose(f);
char nm[32];sprintf(nm,"r%d.txt",part);FILE*o=fopen(nm,"w");static const int ox[16]={1,1,0,-1,-1,-1,0,1,2,1,-1,-2,-2,-1,1,2},oy[16]={0,1,1,1,0,-1,-1,-1,1,2,2,1,-1,-2,-2,-1};
for(int s=part;s<n;s+=of){for(int i=0;i<N;i++)D[i]=1e30f;hn=0;int S=Y[s]*W+X[s];D[S]=0;pr[S]=-1;push(0,S);
while(hn){Q q=pop();if(q.d>D[q.i])continue;int x=q.i%W,y=q.i/W;for(int k=0;k<16;k++){int yy=y+oy[k];if(yy<0||yy>=H)continue;int xx=(x+ox[k]+W)%W,j=yy*W+xx;if(c[j]<=0)continue;if(k>7){int a=y*W+(x+ox[k]/2+W)%W,b;int m1=((x+(ox[k]>0?1:-1))+W)%W,n1=y+(oy[k]>0?1:-1);if(c[n1*W+m1]<=0)continue;(void)a;(void)b;}else if(ox[k]&&oy[k]){if(c[y*W+xx]<=0&&c[yy*W+x]<=0)continue;}
float d=q.d+.5f*(c[q.i]+c[j])*hypotf(ox[k]*cs[y],oy[k]);if(d<D[j]-1e-4f){D[j]=d;pr[j]=q.i;if(hn<2*N-2)push(d,j);}}}
for(int t=s+1;t<n;t++){int T=Y[t]*W+X[t];if(D[T]>1e29f||T==S)continue;int m=0;for(int i=T;i>=0;i=pr[i]){px[m]=i%W;py[m]=i/W;ac[m]=D[i];m++;}for(int i=1;i<m;i++){while(px[i]-px[i-1]>W/2)px[i]-=W;while(px[i]-px[i-1]<-W/2)px[i]+=W;}
fprintf(o,"%d %d %.0f",t,s,D[T]);int i=0;fprintf(o," %d %d",px[0],py[0]);while(i<m-1){int best=i+1,lo=i+1;for(int st=1;;){int k=lo+st;if(k>m-1)k=m-1;if(k==lo)break;float l=line(px[i],py[i],px[k],py[k]);if(l>=0&&l<=1.012f*(ac[i]-ac[k])+.35f){lo=best=k;st*=2;}else{if(st==1)break;st=1;}}i=best;fprintf(o," %d %d",px[i],py[i]);}fprintf(o,"\n");}
fflush(o);}fclose(o);return 0;}
