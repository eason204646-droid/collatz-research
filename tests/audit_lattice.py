"""Check all middle-band lattice enumerations by sums of floors."""

from fractions import Fraction as F
from math import ceil

from collatz.bounds import alpha_bounds, bracket_sequence, require
from collatz.narrow import MIDDLE, phase_table, points, setup


def floors(count, modulus, slope, offset):
    """Sum floor((slope*i+offset)/modulus) for 0 <= i < count."""
    a,slope = divmod(slope,modulus)
    b,offset = divmod(offset,modulus)
    whole = a*count*(count-1)//2+b*count
    if not slope or not count:
        return whole
    # Count the same integer pairs by positive ordinate instead of abscissa.
    height = (slope*(count-1)+offset)//modulus
    return whole+height*count-floors(height,slope,modulus,modulus-offset+slope-1)


def audit():
    lo,hi = alpha_bounds(40100)
    caps = [2**e for e,_,_ in MIDDLE]
    blocks,rows = phase_table(73,*alpha_bounds(128),F(1,2**44))
    total = 0
    for cap,br,(_,size,_) in zip(caps,bracket_sequence(lo,caps),MIDDLE,strict=True):
        h = F(rows[size-1][0],2**40)
        width = cap+ceil(3*h/(4*setup(cap,br,lo,hi)))
        cuts = [round(F(size*j,4)) for j in range(5)]
        for start,end in zip(cuts,cuts[1:]):
            t = sum(k+1 for k in blocks[:start])
            m = sum(k+1 for k in blocks[start:size])
            n = sum(blocks[:end])
            radius = ceil(F(width,2**t))
            # Local ranges are 2-1 and 10-5. Expand the full numerator directly.
            limit = sum((2 if blocks[i] == 1 else 10)*2**sum(k+1 for k in blocks[start:i])
                        *3**sum(blocks[i+1:end]) for i in range(start,end))
            q,a = 2**m,3**n
            expected = floors(radius,q,a,limit)-floors(radius,q,a,-limit-1)
            seen = set(points(m,n,limit,radius))
            require(len(seen) == expected and all(
                0 <= b < radius and abs(d) <= limit and (a*b+d)%q == 0
                for b,d in seen), 'lattice enumeration')
            total += expected
    return total


if __name__ == '__main__':
    print(f'{4*len(MIDDLE)} rectangles checked, {audit()} points')
