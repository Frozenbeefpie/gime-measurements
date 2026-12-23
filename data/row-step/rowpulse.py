#!/usr/bin/env python3
"""Row width pulses of 4 cycles, read from photos of a real 1986 CoCo 3 (19 screens).
(C) 2026 Luc Dion, CC BY 4.0. Uses the gime-die equations of rowstep.py (MIT License, see THIRD_PARTY.md).
Python 3, no other package. Run: python rowpulse.py

Each turn, $FF99 takes another width for 4 fast cycles, one cycle later than on the turn before.
Every step is replayed from the row address read on the photo, so one misread row cannot spoil the next.
Doubtful rows are left out.
The zone has two constants, START and END, the same for every screen. They count from the picture, not from HS:
PHASE is the measured time from HS to the picture for each row length (see section 3 of the note).

"at once": the three width bits change together.
"rule": the same for every screen. HRES bit 0 changes first. Then, if bits 2-1 go from 10 to 01 (80 to 40 bytes),
the row length passes through 16 bytes, then through no length at all, before the new one.
The rule was found on these same photos."""
import os, re
import rowstep
from rowstep import toggle, width
HERE = os.path.dirname(os.path.abspath(__file__))
wrap = lambda x: (x + 2048) % 4096 - 2048
START, END = -9, 21                         # an earlier start gives the same result: no pulse comes before it
PHASE = {160: 56, 80: 55, 40: 54, 128: 64, 64: 63, 32: 62}
NONE = -1                                    # no row length selected: no address bit has a pending change
pending = lambda a, v: 0 if v == NONE else rowstep.pending(a, v)

def load(name):
    P, sure = {}, {}
    for line in open(os.path.join(HERE, name + '.txt')):
        if line[0] == '#': base, pulse, first = re.search(r'= \$(\w+), pulse \$(\w+)\. .* row (\d+)\.', line).groups(); continue
        m = re.match(r'\s*(\d+) S=\s*(\d+)( \?)?', line); P[int(m[1])] = int(m[2]); sure[int(m[1])] = not m[3]
    base, pulse, first = int(base, 16), int(pulse, 16), int(first)
    T = [(k, P[r], wrap(P[r + 1] - P[r])) for k in range(32) for r in [first + 3 * k] if r + 1 < 96 and sure[r] and sure[r + 1]]
    return base, pulse, T

def states(old, new, rule):
    if not rule: return [new]
    h, g = old >> 2 & 7, new >> 2 & 7; e = h & 6 | g & 1
    s = [e << 2 | 2] if e != h else []
    if (h >> 1, g >> 1) == (2, 1): s += [(e & 1) << 2 | 2, NONE]
    return s + [new]

def write(a, old, new):
    t = pending(a, old)
    for _ in range(8):
        n = pending(a, new); fall = t & ~n
        if not fall: break
        a = toggle(a, fall); t = n
    return a

def step(a, base, pulse, t, W0, W1, rule):
    a0, v, fired = a, base, False
    for tt, x in ((t, pulse), (t + 4, base)):
        if not fired and tt >= W1: a = toggle(a, pending(a, v)); fired = True
        if not fired and tt >= W0:
            for z in states(v, x, rule): a = write(a, v, z); v = z
        v = x
    return (a if fired else toggle(a, pending(a, v))) - a0

if __name__ == '__main__':
    total = {}
    print('1986: turns that match the adder / sure turns')
    for n in range(1, 20):
        base, pulse, T = load('pul_%d' % n); bits = bin((base ^ pulse) & 28).count('1')
        first = 51 if width(base) in (160, 80, 40) else 55        # delay of the first turn in the test program
        shift = PHASE[width(base)] - first
        best = [sum(wrap(step(a, base, pulse, k, START + shift, END + shift, rule) - d) == 0 for k, a, d in T) for rule in (0, 1)]
        print('pul_%-2d %3d / %-3d  %d width bit(s)  at once %2d, rule %2d of %d' % (n, width(base), width(pulse), bits, *best, len(T)))
        t = total.setdefault(bits > 1, [0, 0, 0])
        for i, x in enumerate((*best, len(T))): t[i] += x
    for k in total: print('%s: at once %d, rule %d of %d' % ('two or three bits' if k else 'one bit', *total[k]))
