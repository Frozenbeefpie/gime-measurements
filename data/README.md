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

`blink_films.txt` (December 23, 2026): when blinking text changes in films of both machines, for three timer values.

How to read a line such as `Z001 F0 -56 Z0 -97:#180`:

- `F` or `S`: fast (1.79 MHz) or slow (0.89 MHz) CPU, followed by the timer value.
- `-56`: when the write happens, in CPU cycles from the HS edge.
- `Z0`: which variant of the write is tested.
- `-97:`: first read position. Then come runs of results: `#` = flag seen, `.` = flag not seen, each with its count.

The 1987 files also say "GIME 1986 TIMER" in the title. That is the program's name, not the machine.

## Interrupts (`interrupts/`), November 17, 2026

| File | Content |
|---|---|
| `M18` | VBORD level by line (`V1`, `V2`) and HBORD level by cycle (`H1`, `H2`; the flag is read 5 cycles after enabling, so HBORD looks 5 cycles too long). The first part is a table of instruction timings. |
| `M20` | Uses the field sync interrupt of the PIA. Is an interrupt lost when `$FF02` is read close to the edge? 1 = taken, 0 = lost |
| `M21` | Same interrupt. `X`: number of instructions run before the interrupt is taken, for each edge position. Taken at the first instruction end at least 2 cycles after the edge. |

`GIMEHB` (December 25, 2026): HBORD and the position of HS in 41 modes. Each line gives `$FF90`, `$FF98`, `$FF99`; the time from HS to FS in cycles, with a fixed code offset of 49; then two sweeps. `A` reads the flag 5 cycles after HBORD is enabled, `B` 15 cycles after. The digit is the reading at position 0, and the two numbers are the positions where it changes to 1 and back to 0. Real length = length of `A` - 5 = length of `B` - 15. The list is run twice, and both runs are identical on both machines.

`EI2` (December 23, 2026): serial interrupt with the serial output wired to the input (`B92` = `$FF92`, `B93` = `$FF93`). First digit: `$FF22` bit 0 with the output bit at 1. Then eight reads of the flag: two after enabling with the line at 1, two after 1 to 0, two after 0 to 1, one after 1 to 0, one after 0 to 1. Last group: line at 0, then two reads after enabling. The `COUNTS` line, in one file only, is a check of the wire before the test.

`M20` and `M21` are byte-for-byte identical on the two revisions. They were run separately on each machine.

## Frame and line (`frame/`), November 5-7, 2026

| File | Content |
|---|---|
| `M1_V0.6` | General survey. `T049`: sync edges and timer flags over ten frames |
| `M2` | Phase between sync signals. `K` includes a fixed code offset, so only compare one machine with the other |
| `M7` | `L` = lines per frame, `V` = line where VBORD is seen, for each mode |

## Row step (`row-step/`), December 16-18, 2026

Row start addresses read from photos of a real 1986 (`pis_*`, `pil_*`) and a real 1987 (`pis87_*`, `pil87_*`). `S` is the address of each row, modulo 2048 bytes. The other columns are quality figures of the photo decoder. The top rows are read poorly, so the comparison uses rows 57 to 89. The 1987 photos have more misread rows, which cancel out on the next row, so the script checks lasting shifts there. Run `python rowstep.py` to repeat both comparisons.

The screens for 160/128, 160/32 and 80/64 bytes of that series are not included: their photos decode less reliably. The pulse series below covers those pairs.

**Width pulses, December 23, 2026.** `pul_1` to `pul_19`: row addresses read from photos of the 1986. `latch_1987.txt`: the row where each 1987 screen takes the pulse. After a pulse late in the line (about turn 26 and later) the decoder can slip by one row, so use the step after each turn, not the absolute address. The first line of each file gives the two `$FF99` values. `?` marks a doubtful row. Run `python rowpulse.py`.

## General survey (`survey/`), December 23, 2026

`GIMETX` and `GIMETY`, one run per machine each. `GIMETY` repeats part `A` in 14 modes.

| Lines | Content |
|---|---|
| `A` | `$FF90`, `$FF98`, `$FF99`; HS per frame (minimum; then maximum and, in hexadecimal, how many of 64 frames had it; the extra line is the first frame counted); first picture line, first border line; then picture start, picture end and FS in cycles after HS, three searches each. Those cycles include a fixed code offset. |
| `B` | Serial interrupt while the serial output is switched, no cable. Never set. See `EI2` in `interrupts/` for the test with a wire |
| `C` | Timer value, `$FF91`, number of flags seen in 8192 readings. `C0` = writing 0, one trial per order, not conclusive |
| `C0` in `GIMETY` | 0 written to the running 279 ns timer at 16 times. Pairs: flag at once, then flags in the next 0.1 s. First group `$FF95` then `$FF94`, second group the reverse |
| `D` | Interrupts taken with the output off, on, off, on |
| `E` | Loops per frame after reading `$FFD8`, writing `$FFD9`, and so on |
| `F` | Plain reads. `FFF` lines go from address +16 down to +1 |
| `G` | Speed switch, against HBORD and the 279 ns timer |

## Lines per field changed inside the frame (`frame/LPF_midframe_*`), December 23, 2026

One line per case, in the order of the table of section 13, for two frames in a row: first picture line `TO` first border line.

## Speed switch (`speed/`), December 14, 2026

`M33`: the CPU wakes on HS, runs a sequence, waits `d` cycles and looks for HBORD. `RA` and `RB` are the first `d` where it is seen, in two passes. `D8` = write `$FFD8`, `D9` = write `$FFD9`, `N` = NOP, `B` = BRN, which delays the sequence by an odd number of cycles. Compare `V00` with the other lines, modulo 114.

## Memory mapping (`memory/`), December 12, 2026

`M26`: `R00` = register reads. `M01` to `M04` = is the new page used by the next instruction (`Y`), slow and fast. `M08` = block numbers after a write, showing the 128K wrap. `M10` = loops per frame after each speed register (999 = slow, 1998 = fast).

`open_bus.txt` (December 24, 2026): `$FF80` read in two ways, with three setups of the cartridge slot. The `R00` line of `M26` shows the same leftover values, so its `00` on the 1986 is not a register value.

## Keyboard (`keyboard/`), December 11, 2026

`M23`: value of `$FF92` (`02` = keyboard flag). `K04` = key still held one frame later. `K06` = first reads after a column change, at low (`L`) and high (`R`) speed. `K07`, `K08` = number of IRQ and FIRQ taken while a key is held.

## Composite output (`composite/`), December 22, 2026

Oscilloscope screens, 1X probe, 20 MHz limit. `staircase` = palette 0, 16, 32, 48 across the line; `sync` = horizontal sync. The levels in the note come from the traces, not from the scope's automatic figures.

`white` (December 26, 2026): picture and border all white. `1987_rgb_pin_a`, `_b`, `_c`: the three colour pins of the RGB connector, in no particular order. `1987_rgb_vsync`: its vertical sync, 16.75 ms = 263 lines.

## Side borders (`overscan/`), December 26, 2026

Reports of `GIMEOVR`. The first parts list the positions ("phases") where a frame with 8 pulses doesn't have 263 lines, for pulses of 4 and 8 cycles. The tables then give the frame length against the number of lines with a pulse. In the 1986 file the number in brackets is the raw count, in turns of 20 cycles, and `NOT MORE THAN` means that the frame ended before the last pulse, so its length is not known. In the 1987 file `RANGE-1 -1` means that no position changed the frame.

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
| `semigraphics_halves_1986_1987` | Semigraphics blocks in 32-column text for nine values of `$FF9C`, enlarged (November 16; `$01`, `$0C`, `$0D` and `$0E`: December 11) |
| `lines_per_field_1986_1987` | Lines per field changed inside the frame (December 23) |
| `ff99_bit4_1986_1987` | `$FF99` bit 4 in CoCo 1/2 modes. The lower part is memory after the page (December 23) |
| `sam_v_colours_1986_1987` | GM 0 to 7 with SAM V = 6 and 7 (December 23) |
| `ff9c_all_values_1986_1987` | `$FF9C` = 0 to 15 in CoCo 1/2 graphics (December 23) |
| `palette_marks_1986_1987` | Palette accesses at 0.89 MHz, one cycle later every 6 lines: read, write of the same value, writes of two colours in turn (December 23) |
| `width_pulse_1986_1987` | 160 bytes per row, 80 for 4 cycles, one cycle later on each turn (December 23) |
| `width_pulse_visible_1986` | 64 bytes per row with pulses to 40; 80 bytes per row with later pulses to 40 (December 23) |
| `composite_bits_1986_1987` | Composite TV, `$FF98` = `$80`, `$A0`, `$90`. Palette: 16 colours per row, 0 to 63. 640 pixels in 2 colours, bytes from top to bottom: `FF AA 55 CC 66 33 99 00` (December 23) |
| `underline_1987` | Underlined text with `$FF98` bits 2-0 = 4, 5 and 6 (December 23) |
| `overscan_1987` | Test card, normal and with the side borders open (December 26) |
| `overscan_1986` | Open lines and moved lines on a 1986 (December 26) |
| `pmode4_bit4_1986_1987` | `GIMEP4`: PMODE 4, then with `$FF99` bit 4 set (December 25) |
