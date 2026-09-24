// Exhaustive arithmetic-profile search for A002887, phase A.
//
// A002887(k) is the least order of a tree whose cutting center has exactly k
// vertices, where the cutting number of v is the number of unordered pairs
// {u,w}, both different from v, whose unique path passes through v.
//
// Reduction (re-derived independently; see PROOF.md).  For a
// tree T of order N and a vertex v whose deletion leaves components of sizes
// s_1..s_d,
//
//     c(v) = ((N-1)^2 - sum_j s_j^2) / 2.                                (1)
//
// Harary and Ostrand proved the cutting center is a path v_1..v_k.  Delete the
// k-1 path edges; let b_i be the order of the rooted component at v_i,
// x_i = b_1+...+b_{i-1} and R_i = N - x_i - b_i.  The branches hanging at v_i
// partition b_i - 1; let q_i be the sum of their squares.  By (1) all k centre
// vertices share a cutting number if and only if there is an integer K with
//
//     x_i^2 + R_i^2 + q_i = K   for every i,                             (2)
//
// and then the common value is C = ((N-1)^2 - K)/2.
//
// Two elementary facts drive the pruning.  If q is the square sum of a
// partition of n then
//
//     n <= q <= n^2      and      q = n (mod 2),                         (3)
//
// the congruence because q - n = sum_j p_j(p_j - 1) is even.  Writing SS(n) for
// the exact attainable set, (2) says q_i = K - x_i^2 - R_i^2 lies in SS(b_i-1).
// So at each vertex, with S = N - x_i and R = S - b,
//
//     K >= x^2 + (S-b)^2 + (b-1),                                        (4)
//     K <= x^2 + (S-b)^2 + (b-1)^2.                                      (5)
//
// (4) and (5) are tested against the running min and max of the surviving K set
// before any bitset work, which is what makes the sweep cheap: for a fixed K
// they confine b to a short interval near S - sqrt(K - x^2) together with a
// tail of large b, so almost every b is rejected in constant time.
//
// Two further conditions come from the two ends of the path.  At i=1 we have
// x=0 and at i=k we have R=0, so K >= (N-b_1)^2 and K >= (N-b_k)^2, hence both
// end components are at least N - sqrt(K); with the other k-2 components at
// least one each this gives
//
//     4K >= (N + k - 2)^2,                                               (6)
//
// which restricts the root level.  Localised at an interior vertex, the last
// vertex has x_k = N - b_k with K >= x_k^2, and the after-1 vertices strictly
// between the current one and the last contribute at least one each, so for
// after >= 1
//
//     x + b + after - 1 <= x_k <= sqrt(K).                               (7)
//
// Only an upper bound on the surviving K is available here, so (7) is applied
// with sqrt(max K), which is still necessary.  Both (6) and (7) leave the output
// unchanged and are checked to do so.
//
// This program reports every (composition, K) pair satisfying (2) exactly.  The
// strict-domination requirement, namely that all off-path vertices have cutting
// number strictly below C, is a separate exact test applied afterwards by
// realizing a tree and running verify_tree.py, so a pair reported here is
// necessary but not yet sufficient.
//
// Usage:  center_profiles <k> <min_order> <max_order> [max_candidates]
// Output: progress lines on stderr, "CAND <k> <N> <K> <b_1> ... <b_k>" on stdout.

#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <cstring>
#include <ctime>
#include <vector>

typedef uint64_t u64;
typedef long long ll;

static int K_PARTS;
static int ORDER;
static int NWORDS;
static ll CAND_LIMIT;
static ll CAND_FOUND;

// ss[n] holds bit q iff some partition of n has square sum q.
static std::vector<std::vector<u64> > ss;

static void build_square_sums(int limit) {
    ss.assign(limit + 1, std::vector<u64>());
    for (int n = 0; n <= limit; ++n)
        ss[n].assign((size_t)((ll)n * n) / 64 + 1, 0);
    ss[0][0] = 1;
    for (int part = 1; part <= limit; ++part) {
        ll shift = (ll)part * part;
        int wo = (int)(shift >> 6);
        int sh = (int)(shift & 63);
        for (int total = part; total <= limit; ++total) {
            const std::vector<u64> &src = ss[total - part];
            std::vector<u64> &dst = ss[total];
            int ns = (int)src.size();
            int nd = (int)dst.size();
            for (int j = ns - 1; j >= 0; --j) {
                u64 v = src[j];
                if (!v) continue;
                int t = j + wo;
                if (t < nd) dst[t] |= v << sh;
                if (sh && t + 1 < nd) dst[t + 1] |= v >> (64 - sh);
            }
        }
    }
}

// One level of the search: the set of still-possible K, as a bitset over K with
// the first and last nonempty word tracked.
struct Level {
    std::vector<u64> bits;
    int first, last;      // word range, first > last means empty
    ll kmin, kmax;
};

static std::vector<Level> level;
static int comp[32];

static inline void summarise(Level &L) {
    L.first = L.bits.size();
    L.last = -1;
    for (int j = 0; j < (int)L.bits.size(); ++j)
        if (L.bits[j]) { L.first = j; break; }
    if (L.first == (int)L.bits.size()) { L.kmin = 1; L.kmax = 0; return; }
    for (int j = (int)L.bits.size() - 1; j >= 0; --j)
        if (L.bits[j]) { L.last = j; break; }
    u64 lo = L.bits[L.first];
    int b = 0;
    while (!((lo >> b) & 1)) ++b;
    L.kmin = (ll)L.first * 64 + b;
    u64 hi = L.bits[L.last];
    int t = 63;
    while (!((hi >> t) & 1)) --t;
    L.kmax = (ll)L.last * 64 + t;
}

// dst <- src AND (ss[n] << off), restricted to src's word range.
static void and_shifted(const Level &src, Level &dst, int n, ll off) {
    memset(&dst.bits[0], 0, dst.bits.size() * sizeof(u64));
    const std::vector<u64> &S = ss[n];
    int ns = (int)S.size();
    int wo = (int)(off >> 6);
    int sh = (int)(off & 63);
    for (int j = src.first; j <= src.last; ++j) {
        u64 v = src.bits[j];
        if (!v) continue;
        int t = j - wo;
        u64 m = 0;
        if (t >= 0 && t < ns) m = S[t] << sh;
        if (sh && t - 1 >= 0 && t - 1 < ns) m |= S[t - 1] >> (64 - sh);
        dst.bits[j] = v & m;
    }
    summarise(dst);
}

// Level 0 is every admissible common cutting value.  The centre value
// C = ((N-1)^2 - K)/2 must be at least 1: a tree all of whose cutting numbers
// are zero has no cut vertex at all, and the two-vertex tree would otherwise be
// reported as having a two-vertex cutting centre.  So K <= (N-1)^2 - 2.
static void fill_root(Level &dst, int N) {
    memset(&dst.bits[0], 0, dst.bits.size() * sizeof(u64));
    ll top = (ll)(N - 1) * (N - 1) - 2;
    ll s = (ll)(N + K_PARTS - 2) * (N + K_PARTS - 2);
    ll bot = s / 4 + ((s % 4) ? 1 : 0);                   // (6)
    if (top < bot) { dst.first = dst.bits.size(); dst.last = -1;
                     dst.kmin = 1; dst.kmax = 0; return; }
    for (ll K = bot; K <= top; ++K) dst.bits[K >> 6] |= (u64)1 << (K & 63);
    summarise(dst);
}

static inline ll isqrt_ll(ll v) {
    if (v < 0) return -1;
    ll r = (ll)__builtin_sqrt((double)v);
    while (r > 0 && r * r > v) --r;
    while ((r + 1) * (r + 1) <= v) ++r;
    return r;
}

static void report(int depth) {
    // Canonical orientation: keep the composition no larger than its reverse.
    for (int i = 0, j = K_PARTS - 1; i < j; ++i, --j) {
        if (comp[i] < comp[j]) break;
        if (comp[i] > comp[j]) return;
    }
    const Level &L = level[depth];
    for (int j = L.first; j <= L.last && CAND_FOUND < CAND_LIMIT; ++j) {
        u64 v = L.bits[j];
        while (v && CAND_FOUND < CAND_LIMIT) {
            int b = __builtin_ctzll(v);
            v &= v - 1;
            ll K = (ll)j * 64 + b;
            printf("CAND %d %d %lld", K_PARTS, ORDER, K);
            for (int i = 0; i < K_PARTS; ++i) printf(" %d", comp[i]);
            printf("\n");
            ++CAND_FOUND;
        }
    }
    fflush(stdout);
}

static void dfs(int depth, ll x) {
    ll S = ORDER - x;
    int after = K_PARTS - depth;              // vertices after this one
    if (after == 0) {
        ll b = S;
        if (b < 1) return;
        ll off = x * x;                        // R = 0 at the last vertex
        Level &prev = level[depth - 1];
        if (prev.kmax < off + (b - 1)) return;
        if (prev.kmin > off + (b - 1) * (b - 1)) return;
        and_shifted(prev, level[depth], (int)(b - 1), off);
        if (level[depth].last < 0) return;
        comp[depth - 1] = (int)b;
        report(depth);
        return;
    }
    Level &prev = level[depth - 1];
    if (prev.last < 0) return;
    ll bmax = S - after;                      // each later vertex needs one
    ll tail = isqrt_ll(prev.kmax) - x - after + 1;        // (7)
    if (tail < bmax) bmax = tail;
    for (ll b = 1; b <= bmax; ++b) {
        ll R = S - b;
        ll off = x * x + R * R;
        if (prev.kmax < off + (b - 1)) continue;
        if (prev.kmin > off + (b - 1) * (b - 1)) continue;
        and_shifted(prev, level[depth], (int)(b - 1), off);
        if (level[depth].last < 0) continue;
        comp[depth - 1] = (int)b;
        dfs(depth + 1, x + b);
        if (CAND_FOUND >= CAND_LIMIT) return;
    }
}

int main(int argc, char **argv) {
    if (argc < 4) {
        fprintf(stderr, "usage: %s k min_order max_order [max_candidates]\n",
                argv[0]);
        return 2;
    }
    K_PARTS = atoi(argv[1]);
    int lo = atoi(argv[2]);
    int hi = atoi(argv[3]);
    CAND_LIMIT = (argc > 4) ? atoll(argv[4]) : 200000;

    clock_t t0 = clock();
    build_square_sums(hi);
    fprintf(stderr, "square-sum spectra up to %d built in %.1f s\n", hi,
            (double)(clock() - t0) / CLOCKS_PER_SEC);

    for (int N = lo; N <= hi; ++N) {
        if (N < K_PARTS) continue;
        ORDER = N;
        NWORDS = (int)(((ll)(N - 1) * (N - 1)) / 64) + 2;
        level.assign(K_PARTS + 1, Level());
        for (int d = 0; d <= K_PARTS; ++d) {
            level[d].bits.assign(NWORDS, 0);
            level[d].first = NWORDS; level[d].last = -1;
            level[d].kmin = 1; level[d].kmax = 0;
        }
        fill_root(level[0], N);
        CAND_FOUND = 0;
        clock_t t1 = clock();
        dfs(1, 0);
        fprintf(stderr, "order %d: candidates %lld  (%.2f s)\n", N, CAND_FOUND,
                (double)(clock() - t1) / CLOCKS_PER_SEC);
        fflush(stderr);
        if (CAND_FOUND > 0) {
            printf("FIRST %d %d %lld\n", K_PARTS, N, CAND_FOUND);
            return 0;
        }
    }
    printf("NONE %d through %d\n", K_PARTS, hi);
    return 0;
}
