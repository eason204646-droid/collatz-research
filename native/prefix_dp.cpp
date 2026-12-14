// Count positive y in [2^k,2^(k+1)) whose first negative score comes late.
// C++17.  The score is D_t=8*A_t-5*t for the merged Collatz map.
// See notes/prefix-finite.md for the certificate and its limits.
#include <algorithm>
#include <array>
#include <atomic>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <thread>
#include <vector>

namespace {
using U = std::uint64_t;
constexpr int start = 15, limit = 40;
#ifndef CHUNK
#define CHUNK 9
#endif
constexpr int b = CHUNK;
static_assert(1 <= b && b <= 10);
constexpr U safe = U(1) << 58;

struct Jump { unsigned factor, end; int delta, need; };
Jump jump[1 << b];
unsigned char loss[1 << b][5*b];

void make_jumps() {
    for (unsigned r = 0; r < (1u << b); ++r) {
        unsigned x = r, f = 1;
        int s = 0, need = 0;
        for (int i = 1; i <= b; ++i) {
            if (x & 1) { f *= 3; x = (3*x + 1)/2; s += 3; }
            else { x /= 2; s -= 5; }
            while (need < -s) loss[r][need++] = static_cast<unsigned char>(i);
        }
        if (x >= f) throw std::logic_error("low residue bound");
        jump[r] = {f, x, s, need};
    }
}

inline int first_loss(U x, int t, int s) {
    while (t < 8192) {
        if (x >= safe) {
            U high = 0;
            do {
                if (high > std::numeric_limits<U>::max()/2 || t >= 8192)
                    throw std::overflow_error("unresolved trajectory");
                U half = (x >> 1) | (high << 63);
                ++t;
                if (x & 1) {
                    U next = x + half + 1;
                    high += (high >> 1) + (next <= x);
                    x = next;
                    s += 3;
                } else {
                    x = half;
                    high >>= 1;
                    s -= 5;
                    if (s < 0) return t;
                }
            } while (high || x >= safe);
        }
        unsigned r = x & ((1u << b) - 1);
        const Jump& j = jump[r];
        if (s < j.need) return t + loss[r][s];
        x = (x >> b)*j.factor + j.end;
        s += j.delta;
        t += b;
    }
    throw std::overflow_error("trajectory too long");
}

struct row {
    U count = 0, sum = 0, passed = 0, ties = 0, min_y = 0;
    int max_t = 0;
    void add_max(int t, U y, U n) {
        if (t > max_t) { max_t = t; min_y = y; ties = n; }
        else if (t == max_t) { min_y = std::min(min_y, y); ties += n; }
    }
    void add(int k, U y, int t) {
        ++count;
        sum += t;
        passed += t > 100*(k - 14);
        add_max(t, y, 1);
    }
    void merge(const row& w) {
        count += w.count;
        sum += w.sum;
        passed += w.passed;
        add_max(w.max_t, w.min_y, w.ties);
    }
};

using Table = std::array<row, limit>;
struct Prefix { U r, x, m; int s; };
std::vector<Prefix> roots;
std::atomic<unsigned> cursor{0};
int stop;

void visit(Table& out, int k, U r, U x, U m, int s) {
    U y = r + (U(1) << k), z = x + m;
    out[k].add(k, y, first_loss(z, k, s));
    if (k + 1 == stop) return;

    // The two lifts have opposite next parity.  Only an even step can
    // lower D by 5, so discard that child exactly when it would go negative.
    U odd = (x & 1) ? x : z;
    U odd_r = (x & 1) ? r : y;
    visit(out, k + 1, odd_r, (3*odd + 1)/2, 3*m, s + 3);
    if (s >= 5)
        visit(out, k + 1, (x & 1) ? y : r,
              ((x & 1) ? z : x)/2, m, s - 5);
}

void worker(Table& out) {
    for (;;) {
        unsigned i = cursor.fetch_add(1, std::memory_order_relaxed);
        if (i >= roots.size()) return;
        auto [r, x, m, s] = roots[i];
        visit(out, start, r, x, m, s);
    }
}
} // namespace

int main(int argc, char** argv) {
    stop = argc > 1 ? std::atoi(argv[1]) : 32;
    int threads = argc > 2 ? std::atoi(argv[2]) : 1;
    if (argc > 3 || stop <= start || stop > limit || threads < 1 || threads > 128) {
        std::cerr << "Usage: prefix_dp [stop_bits 16..40] [threads 1..128]\n";
        return 1;
    }
    make_jumps();
    for (U r = 0; r < (U(1) << start); ++r) {
        U x = r, m = 1;
        int s = 0;
        for (int i = 0; i < start && s >= 0; ++i) {
            if (x & 1) { x = (3*x + 1)/2; s += 3; m *= 3; }
            else { x /= 2; s -= 5; }
        }
        if (s >= 0) roots.push_back({r, x, m, s});
    }
    std::vector<Table> partial(threads);
    std::vector<std::thread> jobs;
    for (int i = 0; i < threads; ++i) jobs.emplace_back(worker, std::ref(partial[i]));
    for (auto& job : jobs) job.join();

    std::cout << "k survivors sum_first_loss max_first_loss smallest_argmax ties passed\n";
    for (int k = start; k < stop; ++k) {
        row w;
        for (const Table& part : partial) w.merge(part[k]);
        std::cout << k << ' ' << w.count << ' ' << w.sum << ' ' << w.max_t << ' '
                  << w.min_y << ' ' << w.ties << ' ' << w.passed << '\n';
    }
}
