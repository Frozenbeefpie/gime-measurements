# Evidence files

(C) 2026 Luc Dion, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)

These are the reports as the test programs wrote them on real CoCo 3s, one file per revision. Only the line endings were changed. The programs print some words in French.

## Timer (`timer/`), November 5-6, 2026

| File | Content |
|---|---|
| `M5_V0.5` (1986 only) | Restart position against HS, for several values of N |
| `M5_V0.6` | Exact threshold; `$FF95` alone; `STD $FF94` |
| `M5_V0.7`, `M5_V0.8` | Restarting a running timer; 279 ns clock; write order |
| `M5_V0.9`, `M5_V0.10` | Writing zero to a running timer |

How to read a line such as `Z001 F0 -56 Z0 -97:#180`:

- `F` or `S`: fast (1.79 MHz) or slow (0.89 MHz) CPU, followed by the timer value.
- `-56`: when the write happens, in CPU cycles from the HS edge.
- `Z0`: which variant of the write is tested.
- `-97:`: first read position. Then come runs of results: `#` = flag seen, `.` = flag not seen, each with its count.

The 1987 files also say "GIME 1986 TIMER" in the title. That is the program's name, not the machine.

## Interrupts (`interrupts/`), November 17, 2026

| File | Content |
|---|---|
| `M18` | VBORD level by line (`V1`, `V2`) and HBORD level by cycle (`H1`, `H2`). The first part is a table of instruction timings. |
| `M20` | Uses the field sync interrupt of the PIA. Is an interrupt lost when `$FF02` is read close to the edge? 1 = taken, 0 = lost |
| `M21` | Same interrupt. `X`: number of instructions run before the interrupt is taken, for each edge position. Taken at the first instruction end at least 2 cycles after the edge. |

`M20` and `M21` are byte-for-byte identical on the two revisions. They were run separately on each machine.

## Frame and line (`frame/`), November 5-7, 2026

| File | Content |
|---|---|
| `M1_V0.6` | General survey. `T049`: sync edges and timer flags over ten frames |
| `M2` | Phase between sync signals. `K` includes a fixed code offset, so only compare one machine with the other |
| `M7` | `L` = lines per frame, `V` = line where VBORD is seen, for each mode |

## Row step (`row-step/`), December 16-18, 2026

Row start addresses read from photos of a real 1986 (`pis_*`, `pil_*`) and a real 1987 (`pis87_*`, `pil87_*`). `S` is the address of each row, modulo 2048 bytes. The other columns are quality figures of the photo decoder. The top rows are read poorly, so the comparison uses rows 57 to 89. The 1987 photos have more misread rows, which cancel out on the next row, so the script checks lasting shifts there. Run `python rowstep.py` to repeat both comparisons.

The screens for 160/128, 160/32 and 80/64 bytes are not included: their photos decode less reliably, and the model does not explain them.

## Lines per field changed inside the frame (`frame/LPF_midframe_*`), December 23, 2026

One line per case, in the order of the table of section 13, for two frames in a row: first picture line `TO` first border line.

## Speed switch (`speed/`), December 14, 2026

`M33`: the CPU wakes on HS, runs a sequence, waits `d` cycles and looks for HBORD. `RA` and `RB` are the first `d` where it is seen, in two passes. `D8` = write `$FFD8`, `D9` = write `$FFD9`, `N` = NOP, `B` = BRN, which delays the sequence by an odd number of cycles. Compare `V00` with the other lines, modulo 114.

## Memory mapping (`memory/`), December 12, 2026

`M26`: `R00` = register reads. `M01` to `M04` = is the new page used by the next instruction (`Y`), slow and fast. `M08` = block numbers after a write, showing the 128K wrap. `M10` = loops per frame after each speed register (999 = slow, 1998 = fast).

## Keyboard (`keyboard/`), December 11, 2026

`M23`: value of `$FF92` (`02` = keyboard flag). `K04` = key still held one frame later. `K06` = first reads after a column change, at low (`L`) and high (`R`) speed. `K07`, `K08` = number of IRQ and FIRQ taken while a key is held.

## Composite output (`composite/`), December 22, 2026

Oscilloscope screens, 1X probe, 20 MHz limit. `staircase` = palette 0, 16, 32, 48 across the line; `sync` = horizontal sync. The levels in the note come from the traces, not from the scope's automatic figures.

## Photos (`../photos/`)

Resized, without camera metadata.

| File | Content |
|---|---|
| `ff9d_*` | Start address written at a given time after FS (November 15) |
| `row20_1987_1986` | 20-byte rows: each row starts 16 bytes after the last (November 8) |
| `lpf10_1987_spacetime` | Lines per field = 10: one screen column from each video frame, side by side. The picture scrolls through all of RAM and repeats (November 8) |
| `row40_cres11_*` | 40-byte rows, with colour depth 11 in the middle (December 22) |
| `gimetort_*` | Seven timing tests on one screen (December 14) |
| `row32_1986_1987` | 32-byte rows starting 24 bytes into the screen (December 22) |
| `ff9e_text32_1986_1987` | `$FF9E` in 32-column text (December 22) |
| `text_border_1986_1987` | Border colour in 32-column text (December 11) |
| `ff9c_vdg_graphics_1986_1987` | `$FF9C` in CoCo 1/2 graphics (December 11) |
| `ff9c_text32_1986_1987` | `$FF9C` in 32-column text (November 16) |
| `lines_per_field_1986_1987` | Lines per field changed inside the frame (December 23) |
| `ff99_bit4_1986_1987` | `$FF99` bit 4 in CoCo 1/2 modes. The lower part is memory after the page (December 23) |
| `sam_v_colours_1986_1987` | GM 0 to 7 with SAM V = 6 and 7 (December 23) |
| `ff9c_all_values_1986_1987` | `$FF9C` = 0 to 15 in CoCo 1/2 graphics (December 23) |
| `palette_marks_1986_1987` | Palette accesses at 0.89 MHz, one cycle later every 6 lines: read, write of the same value, writes of two colours in turn (December 23) |
