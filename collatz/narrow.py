"""Finite circular concentration checks for canonical height one."""

from collections import Counter
from fractions import Fraction as F
from itertools import product
from math import prod, ceil
from functools import cache

from .bounds import require, alpha_bounds, bracket_sequence, check_small


WORDS = {1: ('01', '10'), 2: ('011', '101', '110')}
NUMS = {1: (2, 1), 2: (10, 7, 5)}
DIFF = {k: Counter(a+b-c-d for a,b,c,d in product(v, repeat=4))
        for k,v in NUMS.items()}


def schedule(slope: F, phase: F, count: int) -> tuple[int, ...]:
    """Numbers of odd departures in the first count complete blocks."""
    if not F(3, 2) < slope < 2 or not 0 <= phase < slope-1:
        raise ValueError('not a block boundary')
    out = []
    for _ in range(count):
        k = 2 if phase+slope < 2 else 1
        phase += k*slope - k - 1
        require(0 <= phase < slope-1, 'block alignment')
        out.append(k)
    return tuple(out)


def rectangle(m: int, n: int, limit: int, radius: int):
    """Bound basis coordinates by Cramer's rule, including both signs of b."""
    q = 1 << m
    u, v = (0, q), (-1, pow(3, n, q))
    while v[1] and v[1].bit_length()-limit.bit_length() > abs(v[0]).bit_length()-radius.bit_length():
        t, d = divmod(u[1], v[1])
        u, v = v, (u[0]-t*v[0], d)
    require(abs(u[0]*v[1]-v[0]*u[1]) == q, 'basis determinant')
    require(all((x[0]*pow(3,n,q)+x[1]) % q == 0 for x in (u,v)), 'basis membership')
    def bound(x):
        return ((radius-1)*abs(x[1]) + limit*abs(x[0]))//q
    return u,v,bound(v),bound(u)


def points(m: int, n: int, limit: int, radius: int):
    """Enumerate 0 <= b < radius, |D| <= limit, D = -3^n b mod 2^m."""
    u,v,r,s = rectangle(m,n,limit,radius)
    for i in range(-r,r+1):
        low,high = -s,s
        for a,c,left,right in ((i*u[0],v[0],0,radius-1),(i*u[1],v[1],-limit,limit)):
            if c < 0:
                a,c,left,right = -a,-c,-right,-left
            if c:
                low = max(low,-((a-left)//c))
                high = min(high,(right-a)//c)
        for j in range(low,high+1):
            b = i*u[0]+j*v[0]
            d = i*u[1]+j*v[1]
            if 0 <= b < radius and abs(d) <= limit:
                yield b,d


def difference_count(group, target, depth=None):
    """Ordered quadruples with the exact indicated numerator difference."""
    terms = []
    t = sum(group)+len(group)
    for k in reversed(group):
        t -= k+1
        base = 3**k
        terms.append((base, 1 << t, DIFF[k]))

    @cache
    def visit(j, d):
        if j == depth:
            return prod(DIFF[k][0] for k in group[:len(group)-j])
        if j == len(terms):
            return int(d == 0)
        base, scale, weights = terms[j]
        val = 0
        for delta,w in weights.items():
            z = d - scale*delta
            if z % base == 0:
                val += w*visit(j+1,z//base)
        return val
    return visit(0, target)


def moment(blocks, start, end, width, depth=None):
    group = blocks[start:end]
    m = sum(blocks[start:])+len(blocks)-start
    n = sum(blocks[:end])
    radius = (width+(1 << (sum(blocks[:start])+start))-1) >> (sum(blocks[:start])+start)
    limit = t = 0
    for k in group:
        limit = limit*3**k + ((max(DIFF[k])) << t)
        t += k+1
    zero = prod(DIFF[k][0] for k in group)
    if depth == 0:
        _,_,r,s = rectangle(m,n,limit,radius)
        return zero*(2*r+1)*(2*s+1)
    total = 0
    for b,d in points(m, n, limit, radius):
        w = difference_count(group, d, depth) if d and depth != 0 else zero
        total += (1 if not b else 2)*(radius-b)*w
    return F(total, radius)


def histogram(blocks, bits):
    """Cyclic DP with one integer lane per bin, flooring each contribution."""
    length = sum(blocks)+len(blocks)
    lanes = 1 << bits
    lane = (prod(k+1 for k in blocks).bit_length()+7)//8
    size = lanes*lane*8
    mask = (1 << size)-1
    z = 1
    t = n = 0
    for k in blocks:
        n += k
        w = -pow(3**n, -1, 1 << (length-t)) << t
        shifts = [((a*w >> (length-bits)) % lanes)*lane*8 for a in NUMS[k]]
        z = sum(((z << s) & mask) | (z >> (size-s)) for s in shifts)
        t += k+1
    data = z.to_bytes(lanes*lane, 'little')
    return [int.from_bytes(data[i:i+lane], 'little') for i in range(0,len(data),lane)]


def grid_bound(blocks, bits, width):
    length = sum(blocks)+len(blocks)
    h = histogram(blocks,bits)
    span = ceil(F(width,1 << (length-bits)))+len(blocks)+1
    if span >= len(h):
        return sum(h)
    value = best = sum(h[:span])
    for i,x in enumerate(h):
        value += h[(i+span)%len(h)] - x
        best = max(best,value)
    return best


# (inclusive upper endpoint, blocks, bin bits)
GRID = (
    (8191, 10, 13), (15600, 12, 14), (47467, 12, 14), (79334, 13, 14),
    (190536, 14, 14), (10781273, 19, 20), (64497106, 20, 17),
    (118212939, 21, 16), (171928772, 22, 16), (397573378, 23, 17),
    (6586818669, 26, 20), (72057431990, 28, 20), (137528045311, 29, 18),
    (890638885192, 31, 20), (1643749725073, 32, 18), (3903082244716, 33, 18),
    (5409303924478, 34, 19), (11571718688838, 35, 20), (64021008208554, 36, 20),
)


def phase_table(count, lo, hi, radius=F(1,2*3**14)):
    blocks = schedule(lo, F(0), count)
    upper = hi + radius
    h = gap = F(1,10)
    j = 0
    rows = []
    for k in blocks:
        for _ in range(k):
            j += 1
            h = min(h, int(j*lo)+1-j*upper)
            gap = min(gap, h, (j*lo)%1)
        rows.append((int(h*(1 << 40)), gap))
    return blocks, rows


def setup(cap, bracket, lo, hi):
    require(bracket.b + bracket.d > cap and bracket.b > 0 and bracket.d > 0
            and bracket.c*bracket.b-bracket.a*bracket.d == 1
            and F(bracket.a,bracket.b) < lo, 'Farey certificate')
    delta = F(bracket.c,bracket.d)-hi
    require(delta > 0, 'log precision')
    return delta


def retained(h,gap,lower):
    # Starts spoiled by one slot have distinct phases separated by at least gap.
    require(gap > 0, 'phase separation')
    loss = F(ceil(h/gap), 125000)
    require(h > loss, 'positive retained fraction')
    return (h-loss)*lower


def grid_proof(lo,hi):
    blocks, hs = phase_table(36,lo,hi)
    caps = [5000]+[c for c,_,_ in GRID]
    first,*rest = bracket_sequence(lo,caps)
    require(setup(5000,first,lo,hi) > F(1,2*3**14), 'initial denominator')
    for lower,(cap,i,bits),br in zip(caps[:-1],GRID,rest,strict=True):
        delta = setup(cap,br,lo,hi)
        scaled,gap = hs[i-1]
        h = F(scaled,1 << 40)
        width = ceil(3*h/(4*delta))+cap
        require(0 < h <= F(1,10) and width < 1 << (sum(blocks[:i])+i), 'grid range')
        bound = grid_bound(blocks[:i],bits,width)
        require(lower < cap, 'grid endpoints')
        require(bound < retained(h,gap,lower+1), 'grid count')


# (upper exponent, number of blocks, depth of exact ternary recursion).
MIDDLE = (
    (46,42,11), (47,42,11), (48,43,11), (49,45,13), (50,45,11),
    (51,46,7), (52,47,7), (53,48,7), (54,49,7), (55,50,7), (56,51,7),
    (57,53,11), (58,53,7), (59,56,14), (62,56,7), (64,59,7), (66,61,7),
    (67,62,7), (68,65,11), (72,65,7), (73,68,7), (74,69,7), (75,73,11),
    (77,73,7),
)


def moment_check(blocks,h,width,required,depth):
    require(0 < h <= F(1,10) and 0 < 2*width < 1 << (sum(blocks)+len(blocks)),
            'triangle support')
    cuts = [round(F(len(blocks)*j,4)) for j in range(5)]
    require(all(a < b for a,b in zip(cuts,cuts[1:])), 'partition')
    value = prod(moment(blocks,a,b,width,depth) for a,b in zip(cuts,cuts[1:]))
    return 16*value < required**4


def high_proof(last=20000):
    require(last >= 140, 'tail too short')
    lo,hi = alpha_bounds(2*last+100)
    # Use a shorter enclosure in the phase calculation.
    blocks,hs = phase_table(11*last//10, *alpha_bounds(128), F(1,2**44))
    rows = list(MIDDLE)
    e = rows[-1][0]
    while e < last:
        e = min(last, max(e+1, e*103//100 if e >= 140 else e+1))
        rows.append((e,0,0))
    caps = [1 << e for e,_,_ in rows]
    lower = GRID[-1][0]+1
    require(lower > 1 << 45, 'phase radius')
    for (e,count,depth),cap,br in zip(rows,caps,bracket_sequence(lo,caps),strict=True):
        require(lower <= cap, 'moment endpoints')
        delta = setup(cap,br,lo,hi)
        if count:
            choices = [count]
        else:
            # Try a few consecutive complete-block endpoints near K=4 log2(Y)/3.
            estimate = ceil(3*F(hs[e-1][0],1<<40)/(4*delta))+cap
            i = (estimate.bit_length()+1)*492//1000 + (5 if e > 300 else 0)
            choices = range(i,i+9)
        for i in choices:
            scaled,gap = hs[i-1]
            h = F(scaled,1 << 40)
            width = ceil(3*h/(4*delta))+cap
            if moment_check(blocks[:i],h,width,retained(h,gap,lower),depth):
                break
        else:
            raise ArithmeticError(f'moment bound failed for exponent {e}')
        lower = cap+1
    require(lower == (1 << last)+1, 'final endpoint')
    return len(rows)


if __name__ == '__main__':
    check_small()
    grid_proof(*alpha_bounds(256))
    print(f'下降验证和 {len(GRID)} 段分箱证书通过，至 {GRID[-1][0]:,}。',flush=True)
    print(f'四阶矩 {high_proof()} 段证书通过，至 2^20000 个奇数。')
