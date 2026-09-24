// Exhaustive arithmetic-profile search for A002887, phase A, K-outer version.
//
// Same reduction as center_profiles.cpp (see that file and PROOF.md), but the
// loop order is inverted: the common cutting parameter K is enumerated first and
// the centre-path composition is then grown left to right.  With K fixed each
// vertex admits only a short interval of component sizes, so the search is
// almost deterministic.  This is asymptotically much cheaper than carrying a
// bitset of surviving K values down the composition tree, and the two programs
// are independent implementations that must agree.
//
// For a vertex with x vertices strictly to its left, S = N - x, component size b
// and R = S - b, write A = K - x^2.  The branch square sum is q = A - R^2 and
// the constraints n <= q <= n^2 for a partition of n = b-1 read
//
//     (S-b)^2 + (b-1)   <= A        (lower)                              (L)
//     (S-b)^2 + (b-1)^2 >= A        (upper)                              (U)
//
// The left side of (L) strictly decreases in b on [1,S], so (L) holds exactly on
// a terminal interval b >= b_lo, obtained in closed form: with t = S - b it says
// t^2 - t + S - 1 <= A.  The left side of (U) is symmetric about b = (S+1)/2 and
// convex, so (U) fails exactly on a middle interval, and a failure at b lets the
// scan jump straight to S+2-b.  Both facts are used below, which is what keeps
// the per-vertex work constant.
//
// Two further necessary conditions come from looking at the two ends of the
// centre path.  At the first vertex x = 0, so K >= (N-b_1)^2, and at the last
// vertex R = 0, so K >= (N-b_k)^2; hence both b_1 and b_k are at least
// N - sqrt(K).  Since the other k-2 centre components have order at least one,
//
//     N >= b_1 + b_k + (k-2) >= 2(N - sqrt(K)) + k - 2,
//     so  4K >= (N + k - 2)^2,                                           (G)
//
// which throws away every small K outright.  The same argument localised at an
// interior vertex bounds b from above: the last vertex has x_k = N - b_k, the
// after-1 vertices strictly between the current one and the last contribute at
// least one each, and K >= x_k^2, so for after >= 1
//
//     x + b + after - 1 <= x_k <= sqrt(K).                               (T)
//
// (T) is what stops the scan from walking up the long tail of large b at
// interior vertices, where (U) alone is weak.
//
// Only K = N-1 (mod 2) is scanned: q = b-1 (mod 2) for any square sum of a
// partition of b-1, and x^2 + R^2 = x + R = N - b (mod 2), so K = N-1 (mod 2)
// for every vertex simultaneously.  The centre value C = ((N-1)^2 - K)/2 is
// required to be at least 1, since a tree with no cut vertex at all has no
// cutting centre in the intended sense.
//
// Reports every (composition, K) satisfying the equal-cutting-number system
// exactly.  The strict-domination condition on off-path vertices is applied
// afterwards by realizing an explicit tree and running verify_tree.py.
//
// Usage:  center_scan <k> <min_order> <max_order> [max_candidates]

#include <cstdio>
#include <cstdlib>
#include <cstdint>
#include <ctime>
#include <vector>

typedef uint64_t u64;
typedef long long ll;

static int K_PARTS, ORDER;
static ll CAND_LIMIT, CAND_FOUND;
static ll CURRENT_K, CURRENT_ROOT;      // CURRENT_ROOT = floor(sqrt(CURRENT_K))
static int comp[32];
static ll NODES[34];                    // visited vertices per depth, diagnostic

static std::vector<std::vector<u64> > ss;

static void build_square_sums(int limit) {
    ss.assign(limit + 1, std::vector<u64>());
    for (int n = 0; n <= limit; ++n)
        ss[n].assign((size_t)((ll)n * n) / 64 + 1, 0);
    ss[0][0] = 1;
    for (int part = 1; part <= limit; ++part) {
        ll shift = (ll)part * part;
        int wo = (int)(shift >> 6), sh = (int)(shift & 63);
        for (int total = part; total <= limit; ++total) {
            const std::vector<u64> &src = ss[total - part];
            std::vector<u64> &dst = ss[total];
            int ns = (int)src.size(), nd = (int)dst.size();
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

static inline bool attainable(int n, ll q) {
    if (q < 0) return false;
    if (q > (ll)n * n) return false;
    return (ss[n][(size_t)(q >> 6)] >> (q & 63)) & 1;
}

static inline ll isqrt_ll(ll v) {
    if (v < 0) return -1;
    ll r = (ll)__builtin_sqrt((double)v);
    while (r > 0 && r * r > v) --r;
    while ((r + 1) * (r + 1) <= v) ++r;
    return r;
}

static void emit() {
    for (int i = 0, j = K_PARTS - 1; i < j; ++i, --j) {
        if (comp[i] < comp[j]) break;
        if (comp[i] > comp[j]) return;      // keep one of each reversal pair
    }
    printf("CAND %d %d %lld", K_PARTS, ORDER, CURRENT_K);
    for (int i = 0; i < K_PARTS; ++i) printf(" %d", comp[i]);
    printf("\n");
    ++CAND_FOUND;
}

static void chain(int depth, ll x) {
    ll S = ORDER - x;
    ll A = CURRENT_K - x * x;
    if (A < 0) return;
    int after = K_PARTS - depth;
    if (after == 0) {
        if (attainable((int)(S - 1), A)) { comp[depth - 1] = (int)S; emit(); }
        return;
    }
    ll bmax = S - after;
    ll tail = CURRENT_ROOT - x - after + 1;        // (T)
    if (tail < bmax) bmax = tail;
    if (bmax < 1) return;
    // (L): t^2 - t + (S-1) <= A with t = S-b.
    ll disc = 4 * A - 4 * S + 5;
    if (disc < 0) return;
    ll t = (1 + isqrt_ll(disc)) / 2;
    while (t > 0 && t * t - t + S - 1 > A) --t;
    while ((t + 1) * (t + 1) - (t + 1) + S - 1 <= A) ++t;
    ll b = S - t;
    if (b < 1) b = 1;
    while (b <= bmax) {
        ll R = S - b;
        if (R * R + (b - 1) * (b - 1) < A) {   // (U) fails on a middle interval
            ll jump = S + 2 - b;
            if (jump <= b) break;
            b = jump;
            continue;
        }
        ll q = A - R * R;
        if (attainable((int)(b - 1), q)) {
            ++NODES[depth];
            comp[depth - 1] = (int)b;
            chain(depth + 1, x + b);
            if (CAND_FOUND >= CAND_LIMIT) return;
        }
        ++b;
    }
}

int main(int argc, char **argv) {
    if (argc < 4) {
        fprintf(stderr, "usage: %s k min_order max_order [max_candidates]\n",
                argv[0]);
        return 2;
    }
    K_PARTS = atoi(argv[1]);
    int lo = atoi(argv[2]), hi = atoi(argv[3]);
    CAND_LIMIT = (argc > 4) ? atoll(argv[4]) : 200000;

    clock_t t0 = clock();
    build_square_sums(hi);
    fprintf(stderr, "square-sum spectra up to %d built in %.1f s\n", hi,
            (double)(clock() - t0) / CLOCKS_PER_SEC);

    for (int N = lo; N <= hi; ++N) {
        if (N < K_PARTS) continue;
        ORDER = N;
        CAND_FOUND = 0;
        clock_t t1 = clock();
        ll top = (ll)(N - 1) * (N - 1) - 2;
        // (G): 4K >= (N+k-2)^2.
        ll floorK = 0;
        {
            ll s = (ll)(N + K_PARTS - 2) * (N + K_PARTS - 2);
            floorK = s / 4 + ((s % 4) ? 1 : 0);
        }
        ll start = floorK;
        if (((start ^ (N - 1)) & 1) != 0) ++start;   // K = N-1 (mod 2)
        for (int d = 0; d <= K_PARTS + 1; ++d) NODES[d] = 0;
        for (ll K = start; K <= top; K += 2) {
            CURRENT_K = K;
            CURRENT_ROOT = isqrt_ll(K);
            chain(1, 0);
            if (CAND_FOUND >= CAND_LIMIT) break;
        }
        fprintf(stderr, "order %d: candidates %lld  (%.2f s)  K in [%lld,%lld]"
                "  nodes", N, CAND_FOUND,
                (double)(clock() - t1) / CLOCKS_PER_SEC, start, top);
        for (int d = 1; d <= K_PARTS; ++d) fprintf(stderr, " %lld", NODES[d]);
        fprintf(stderr, "\n");
        fflush(stderr);
        if (CAND_FOUND > 0) {
            printf("FIRST %d %d %lld\n", K_PARTS, N, CAND_FOUND);
            fflush(stdout);
            return 0;
        }
    }
    printf("NONE %d through %d\n", K_PARTS, hi);
    return 0;
}
