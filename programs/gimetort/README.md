# GIMETORT V0.3 - a GIME torture screen for the CoCo 3

(C) 2026 Luc Dion - CC BY 4.0

One still picture, locked to the CPU cycle after the vertical sync, that pushes the GIME at seven points. The photos of real 1986 and 1987 machines are the reference: a faithful emulator or FPGA should show the same picture.

| Real 1986 | Real 1987 |
|---|---|
| ![GIMETORT on a real 1986](../../photos/gimetort_1986.jpg) | ![GIMETORT on a real 1987](../../photos/gimetort_1987.jpg) |

## Run

A CoCo 3 with 128K and a 6809, on an RGB monitor (or an emulator set to RGB: the colours are chosen for it). Start it cold (the program uses the graphics pages of the default `PCLEAR 4`), then:

```
LOADM"GIMETORT":EXEC
```

Any key returns to BASIC. The machine only has to match one of the two photos, not a mix of both.

## What to look for

320 x 192, 16 colours, 1.79 MHz, 114 CPU cycles per line. Red marks every 32 pixels, green marks on the left every 10 rows, yellow every 50.

| Band | What the program does | Real 1986 | Real 1987 |
|---|---|---|---|
| Title | Writes `$FF9D` twice per frame, about 7 and 1440 cycles after FS | "GIME 1986" in red | "GIME 1987" in green |
| 1 PALETTE | Six palette writes per line, one cycle later on each line | Slanted columns, 4 pixels per line, with a few sparkle dots | Same |
| 2 BORDER | `$FF9A` set to white near the right edge and back near the left edge, one cycle later on each line | Slanted white edges, not whole lines | Same |
| 3 H-SCROLL | `$FF9F` = 4 written around the moment the GIME takes it, one cycle later on each line | About 11 lines shifted by 16 pixels, then normal | 13 lines shifted, then 7 normal |
| 4 COLOR MODE | `$FF99` from 16 to 4 colours inside the line, two cycles later on each line | Straight diagonal | Same |
| 5 TIMER | Timer = 2, clocked by HS, reloading by itself; white line when the flag is seen | One line in 4 | One line in 3 |
| 6 CPU SPEED | `$FFD8`, then 0 to 7 slow `NOP`, then `$FFD9`, then white | 8 steps, 4 fast cycles each | Same |
| 7 WIDTH | `$FF99` from 160 to 128 bytes per row inside the line | Pixels doubled after the write; the next rows start at shifted addresses | Same |

The measurements behind each band are in the [main note](../../README.md): sections 1 (timer), 4 and 5 (video registers and row width), 7 (CPU speed) and 12 (sparkle dots).

The 1986 count in band 3 comes from an angled photo and may be off by one line.

A test like this can be passed by adjusting an emulator to this one picture. The rules in the note are the better target.

## Files

- `GIMETORT.DSK`: the disk that was run on the real machines.
- `gimetort.asm`: the complete source. `lwasm --6809 --decb -o GIMETORT.BIN gimetort.asm` gives the same program as the disk.
- `mktort.py`: writes `gimetort.asm`, from `gimetort_head.asm`, `gimetort_tail.asm`, the picture and the code of each line. `mkdsk.py` makes the disk image.
