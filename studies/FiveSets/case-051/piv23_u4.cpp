// Exact integer DP for n=23 unique-4-pair regime: d<=10, g=3, for both 1+1 (r=20) and 2+1 (r=19).
#include <array>
#include <vector>
#include <algorithm>
#include <numeric>
#include <unordered_map>
#include <iostream>
#include <stdexcept>
using namespace std;
using I=__int128_t;
using K=unsigned long long;
using V=array<int,7>;
using ll=long long;
constexpr int widths[7]={4,3,2,1,3,2,1};
int cap;
I W[78][78],L=1;
void init(int max_slot){
 L=1;
 for(int j=1;j<=max_slot+1;j++)L=L/gcd(int(L%j),j)*j;
 for(int i=0;i<=max_slot;i++)W[i][0]=L/(i+1);
 for(int j=1;j<=max_slot;j++)for(int i=0;i+j<=max_slot;i++)W[i][j]=W[i][j-1]-W[i+1][j-1];
}
ll to1e8(I mass){
 I a=mass*10000; I q1=a/L, r1=a%L; I b=r1*10000; I q2=(b+L-1)/L; return (ll)(q1*10000+q2);
}
K key(const V&s,int a,int b,int T){
 K t=(T*128+a)*128+b; for(int x:s)t=t*32+x; return t;
}
unordered_map<K,I> slab,visited;
I split(V s,int a,int b,int T){
 if(T==0)return W[a][b];
 if((T&1)&&!(s[0]+s[1]+s[2]+s[3]))return 0;
 if((T&2)&&!(s[0]+s[4]+s[5]+s[6]))return 0;
 if(T==1)s[4]=s[5]=s[6]=0;
 if(T==2)s[1]=s[2]=s[3]=0;
 K k=key(s,a,b,T);
 auto it=slab.find(k);if(it!=slab.end())return it->second;
 int t=6;while(!s[t])--t;
 int h=widths[t]; s[t]--;
 I ans=split(s,a,b,T);
 if((T&1)&&t<4)ans+=split(s,a+h,b,T-1)-split(s,a+h,b,T);
 if((T&2)&&(t==0||t>=4))ans+=split(s,a,b+h,T-2)-split(s,a,b+h,T);
 slab.emplace(k,ans); return ans;
}
I solve(V s,int a,int b,int T,int r,int g){
 if(!T)return W[a][b];
 if((T&1)&&!(s[0]+s[1]+s[2]+s[3]))return 0;
 if((T&2)&&!(s[0]+s[4]+s[5]+s[6]))return 0;
 int S=inner_product(s.begin(),s.end(),widths,0);
 if(S>g*r)return 0;
 if(T!=3||a+b>=cap||S<=r)return split(s,a,b,T);
 if(a>b||(a==b&&lexicographical_compare(s.begin()+4,s.end(),s.begin()+1,s.begin()+4))){
    swap(a,b);for(int i=1;i<=3;i++)swap(s[i],s[i+3]);
 }
 K k=(key(s,a,b,T)*32+r)*8+g;
 auto it=visited.find(k);if(it!=visited.end())return it->second;
 I best=0;
 for(int j=max(2,(S+r-1)/r);j<=g;j++){
    int f=max(0,S-(j-1)*r);
    int sizes[8];for(int i=0;i<7;i++)sizes[i]=s[i]*widths[i];
    sizes[7]=sizes[1]+sizes[2]+sizes[3];
    I in[8]{},out[8]{};
    V p{};
    auto go=[&](auto&& self,int idx,int left)->void{
        if(idx<7){
            for(p[idx]=0;p[idx]<=min(s[idx],left);p[idx]++)self(self,idx+1,left-p[idx]);
            return;
        }
        if(left)return;
        V u=s,v=s;
        for(int i=0;i<7;i++){u[i]-=p[i];v[i]-=p[i];}
        u[1]+=p[0];v[4]+=p[0];
        u[2]+=p[1];v[5]+=p[4];
        u[3]+=p[2];v[6]+=p[5];
        I q=solve(u,a+1,b,p[3]?2:3,r-1,j)+solve(v,a,b+1,p[6]?1:3,r-1,j);
        for(int i=0;i<8;i++){
            int m=i<7?p[i]:p[1]+p[2]+p[3];
            if(f*m<=sizes[i])in[i]=max(in[i],q);
            if(f*(j-m)<=S-sizes[i])out[i]=max(out[i],q);
        }
    };
    go(go,0,j);
    best=max(best,min(*min_element(in,in+8),*min_element(out,out+8)));
 }
 visited.emplace(k,best);return best;
}
int main(int argc,char**argv){
 cap=atoi(argv[1]);
 int mode=atoi(argv[2]); // 1=1+1 (r=20, g=3, d<=10), 2=2+1 (r=19, g=3, d<=10)
 init(40);
 if(mode==1){
    for(int d=6;d<=10;d++)
     for(int u=1;u<=min(3,d);u++)
      for(int w=u;w<=min(3,d)&&u+w<=4*d-20;w++)
       for(int c=max(0,u+w-d);c<=u;c++)
        cout<<d<<" "<<u<<" "<<w<<" "<<c<<" "<<to1e8(solve({d-u-w+c,u-c,0,0,w-c,0,0},0,0,3,20,3))<<"\n";
 } else {
    for(int e2=0;e2<=3;e2++)
     for(int e3=0;e3+2*e2<=6;e3++)
      for(int l3=0;l3<=3;l3++)
       for(int n4=0;n4+e3+e2+l3<=10;n4++){
        if(n4+e3+e2==0 || n4+l3==0) continue;
        int max_k = min(10 - (n4+e3+e2+l3), 3 - l3);
        if(4*n4 + 3*e3 + 2*e2 + 3*l3 + 3*max_k < 19) continue;
        cout<<n4<<" "<<e3<<" "<<e2<<" "<<l3<<" "<<to1e8(solve({n4,e3,e2,0,l3,0,0},0,0,3,19,3))<<"\n";
       }
 }
 cerr<<"done nodes="<<visited.size()<<" slab="<<slab.size()<<"\n";
}
