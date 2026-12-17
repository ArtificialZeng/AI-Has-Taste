// Validation oracle: enumerate ALL loops of an R x C cell grid by plain path-extension DFS, hash clue vector, histogram multiplicities.
#include <cstdio>
#include <cstdint>
#include <cstdlib>
#include <vector>
#include <algorithm>
#include <map>
using namespace std; int R,C; vector<uint64_t> H; bool vis[400]; int px[400],py[400]; uint64_t zc[400]; 
// clue-vector hash = sum over loop edges of (z[cell1]+z[cell2]) mod 2^64, a linear function of the clues; 4-clue loops (unit squares) skipped
static uint64_t ew(int x,int y,int X,int Y){ if(x>X||y>Y){swap(x,X);swap(y,Y);} uint64_t w=0; if(x==X){ if(x>0)w+=zc[(x-1)*C+y]; if(x<R)w+=zc[x*C+y]; } else { if(y>0)w+=zc[x*C+y-1]; if(y<C)w+=zc[x*C+y]; } return w; }
int sx,sy; void dfs(int x,int y,int len,uint64_t h){ static const int dx[]={0,1,0,-1},dy[]={1,0,-1,0};
  for(int d=0;d<4;d++){int X=x+dx[d],Y=y+dy[d]; if(X<0||Y<0||X>R||Y>C)continue;
    if(X==sx&&Y==sy){ if(len>3 && x==sx+1) H.push_back(h+ew(x,y,X,Y)); continue; } // start leaves right, returns from below: each loop once
    if(X<sx||(X==sx&&Y<sy)||vis[X*(C+1)+Y])continue; vis[X*(C+1)+Y]=1; dfs(X,Y,len+1,h+ew(x,y,X,Y)); vis[X*(C+1)+Y]=0; } }
int main(int c,char**v){R=atoi(v[1]);C=atoi(v[2]); uint64_t s=0x9E3779B97F4A7C15ull; for(int i=0;i<R*C;i++){s^=s<<13;s^=s>>7;s^=s<<17;zc[i]=s*0xD1342543DE82EF95ull|1;}
  for(sx=0;sx<R;sx++)for(sy=0;sy<C;sy++){vis[sx*(C+1)+sy]=1;vis[sx*(C+1)+sy+1]=1;dfs(sx,sy+1,1,ew(sx,sy,sx,sy+1));vis[sx*(C+1)+sy]=0;vis[sx*(C+1)+sy+1]=0;}
  long L=H.size(); sort(H.begin(),H.end()); map<int,long> m; for(size_t i=0;i<H.size();){size_t j=i;while(j<H.size()&&H[j]==H[i])j++;m[j-i]++;i=j;}
  printf("brute %dx%d loops=%ld diagrams by multiplicity:",R,C,L);for(auto&p:m)printf(" mult%d:%ld",p.first,p.second);puts(""); }
