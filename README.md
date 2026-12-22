# Tandy GIME (TCC1014) timing, measured on working 1986 and 1987 chips

**Luc Dion** - version 1.0, December 22, 2026 - (C) 2026 Luc Dion - DOI: [10.5281/zenodo.25545155](https://doi.org/10.5281/zenodo.25545155)

Since November 4, 2026, I have been measuring the CoCo 3's GIME from the outside: I run test programs on working machines and record what the chip does. The goal is a model of both revisions, 1986 and 1987, accurate enough for an emulator or an FPGA. This note gives the rules that are solid today. It also compares them with the logic now being read from the 1986 die by the [gime-die](https://github.com/brazilofmux/gime-die) project.

The two approaches complete each other. A die shows why a chip behaves as it does. Measurements show when things happen, and they work on both revisions.

## Main results

- **The two revisions latch the screen start address at different times.** The 1987 chip takes `$FF9D` about 4 lines after field sync. The 1986 chip waits for the first active line, up to 39 lines later at 60 Hz.
- **The timer is now described beyond the known "+2 / +1" rule:** pending reloads, write order, writing zero, and restarts close to horizontal sync.
- **The moment the CPU takes an interrupt is known to the cycle,** and is the same on both machines.
- **The 1986 chip has a row-step fault** when `$FF99` changes late in a line. The 1987 chip doesn't have it. The adder read from the die explains most of it.
- **Several readings of the 1986 die agree with measurements on real chips,** some made weeks earlier.

The raw reports and a few photos are in this repository: see [`data/README.md`](data/README.md).

## Method

- **Machines:** two 512K CoCo 3s with a 1987 GIME and two 128K CoCo 3s with a 1986 GIME, all with a 6809. Not every test was repeated on all four.
- **Timing tests** sweep a register access one CPU cycle at a time against a known edge, and report as text. In the phase tests, every edge was sharp: 0 of 16 tries on one cycle, 16 of 16 on the next.
- **Video tests** draw a known pattern, then change a register at a controlled time. I read the result from photos of an RGB monitor (CM-8).
- **Units:** a "cycle" is a fast CPU cycle (1.79 MHz) unless stated. A line is 114 cycles. "FS" and "HS" are the falling edges of field and horizontal sync as the PIA sees them.
- Analysis and writing were done with the help of Claude (Anthropic).

## 1. Timer (`$FF94` / `$FF95`)

Already known: the timer counts N+2 on a 1986 GIME and N+1 on a 1987, it starts on a write to `$FF94`, and writing `$FF95` alone doesn't restart it (John Kowalski). Writing zero raises an interrupt at once instead of simply stopping the timer (Tim Lindner). My measurements confirm the periods: with N = 1, ten frames gave 1316 interrupts on the 1987 and 878 on the 1986.

One mechanism explains the difference. The counter can have a **reload pending**, and a pending reload uses up one clock.

| Event | 1986 | 1987 |
|---|---|---|
| Counter expires | Flag set, reload stays pending: period N+2 | Flag set, reload at once: period N+1 |
| Write to `$FF94` while a reload is pending | Reload stays pending | Pending reload is cancelled |
| `$FF95` then `$FF94`, normal case | First expiry after N+2 | First expiry after N+1 |
| Same, but an HS edge falls between the two writes | First expiry after N+1 | N+1 |
| `STD $FF94` (high byte first), timer stopped | N+2 | N+2 |
| Write 0 to a running timer, 0.89 MHz | Flag at the next HS | Flag at once |
| Write 0 to a running timer, 1.79 MHz | Flag at the next HS | Flag at once if written 0 to 8 cycles after HS, otherwise at the next HS |

The table is for the HS clock (`$FF91` bit 5 = 0). Changing that bit doesn't restart the timer.

## 2. Interrupts

These rules are the same on both revisions:

- A flag is set by the **rising edge of (source level AND enable bit)**. Enabling VBORD while its level is already active therefore sets the flag immediately.
- VBORD is a level, not a pulse. In a 192-line, 60 Hz screen it is active from line 235 after FS to line 42 of the next frame.
- HBORD is active for 55 of the 114 cycles of each line.
- Reading `$FF92` or `$FF93` returns the flags and clears them. Writing to them keeps flags already set.
- The 6809 takes an interrupt at the end of the first instruction that finishes **at least 2 cycles after the edge**. `SYNC` wakes 4 cycles after it.

The last rule describes the 6809 more than the GIME. I measured it with the field sync interrupt, which goes through the PIA, and swept it cycle by cycle at both speeds. The 1986 and 1987 reports are byte-for-byte identical.

## 3. Frame and line

- A frame is **263 lines** at 60 Hz and 314 at 50 Hz. The 1987 sometimes gives 313 at 50 Hz. FS stays low for 4 lines.
- FS falls 11 cycles later within the line on the 1986 than on the 1987 (measured in 32-column text).
- VBORD arrives this many lines after FS, on both revisions:

| Lines per field (`$FF99` bits 6-5) | 60 Hz | 50 Hz |
|---|---|---|
| 192 (00) | 235 | 262 |
| "200" (01) | 240 | 267 |
| undefined (10) | never | never |
| 225 (11) | 251 | 278 |

## 4. When the video registers take effect

| Register | 1986 | 1987 |
|---|---|---|
| `$FF9D` start address | First active line (FS + 26 to 43 lines at 60 Hz, depending on the mode) | FS + 450 to 465 cycles, about 4 lines, in every mode |
| `$FF9C` vertical scroll | First active line | First active line |
| `$FF9F` horizontal offset | Once per line, about 3 cycles before the first visible pixel | Same |
| Palette, `$FF9A` border | At once, to the pixel | Same |
| `$FF98` / `$FF99` colour depth, text/graphics, row width | Within the current line | Same |

On the 1987, the start address and the vertical scroll are therefore taken about 22 to 39 lines apart at 60 Hz. A program that writes both in between gets one in this frame and the other in the next.

Each video byte is read again on every line, within about one cycle of being displayed.

![Start address written 480 cycles after FS: the 1986 shows the new page (blue)](photos/ff9d_480cycles_1986.jpg)
![Same write on a 1987: the old page (red) stays for this frame](photos/ff9d_480cycles_1987.jpg)

*`$FF9D` written 480 cycles after FS, to switch from a red page to a blue one. The 1986 (first photo) still takes it. The 1987 (second photo) has already latched the old address. Written at 435 cycles, the 1987 [takes it too](photos/ff9d_435cycles_1987.jpg).*

## 5. Changing the row width late in a line

The 1987 chip decides the length of the next row step at **one point** in each line. On 20 screens photographed on a real 1987, only writes that landed on that point changed the row step: 112 of 113 writes fit this rule, and the exception looks like misread rows. The 1986 chip has a **zone** of 20 to 28 cycles in which each change can move the start of the next row, by amounts such as -64, +192, -80 or +176 bytes.

The row-step adder published by gime-die explains these numbers. Each address bit A3-A8 has its own clock. If a write to `$FF99` cancels a bit's pending change, that bit toggles once too often. I simulated the published equations and compared them with row addresses read from photos of a real 1986:

| Row width changes (bytes) | Rows after a write that match | All rows |
|---|---|---|
| 128 / 64, both directions | 71 of 72 | 263 of 264 |
| 160 to 80 or 40, and back | 81 of 83 | 455 of 462 |
| 80 to 160, and back | 16 of 17 | 65 of 66 |
| 80 to 40, and back | 7 of 17 | 56 of 66 |

The first column is the real test, because rows with no write before them match trivially. The zone's limits were fitted to these photos. As a check on the wide modes, I fitted them on 4 screens only and predicted 12 others: 57 of 60 rows after a write matched. The mismatches in the first three lines look like photo-reading errors. You can rerun the comparison with [`rowstep.py`](data/row-step/rowstep.py).

The equations are gime-die's; the measurements, the zone's timing and the comparison are mine. Changes between 80 and 40 bytes, as the table shows, and changes between the 5/4 and plain widths (such as 160 to 128) are **not explained yet**.

## 6. Agreement with the 1986 die

"Die" is what gime-die had published on December 22, 2026. "Measured" gives the date of my real-machine results.

| Behaviour | Die (1986) | Measured (1986 and 1987, unless noted) |
|---|---|---|
| 20-byte rows (HRES 001) | Step by 16 bytes; prediction, untested | Same. November 8 |
| Lines per field = 10 | Picture or border stays latched; prediction, untested | Same, and the address counter runs freely through all of RAM. November 8 |
| Last picture lines | 233, 238, 249 (60 Hz); 260, 265, 276 (50 Hz) | VBORD exactly 2 lines after each. November 7 |
| Colour depth 11 | Always palette 0; untested | Same. December 22 |
| 40-byte rows (HRES 011) | One row in 32 leads 256 bytes too low; untested | Seen on the 1986, absent on the 1987. December 22 |

![40-byte rows on a 1986: the pattern breaks partway down](photos/row40_cres11_1986.jpg)
![40-byte rows on a 1987: regular pattern](photos/row40_cres11_1987.jpg)

*40-byte rows, 1986 then 1987. The number "04" shows up twice on the 1986 because the row address falls back. The plain band in the middle is colour depth 11, which shows palette 0 only.*

The effect of lines-per-field 10 was described long ago by John Kowalski, who called it "zero/infinite lines". What I add is the free-running address: on a 512K machine with 16 bytes per line, the picture repeats every 2.09 s (2.08 s calculated).

**One possible disagreement:** in the die reading, the frame ends at line 261 (60 Hz) or 312 (50 Hz). As I read it, counting line 0, that makes 262 and 313 lines. I measure 263 and 314.

Two of my test programs, GIMETST1 and GIMETORT, were shared with a limited audience in December 2026, and I showed demos on Facebook and YouTube. Of the five behaviours in the table above, they touch only one: GIMETST1 shows the VBORD delay in 225-line mode. The other four are not in either program.

## What is not settled

- The two unexplained row-width cases of section 5.
- The exact shape of the dots left by palette writes in the visible line. The effect itself is known (Kowalski); I see it on both revisions.
- `$FF9C` in CoCo 1/2 graphics modes, which differs between 1986 and 1987.
- Frame timing at 50 Hz to the cycle, the serial interrupt (EI2), and behaviour with a 6309.

I searched public references for earlier work, but not exhaustively. If something here was published before, please tell me and I will credit it.

## Credits

- **John Kowalski (Sock Master)**, [GIME register reference](https://www.cococommunity.net/socks-gime-register-reference/): timer offsets, lines-per-field 10, palette glitches and much more.
- **Tim Lindner**, [GIME timer tests](https://tlindner.macmess.org/?p=762): writing zero to the timer.
- **Craig Allsop**: the CT3 video and sync tests, which I also ran on both revisions. They showed that writing to `$FF92` keeps flags already set.
- **The gime-die project**: the 1986 logic. Its die images are the work of Sean Riddle, Erik Gavriluk and Roger Taylor.

## License

(C) 2026 Luc Dion. The text, data, photos and script in this repository are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). You may share and adapt them, including commercially, if you credit **Luc Dion**, link to the license and say what you changed. Full text: [`LICENSE`](LICENSE).

The equations translated from gime-die keep their own MIT License: see [`THIRD_PARTY.md`](THIRD_PARTY.md).

Suggested credit: *Luc Dion, "Tandy GIME (TCC1014) timing, measured on working 1986 and 1987 chips", version 1.0, 2026, https://doi.org/10.5281/zenodo.25545155, CC BY 4.0.*
