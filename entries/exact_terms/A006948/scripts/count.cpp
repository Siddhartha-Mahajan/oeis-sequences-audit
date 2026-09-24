// Two exact, structurally different counts of zero-entropy permutations.
// clang++ -O3 -std=c++17 count.cpp -o /tmp/zero_entropy_count
// /tmp/zero_entropy_count expand 14
// /tmp/zero_entropy_count markov 12
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <vector>
using U=uint64_t;
using Mask=uint32_t;
const U known[]={0,1,2,4,12,30,90,244,776,2218,6946,20468};

struct Markov {
    int n;
    U nodes=0;
    explicit Markov(int size):n(size){}
    U search(int depth,int prev,Mask available,std::array<Mask,16> adj,std::array<Mask,16> reach) {
        ++nodes;
        if(depth==n)return 1;
        U total=0;Mask choices=available;
        while(choices) {
            Mask bit=choices&-choices;choices-=bit;int value=__builtin_ctz(bit);
            auto nextadj=adj;auto nextreach=reach;bool good=true;
            if(depth) {
                int row=depth-1,lo=std::min(prev,value),hi=std::max(prev,value);
                nextadj[row]=((Mask(1)<<hi)-1)^((Mask(1)<<lo)-1);
                Mask destinations=nextadj[row],r=Mask(1)<<row;
                while(destinations) {
                    int v=__builtin_ctz(destinations);destinations&=destinations-1;
                    r|=reach[v];
                }
                for(int v=0;v<n-1;++v)if(reach[v]&(Mask(1)<<row))nextreach[v]|=r;
                Mask component=0;
                for(int v=0;v<n-1;++v)
                    if((r&(Mask(1)<<v))&&(nextreach[v]&(Mask(1)<<row)))component|=Mask(1)<<v;
                Mask scan=component;
                while(scan) {
                    int v=__builtin_ctz(scan);scan&=scan-1;
                    if(__builtin_popcount(nextadj[v]&component)>1){good=false;break;}
                }
            }
            if(good)total+=search(depth+1,value,available^bit,nextadj,nextreach);
        }
        return total;
    }
    U run() {
        std::array<Mask,16> adj{},reach{};
        for(int i=0;i<n-1;++i)reach[i]=Mask(1)<<i;
        return search(0,0,(Mask(1)<<n)-1,adj,reach);
    }
};

std::array<int,16> decode(U code,int n) {
    std::array<int,16> p{};
    for(int i=0;i<n;++i)p[i]=(code>>(4*i))&15;
    return p;
}

void expansions(int N) {
    std::vector<std::unordered_set<U>> all(N+1);all[1].insert(0);
    std::cout<<"{\"method\":\"expand\",\"n\":1,\"count\":1,\"seconds\":0}"<<std::endl;
    for(int n=2;n<=N;++n) {
        auto start=std::chrono::steady_clock::now();U candidates=0;
        for(int m=1;m<n;++m)for(U code:all[m]) {
            auto p=decode(code,m);Mask unseen=(Mask(1)<<m)-1;
            while(unseen) {
                int first=__builtin_ctz(unseen);std::vector<int> cycle;
                int v=first;
                do {cycle.push_back(v);unseen&=~(Mask(1)<<v);v=p[v];}while(v!=first);
                int K=cycle.size();
                for(int width:{2,3})if(m+(width-1)*K==n) {
                    std::array<int,16> sizes{},starts{},cyclepos{};sizes.fill(1);cyclepos.fill(-1);
                    for(int j=0;j<K;++j){sizes[cycle[j]]=width;cyclepos[cycle[j]]=j;}
                    for(int j=1;j<m;++j)starts[j]=starts[j-1]+sizes[j-1];
                    for(Mask signs=0;signs<(Mask(1)<<K);++signs) {
                        U expanded=0;
                        for(int j=0;j<m;++j)for(int a=0;a<sizes[j];++a) {
                            int b=(cyclepos[j]>=0&&(signs&(Mask(1)<<cyclepos[j])))?width-1-a:a;
                            expanded|=U(starts[p[j]]+b)<<(4*(starts[j]+a));
                        }
                        all[n].insert(expanded);++candidates;
                    }
                }
            }
        }
        U count=all[n].size();if(n<=11&&count!=known[n])throw std::runtime_error("Known term mismatch");
        double seconds=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
        std::cout<<"{\"method\":\"expand\",\"n\":"<<n<<",\"count\":"<<count
                 <<",\"candidates\":"<<candidates<<",\"seconds\":"<<seconds<<"}"<<std::endl;
    }
}
int main(int argc,char**argv) {
    if(argc!=3)return 2;std::string method=argv[1];int N=std::stoi(argv[2]);
    if(N<1||N>16)return 2;
    if(method=="expand")expansions(N);
    else if(method=="markov")for(int n=1;n<=N;++n) {
        auto start=std::chrono::steady_clock::now();Markov solver(n);U count=solver.run();
        if(n<=11&&count!=known[n])throw std::runtime_error("Known term mismatch");
        double seconds=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
        std::cout<<"{\"method\":\"markov\",\"n\":"<<n<<",\"count\":"<<count
                 <<",\"nodes\":"<<solver.nodes<<",\"seconds\":"<<seconds<<"}"<<std::endl;
    }
    else return 2;
}
