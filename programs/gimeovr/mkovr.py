# mkovr.py - GIMEOVR.DSK (M44): horizontal overscan on real CoCo 3s   (C) 2026 Luc Dion
# usage: python mkovr.py   (needs numpy, Pillow and LWTOOLS; set LWASM if lwasm is not in the PATH)
import os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
here = os.path.dirname(os.path.abspath(__file__)); os.chdir(here); sys.path.insert(0, here)
import mkdsk
W, H, VER = 362, 192, 'V0.2'
def card():
    im = Image.new('P', (W, H), 1); d = ImageDraw.Draw(im); d.fontmode = '1'
    big, sm = ImageFont.load_default(size=20), ImageFont.load_default(size=12)
    for x in range(0, W, 8): d.line((x, 0, x, H - 1), fill=9)
    for y in range(0, H, 8): d.line((0, y, W, y), fill=9)
    d.rectangle((0, 0, W - 1, H - 1), outline=7); d.ellipse((92, 6, 271, 185), outline=4, width=3)
    for x in (12, 331): d.line((x, 1, x, H - 2), fill=6)                   # what a normal 320-dot picture shows
    for k in range(8): d.rectangle((8 + k * 44, 152, 43 + k * 44, 175), fill=k)
    d.text((92, 44), 'GIMEOVR  362 DOTS', font=big, fill=7); d.text((118, 118), '(C) 2026 LUC DION', font=sm, fill=3)
    d.text((16, 88), '<LEFT EDGE', font=sm, fill=6); d.text((W - 90, 88), 'RIGHT EDGE>', font=sm, fill=6)
    a = np.array(im); return a[:, ::2] << 4 | a[:, 1::2]
def pack(a):
    t = [a[1].copy(), a[8].copy()]; o = bytearray()
    for m in range(H):
        c = []
        for k in (0, 1):
            df = np.nonzero(a[m] != t[k])[0].tolist(); e = bytearray([k])
            seg = []
            for i in df:
                if seg and i - seg[-1][1] <= 3: seg[-1][1] = i
                else: seg.append([i, i])
            for s, z in seg:
                b = bytes(a[m, s:z + 1]); i = 0
                while i < len(b):                                          # runs of 5 or more, else literals
                    r = 1
                    while i + r < len(b) and b[i + r] == b[i]: r += 1
                    if r >= 5: e += bytes([s + i, 0, r, b[i]]); i += r; continue
                    j = i
                    while j < len(b) and not (j + 5 <= len(b) and len(set(b[j:j + 5])) == 1): j += 1
                    e += bytes([s + i, j - i]) + b[i:j]; i = j
            c.append(e + b'\xff')
        o += min(c, key=len)
    return t, bytes(o)
def unpack(t, o):
    r, p = [], 0
    for m in range(H):
        w = bytearray(bytes(t[o[p]])); p += 1
        while o[p] != 255:
            s, n = o[p], o[p + 1]; p += 2
            if n: w[s:s + n] = o[p:p + n]; p += n
            else: w[s:s + o[p]] = bytes([o[p + 1]]) * o[p]; p += 2
        p += 1; r.append(bytes(w))
    return r
def main():
    a = card(); t, o = pack(a); assert unpack(t, o) == [bytes(x) for x in a]
    f = lambda n, b: n + '\n' + ''.join('        fcb     ' + ','.join(map(str, b[i:i + 24])) + '\n' for i in range(0, len(b), 24))
    open('card.inc', 'w', newline='\n').write(f('TPL0', bytes(t[0])) + f('TPL1', bytes(t[1])) + f('CARD', o)); print('card', len(o), 'bytes')
    lw = os.environ.get('LWASM', 'lwasm')
    subprocess.run([lw, '--6809', '--decb', '-o', 'GIMEOVR.BIN', 'gimeovr.asm'], check=True)
    subprocess.run([lw, '--6809', '--decb', '-o', 'GIMET.BIN', 'gimet.asm'], check=True)
    s = open('gimeovr.bas', encoding='ascii').read().replace('@VER@', VER); assert all(len(l) < 250 for l in s.splitlines())
    rd = lambda p: open(p, 'rb').read()
    open('GIMEOVR.DSK', 'wb').write(mkdsk.build([('GO.BAS', s.replace('\n', '\r').encode('ascii'), 0, True), ('GIMEOVR.BIN', rd('GIMEOVR.BIN'), 2, False), ('GIMET.BIN', rd('GIMET.BIN'), 2, False)]))
    print('GIMEOVR.DSK', VER)
if __name__ == '__main__': main()
