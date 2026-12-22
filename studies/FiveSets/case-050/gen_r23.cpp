// gen_r23.cpp: Generates exact integer 5-mark upper-bound table r23.txt for n=23, M=37, H=3
// from inputs23/base1.json and inputs23/merged.json (N = 23 - 5 = 18, L = 175, lim = 15, R = 36).
// ISO C++17, exact integer arithmetic, zero floating point.
#include <algorithm>
#include <array>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <unordered_map>
#include <vector>
using namespace std;
using I=long long;
using V=array<int,5>;
constexpr I S=1000000000000LL;
void need(bool ok){if(!ok)throw runtime_error("certificate rejected");}
unsigned key(V v,int k){
    sort(v.begin(),v.begin()+k);
    unsigned t=0;
    if(k && !v[0])return 0;
    for(int i=0;i<k;i++)t=t*64+v[i];
    return t;
}
struct Reader{
    ifstream in;
    int k=0;
    I rows=0,checks=0;
    int R,limit;
    V d{},c{};
    I x[5]{},y[5][5]{},Y=0,X=0,Z=0;
    Reader(const char* file,int r,int lim):in(file),R(r),limit(lim){}
    void want(char ch){char a;need(bool(in>>a)&&ch==a);}
    I num(I low=0,I high=S){I a;need(bool(in>>a)&&low<=a&&a<=high);return a;}
    void record(){
        if(rows++)want(',');
        want('[');want('[');
        for(int i=0;i<k;i++){if(i)want(',');num(d[i],d[i]);}
        want(']');want(',');
    }
    void coeff(){
        Y=X=Z=0;
        for(int i=0;i<k;i++){
            if(i&&d[i-1]==d[i])x[i]=x[i-1];
            else {if(i)want(',');x[i]=num(-S);}
            X+=4*d[i]*x[i];
        }
        for(int i=0;i<k;i++)for(int j=i+1;j<k;j++){
            if(i&&d[i-1]==d[i])y[i][j]=y[i-1][j];
            else if(j>i+1&&d[j-1]==d[j])y[i][j]=y[i][j-1];
            else {want(',');y[i][j]=num();}
            Y=max(Y,y[i][j]);Z+=d[i]*d[j]*y[i][j];
        }
    }
    virtual void state()=0;
    virtual void branch(unsigned child,I cost)=0;
    void walk(int j,int cap,I cost){
        if(j==k){
            V v{};bool used=false;
            for(int i=0;i<k;i++){v[i]=d[i]-c[i];used|=bool(c[i]);}
            if(used){checks++;branch(key(v,k),cost);}
            return;
        }
        I t=x[j];for(int i=0;i<j;i++)t-=y[i][j]*c[i];
        int low=j&&d[j-1]==d[j]?c[j-1]:0;
        for(c[j]=low;c[j]<=min(cap,d[j]);c[j]++)walk(j+1,cap,cost+t*c[j]);
    }
    void gen(int j,int low,int rem){
        if(j==k){state();return;}
        for(int a=low;a<=limit&&a*(k-j)<=rem;a++){d[j]=a;gen(j+1,a,rem-a);}
    }
    unsigned omit(int i){
        V v=d;v[i]=d[k-1];return key(v,k-1);
    }
    int total(){int v=0;for(int i=0;i<k;i++)v+=d[i];return v;}
    void check(){
        want('[');
        for(k=1;k<=5;k++)gen(0,1,R-5+k);
        want(']');in>>ws;need(in.eof());
        cout<<rows<<" states, "<<checks<<" deletion vectors"<<endl;
    }
};
struct Local:Reader{
    I f=0;
    unordered_map<unsigned,I> F{{0,0}};
    Local():Reader("inputs23/base1.json",36,36){}
    void branch(unsigned child,I cost)override{need(f-F.at(child)>=cost);}
    void state()override{
        record();f=num();want(',');want('[');coeff();want(']');want(']');
        I gap=k*f+X-Z;
        for(int i=0;i<k;i++)gap-=k==1?S:F.at(omit(i));
        need(gap>=0);
        walk(0,36,0);
        need(F.emplace(key(d,k),f).second);
    }
};
struct Blend:Reader{
    Local &base;
    int L,N;
    ofstream out;
    unordered_map<unsigned,vector<I>> G{{0,{0}}};
    I b=0,p=0,A=0;
    Blend(Local &f,const char* file,const char* dest,int r,int lim,int l,int n):
       Reader(file,r,lim),base(f),L(l),N(n),out(dest){}
    I high(unsigned id,I t){
        auto &g=G.at(id);
        I best=g[0];
        for(int j=1;j<(int)g.size();j++)best=max(best,g[j]-t*j);
        return best;
    }
    void branch(unsigned child,I cost)override{A=max(A,cost+high(child,b));}
    void state()override{
        unsigned id=key(d,k);
        if(k==1){G[id]={base.F.at(id)};return;}
        record();want('[');
        int cap=0;
        for(int i=0;i<k;i++)for(int j=0;j<i;j++)cap+=6*d[i]*d[j];
        int r=total(),lo=max(4,(4*r+3*k-1)/(3*k)),hi=min(N,4*r);
        if(lo>hi)lo=hi;
        vector<I> g(min(L,cap)+1,S);
        g[0]=base.F.at(id);
        do{
            want('[');coeff();want(',');b=num();want(',');p=num();want(']');
            A=-100*S;
            walk(0,3,0);
            I sum=Z-X;
            for(int i=0;i<k;i++)sum+=high(omit(i),p);
            I y=max({Y-2*b,(2*Y+2)/3-b,(Y+1)/2});
            for(int e=0;e<(int)g.size();e++){
                I candidate=0;
                for(int m:{lo,hi}){
                    I val=sum+m*A+(y+(k-2)*p+(m-4)*b)*e;
                    val=max(val,0LL);
                    candidate=max(candidate,(val+k+m-1)/(k+m));
                }
                g[e]=min(g[e],candidate);
            }
            in>>ws;if(in.peek()!=',')break;want(',');
        }while(true);
        want(']');want(']');
        if(k==5){
            for(int u:d)out<<u<<" ";
            for(I v:g)out<<v<<" ";
            out<<"\n";need(bool(out));
        }
        need(G.emplace(id,std::move(g)).second);
    }
};
int main(){
    try{
        Local base1;base1.check();
        // n=23: N = 23-5 = 18 ordinary vertices; L = 175 (from sum(c_xy-1)=117 odd => #(c=2)>=1 => max e = 1 + 58*3 = 175)
        Blend(base1,"inputs23/merged.json","r23.txt",36,15,175,18).check();
        return 0;
    }catch(const exception&e){cerr<<e.what()<<"\n";return 1;}
}
