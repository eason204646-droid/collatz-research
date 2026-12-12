// Radix-three number theoretic transform for the integer in notes/primitive.md.
// A single thread, no floating point. All modular products have two uint32_t
// factors promoted to uint64_t. Compiles with C++17 and the standard library.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using u32 = std::uint32_t;
using u64 = std::uint64_t;
constexpr u64 scale = u64(1) << 46;

static void check(bool ok, const char* reason) {
    if (!ok) throw std::runtime_error(reason);
}

static u32 size_at(int depth) {
    u32 size = 1;
    for (int j = 0; j < depth; j++) size *= 3;
    return size;
}

// If u is a unit, f_j(u) = p h_j(2u) + (1-p) f_j(2u).
// h_j(1+3v)=f_{j-1}(v), with zero mass on the other classes.
static std::vector<u64> upper_law(int depth) {
    std::vector<u64> prev(1, scale);
    for (int j = 1; j <= depth; j++) {
        const u32 m = size_at(j);
        std::vector<u64> f(m);
        u32 v = (u64(1) << 60) % m;
        u64 bound = scale;
        for (int t = -60; t < int(2*m/3); t++) {
            const u64 a = (v % 3 == 1) ? prev[v/3] : 0;
            check(a <= scale && bound <= scale, "probability out of range");
            bound = std::min(scale, (31867*a + 50507) / 50508
                                    + (27767*bound + 75234) / 75235);
            v = (v + m*(v%2))/2;
            if (t >= 0) {
                check(f[v] == 0 && v%3 && bound > 0 && bound <= scale, "unit orbit");
                f[v] = bound;
            }
        }
        check(v == 1, "unit period");
        prev.swap(f);
    }
    return prev;
}

template<u32 P> struct Field {
    static u32 plus(u32 x, u32 y) {
        u64 s = u64(x)+y;
        return u32(s >= P ? s-P : s);
    }
    static u32 minus(u32 x, u32 y) {
        return x >= y ? x-y : u32(u64(x)+P-y);
    }
    static u32 times(u32 x, u32 y) {
        return u32(u64(x)*y % P);
    }
    static u32 power(u32 x, u32 n) {
        u32 out = 1;
        for (; n; n >>= 1) {
            if (n & 1) out = times(out, x);
            x = times(x,x);
        }
        return out;
    }

    static u32 evaluate(const std::vector<u64>& f, u32 root) {
        const u32 m = u32(f.size()), third = m/3;
        const u32 zeta = power(root, third);
        check(zeta != 1 && power(zeta, 3) == 1, "bad root order");
        std::vector<u32> a(m), w1(third), w2(third);
        for (u32 i = 0; i < m; i++) a[i] = u32(f[i] % P);
        // Decimation in frequency. After the first step the first third
        // contains only nonprimitive frequencies, and need not be recursed.
        for (u32 width = m; width > 1; width /= 3) {
            const u32 stride = width/3;
            const u32 squared = times(root,root);
            w1[0] = w2[0] = 1;
            for (u32 j = 1; j < stride; j++) {
                w1[j] = times(w1[j-1],root);
                w2[j] = times(w2[j-1],squared);
            }
            for (u32 base = (width == m ? 0 : third); base < m; base += width) {
                for (u32 j = 0; j < stride; j++) {
                    const u32 k = base+j;
                    const u32 x = a[k], y = a[k+stride], z = a[k+2*stride];
                    const u32 d = times(zeta,minus(y,z));
                    a[k] = plus(plus(x,y),z);
                    a[k+stride] = times(plus(minus(x,z),d),w1[j]);
                    a[k+2*stride] = times(minus(minus(x,y),d),w2[j]);
                }
            }
            root = times(root,squared);
        }
        // The digit-reversed positions third+j and m-1-j are opposites.
        u32 sum = 0;
        for (u32 j = 0; j < third; j++) {
            const u32 v = times(a[third+j],a[m-1-j]);
            sum = plus(sum,times(v,v));
        }
        return plus(sum,sum);
    }
};

template<u32 P, u32 R> static void emit(const std::vector<u64>& f) {
    // R has order 3^16. Reduce it to the current length.
    const u32 root = Field<P>::power(R,size_at(16)/u32(f.size()));
    const u32 value = Field<P>::evaluate(f,root);
    std::cout << P << ' ' << root << ' ' << value << std::endl;
}

int main(int argc, char** argv) {
    try {
        const int depth = argc == 2 ? std::stoi(argv[1]) : 16;
        check(depth >= 1 && depth <= 16, "depth must be in 1..16");
        const auto f = upper_law(depth);
        u64 mass = 0;
        for (auto v : f) {
            check(mass <= 2*scale, "mass overflow");
            mass += v;
        }
        check(mass >= scale && mass <= 2*scale, "bad upper mass");
        std::cout << depth << ' ' << scale << ' ' << mass << std::endl;
        emit<86093443u, 4u>(f);
        emit<258280327u, 15625u>(f);
        emit<860934421u, 1048576u>(f);
        emit<3357644239u, 1166463325u>(f);
        emit<3788111449u, 1569608591u>(f);
        emit<3874204891u, 3689290719u>(f);
        emit<4218578659u, 1595041678u>(f);
    } catch (const std::exception& ex) {
        std::cerr << ex.what() << '\n';
        return 1;
    }
}
