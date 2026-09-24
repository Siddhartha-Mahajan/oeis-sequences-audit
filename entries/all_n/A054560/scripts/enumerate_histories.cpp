#include <array>
#include <bit>
#include <chrono>
#include <cstdint>
#include <iostream>
#include <stdexcept>

// Ordered distinct triples; new vertices are numbered in birth order.
using U = unsigned __int128;
std::array<std::array<uint64_t,16>,16> weights{};
std::array<unsigned,5> triples{};
uint64_t histories = 0;
constexpr std::array<unsigned,4> multiplier{6,6,3,1}; // 6/r!

U pairbit(int a, int b) {
    if (a > b) std::swap(a,b);
    return U(1) << (b*(b-1)/2+a);
}
void visit(int depth, int v, U pairs, uint64_t weight) {
    if (depth == 5) {
        int e = std::popcount(uint64_t(pairs)) + std::popcount(uint64_t(pairs >> 64));
        weights[v][e] += weight;
        ++histories;
        return;
    }
    auto add = [&](std::array<int,3> a, int old) {
        for (int j=old;j<3;++j) a[j]=v+j-old;
        unsigned mask=(1u<<a[0])|(1u<<a[1])|(1u<<a[2]);
        for (int j=0;j<depth;++j) if (triples[j]==mask) return;
        triples[depth]=mask;
        U next=pairs|pairbit(a[0],a[1])|pairbit(a[0],a[2])|pairbit(a[1],a[2]);
        visit(depth+1,v+3-old,next,weight*multiplier[3-old]);
    };
    add({},0);
    for(int i=0;i<v;++i) {
        add({i,0,0},1);
        for(int j=i+1;j<v;++j) {
            add({i,j,0},2);
            for(int k=j+1;k<v;++k) add({i,j,k},3);
        }
    }
}
int main() {
    auto start=std::chrono::steady_clock::now();
    visit(0,0,0,1);
    std::cout << "vertices,pairs,labeled_full_support\n";
    U factorial=1;
    constexpr uint64_t denominator=120*7776; // 5! * 6^5
    for(int v=0;v<=15;++v) {
        if(v) factorial*=v;
        for(int e=0;e<=15;++e) if(weights[v][e]) {
            U num=factorial*weights[v][e];
            if(num%denominator) throw std::runtime_error("nonintegral count");
            U count=num/denominator;
            if(count>UINT64_MAX) throw std::runtime_error("overflow");
            std::cout<<v<<','<<e<<','<<uint64_t(count)<<'\n';
        }
    }
    std::cerr << "histories=" << histories << " elapsed_seconds="
        << std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<'\n';
}
