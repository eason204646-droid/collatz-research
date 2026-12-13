"""Independent array recount of every bin. Run with python -m tests.audit_grid."""

from itertools import accumulate

from collatz.bounds import alpha_bounds, require
from collatz.narrow import GRID, histogram, schedule


def recount(blocks, bits):
    """Generate all one-zero patterns, using odd positions directly."""
    q = 2**sum(k+1 for k in blocks)
    bins = 2**bits
    weights = [pow(3, -j, q) for j in range(1, sum(blocks)+1)]
    counts = [1]+[0]*(bins-1)
    # Walk backwards from the end. A block with k odds has exactly one zero.
    for k, end in reversed(list(zip(blocks, accumulate(blocks)))):
        start = end-k + len(blocks)-1
        blocks = blocks[:-1]
        new = [0]*bins
        for zero in range(k+1):
            value = -sum(weights[end-k+i]*2**(start+i+(i>=zero)) for i in range(k))
            shift = (value%q)*bins//q
            if shift:
                shifted = counts[-shift:]+counts[:-shift]
            else:
                shifted = counts
            new = [x+y for x,y in zip(new,shifted)]
        counts = new
    return counts


if __name__ == '__main__':
    lo,_ = alpha_bounds(256)
    for cap,count,bits in GRID:
        blocks = schedule(lo, 0, count)
        require(recount(blocks,bits) == histogram(blocks,bits), f'grid mismatch at {cap}')
    print(f'{len(GRID)} complete histograms agree')
