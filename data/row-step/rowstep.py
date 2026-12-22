#!/usr/bin/env python3
"""1986 GIME row step: the die's adder against rows read from photos of a real 1986 CoCo 3.
(C) 2026 Luc Dion, CC BY 4.0 (except the equations below). Python 3, no other package. Run: python rowstep.py

The equations of t3..t8 and the row-length selects are translated from gime_vrow.v and gime_vsel.v
of https://github.com/brazilofmux/gime-die, MIT License, Copyright (c) 2026 Stephen Dennis
(full text in THIRD_PARTY.md at the top of this repository).

Rule: each address bit A3-A8 toggles when its clock rises. That is at the row pulse (time W1) for
every bit that must change, and also whenever a $FF99 write between W0 and W1 cancels a pending change.
Rows with no write before them match trivially, so they are counted apart.
Time unit: fast CPU cycle. The window write of row r is at time r, the return write 4 cycles later."""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))

def pending(a, ff99):
    h = (ff99 >> 2) & 7; m = 16 << (h >> 1); x5 = h & 1; nx = 1 - x5
    a3, a4, a5, a6, a7 = ((a >> i) & 1 for i in range(3, 8))
    m16, m32, m64, m128 = (int(m == k) for k in (16, 32, 64, 128))
    t3 = x5 & m32
    t4 = (x5 & m64) | (m32 & x5 & a3) | m16
    t5 = (m16 & a4) | (nx & m32) | (x5 & m32 & (1 - (a3 & a4))) | (m64 & x5 & a4) | (m128 & x5)
    t6 = (a5 & x5 & m128) | (m64 & x5 & (1 - (a4 & a5))) | (m64 & nx) | (m32 & a5) | (x5 & a4 & a3 & m32) | (m16 & a4 & a5)
    t7 = (x5 & a6 & a4 & a3 & m32) | (m64 & a4 & a5 & x5) | (a6 & m64) | (x5 & m128 & (1 - (a5 & a6))) | (a6 & a5 & m32) | (m16 & a4 & a5 & a6) | (m128 & nx)
    t8 = (x5 & a7 & a5 & a4 & m64) | (m128 & x5 & a5 & a6) | (a7 & x5 & m128) | (m128 & a7 & nx) | (m64 & a6 & a7) | (m32 & a5 & a6 & a7) | (m16 & a4 & a5 & a6 & a7)
    return t3 << 3 | t4 << 4 | t5 << 5 | t6 << 6 | t7 << 7 | t8 << 8

def toggle(a, mask):
    n = a ^ mask
    return n + 512 if (a & 256) and not (n & 256) else n     # A9 and up ripple when A8 falls

def write(a, old, new):
    t = pending(a, old)
    for _ in range(8):
        n = pending(a, new); fall = t & ~n
        if not fall: break
        a = toggle(a, fall); t = n
    return a

def width(v):
    h = (v >> 2) & 7
    return (16 << (h >> 1)) * (5 if h & 1 else 4) // 4

def simulate(base, win, period, phase, events, W0, W1, rows=100, first=14):
    a, v, S = 0, base, [0]
    for r in range(rows):
        hit = 0 <= r - first < 115 and 0 <= (r - first) % period - phase < events
        late = v
        for t, x in ([(r, win), (r + 4, base)] if hit else []):
            if t < W0 + (width(x) > width(v)): v = late = x   # a widening write acts 1 cycle later
            elif t < W1: a = write(a, v, x); v = late = x
            else: late = x
        a = toggle(a, pending(a, v)); v = late
        S.append(a)
    return S

def photo(name):
    S = {}
    for line in open(os.path.join(HERE, name + '.txt')):
        m = re.match(r'\s*(\d+) S=\s*(\d+)', line)
        if m: S[int(m[1])] = int(m[2])
    return S

N, W = (60, 88), (68, 88)       # W0, W1: narrow (128/64), wide (160/80/40)
GROUPS = [
 ('128 / 64, both directions', N, [('pis_%d' % (p + 1), 0x7A, 0x72, 4, p, 1) for p in range(4)] +
   [('pis_9', 0x7A, 0x72, 6, 0, 2), ('pis_10', 0x7A, 0x72, 6, 3, 2), ('pis_13', 0x72, 0x7A, 4, 2, 1), ('pis_14', 0x72, 0x7A, 4, 3, 1)]),
 ('160 to 80 or 40, and back', W, [('pis_%d' % (p + 5), 0x7E, 0x76, 4, p, 1) for p in range(4)] +
   [('pil_%d' % (p + 1), 0x7E, 0x76, 8, p, 1) for p in range(8)] + [('pil_9', 0x7E, 0x6E, 4, 0, 1), ('pil_10', 0x7E, 0x6E, 4, 2, 1)]),
 ('80 to 160, and back', W, [('pil_13', 0x76, 0x7E, 4, 0, 1), ('pil_14', 0x76, 0x7E, 4, 2, 1)]),
 ('80 to 40, and back (NOT explained)', W, [('pil_11', 0x76, 0x6E, 4, 0, 1), ('pil_12', 0x76, 0x6E, 4, 2, 1)])]

wrap = lambda d: (d + 1024) % 2048 - 1024                    # the picture repeats every 2048 bytes
if __name__ == '__main__':
    for title, (W0, W1), screens in GROUPS:
        ok = total = moved = good = 0; bad = []
        for name, *p in screens:
            S, R, w = simulate(*p, W0, W1), photo(name), width(p[0])
            for r in range(57, 90):
                if r in R and r - 1 in R:
                    sim, real = S[r] - S[r - 1] - w, wrap(R[r] - R[r - 1] - w); total += 1
                    match = abs(wrap(sim - real)) <= 2; ok += match
                    if (r - 1 - 14) % p[2] - p[3] in range(p[4]):       # row that follows a $FF99 write
                        moved += 1; good += match
                    if match: pass
                    else: bad.append('  %s row %d: simulated %+d, photo %+d' % (name, r, sim, real))
        print('%-36s rows after a write: %d of %d match; all rows: %d of %d' % (title, good, moved, ok, total)); print('\n'.join(bad)) if bad else None

    # 1987: a single latch point. Only a write at row time 84-87 changes the row step, once.
    # The lasting shift is the median over the rows up to the next write, so that single
    # misread rows (which cancel out on the next row) do not count.
    from statistics import median
    good = total = latched = 0
    for title, _, screens in GROUPS[:2]:
        for name, base, win, period, phase, events in screens:
            if base == 0x72: continue                        # 64-byte base screens: photos not decoded
            R, w = photo(name.replace('_', '87_')), width(base)
            writes = [r for r in range(57, 89) if 0 <= (r - 14) % period - phase < events]
            offset = lambda lo, hi: median(wrap(R[r] - w * r) for r in range(lo, hi) if r in R)
            for k, r in enumerate(writes[1:-1] + writes[-1:], 1):
                before = offset(writes[k - 1] + 1, r + 1)
                after = offset(r + 1, writes[k + 1] + 1 if k + 1 < len(writes) else 90)
                hit = 84 <= r <= 87; expect = width(win) - w if hit else 0
                total += 1; latched += hit; match = abs(wrap(after - before - expect)) <= 2; good += match
                if not match: print('  %s write %d: expected %+d, photo %+d' % (name.replace('_', '87_'), r, expect, wrap(after - before)))
    print('1987, single latch point: %d of %d writes match (%d of them hit the latch point)' % (good, total, latched))
