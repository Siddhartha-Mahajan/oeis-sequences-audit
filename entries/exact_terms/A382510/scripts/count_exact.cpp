#include <algorithm>
#include <atomic>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <functional>
#include <iomanip>
#include <iostream>
#include <map>
#include <mutex>
#include <numeric>
#include <string>
#include <thread>
#include <utility>
#include <vector>

using u64 = std::uint64_t;
using u128 = __uint128_t;

namespace {

u64 ipow(u64 a, int e) {
    u64 out = 1;
    while (e--) out *= a;
    return out;
}

u64 isqrt_u64(u64 n) {
    u64 x = static_cast<u64>(std::sqrt(static_cast<long double>(n)));
    while (static_cast<u128>(x + 1) * (x + 1) <= n) ++x;
    while (static_cast<u128>(x) * x > n) --x;
    return x;
}

u64 mod_pow(u64 a, u64 e, u64 n) {
    u64 out = 1;
    while (e) {
        if (e & 1) out = static_cast<u64>(static_cast<u128>(out) * a % n);
        a = static_cast<u64>(static_cast<u128>(a) * a % n);
        e >>= 1;
    }
    return out;
}

bool is_prime(u64 n) {
    if (n < 2) return false;
    for (u64 p : {2ULL, 3ULL, 5ULL, 7ULL, 11ULL, 13ULL, 17ULL, 19ULL,
                  23ULL, 29ULL, 31ULL, 37ULL}) {
        if (n % p == 0) return n == p;
    }
    u64 d = n - 1, s = 0;
    while ((d & 1) == 0) d >>= 1, ++s;
    // Deterministic well beyond the < 2^32 cofactors occurring here.
    for (u64 a : {2ULL, 3ULL, 5ULL, 7ULL, 11ULL}) {
        if (a >= n) continue;
        u64 x = mod_pow(a, d, n);
        if (x == 1 || x == n - 1) continue;
        bool witness = true;
        for (u64 r = 1; r < s; ++r) {
            x = static_cast<u64>(static_cast<u128>(x) * x % n);
            if (x == n - 1) {
                witness = false;
                break;
            }
        }
        if (witness) return false;
    }
    return true;
}

u64 pollard_factor(u64 n) {
    if (n % 2 == 0) return 2;
    if (n % 3 == 0) return 3;
    for (u64 c = 1;; ++c) {
        u64 x = 2, y = 2, d = 1;
        auto step = [n, c](u64 z) {
            return (static_cast<u64>(static_cast<u128>(z) * z % n) + c) % n;
        };
        while (d == 1) {
            x = step(x);
            y = step(step(y));
            d = std::gcd(x > y ? x - y : y - x, n);
        }
        if (d != n) return d;
    }
}

void factor_recursive(u64 n, std::map<u64, int>& factors) {
    if (n == 1) return;
    if (is_prime(n)) {
        ++factors[n];
        return;
    }
    u64 d = pollard_factor(n);
    factor_recursive(d, factors);
    factor_recursive(n / d, factors);
}

void divisors_recursive(const std::vector<std::pair<u64, int>>& factors,
                        std::size_t i, u64 current, std::vector<u64>& out) {
    if (i == factors.size()) {
        out.push_back(current);
        return;
    }
    auto [p, exponent] = factors[i];
    for (int e = 0; e <= exponent; ++e) {
        divisors_recursive(factors, i + 1, current, out);
        if (e != exponent) current *= p;
    }
}

struct ShardResult {
    u64 count = 0;
    u64 checksum_sum = 0;
    u64 checksum_xor = 0;
    u64 prefixes = 0;
    std::vector<u64> first_witness;
    std::vector<u64> last_witness;
};

u64 tuple_hash(const std::vector<u64>& values) {
    u64 h = 0xcbf29ce484222325ULL;
    for (u64 x : values) {
        for (int i = 0; i < 8; ++i) {
            h ^= (x >> (8 * i)) & 255;
            h *= 0x100000001b3ULL;
        }
    }
    return h;
}

class Counter {
  public:
    explicit Counter(int n) : n_(n), k_(ipow(100, n - 1)) {
        if (n < 2 || n > 5) {
            throw std::runtime_error("this certified implementation supports 2 <= n <= 5");
        }
    }

    ShardResult run_first(u64 first) const {
        ShardResult result;
        if (n_ == 2) {
            std::vector<u64> prefix;
            finish_pair(prefix, 1, 0, result);
            result.prefixes = 1;
            return result;
        }
        std::vector<u64> prefix{first};
        enumerate_prefix(prefix, first, first, result);
        return result;
    }

    u64 max_first() const {
        if (n_ == 2) return 1;
        u64 a = 1;
        while (prefix_possible(1, 0, a, n_)) ++a;
        return a - 1;
    }

  private:
    bool prefix_possible(u64 product, u64 sum, u64 next, int remaining) const {
        u128 left = product;
        for (int i = 0; i < remaining; ++i) left *= next;
        u128 right = static_cast<u128>(k_) * (sum + static_cast<u64>(remaining) * next);
        return left <= right;
    }

    void enumerate_prefix(std::vector<u64>& prefix, u64 product, u64 sum,
                          ShardResult& result) const {
        if (static_cast<int>(prefix.size()) == n_ - 2) {
            ++result.prefixes;
            finish_pair(prefix, product, sum, result);
            return;
        }
        const u64 start = prefix.empty() ? 1 : prefix.back();
        const int remaining = n_ - static_cast<int>(prefix.size());
        for (u64 x = start; prefix_possible(product, sum, x, remaining); ++x) {
            prefix.push_back(x);
            enumerate_prefix(prefix, product * x, sum + x, result);
            prefix.pop_back();
        }
    }

    void finish_pair(const std::vector<u64>& prefix, u64 product, u64 sum,
                     ShardResult& result) const {
        // (product*x-k)*(product*y-k) = k*(k+product*sum).
        const u64 m = k_ + product * sum;
        const u64 target = k_ * m;
        std::map<u64, int> factor_map{{2, 2 * (n_ - 1)}, {5, 2 * (n_ - 1)}};
        factor_recursive(m, factor_map);
        std::vector<std::pair<u64, int>> factors(factor_map.begin(), factor_map.end());
        std::vector<u64> divisors;
        divisors.reserve(1024);
        divisors_recursive(factors, 0, 1, divisors);
        const u64 root = isqrt_u64(target);
        const u64 minimum = prefix.empty() ? 1 : prefix.back();
        for (u64 u : divisors) {
            if (u > root || (u + k_) % product != 0) continue;
            const u64 x = (u + k_) / product;
            if (x < minimum) continue;
            const u64 v = target / u;
            if ((v + k_) % product != 0) continue;
            const u64 y = (v + k_) / product;
            if (y < x) continue;
            std::vector<u64> values(prefix);
            values.push_back(x);
            values.push_back(y);
            u128 full_product = 1;
            u64 full_sum = 0;
            for (u64 value : values) full_product *= value, full_sum += value;
            assert(full_product == static_cast<u128>(k_) * full_sum);
            const u64 hash = tuple_hash(values);
            ++result.count;
            result.checksum_sum += hash;
            result.checksum_xor ^= hash;
            if (result.first_witness.empty() || values < result.first_witness)
                result.first_witness = values;
            if (result.last_witness.empty() || result.last_witness < values)
                result.last_witness = values;
        }
    }

    int n_;
    u64 k_;
};

void print_tuple(std::ostream& out, const std::vector<u64>& values) {
    out << '[';
    for (std::size_t i = 0; i < values.size(); ++i) {
        if (i) out << ',';
        out << values[i];
    }
    out << ']';
}

}  // namespace

int main(int argc, char** argv) {
    int n = 5;
    unsigned workers = std::max(1u, std::thread::hardware_concurrency());
    std::string output;
    for (int i = 1; i < argc; ++i) {
        const std::string arg = argv[i];
        if (arg == "--n" && i + 1 < argc) n = std::stoi(argv[++i]);
        else if (arg == "--workers" && i + 1 < argc) workers = std::stoul(argv[++i]);
        else if (arg == "--output" && i + 1 < argc) output = argv[++i];
        else {
            std::cerr << "usage: count_exact [--n 2..5] [--workers N] [--output FILE]\n";
            return 2;
        }
    }

    Counter counter(n);
    const u64 max_first = counter.max_first();
    std::vector<ShardResult> shards(max_first + 1);
    std::atomic<u64> next{1};
    std::vector<std::thread> threads;
    for (unsigned w = 0; w < workers; ++w) {
        threads.emplace_back([&] {
            while (true) {
                const u64 a = next.fetch_add(1);
                if (a > max_first) break;
                shards[a] = counter.run_first(a);
            }
        });
    }
    for (auto& thread : threads) thread.join();

    u64 total = 0, checksum_sum = 0, checksum_xor = 0, prefixes = 0;
    std::vector<u64> first, last;
    for (u64 a = 1; a <= max_first; ++a) {
        total += shards[a].count;
        checksum_sum += shards[a].checksum_sum;
        checksum_xor ^= shards[a].checksum_xor;
        prefixes += shards[a].prefixes;
        if (!shards[a].first_witness.empty() && (first.empty() || shards[a].first_witness < first))
            first = shards[a].first_witness;
        if (!shards[a].last_witness.empty() && (last.empty() || last < shards[a].last_witness))
            last = shards[a].last_witness;
    }

    std::ostream* out = &std::cout;
    std::ofstream file;
    if (!output.empty()) {
        file.open(output);
        out = &file;
    }
    *out << "n=" << n << '\n';
    *out << "K=100^(n-1)=" << ipow(100, n - 1) << '\n';
    *out << "max_first=" << max_first << '\n';
    *out << "prefixes=" << prefixes << '\n';
    *out << "count=" << total << '\n';
    *out << "checksum_sum=0x" << std::hex << std::setw(16) << std::setfill('0')
         << checksum_sum << '\n';
    *out << "checksum_xor=0x" << std::setw(16) << checksum_xor << std::dec << '\n';
    *out << "first="; print_tuple(*out, first); *out << '\n';
    *out << "last="; print_tuple(*out, last); *out << '\n';
    *out << "shards_by_first:\n";
    for (u64 a = 1; a <= max_first; ++a) {
        *out << a << ' ' << shards[a].prefixes << ' ' << shards[a].count << " 0x"
             << std::hex << shards[a].checksum_sum << " 0x" << shards[a].checksum_xor
             << std::dec << '\n';
    }
}
