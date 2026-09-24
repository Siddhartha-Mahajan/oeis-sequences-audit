#include <array>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>

using Matrix = std::array<int64_t,16>;
constexpr int KEYS = 9*25*41*33;
struct Factor { int multiplicity=0, degree=0; std::array<int,5> c{}; };
struct Class { bool known=false, real=false; int degree=0, nf=0; std::array<int,5> q{}; std::array<Factor,2> factors{}; };
int n=4;
Matrix a{};
std::vector<int> alphabet;
std::vector<uint64_t> hist(KEYS);
std::vector<Class> classes(KEYS);
bool counting=false;
uint64_t total=0, answer=0, complex_answer=0, real_spectrum=0;
uint64_t repeated_checked=0, repeated_all_checked=0, charpoly_checked=0;

int64_t det3(int i,int j,int k,int x,int y,int z) {
    return a[4*i+x]*(a[4*j+y]*a[4*k+z]-a[4*j+z]*a[4*k+y])
          -a[4*i+y]*(a[4*j+x]*a[4*k+z]-a[4*j+z]*a[4*k+x])
          +a[4*i+z]*(a[4*j+x]*a[4*k+y]-a[4*j+y]*a[4*k+x]);
}
std::array<int,4> characteristic() {
    // Coefficients are alternating sums of principal minors; zero padding
    // embeds smaller matrices in 4 by 4 without changing these coefficients.
    std::array<int,4> c{};
    for(int i=0;i<4;++i) {
        c[0]-=a[4*i+i];
        for(int j=i+1;j<4;++j) {
            c[1]+=a[4*i+i]*a[4*j+j]-a[4*i+j]*a[4*j+i];
            for(int k=j+1;k<4;++k) c[2]-=det3(i,j,k,i,j,k);
        }
    }
    c[3]=a[0]*det3(1,2,3,1,2,3)-a[1]*det3(1,2,3,0,2,3)
        +a[2]*det3(1,2,3,0,1,3)-a[3]*det3(1,2,3,0,1,2);
    return c;
}
int key(const std::array<int,4>& c) {
    if(c[0]<-4 || c[0]>4 || c[1]<-12 || c[1]>12 || c[2]<-20 || c[2]>20 || c[3]<-16 || c[3]>16)
        throw std::runtime_error("coefficient out of proven range");
    return (((c[0]+4)*25+c[1]+12)*41+c[2]+20)*33+c[3]+16;
}
Matrix multiply(const Matrix& b,const Matrix& c) {
    Matrix d{};
    for(int i=0;i<n;++i) for(int j=0;j<n;++j)
        for(int k=0;k<n;++k) d[4*i+j]+=b[4*i+k]*c[4*k+j];
    return d;
}
void check_characteristic(const std::array<int,4>& c) {
    // Independent Faddeev-LeVerrier trace recurrence, sampled deterministically.
    Matrix b{};
    for(int i=0;i<n;++i) b[4*i+i]=1;
    for(int k=1;k<=n;++k) {
        b=multiply(a,b);
        int64_t tr=0;
        for(int i=0;i<n;++i) tr+=b[4*i+i];
        if(tr%k || -tr/k!=c[k-1]) throw std::runtime_error("charpoly disagreement");
        for(int i=0;i<n;++i) b[4*i+i]+=c[k-1];
    }
    for(auto z:b) if(z) throw std::runtime_error("Cayley-Hamilton failure");
    ++charpoly_checked;
}
Matrix evaluate(const std::array<int,5>& p,int degree) {
    Matrix b{};
    for(int i=0;i<n;++i) b[4*i+i]=p[0];
    for(int k=1;k<=degree;++k) {
        b=multiply(b,a);
        for(int i=0;i<n;++i) b[4*i+i]+=p[k];
    }
    return b;
}
int exact_rank(Matrix b) {
    int rank=0;
    for(int col=0;col<n && rank<n;++col) {
        int pivot=rank;
        while(pivot<n && b[4*pivot+col]==0) ++pivot;
        if(pivot==n) continue;
        for(int j=0;j<n;++j) std::swap(b[4*pivot+j],b[4*rank+j]);
        for(int i=rank+1;i<n;++i) if(b[4*i+col]) {
            int64_t x=b[4*rank+col],y=b[4*i+col];
            int64_t common=std::gcd(x,y);
            x/=common; y/=common;
            for(int j=col;j<n;++j) b[4*i+j]=x*b[4*i+j]-y*b[4*rank+j];
            int64_t rowgcd=0;
            for(int j=col+1;j<n;++j) rowgcd=std::gcd(rowgcd,b[4*i+j]);
            if(rowgcd>1) for(int j=col+1;j<n;++j) b[4*i+j]/=rowgcd;
        }
        ++rank;
    }
    return rank;
}
void leaf() {
    auto c=characteristic();
    if((total&4095)==0) check_characteristic(c);
    ++total;
    int id=key(c);
    if(!counting) { ++hist[id]; return; }
    const auto& info=classes[id];
    if(!info.known) throw std::runtime_error("missing polynomial classification");
    if(info.real) ++real_spectrum;
    if(info.degree==n) { ++hist[id]; ++complex_answer; if(info.real) ++answer; return; }
    ++repeated_all_checked;
    if(info.real) ++repeated_checked;
    bool annihilated=true;
    for(auto z:evaluate(info.q,info.degree)) if(z) annihilated=false;
    bool geometric=true;
    for(int f=0;f<info.nf;++f) {
        const auto& factor=info.factors[f];
        auto b=evaluate(factor.c,factor.degree);
        if(n-exact_rank(b)!=factor.degree*factor.multiplicity) geometric=false;
    }
    if(annihilated!=geometric) throw std::runtime_error("diagonalizability tests disagree");
    if(annihilated) { ++hist[id]; ++complex_answer; if(info.real) ++answer; }
}
void enumerate(int cell) {
    if(cell==n*n) { leaf(); return; }
    for(int v:alphabet) { a[4*(cell/n)+cell%n]=v; enumerate(cell+1); }
}
int main(int argc,char** argv) {
    if(argc<4) { std::cerr<<"usage: enumerate n ternary|binary|sign histogram|count [classification.txt]\n"; return 2; }
    n=std::stoi(argv[1]);
    if(n<1 || n>4) throw std::runtime_error("supported dimensions: 1..4");
    std::string kind=argv[2];
    if(kind=="ternary") alphabet={-1,0,1};
    else if(kind=="binary") alphabet={0,1};
    else if(kind=="sign") alphabet={-1,1};
    else throw std::runtime_error("unknown alphabet");
    counting=std::string(argv[3])=="count";
    if(counting) {
        if(argc!=5 && argc!=6) throw std::runtime_error("classification file required");
        std::ifstream in(argv[4]);
        if(!in) throw std::runtime_error("cannot open classification");
        int id;
        while(in>>id) {
            auto& t=classes.at(id);
            t.known=true;
            in>>t.real>>t.degree;
            for(int j=0;j<=t.degree;++j) in>>t.q[j];
            in>>t.nf;
            if(t.nf>2) throw std::runtime_error("too many repeated factors");
            for(int j=0;j<t.nf;++j) {
                auto& f=t.factors[j]; in>>f.multiplicity>>f.degree;
                for(int k=0;k<=f.degree;++k) in>>f.c[k];
            }
            if(!in) throw std::runtime_error("bad classification record");
        }
    } else if(std::string(argv[3])!="histogram") throw std::runtime_error("bad mode");
    auto start=std::chrono::steady_clock::now();
    enumerate(0);
    uint64_t expected=1;
    for(int i=0;i<n*n;++i) expected*=alphabet.size();
    if(total!=expected) throw std::runtime_error("enumeration incomplete");
    if(counting) {
        if(argc==6) {
            std::ofstream out(argv[5]);
            if(!out) throw std::runtime_error("cannot write accepted histogram");
            out<<"key,diagonalizable_complex\n";
            for(int i=0;i<KEYS;++i) if(classes[i].known) out<<i<<','<<hist[i]<<'\n';
        }
        std::cout<<"{\"n\":"<<n<<",\"alphabet\":\""<<kind<<"\",\"total\":"<<total
                 <<",\"real_spectrum\":"<<real_spectrum<<",\"diagonalizable_real\":"<<answer
                 <<",\"diagonalizable_complex\":"<<complex_answer
                 <<",\"repeated_matrices_double_checked\":"<<repeated_checked
                 <<",\"all_repeated_matrices_double_checked\":"<<repeated_all_checked
                 <<",\"charpolys_trace_checked\":"<<charpoly_checked<<"}\n";
    } else {
        std::cout<<"key,c1,c2,c3,c4,count\n";
        for(int i=0;i<KEYS;++i) if(hist[i]) {
            int t=i; int c4=t%33-16; t/=33; int c3=t%41-20; t/=41;
            int c2=t%25-12; t/=25; int c1=t-4;
            std::cout<<i<<','<<c1<<','<<c2<<','<<c3<<','<<c4<<','<<hist[i]<<'\n';
        }
    }
    std::cerr<<"n="<<n<<" alphabet="<<kind<<" mode="<<argv[3]<<" matrices="<<total<<" elapsed_seconds="
             <<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<'\n';
    return 0;
}
