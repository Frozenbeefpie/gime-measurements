# mktort.py - GIMETORT : GIME "torture" screen for photo comparison (real 1986 / 1987 vs emulators)
# (C) 2026 Luc Dion
# One 320x192x16 picture, locked to the cycle after the FS edge (SYNC), 1.79 MHz, 114 cycles per
# line. The 6809 code is generated here line by line (each line block = exactly 114 cycles) and
# the two pictures (pages $60000 / $68000) are drawn here, RLE-compressed in the program.
# Bands (top to bottom):
#   T  page latch : $FF9D = page A at ~7 cycles, page B at ~1440 cycles after FS. The 1987 GIME
#      latches the address ~455 cycles after FS (page A : "GIME 1987"), the 1986 at the first
#      active line (page B : "GIME 1986").
#   1  PALETTE : 6 palette writes per line (colour 8), staircase +1 cycle per line.
#   2  BORDER : $FF9A white near the right edge, back near the left edge, staircase.
#   3  H-SCROLL : $FF9F : offset 4 (16 px) written around the latch point (staircase) : block of shifted lines.
#   4  COLOR MODE : $FF99 CRES : 16 -> 4 colours in the middle of the line, staircase.
#   5  TIMER : N = 2 on HS, free-running ; colour 8 white on the lines where the flag is seen.
#      1987 = every 3 lines, 1986 = every 4 lines.
#   6  CPU SPEED : $FFD8 (slow), k slow NOP, $FFD9, colour 8 white ; k = 0..7.
#   7  WIDTH : $FF99 HRES : 160 -> 128 bytes in the middle of the line (address counter zigzag on real).
# usage : python mktort.py -> gimetort.asm, GIMETORT.BIN, GIMETORT.DSK, preview PNG. Needs Pillow and lwasm (LWTOOLS, in the PATH
# or in the LWASM environment variable). The labels use the default Pillow font: another Pillow version may draw them differently.
# The published disk is made from the published gimetort.asm.
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
here = os.path.dirname(os.path.abspath(__file__)); os.chdir(here)
sys.path.insert(0, here)
import mkdsk
VER = 'V0.3'
LINE = 114
M0 = int(os.environ.get('TORT_M0', '42'))   # block (line) of picture row 0 after the FS wake
T0 = 23                                       # cycle of block 0 (GFXMID : STA ,U at 4583 = x 99)
DEF8 = 0x09                                   # colour 8 default (dark blue)
W8 = 0x3F                                     # colour 8 "on" (white)
BRD = 0x07                                    # border default (dark grey)

# ------------------------------------------------------------------ picture
PAL = [0x00, 0x01, 0x10, 0x07, 0x04, 0x20, 0x26, 0x38, DEF8, 0x24, 0x12, 0x36, 0x1B, 0x2D, 0x34, 0x3F]
BANDS = [  # name, first row, rows, label
    ('T', 0, 24, None),
    ('1', 26, 32, '1 PALETTE'),
    ('2', 60, 16, '2 BORDER'),
    ('3', 78, 20, '3 H-SCROLL'),
    ('4', 100, 20, '4 COLOR MODE'),
    ('5', 122, 26, '5 TIMER'),
    ('6', 150, 20, '6 CPU SPEED'),
    ('7', 172, 20, '7 WIDTH'),
]
font = ImageFont.load_default()

def text(img, x, y, s, c, bg=None):
    d = ImageDraw.Draw(img)
    if bg is not None:
        l, t, r, b = d.textbbox((x, y), s, font=font)
        d.rectangle((l - 1, y, r, y + 9), fill=bg)
    d.text((x, y - 1), s, fill=c, font=font)

def picture(page):
    im = Image.new('P', (320, 192), 0)
    d = ImageDraw.Draw(im)
    for name, r0, n, lab in BANDS:
        if name == 'T':
            continue
        if name in ('4', '7'):
            for y in range(r0, r0 + n):     # byte $1B : 16 col = 1,11 ; 4 col = 0,1,2,3
                for x in range(0, 320, 2):
                    im.putpixel((x, y), 1); im.putpixel((x + 1, y), 11)
        else:
            d.rectangle((0, r0, 319, r0 + n - 1), fill=8)
        for x in range(0, 320, 32):        # ruler : red every 32 px (full height in band 3)
            if name == '3':
                d.rectangle((x, r0, x + 1, r0 + n - 1), fill=9)
            else:
                d.rectangle((x, r0, x + 1, r0 + 1), fill=9)
                d.rectangle((x, r0 + n - 2, x + 1, r0 + n - 1), fill=9)
        text(im, 2, r0 + 2, lab, 15, 0)
    for y in range(0, 192):                # left : green every 10 rows, yellow every 50
        if y % 50 == 0:
            d.rectangle((0, y, 7, y), fill=11)
        elif y % 10 == 0:
            d.rectangle((0, y, 3, y), fill=10)
    text(im, 8, 1, 'GIMETORT %s  (C) 2026 LUC DION' % VER, 15)
    if page == 'A':
        text(im, 8, 12, 'GIME 1987', 10)
    else:
        text(im, 8, 12, 'GIME 1986', 9)
    return im

def pack(im):
    px = list(im.getdata())
    return bytes((px[i] << 4) | px[i + 1] for i in range(0, len(px), 2))

def rle_row(row):
    out = bytearray(); i = 0; lit = bytearray()
    def flush():
        while lit:
            k = lit[:128]; del lit[:128]
            out.append(len(k) - 1); out.extend(k)
    while i < len(row):
        j = i
        while j < len(row) and row[j] == row[i] and j - i < 127:
            j += 1
        if j - i >= 3:
            flush(); out.append(0x80 + j - i - 3); out.append(row[i]); i = j
        else:
            lit.append(row[i]); i += 1
    flush()
    return out

def rle(data, rows):
    """per row of 160 bytes : $FD k = previous row k more times, else RLE tokens of exactly 160
    bytes (n < $80 : n+1 literals ; $80..$FC : n-$80+3 repeats) ; $FF = end"""
    out = bytearray(); prev = None; rep = 0
    for r in range(rows):
        row = data[r * 160:(r + 1) * 160]
        if row == prev and rep < 255:
            rep += 1; continue
        if rep:
            out += bytes([0xFD, rep]); rep = 0
        out += rle_row(row); prev = row
    if rep:
        out += bytes([0xFD, rep])
    out.append(0xFF)
    return bytes(out)

# ------------------------------------------------------------------ cycle-exact code
LBL = [0]
def delay(n, free_a=True):
    """n cycles of code (n = 0 or >= 2). Clobbers A and B (every group reloads its registers).
    MUL = 11 cycles in 1 byte ; DECA/BNE loop for long waits."""
    assert n == 0 or n >= 2, n
    out = []
    while n >= 140:
        k = min(255, (n - 2 - 13) // 5)   # LDA #k (2) + k * (DECA 2 + BNE 3)
        LBL[0] += 1
        out += ['        lda     #%d' % k, 'dl%d     deca' % LBL[0], '        bne     dl%d' % LBL[0]]
        n -= 2 + 5 * k
    q = n // 11; r = n - 11 * q
    if r == 1:
        q -= 1; r += 11
    out += ['        mul'] * q
    while r > 0:
        if r in (3, 5, 7, 9, 11):
            out.append('        brn     *'); r -= 3
        else:
            out.append('        nop'); r -= 2
    return out

class Block:
    """one line : groups (write phase, [(asm, cycles)...]) ; the last instruction of a group
    is a store whose write cycle is its last cycle. Phase convention : STA ,U starting at 0 = 0."""
    def __init__(self):
        self.g = []
    def add(self, phase, ins):
        self.g.append((phase, ins))
    def code(self, free_a=True):
        """items : int = delay cycles (merged later across blocks), str = asm line"""
        t = 0; out = []
        for ph, ins in sorted(self.g, key=lambda e: e[0]):
            tot = sum(c for _, c in ins)
            s = ph - (tot - 4)
            if s < t:
                raise ValueError('conflict at phase %d (t=%d)' % (ph, t))
            out.append(s - t); t = s
            out += ['        ' + a for a, _ in ins]; t += tot
        assert t <= LINE, t
        out.append(LINE - t)
        return out

def emit(items):
    out = []; d = 0
    for it in items + ['']:
        if isinstance(it, int):
            d += it; continue
        if it.startswith(';'):
            out.append(it); continue
        if d == 1:
            raise ValueError('1-cycle gap before ' + it + ' after ' + str(out[-6:]))
        out += delay(d); d = 0
        if it:
            out.append(it)
    return out

def st(reg, val, addr):   # LDx #val ; STx >addr  (2 + 5)
    return [('ld%s     #$%02X' % (reg, val), 2), ('st%s     >$%04X' % (reg, addr), 5)]

def frame_code():
    out = []
    nblk = M0 + 192
    rows = {}
    for name, r0, n, lab in BANDS:
        for k in range(n):
            rows[r0 + k] = (name, k, n)
        if name == '3':
            rows[r0 + n] = ('3x', 0, 0)        # $FF9F back to 0 for the line after the band
    items = [23 - 23]
    for m in range(nblk):
        b = Block(); r = m - M0; free_a = True
        band = rows.get(r, (None, 0, 0))
        name, k, n = band
        if m == 12:
            b.add(50, st('a', 0xD0, 0xFF9D))                     # page B (1986 latch later)
        if name == '1':
            ins = []
            cols = [W8, 0x24, W8, 0x12, W8, DEF8]
            for j, c in enumerate(cols):
                b.add(4 + k + 7 * j, st('a', c, 0xFFB8))
        elif name == '2':
            b.add(47 + k, st('a', 0x3F, 0xFF9A))
            b.add(81 + k, st('a', BRD, 0xFF9A))
        elif name == '3':
            b.add(20, st('a', 0x00, 0xFF9F))
            b.add(74 + k, st('a', 0x04, 0xFF9F))
        elif name == '3x':
            b.add(20, st('a', 0x00, 0xFF9F))
        elif name == '4':
            b.add(4 + 2 * k, st('a', 0x1D, 0xFF99))
            b.add(62, st('a', 0x1E, 0xFF99))
        elif name == '5':
            if k == 0:
                b.add(30, [('lda     #$20', 2), ('sta     >$FF92', 5)])
                b.add(40, [('ldb     #2', 2), ('stb     >$FF95', 5)])
                b.add(49, [('clr     >$FF94', 7)])           # start (CLR ext = 7 cycles, write last)
                b.add(56, [('lda     >$FF92', 5)])           # read = clear (phase of the read ~)
                b.add(66, st('a', DEF8, 0xFFB8))
            else:
                b.add(64, [('ldb     >$FF92', 5), ('andb    #$20', 2), ('lda     b,x', 5), ('sta     >$FFB8', 5)])
            if k == n - 1:
                b.add(76, [('clr     >$FF92', 7)])
                b.add(87, [('clr     >$FF95', 7)])
                b.add(98, [('clr     >$FF94', 7)])
                b.add(108, [('lda     >$FF92', 5)])
        elif name == '6':
            kk = k % 8
            # slow section starts at phase 0 (write of $FFD8) ; kk slow NOP (2 slow = 4 fast each),
            # STA $FFD9 (5 slow = 10 fast) ; then colour 8 white, restore in the blank
            ins = [('sta     >$FFD8', 5)] + [('nop', 4)] * kk + [('sta     >$FFD9', 10), ('lda     #$3F', 2), ('sta     >$FFB8', 5)]
            b.add(2 + sum(c for _, c in ins) - 4, ins)
            b.add(64, st('a', DEF8, 0xFFB8))
        elif name == '7':
            b.add(10 + 2 * k, st('a', 0x16, 0xFF99))
            b.add(62, st('a', 0x1E, 0xFF99))
        if name in ('1',) and k == n - 1:
            pass
        if r == -2:
            b.add(70, [('ldx     #tmtab', 3)] + st('a', DEF8, 0xFFB8))
        items.append('; block %d row %d %s' % (m, r, name or ''))
        items += b.code()
    return emit(items)

def main():
    A, B = picture('A'), picture('B')
    pal_rgb = []
    for v in PAL:   # CM-ish preview of the 6-bit RGB values
        rr = ((v >> 5) & 1) * 2 + ((v >> 2) & 1); gg = ((v >> 4) & 1) * 2 + ((v >> 1) & 1); bb = ((v >> 3) & 1) * 2 + (v & 1)
        pal_rgb += [rr * 85, gg * 85, bb * 85]
    for im, n in ((A, 'A'), (B, 'B')):
        im.putpalette(pal_rgb); im.resize((640, 384), Image.NEAREST).save('preview_%s.png' % n)
    pa, pb = pack(A), pack(B)
    title = pb[11 * 160:24 * 160]
    ra, rt = rle(pa, 192), rle(title, 13)
    print('page', len(pa), 'rle', len(ra), 'title', len(rt))
    fr = frame_code()
    src = open('gimetort_head.asm').read()
    src += '\n'.join(fr) + '\n' + open('gimetort_tail.asm').read()
    src = src.replace('@VER@', VER).replace('@DEF8@', '$%02X' % DEF8).replace('@BRD@', '$%02X' % BRD)
    src += '\npal     fcb     ' + ','.join('$%02X' % v for v in PAL) + '\n'
    src += 'tmtab   fcb     $%02X\n        rmb     31\n        fcb     $3F\n' % DEF8
    def fcb(name, data):
        s = name + '\n'
        for i in range(0, len(data), 16):
            s += '        fcb     ' + ','.join('$%02X' % v for v in data[i:i + 16]) + '\n'
        return s
    src += fcb('rleT', rt)
    src += 'endp    equ     *\n        if      endp>$5F00\n        error   "too long"\n        endif\n'
    src += '; picture A : in the PCLEAR 4 graphic pages ($0E00-$25FF, free after a cold start)\n        org     $0E00\n'
    src += fcb('rleA', ra) + 'enda    equ     *\n        if      enda>$2600\n        error   "rleA too long"\n        endif\n        end     entry\n'
    outl = src.split('\n')
    open('gimetort.asm', 'w').write('\n'.join(outl))
    lw = os.environ.get('LWASM', 'lwasm')
    r = subprocess.run([lw, '--6809', '--decb', '-o', 'GIMETORT.BIN', '--list=gimetort.lst', 'gimetort.asm'])
    if r.returncode:
        sys.exit('lwasm failed')
    binb = open('GIMETORT.BIN', 'rb').read()
    open('GIMETORT.DSK', 'wb').write(mkdsk.build([('GIMETORT.BIN', binb, 2, False)]))
    print('GIMETORT.BIN', len(binb), 'bytes')
main()
