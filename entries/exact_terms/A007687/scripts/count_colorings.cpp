// Exact counters for Haas nonequality colorings of Z/nZ.
// clang++ -O3 -std=c++17 count_colorings.cpp -o /tmp/count_colorings
// /tmp/count_colorings linear 4 1 24
// /tmp/count_colorings direct 5 1 14
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using U = uint64_t;
using Count = unsigned __int128;
std::string decimal(Count x) {
    std::string s;
    do { s.push_back('0' + x % 10); x /= 10; } while (x);
    std::reverse(s.begin(), s.end()); return s;
}
struct Triple { int i, j, k; U row; };
std::vector<Triple> triples(int n) {
    std::vector<Triple> ts;
    // Diagonals first: one-variable equations detect contradictions cheaply.
    for (int i=0; i<n; ++i) ts.push_back({i,i,2*i%n,U(1)<<(2*i%n)});
    for (int i=0; i<n; ++i) for (int j=i+1; j<n; ++j) {
        int k=(i+j)%n;
        ts.push_back({i,j,k,(U(1)<<i)^(U(1)<<j)^(U(1)<<k)});
    }
    return ts;
}
Count linear_count(int n) {
    const auto ts=triples(n);
    const U rhsbit=U(1)<<n, varmask=rhsbit-1;
    Count total=0;
    for (U parity=0; parity<rhsbit; ++parity) {
        std::array<U,40> basis{};
        int rank=0; bool consistent=true;
        for (auto t:ts) {
            unsigned pi=(parity>>t.i)&1, pj=(parity>>t.j)&1;
            unsigned pk=(parity>>t.k)&1;
            if ((pi^pj)!=pk) continue;
            U row=t.row | (U(1^(pi&pj))<<n);
            while (row & varmask) {
                int lead=__builtin_ctzll(row & varmask);
                if (basis[lead]) row ^= basis[lead];
                else { basis[lead]=row; ++rank; row=0; break; }
            }
            if (row) { consistent=false; break; }
        }
        if (consistent) total += Count(1)<<(n-rank);
    }
    return total;
}

// Independent color-level backtracking. Each triple is tested as soon as
// all but its largest distinct index have been assigned. Filter that last
// variable's domain. No bit decomposition or GF(2) algebra is used.
struct Direct {
    int n,q;
    std::array<int,40> values{};
    std::array<std::vector<Triple>,40> triggers;
    U nodes=0;
    Direct(int nn,int qq):n(nn),q(qq) {
        for(auto t:triples(n)) {
            std::vector<int> v{t.i,t.j,t.k};
            std::sort(v.begin(),v.end());
            v.erase(std::unique(v.begin(),v.end()),v.end());
            if(v.size()>1) triggers[v[v.size()-2]].push_back(t);
            // The only one-variable triple is (0,0,0); f(0)!=0.
        }
    }
    Count dfs(int d, std::array<unsigned,40> domains) {
        ++nodes;
        if (d==n) return 1;
        Count total=0;
        unsigned available=domains[d];
        while(available) {
            int color=__builtin_ctz(available); available &= available-1;
            values[d]=color;
            auto next=domains;
            bool good=true;
            for(auto t:triggers[d]) {
                int last=std::max({t.i,t.j,t.k});
                unsigned keep=0, options=next[last];
                while(options) {
                    int c=__builtin_ctz(options); options &= options-1;
                    int a=t.i==last?c:values[t.i];
                    int b=t.j==last?c:values[t.j];
                    int z=t.k==last?c:values[t.k];
                    if ((a+b)%q != z) keep |= 1u<<c;
                }
                next[last]=keep;
                if (!keep) {good=false;break;}
            }
            if(good) total += dfs(d+1,next);
        }
        return total;
    }
    Count run() {
        std::array<unsigned,40> domains{};
        domains.fill((1u<<q)-1);
        domains[0]&=~1u;
        return dfs(0,domains);
    }
};

// Independent, backwards-only checker: no forward domain filtering and
// no use of the triples() constructor. Ordered pairs are included literally.
struct Backcheck {
    int n,q;
    std::array<int,40> f{};
    std::array<std::vector<std::array<int,3>>,40> checks;
    U nodes=0;
    Backcheck(int nn,int qq):n(nn),q(qq) {
        for(int i=0;i<n;++i)for(int j=0;j<n;++j) {
            int k=(i+j)%n;checks[std::max({i,j,k})].push_back({i,j,k});
        }
    }
    Count run(int d=0) {
        ++nodes;if(d==n)return 1;
        Count total=0;
        for(int c=0;c<q;++c) {
            f[d]=c;bool good=true;
            for(auto t:checks[d])if((f[t[0]]+f[t[1]])%q==f[t[2]]){good=false;break;}
            if(good)total+=run(d+1);
        }
        return total;
    }
};
int main(int argc,char**argv) {
    if(argc!=5) {std::cerr<<"usage: count_colorings linear|direct|backcheck q first last\n";return 2;}
    std::string method=argv[1]; int q=std::stoi(argv[2]);
    int lo=std::stoi(argv[3]),hi=std::stoi(argv[4]);
    if(lo<1 || hi<lo || hi>40 || q<2 || q>5 ||
       (method!="direct" && method!="linear" && method!="backcheck") || (method=="linear" && q!=4)) return 2;
    for(int n=lo;n<=hi;++n) {
        auto start=std::chrono::steady_clock::now(); Count result; U nodes=0;
        if(method=="linear") result=linear_count(n);
        else if(method=="direct") { Direct solver(n,q); result=solver.run(); nodes=solver.nodes; }
        else {Backcheck solver(n,q);result=solver.run();nodes=solver.nodes;}
        double seconds=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
        std::cout<<"{\"method\":\""<<method<<"\",\"q\":"<<q<<",\"n\":"<<n
                 <<",\"count\":\""<<decimal(result)<<"\",\"seconds\":"<<seconds
                 <<",\"nodes\":"<<nodes<<"}"<<std::endl;
    }
}
