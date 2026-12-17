/* Own exhaustive search (Level A). Compile with -DR= -DC= -DDIM= -DP=
 * Enumerate loops L edge by edge, row-major along R. For every element E of T keep it "live" while some local
 * completion of L at each touched cell/vertex gives equal clue for L and L^E, clue<=3, degrees in {0,2} for both.
 * Prune when fewer than P elements (E=0 included) are live, or L closes a cycle with another path open.
 * Leaves: count live E for which L^E really is one cycle with the same clues. No SAT, no heuristics, no limits. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <stdatomic.h>
#include <pthread.h>
#define NE (R*(C+1)+C*(R+1))
#define NV ((R+1)*(C+1))
#define NC (R*C)
#define NT (1<<DIM)
#define W ((NT+63)/64)
typedef struct{uint64_t w[W];}bs;
static int ea[NE],eb[NE],ec[NE][2],ecs[NE][2],evs[NE][2],nec[NE]; static int cellE[NC][4],vertE[NV][4];
static int P3[4]={1,3,9,27}; static bs cm[NC][81],vm[NV][81]; static uint8_t (*inE); /* inE[e*NT+k] */
static int HH[R+1][C],VV[R][C+1];
static int threads=12, splitd=0;
static int kernel(uint8_t B[][NE]){ /* F2 elimination */
  static uint8_t M[NC+NV][NE]; int nr=0;
  for(int c=0;c<NC;c++,nr++)for(int s=0;s<4;s++)M[nr][cellE[c][s]]=1;
  for(int v=0;v<NV;v++,nr++)for(int s=0;s<4;s++)if(vertE[v][s]>=0)M[nr][vertE[v][s]]=1;
  int pr[NE];int rk=0; for(int e=0;e<NE;e++){pr[e]=-1;int r=rk;while(r<nr&&!M[r][e])r++; if(r==nr)continue;
    if(r!=rk)for(int x=0;x<NE;x++){uint8_t t=M[r][x];M[r][x]=M[rk][x];M[rk][x]=t;}
    for(int q=0;q<nr;q++)if(q!=rk&&M[q][e])for(int x=0;x<NE;x++)M[q][x]^=M[rk][x]; pr[e]=rk++;}
  int d=0; for(int f=0;f<NE;f++)if(pr[f]<0){ if(d<DIM){memset(B[d],0,NE);B[d][f]=1;for(int e=0;e<NE;e++)if(pr[e]>=0&&M[pr[e]][f])B[d][e]=1;} d++;}
  return d;}
typedef struct{ bs live[NE+1]; uint8_t cs[NC],vs[NV]; short mate[NV]; uint8_t x[NE]; int open,closed; uint64_t nodes,leaves; uint64_t hist[NT+1]; } st;
static pthread_mutex_t mu=PTHREAD_MUTEX_INITIALIZER; static FILE*out; static atomic_long nexttask; static atomic_long donetask;
typedef struct{uint8_t x[NE];}pre; static pre*tasks; static long ntasks,captasks; static int collecting;
static inline int alive(const bs*b){ if(!(b->w[0]&1))return 0; int t=0; for(int i=0;i<W;i++)t+=__builtin_popcountll(b->w[i]); return t>=P; }
static void leaf(st*s){ s->leaves++; int cnt=0; 
  for(int k=0;k<NT;k++)if(s->live[NE].w[k>>6]>>(k&63)&1){ /* full re-verification of L^E_k */
    short nb[NV][2];uint8_t dg[NV];memset(dg,0,sizeof dg);int m=0,ok=1,s0=-1;
    for(int e=0;e<NE&&ok;e++)if(s->x[e]^inE[(size_t)e*NT+k]){int a=ea[e],b=eb[e];if(dg[a]>1||dg[b]>1){ok=0;break;}nb[a][dg[a]++]=b;nb[b][dg[b]++]=a;m++;s0=a;}
    if(!ok||!m)continue; for(int v=0;v<NV;v++)if(dg[v]==1)ok=0; if(!ok)continue;
    for(int c=0;c<NC&&ok;c++){int p=0,q=0;for(int i=0;i<4;i++){int e=cellE[c][i];p+=s->x[e];q+=s->x[e]^inE[(size_t)e*NT+k];}if(p!=q||p>3)ok=0;} if(!ok)continue;
    int pv=-1,c=s0,l=0;do{int nx=nb[c][0]!=pv?nb[c][0]:nb[c][1];pv=c;c=nx;l++;}while(c!=s0); if(l==m)cnt++; }
  s->hist[cnt]++;
  if(cnt>=P){char g[NC+1];for(int c=0;c<NC;c++){int p=0;for(int i=0;i<4;i++)p+=s->x[cellE[c][i]];g[c]='0'+p;}g[NC]=0;
    pthread_mutex_lock(&mu);fprintf(out,"%d %s\n",cnt,g);pthread_mutex_unlock(&mu);} }
static void rec(st*s,int d);
static inline void go(st*s,int d,int b){ 
  int a=ea[d],z=eb[d]; short ma=0,mz=0; int oo=s->open,oc=s->closed;
  for(int i=0;i<nec[d];i++)s->cs[ec[d][i]]+=(b+1)*ecs[d][i];
  s->vs[a]+=(b+1)*evs[d][0]; s->vs[z]+=(b+1)*evs[d][1];
  bs*n=&s->live[d+1]; const bs*o=&s->live[d],*m1=&cm[ec[d][0]][s->cs[ec[d][0]]],*m2=nec[d]==2?&cm[ec[d][1]][s->cs[ec[d][1]]]:m1,*m3=&vm[a][s->vs[a]],*m4=&vm[z][s->vs[z]];
  for(int i=0;i<W;i++)n->w[i]=o->w[i]&m1->w[i]&m2->w[i]&m3->w[i]&m4->w[i];
  if(alive(n)){ int ok=1;
    if(b){ ma=s->mate[a];mz=s->mate[z]; /* mate[v]=v if isolated; degree<=2 guaranteed by E=0 mask */
      if(ma==z){ if(s->open!=1)ok=0; else {s->closed=1;s->open=0;} }
      else { int ia=(ma==a),iz=(mz==z); s->mate[ma]=mz;s->mate[mz]=ma; s->open+= (ia&&iz)?1:(!ia&&!iz)?-1:0; } }
    s->x[d]=b; if(ok)rec(s,d+1);
    if(b&&ma!=z){ s->mate[ma]=a;s->mate[mz]=z; s->mate[a]=ma; s->mate[z]=mz; }
    s->open=oo;s->closed=oc; s->x[d]=0; }
  for(int i=0;i<nec[d];i++)s->cs[ec[d][i]]-=(b+1)*ecs[d][i];
  s->vs[a]-=(b+1)*evs[d][0]; s->vs[z]-=(b+1)*evs[d][1]; }
static void rec(st*s,int d){ s->nodes++;
  if(collecting&&d==splitd){ if(ntasks==captasks){captasks=captasks?2*captasks:4096;tasks=realloc(tasks,captasks*sizeof(pre));} memcpy(tasks[ntasks++].x,s->x,NE); return; }
  if(d==NE){ if(s->closed)leaf(s); return; }
  go(s,d,0); if(!s->closed)go(s,d,1); }
static st* fresh(void){ st*s=calloc(1,sizeof(st)); memset(&s->live[0],0xff,sizeof(bs)); if(NT<64)s->live[0].w[0]=(1ull<<NT)-1;
  for(int v=0;v<NV;v++){s->mate[v]=v;for(int i=0;i<4;i++)if(vertE[v][i]<0)s->vs[v]+=P3[i];} return s;}
/* replay a prefix through go(): descend only along the given bits */
static const uint8_t*rp; 
static void replay(st*s,int d,const uint8_t*x){ /* re-apply bookkeeping for prefix, no pruning needed (prefix survived) */
  for(int e=0;e<d;e++){int b=x[e],a=ea[e],z=eb[e];
    for(int i=0;i<nec[e];i++)s->cs[ec[e][i]]+=(b+1)*ecs[e][i]; s->vs[a]+=(b+1)*evs[e][0];s->vs[z]+=(b+1)*evs[e][1];
    for(int i=0;i<W;i++){uint64_t w=s->live[e].w[i]&vm[a][s->vs[a]].w[i]&vm[z][s->vs[z]].w[i];for(int q=0;q<nec[e];q++)w&=cm[ec[e][q]][s->cs[ec[e][q]]].w[i];s->live[e+1].w[i]=w;}
    s->x[e]=b; if(b){short ma=s->mate[a],mz=s->mate[z]; if(ma==z){s->closed=1;s->open=0;}else{int ia=ma==a,iz=mz==z;s->mate[ma]=mz;s->mate[mz]=ma;s->open+=(ia&&iz)?1:(!ia&&!iz)?-1:0;}} } }
static void*work(void*arg){ st*tot=arg; st*s=fresh(); long t;
  while((t=atomic_fetch_add(&nexttask,1))<ntasks){ st*q=fresh(); replay(q,splitd,tasks[t].x); rec(q,splitd); tot->nodes+=q->nodes;tot->leaves+=q->leaves;for(int i=0;i<=NT;i++)tot->hist[i]+=q->hist[i]; free(q);
    long dn=atomic_fetch_add(&donetask,1)+1; if(dn%(ntasks/10+1)==0){fprintf(stderr,"  %ld/%ld\n",dn,ntasks);} }
  free(s); return 0;}
int main(int argc,char**argv){ setvbuf(stdout,0,_IOLBF,0); out=fopen(argv[1],"w"); if(argc>2)splitd=atoi(argv[2]); const char*seed=argc>3?argv[3]:0; /* seed: fixed prefix bits as 0/1 string */
  int n=0; memset(HH,-1,sizeof HH);memset(VV,-1,sizeof VV);
  for(int i=0;i<R;i++)for(int j=0;j<C;j++){ if(HH[i][j]<0)HH[i][j]=n++; if(VV[i][j]<0)VV[i][j]=n++; VV[i][j+1]=n++; HH[i+1][j]=n++; }
  if(n!=NE)abort();
  for(int i=0;i<=R;i++)for(int j=0;j<C;j++){int e=HH[i][j];ea[e]=i*(C+1)+j;eb[e]=ea[e]+1;}
  for(int i=0;i<R;i++)for(int j=0;j<=C;j++){int e=VV[i][j];ea[e]=i*(C+1)+j;eb[e]=ea[e]+C+1;}
  for(int i=0;i<R;i++)for(int j=0;j<C;j++){int c=i*C+j,q[4]={HH[i][j],VV[i][j],VV[i][j+1],HH[i+1][j]};for(int s=0;s<4;s++){cellE[c][s]=q[s];ec[q[s]][nec[q[s]]]=c;ecs[q[s]][nec[q[s]]++]=P3[s];}}
  for(int i=0;i<=R;i++)for(int j=0;j<=C;j++){int v=i*(C+1)+j,q[4]={i?VV[i-1][j]:-1,j?HH[i][j-1]:-1,j<C?HH[i][j]:-1,i<R?VV[i][j]:-1};for(int s=0;s<4;s++){vertE[v][s]=q[s];if(q[s]>=0)evs[q[s]][ea[q[s]]==v?0:1]=P3[s];}}
  static uint8_t B[DIM][NE]; int d=kernel(B); if(d!=DIM){printf("DIM MISMATCH kernel=%d\n",d);return 2;}
  inE=calloc((size_t)NE,NT); for(int k=0;k<NT;k++)for(int b=0;b<DIM;b++)if(k>>b&1)for(int e=0;e<NE;e++)inE[(size_t)e*NT+k]^=B[b][e];
  for(int kind=0;kind<2;kind++)for(int o=0;o<(kind?NV:NC);o++)for(int s=0;s<81;s++){ bs*m=kind?&vm[o][s]:&cm[o][s]; int*es=kind?vertE[o]:cellE[o];
    for(int k=0;k<NT;k++){ int ep=0;for(int i=0;i<4;i++)if(es[i]>=0&&inE[(size_t)es[i]*NT+k])ep|=1<<i; int good=0;
      for(int l=0;l<16&&!good;l++){int ok=1;for(int i=0;i<4;i++){int dig=s/P3[i]%3,bit=l>>i&1;if(dig&&dig-1!=bit)ok=0;if(es[i]<0&&bit)ok=0;} if(!ok)continue;
        int x=__builtin_popcount(l),y=__builtin_popcount(l^ep); good=kind?((x==0||x==2)&&(y==0||y==2)):(x==y&&x<=3);}
      if(good)m->w[k>>6]|=1ull<<(k&63);} }
  if(seed){ splitd=strlen(seed); tasks=malloc(sizeof(pre));memset(tasks,0,sizeof(pre));for(int i=0;i<splitd;i++)tasks[0].x[i]=seed[i]-'0';ntasks=1;threads=1; }
  uint64_t n0=0; if(!seed){ if(!splitd)splitd=NE/4; collecting=1; st*s=fresh(); rec(s,0); collecting=0; n0=s->nodes-ntasks; }
  pthread_t th[64]; st*r[64]; for(int i=0;i<threads;i++){r[i]=calloc(1,sizeof(st));pthread_create(&th[i],0,work,r[i]);}
  uint64_t N=n0,Lf=0,*h=calloc(NT+1,8); for(int i=0;i<threads;i++){pthread_join(th[i],0);N+=r[i]->nodes;Lf+=r[i]->leaves;for(int k=0;k<=NT;k++)h[k]+=r[i]->hist[k];}
  if(atomic_load(&donetask)!=ntasks){printf("INCOMPLETE\n");return 3;}
  printf("%dx%d dimT=%d P=%d %s tasks=%ld/%ld nodes=%llu closed_leaves=%llu ",R,C,DIM,P,seed?"SEEDED":"EXHAUSTIVE",atomic_load(&donetask),ntasks,(unsigned long long)N,(unsigned long long)Lf);
  uint64_t big=0;printf("diagrams{");for(int k=P;k<=NT;k++)if(h[k]){printf(" mult%d:%llu%s",k,(unsigned long long)(h[k]/k),h[k]%k?"(NOT DIVISIBLE)":"");big+=h[k];}
  printf(" } %s\n",big?"FOUND":"NONE with mult>=P"); fclose(out); return 0; }
