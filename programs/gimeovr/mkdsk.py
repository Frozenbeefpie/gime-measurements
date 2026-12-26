# mkdsk.py - makes a 35-track Disk BASIC image (.DSK) with files   (C) 2026 Luc Dion
# usage : python mkdsk.py output.dsk NAME.EXT=file[:type] ...
#   type : 0 BASIC, 1 data, 2 binary (default), 3 text (ASCII), A = BASIC in ASCII (type 0, flag $FF)
import sys

def build(entries):
    disk = bytearray(b'\xFF' * (35 * 18 * 256))
    def sec(t, s):
        o = (t * 18 + s - 1) * 256
        return o
    fat = bytearray(b'\xFF' * 68)
    dirent = []
    gran = 0
    for name, data, ftype, ascii in entries:
        base, _, ext = name.upper().partition('.')
        ngr = max(1, (len(data) + 2303) // 2304)
        grans = []
        while len(grans) < ngr:
            if gran >= 68:
                sys.exit("disk full")
            grans.append(gran); gran += 1
        for k, g in enumerate(grans):
            t = g // 2; t = t + 1 if t >= 17 else t
            chunk = data[k * 2304:(k + 1) * 2304]
            o = sec(t, 1 + (g % 2) * 9)
            disk[o:o + len(chunk)] = chunk
            if k < ngr - 1:
                fat[g] = grans[k + 1]
            else:
                rest = len(data) - k * 2304
                nsec = max(1, (rest + 255) // 256)
                fat[g] = 0xC0 + nsec
                last = rest - (nsec - 1) * 256
        ent = bytearray(32)
        ent[0:8] = base[:8].ljust(8).encode('latin1')
        ent[8:11] = ext[:3].ljust(3).encode('latin1')
        ent[11] = ftype
        ent[12] = 0xFF if ascii else 0
        ent[13] = grans[0]
        ent[14] = last >> 8; ent[15] = last & 255
        dirent.append(ent)
    o = sec(17, 2)
    disk[o:o + 256] = bytes(fat) + b'\x00' * (256 - 68)
    d = b''.join(dirent)
    o = sec(17, 3)
    disk[o:o + len(d)] = d
    return disk

if __name__ == '__main__':
    out = sys.argv[1]
    entries = []
    for arg in sys.argv[2:]:
        name, _, path = arg.partition('=')
        path, _, t = path.partition(':')
        ascii = t.upper() in ('3', 'A')
        ftype = 0 if t.upper() == 'A' else (int(t) if t else 2)
        data = open(path, 'rb').read()
        if ascii:
            data = data.replace(b'\r\n', b'\r').replace(b'\n', b'\r')
        entries.append((name, data, ftype, ascii))
    open(out, 'wb').write(build(entries))
