# Tandy GIME (TCC1014) timing, measured on working 1986 and 1987 chips

**Luc Dion** - version 1.8, January 1, 2027 - (C) 2026 Luc Dion - DOI (all versions): [10.5281/zenodo.25545154](https://doi.org/10.5281/zenodo.25545154)

Since November 4, 2026, I have been measuring the CoCo 3's GIME from the outside: I run test programs on working machines and record what the chip does. The goal is a model of both revisions, 1986 and 1987, accurate enough for an emulator or an FPGA. This note gives the rules that are solid today. It also compares them with the logic now being read from the 1986 die by the [gime-die](https://github.com/brazilofmux/gime-die) project.

The two approaches complete each other. A die shows why a chip behaves as it does. Measurements show when things happen, and they work on both revisions.

## Main results

- **The two revisions latch the screen start address at different times.** The 1987 chip takes `$FF9D` about 4 lines after field sync. The 1986 chip waits for the first active line, up to 39 lines later at 60 Hz.
- **The timer is now described beyond the known "+2 / +1" rule:** pending reloads, write order, writing zero, and restarts close to horizontal sync.
- **The moment the CPU takes an interrupt is known to the cycle,** and is the same on both machines.
- **The 1986 chip has a row-step fault** when `$FF99` changes late in a line. The 1987 chip doesn't have it. The adder read from the die explains it when one of the three width bits changes, and one extra rule covers most of the other cases.
- **Several readings of the 1986 die agree with measurements on real chips,** some made weeks earlier.
- **Two row-address faults, one per chip.** The 1986 loses a carry in 40-byte rows; the 1987 adds a false one in 32-byte rows. Both were predicted from the die and seen on real machines.
- Composite video levels and sync width of both chips, the cost of a CPU speed switch, the keyboard interrupt, and `$FF9C` / `$FF9E` in CoCo 1/2 modes.
- **A palette mark lasts one full CPU cycle on the 1986 and about 3/4 of a cycle on the 1987** (section 12). The gime-die project has since found why in the gates of both chips.
- **The picture can start and end on lines the documented settings don't offer**, by changing the lines-per-field bits inside the frame. Both chips do the same (section 13).

- **A picture can cover both side borders**, by changing the width on every line. On a 1987 it is stable and straight. On a 1986 the frame gets longer instead, but a similar change moves chosen lines 128 dots to the right (section 15).

The raw reports and a few photos are in this repository: see [`data/README.md`](data/README.md).

**Changes in version 1.8:**

- New program: [`GIMESCAN`](programs/gimescan/README.md) 0.8.1 compares an emulator, an FPGA core or a real machine with my real 1986 and 1987, and lists every value that differs.
- **Correction:** a frame has 314 lines at 50 Hz on both chips. The 313 given before for the 1987 was a counting error of my test program.
- Section 15: the dots missing at the right edge of the open 1987 picture are there, hidden behind the frame of my monitor.
- Section 9, **correction:** in 32-column text with `$FF99` bit 4 set, the letters are complete, at half width.
- A short history of these tests is now published separately: [project history](https://doi.org/10.5281/zenodo.25697792).

**Changes in version 1.7:**

- Section 15 is new: pictures in the side borders, on both chips, with the test program [`GIMEOVR`](programs/gimeovr/README.md).
- Section 11: length of a white line, on composite and RGB.
- Section 9, **two corrections** in CoCo 1/2 graphics: the colours for GM = 2, 4 and 6 with SAM V = 7, and what PMODE 4 shows when `$FF99` bit 4 is set.

**Changes in version 1.6:**

- Section 2, **correction:** HBORD is active for 50 cycles, not 55, and for 34 in the wide modes.
- Section 3: position of HS in all 32 graphics settings. It follows the width of the dots.
- Section 3: the same thing seen on the screen, with a border change.

**Changes in version 1.5:**

- Section 7, **correction:** unused registers do not reliably read `$00` on a 1986.
- Section 9: which half of a semigraphics block is shown, for nine values of `$FF9C`, on both chips.
- Section 1: gime-die has read the 1987 timer.

**Changes in version 1.4:**

- Section 2: the serial interrupt (EI2), on both chips.
- Section 1: text blink follows the timer.
- Section 11: what `$FF98` bits 5 and 4 do on a composite TV.
- Section 14: the underline row for every setting on a 1987.
- Section 5: the rule for 80 to 40 bytes against the gates of the 1986, and one of their predictions tested.
- The test program GIMETORT, with its source and the photos of real machines to compare with: see [`programs/gimetort`](programs/gimetort/README.md).

**Changes in version 1.3:**

- Section 5: short width pulses, 19 screens on each chip. The mixed pairs that version 1.2 left unexplained follow the adder, and one rule covers most changes between 80 and 40 bytes.
- Section 12: why the marks differ, and where the extra quarter cycle is.
- Section 4: the last write taken, to the cycle, for `$FF9D` and `$FF9C`.
- Section 3: position of HS against the picture, in 14 modes. Smaller additions to sections 1, 2 and 7.

**Changes in version 1.2:** sections 12, 13 and 14 are new. Section 9 now covers all 16 values of `$FF9C` in graphics, SAM V = 7, colour depth and `$FF99` bit 4.

**Changes in version 1.1:** sections 7 to 11 are new. Three points are corrected: the timer table (section 1), the remark on the frame length (section 6), and `$FF9C` in CoCo 1/2 graphics, which does **not** differ between the two chips (section 9).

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
| `$FF95` then `$FF94`, timer stopped | First expiry after N+2 | First expiry after N+1 |
| `$FF94` alone, timer running, no reload pending | First expiry after N+1, then N+2 | N+1 |
| `$FF95` alone, timer stopped at 0 | Starts the timer: first expiry after N+2 | Starts the timer: first expiry after N+2 |
| Same, but an HS edge falls between the two writes | First expiry after N+1 | N+1 |
| `STD $FF94` (high byte first), timer stopped | N+2 | N+2 |
| Write 0 to a running timer, 0.89 MHz | Flag at the next HS | Flag at once |
| Write 0 to a running timer, 1.79 MHz | Flag at the next HS | Flag at once if written 0 to 8 cycles after HS, otherwise at the next HS |

The table is for the HS clock (`$FF91` bit 5 = 0). Changing that bit doesn't restart the timer.

The periods are also N+2 and N+1 with the 279 ns clock (tested with N = 100). Bits 7-4 of `$FF94` are ignored.

Writing 0 to a running timer with the 279 ns clock depends on the write order. On both chips, `$FF95` then `$FF94` sets the flag at once and stops the timer. `$FF94` then `$FF95` gives no flag at once but one later: the first write restarts the count with the old low byte, and that count runs out once. Same result at 16 write times one cycle apart.

**Against the gates of the 1987 (new in 1.5).** gime-die has since read the timer of the 1987. The counter reloads on the same clock edge that sets the flag, hence N+1; the 1986 takes one clock more. While `$FF94` is being written, the 1987 timer runs on its fast clock. That explains the last two rows of the table for that chip.

**Text blink.** Blinking text (attribute bit 7) changes at every **second** expiry of the timer, on both chips. I filmed it at 59.94 frames per second with three timer values:

| Timer | Frames between changes, 1986 | 1987 | Two timer periods |
|---|---|---|---|
| `$0FFF` (as BASIC leaves it) | 31.3 | 30.8 | 31.3 |
| `$07FF` | 15.7 | 15.5 | 15.6 |
| `$03FF` | 7.8 | 7.8 | 7.8 |

I first measured this on the 1987; gime-die then read the same rule in the gates of the 1986. The frame numbers are in [`blink_films.txt`](data/timer/blink_films.txt).

## 2. Interrupts

These rules are the same on both revisions:

- A flag is set by the **rising edge of (source level AND enable bit)**. Enabling VBORD while its level is already active therefore sets the flag immediately.
- VBORD is a level, not a pulse. In a 192-line, 60 Hz screen it is active from line 235 after FS to line 42 of the next frame.
- HBORD is a level too. It is active for part of each 114-cycle line, and the length depends on the mode:

| Mode | Active for | Starts after HS, 1986 | 1987 |
|---|---|---|---|
| 256/512 dots, 32/64 columns, CoCo 1/2 text | **50 cycles** | 95 | 94 |
| 320/640 dots, 40/80 columns | **34 cycles** | 103 | 102 |

**Correction:** versions 1.0 to 1.5 said 55 cycles. My test program enabled HBORD and read the flag 5 cycles later, which made the level look 5 cycles longer. The new test reads after 5 and after 15 cycles, in 41 modes ([1986](data/interrupts/GIMEHB_1986.txt), [1987](data/interrupts/GIMEHB_1987.txt)). In 32 columns the flag is seen at 55 and 65 positions, so the level lasts 50. In the wide modes it is 39 and 49, so 34. With wide dots the count can be one higher. I found the error by comparing with the simulation of both chips published by gime-die, which gives 50 and 34 as well.

- The serial interrupt (EI2) follows `$FF22` bit 0, the serial input. The flag is set when that bit goes from 0 to 1, or when EI2 is enabled while the bit is already 1. Going from 1 to 0 does nothing. Measured with the serial output wired to the input.
- Reading `$FF92` or `$FF93` returns the flags and clears them. Writing to them keeps flags already set.
- Turning off the IRQ or FIRQ output (`$FF90` bits 5 and 4) keeps a flag that is already set. The interrupt is taken as soon as the output is turned on again.
- The 6809 takes an interrupt at the end of the first instruction that finishes **at least 2 cycles after the edge**. `SYNC` wakes 4 cycles after it.

The last rule describes the 6809 more than the GIME. I measured it with the field sync interrupt, which goes through the PIA, and swept it cycle by cycle at both speeds. The 1986 and 1987 reports are byte-for-byte identical.

## 3. Frame and line

- A frame is **263 lines** at 60 Hz and 314 at 50 Hz, on both chips. Versions 1.0 to 1.7 said that the 1987 sometimes gives 313: that was a counting error of my test program, which could miss the last line. It is still visible in the raw report [`M7_1987.txt`](data/frame/M7_1987.txt). FS stays low for 4 lines.
- **HS moves with the mode.** This is the time from HS to the start of the picture (VBORD), in cycles, as read by a fixed probe:

| Mode | 1986 | 1987 |
|---|---|---|
| 320 or 640 dots, 40 or 80 columns | 56 | 53 |
| Same width, 160 / 80 dots in 16 colours | 55 / 54 | 52 / 51 |
| 256 dots, 32 or 64 columns, CoCo 1/2 text | 64 | 53 |
| Same width, 128 / 64 dots in 16 colours | 63 / 62 | 52 / 51 |

The coarse 16-colour modes move it by 1 or 2 cycles on both chips. The 8-cycle step in the narrow modes is only on the 1986. Daniel Spears had already published the change by mode on a 1987, in steps of 140 ns, with FS and VBORD fixed ([gime-data](https://github.com/coco-workshop/gime-data)).

**The rule is the width of the dots (new in 1.6).** I measured all 32 graphics settings on both chips. The number of colours doesn't matter by itself:

| Dot width, compared with a 640-dot mode | HS comes later by | `$FF99` bits 4-0, with `$FF98` = `$80` |
|---|---|---|
| 1 or 2 | 0 | `$08` `$0C` `$10` `$11` `$14` `$15` `$19`-`$1B` `$1D`-`$1F` |
| 4 | 1 cycle | `$00` `$04` `$09` `$0D` `$12` `$13` `$16` `$17` |
| 8 or more | 2 cycles, never more | `$01`-`$03` `$05`-`$07` `$0A` `$0B` `$0E` `$0F` |
| Impossible settings (1024 or 1280 dots) | 2 cycles | `$18` `$1C` |

Colour depth 11 counts as 16 colours. These are whole cycles, as my test program reads them. gime-die gives the cause: HS goes through two flip-flops that run on the dot clock. Their simulation of the two chips agrees with my reports in all 32 settings and in CoCo 1/2 text.

**Seen on the screen.** When a program changes the border at a fixed time after a sync edge, the change moves against the picture with the dot width. gime-die predicted it, and I measured it on photos of a 1987 on December 24 (`GIMEDOT` program). Distances are in dots of a 640-dot mode, from the 4-colour 640-dot mode `$15`:

| `$FF99` | `$14` | `$04` | `$05` |
|---|---|---|---|
| Predicted | +2 | -4 | -12 |
| Measured, 1987 | +1.3 | -4.2 | -12.1 |

The value for `$14` goes the right way but is too small to be sure. On the 1986 the bar hid the reference mode, so I could only compare `$05` with `$04`: -7.6 measured, -8 predicted.

- FS therefore falls 11 cycles later after HS on the 1986 than on the 1987 in the narrow modes, but only 3 cycles later in the wide ones. FS and VBORD keep the same distance on both chips and in every mode tested.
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

**To the cycle.** Last write still taken for the same frame, counted from the moment the CPU wakes from `SYNC` on FS, at 60 Hz with 225 lines:

| Register | 1986 | 1987 |
|---|---|---|
| `$FF9D` | 2960 | **452** |
| `$FF9C` | 2960 | 2961 |

The limits are sharp. A line is 114 cycles, so 2960 is just before line 26, the first active line of that mode.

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

**Short pulses (new in 1.3).** Here the other width is set for 4 cycles only, one cycle later on each turn, 32 turns per screen: 19 screens on each chip. On the 1986, each step is replayed from the address read on the photo, and doubtful rows are left out.

On the 1986, the plain adder explains the changes where **one** of the three width bits changes, including the mixed pairs (such as 160 / 128) that version 1.2 called unexplained. Where two or three bits change, it fails if they all change at the same instant. One rule, the same for every screen, repairs most of it:

- `$FF99` bit 2 takes effect just before bits 3 and 4.
- From 80 to 40 bytes, the row length passes for an instant through 16 bytes, then through no length at all. From 40 to 80 bytes it changes directly.

| Bits that change | Pairs, normal / pulse (bytes) | Bits change at once | With the rule |
|---|---|---|---|
| One | 160/80, 80/160, 160/128, 128/160, 80/64, 64/80, 40/32, 40/160 | 140 of 159 | same |
| Two | 80/40 (2 screens) | 22 of 53 | 49 of 53 |
| Two | 40/80 (3 screens) | 26 of 56 | 48 of 56 |
| Two | 160/32 (2 screens), 32/160 | 11 of 79 | 62 of 79 |
| Two | 128/80, 80/128 | 21 of 38 | 29 of 38 |
| Three | 64/40 | 2 of 27 | 19 of 27 |

The zone uses only two constants, its start and its end, the same for all 19 screens, once the position of HS in each mode is taken into account (section 3). I found the rule on these same photos. The order of the bits and the passing states are deduced from the row addresses; I haven't seen them directly. Some misses are systematic: from address 448 (modulo 1024), a 40-byte row with an 80-byte pulse steps by 544 where the rule gives 160. You can rerun this with [`rowpulse.py`](data/row-step/rowpulse.py).

**Against the gates (new in 1.4).** After version 1.3, gime-die counted the gates on these paths of the 1986. Bit 2 has the shortest path, and 80 to 40 bytes passes through 16: both as in the rule, found without my photos. The count also predicts that 40 to 80 bytes passes through 128 for an instant. My photos don't show that. I compared three versions of the rule on the five 80/40 and 40/80 screens and the 64/40 one, which goes through the same change (136 turns):

| 40 to 80 bytes | 80 to 40 bytes | Rows that match |
|---|---|---|
| Direct | Through 16, then no length (the rule) | **116** |
| Through 128 | Through 16, then no length | 67 |
| Direct | Through 16 only | 62 |

A gate count is not a measured delay. The 128 state may exist but be too short to change the address, which photos can't show.

**On the 1987, the single latch point is fixed against the picture.** Exactly four turns in a row take the pulse's step, which is the length of the pulse. The first one comes at turn 15 with 160- or 128-byte rows, 14 with 80 or 64, and 13 with 40 or 32: the same 1-cycle steps as HS. This is clear on 16 of 19 screens; the other three don't fit clearly enough to tell ([`latch_1987.txt`](data/row-step/latch_1987.txt)). The number on the last row was the predicted one on all nine screens where I checked it.

**The two chips decide at about the same moment.** Counted from the picture, the 1987's latch point and the end of the 1986's zone are within about one cycle of each other.

**Later in the line, a pulse has no lasting effect** on either chip. It only disturbs the line being drawn, and the last row of the screen still has the expected number (three screens on each). In a 256-dot mode, a pulse to a 320-dot width can also start the line early, inside the left border.

![A 4-cycle change from 160 to 80 bytes per row: 1986 on the left, 1987 on the right](photos/width_pulse_1986_1987.jpg)

The equations are gime-die's; the measurements, the zone's timing and the comparison are mine.

![1986: on the left, a 64-byte screen where pulses to 40 bytes start four lines inside the border; on the right, late pulses disturb single lines only](photos/width_pulse_visible_1986.jpg)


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

**Frame length, settled.** Version 1.0 noted that the die reading gave 262 and 313 lines where I measure 263 and 314. The [gime-die findings](https://github.com/brazilofmux/gime-die/blob/main/FINDINGS.md) have since been corrected: line 0 lasts two lines, which gives 263 and 314.

Two of my test programs, GIMETST1 and GIMETORT, were shared with a limited audience in December 2026, and I showed demos on Facebook and YouTube. Of the five behaviours in the table above, they touch only one: GIMETST1 shows the VBORD delay in 225-line mode. The other four are not in either program.

Results that came after version 1.0, on real 1986 and 1987 machines:

| Behaviour | Die | Measured, December 11 to 22 |
|---|---|---|
| 32-byte rows, screen start 24 bytes past a multiple of 32 | 1987 only: one row in 8 jumps 256 bytes too far | Same, 24 rows out of 24 (section 8) |
| `$FF9E` bits 7-6 in 32-column text | Ignored | Same, both chips (section 9) |
| Text border colour from `$FF22` | Coloured when bit 6 = 1 and bit 5 = 0 | Same, both chips (section 9) |
| Horizontal sync width | 10 counts on the 1986 (5.59 us) | 5.59 us; the 1987 gives 5.03 us, 9 counts (section 11) |
| Composite levels | Three outputs weighted 4 : 2 : 1 | 3.9 : 2.2 : 1 and 3.5 : 2.3 : 1 (section 11) |

## 7. Reading registers, speed and memory mapping

**Unused registers.** `$FF80`-`$FF8F`, `$FF90`-`$FF9F` and `$FFC0`-`$FFDF` can't be read back on either chip (`$FF92` and `$FF93` return the interrupt flags). You get what is left on the data bus, so the value depends on the instruction and on the machine. Reading `$FF80` ([data](data/memory/open_bus.txt)):

| In the cartridge slot | `PEEK(&HFF80)`, both chips | `LDA >$FF80`, 1986 | `LDA >$FF80`, 1987 |
|---|---|---|---|
| Nothing | `$7E` | `$00` | `$1B` |
| CoCoSDC in a Multi-Pak | `$7E` | `$00` | `$1B` |
| CoCoSDC straight in the slot | `$7E` | `$08` | `$1B` |

`$7E` is the opcode that follows the read in BASIC. `$1B` is the byte at `$FFFF`, which the 6809 reads just before the data. On the 1986 that byte seems to fade before the read. This is one machine of each chip, so another 1986 may give other values. The gime-die project read the data pin circuit, predicted the 126 (`$7E`) of the `PEEK`, and its notes discuss why the two reads differ.

**Correction:** versions 1.0 to 1.4 said that these addresses read `$00` on the 1986, and that this value could be relied on. It can't.

**CPU speed.** Only `$FFD8` (slow) and `$FFD9` (fast) change it. Writing `$FFD6` or `$FFD7` has no effect on speed. **Reading** `$FFD8`, `$FFD9`, `$FFDE` or `$FFDF` does nothing: only a write acts (both chips). Going from slow to fast adds no cycle. Going to slow and back costs 0 or 1 fast cycle more than the instruction times alone, depending on which half of the slow clock the write falls in. The same code placed an odd number of cycles later gives the other result. In my runs the 1986 and the 1987 were opposite: where one added a cycle, the other didn't. Two runs on each machine gave the same numbers. In other tests a 1987 powered up with its slow clock in either of two phases, so this difference may come from power-up rather than from the chip revision.

**Memory mapping.** A write to `$FFA0`-`$FFAF`, or a task change in `$FF91`, applies from the next instruction fetch, at both speeds, even when the code remaps its own page. The 1986 used here has 128K: its block numbers wrap modulo 16. The 1987 used here has 512K and shows 64 separate blocks.

## 8. Row lengths

Bytes per row for `$FF99` bits 4-2 are 16, 20, 32, 40, 64, 80, 128 and 160, with these exceptions:

- **20-byte rows** show 20 bytes, but each row starts 16 bytes after the last (both chips).
- **40-byte rows, 1986 only:** a row whose address has bits 7 to 3 equal to 11011 is followed by a step of 40 - 256 bytes.
- **32-byte rows, 1987 only:** the same address pattern is followed by a step of 32 + 256 bytes. It needs a screen that starts 24 bytes past a multiple of 32 (`$FF9E` bits 1-0 = 3), so ordinary screens never show it.
- **16 colours in 16- or 20-byte rows:** each byte fills only the left half of its space; the right half is dark (both chips).

The 40-byte and 32-byte faults are the same defect seen from both sides. gime-die found that the 1987 has one more gate to repair the 40-byte carry, and predicted that this gate would misfire in 32-byte rows. First letter of each text row in that test: 1986 `AABBBCCDDDEEFFFGGHHHIIJJ`, 1987 `AABBBCCGGHHHIIJMNNNOOPPT`.

![32-byte rows starting 24 bytes in: the 1986 is regular, the 1987 jumps at rows 8, 16 and 24](photos/row32_1986_1987.jpg)

**Lines per field "200" gives 199 lines** at 60 Hz, on both chips.

## 9. CoCo 1/2 modes

Everything in this section was the same on both chips.

**Row format follows the SAM bits, not `$FF22`.** In graphics, the three SAM V bits alone set the bytes per row (16, 32, 16, 32, 16, 32 for V = 1 to 6) and the lines per row (3, 3, 2, 2, 1, 1). `$FF22` chooses the colours. I checked this with matched pairs for V = 1 to 6, and with mismatched pairs for V = 0 (32 bytes, 3 lines) and V = 6. V = 7 gives 16 bytes per row and 1 line per row, on both chips.

**`$FF9C` changes the height of every row.** Each row starts counting at line (`$FF9C` + 1) modulo 16. BASIC sets `$0F`, so rows normally start at 0. In text, a row ends after line 11, or after line 15 if it started past 11; lines 12 to 15 are blank ([photos](photos/ff9c_text32_1986_1987.jpg)).

| `$FF9C` | Graphics, 3 lines per row | Graphics, 2 lines per row |
|---|---|---|
| 3, 7, 11, 15 | 3 | 2 |
| 0, 4, 8, 12 | 2 | 1 |
| 1, 5, 9, 13 | 1 | 2 |
| 2, 6, 10, 14 | 1 | 1 |

Rows of one line don't change. In 32-column text, `$0F`, `$0B`, `$07`, `$03` and `$00` give rows of 12, 4, 4, 8 and 11 lines.

**Semigraphics blocks lose a half (new in 1.5).** `$FF9C` also decides which half of a block each line shows. Same on both chips:

| `$FF9C` | Lines showing the upper half, then the lower half |
|---|---|
| `$0F` (BASIC) | 6, then 6 |
| `$00`, `$01`, `$03`, `$07` | none, then all (11, 10, 8 and 4 lines) |
| `$0B` | 2, then 2 |
| `$0C` | 1, then 2 |
| `$0D` | none, then 2 |
| `$0E` | 1, then none |

The photos were taken on November 16 and December 11, 2026. Those for `$0F`, `$0B`, `$07`, `$03` and `$00` have been in this repository since version 1.1, but I had not written the rule down. On December 24 gime-die read the circuit on both chips: a latch goes to "lower" at line count 5 and only count 15 sends it back. From that they predicted that values 0 to 10 show the lower half only. The four values I photographed in that range agree, and their circuit gives the right lines for all nine.

![Semigraphics blocks against FF9C, 1986 and 1987](photos/semigraphics_halves_1986_1987.jpg)

The graphics rule comes from the end-of-row logic of the 1986 die: a 3-line row ends as soon as bit 1 of its line counter is set, a 2-line row as soon as bit 0 is set. I tested all 16 values on both chips, with each row showing its own number, and read the photos line by line. They follow the rule, including where the value changes in the middle of a row ([photos](photos/ff9c_all_values_1986_1987.jpg)).

**Correction:** version 1.0 said that `$FF9C` in CoCo 1/2 graphics differs between the chips. It doesn't, as far as these photos show. With shorter rows the picture runs past the end of the page, and my first test had not filled the memory there. The part that differed was leftover memory, not the chip. A second test that fills the memory shows no difference.

![Row height against FF9C in CoCo 1/2 graphics](photos/ff9c_vdg_graphics_1986_1987.jpg)

**Colour depth depends on the SAM bits too.** GM is bits 6-4 of `$FF22`. Same on both chips ([photos](photos/sam_v_colours_1986_1987.jpg)):

| GM | SAM V = 6 | SAM V = 7 |
|---|---|---|
| 0 | 4 dots per byte, 4 colours | 4 dots per byte, 4 colours |
| 2, 4, 6 | 4 dots per byte, 4 colours | 8 dots per byte, 4 colours: colour = 2 x the next bit + this bit (for the last dot of a byte, the next bit counts as 0) |
| 1, 3, 5 | 4 dots per byte, 2 colours: only the low bit of each pair counts | 8 dots per byte, 2 colours |
| 7 | 8 dots per byte, 2 colours | 8 dots per byte, 2 colours |

I read these rules from one test pattern (`$1B`), so other bytes could still show an exception.

**`$FF99` bit 4 in CoCo 1/2 modes** ([photos](photos/ff99_bit4_1986_1987.jpg)), same on both chips:

- 32-column text shows 64 characters per row. Letters are complete, at half width. A semigraphics block shows only its left half.
- PMODE 4: each row moves on by 128 bytes, but only every second byte is shown (bytes 0, 2, 4...), as one wide dot, its bit 7. That makes 64 dots per row. R. Gault had already reported this bit 7 effect on a 1986.

**Correction (1.8):** earlier versions said that the letters lose every other dot. I read the photos again after a question from developers of a VCC fork: every dot is there.

**Corrections (1.7):** versions 1.2 to 1.6 paired the wrong neighbouring dots for a colour (GM = 2, 4, 6 with SAM V = 7), and said that PMODE 4 with bit 4 shows every byte. I found both errors by comparing with the gime-die model. Enlarged photos settle the first one. For the second I wrote a small test, [`GIMEP4`](programs/gimep4/README.md), and ran it on both chips. In its top 48 lines the bytes are `$FF` and `$00` in turn, then `$00` and `$FF`. With bit 4 set, the first band is full and the second is empty, so only the even bytes are shown:

![PMODE 4 stripes, then the same with FF99 bit 4 set: a full band that merges with the border, an empty one, then memory after the page](photos/pmode4_bit4_1986_1987.jpg)

**Other registers in 32-column text:**

- `$FF9E`: bits 7-6 are ignored. Writing 1 moves the screen by 8 bytes, 32 by 256 bytes ([photos](photos/ff9e_text32_1986_1987.jpg)).
- `$FF99` lines per field and the 50 Hz bit still act: 225 lines, and 314 lines per frame.
- `$FF9A` is ignored. The border is black, except when `$FF22` bit 6 = 1 and bit 5 = 0: then it is green, or orange with bit 3 set ([photos](photos/text_border_1986_1987.jpg)).

## 10. Keyboard interrupt (EI1)

Same on both chips:

- The flag is set by an **edge**, not a level: a key held down gives one interrupt, and after the flag is read it stays clear.
- It is **immediate**: the first read of `$FF92` after a key line goes low already shows it, at both speeds. The change can come from a finger or from selecting a different column in `$FF02` while the key is down.
- Enabling EI1 while a key is held sets the flag at once, the same rule as in section 2.
- The flag was also set on release. That may be the key bouncing, so I don't conclude.

Daniel Spears published the edge behaviour on a 1987 on December 13 ([gime-data](https://github.com/coco-workshop/gime-data)). My tests are from December 11 and also cover the 1986.

## 11. Composite video output

Measured on December 22 at the composite jack of one 1986 and one 1987 machine, with a Siglent SDS804X HD oscilloscope and nothing else connected. This is after the motherboard's video amplifier, so a difference between the machines may come from the board and not the GIME.

| | 1986 | 1987 | Die (4 : 2 : 1) |
|---|---|---|---|
| Sync below black | 339 mV | 408 mV | 2 steps |
| Colour 0 to 16 | 151 mV | 177 mV | 1 step |
| Colour 16 to 32 | 243 mV | 203 mV | 2 steps |
| Colour 32 to 48 | 326 mV | 389 mV | 2 steps |
| Weights | 3.9 : 2.2 : 1 | 3.5 : 2.3 : 1 | 4 : 2 : 1 |
| End of picture to start of sync | 6.15 us | 6.71 us | |
| Sync width | 5.59 us | 5.03 us | 5.59 us (1986) |
| End of picture to end of sync | 11.73 us | 11.74 us | |

Equal weights are excluded on both machines. The 16-to-32 step is smaller than 4 : 2 : 1 predicts, mostly on the 1987; I can't explain it yet. The sync ends at the same moment on both chips: the 1987 simply **starts it one count (0.56 us) later**. Daniel Spears had already published a width of 5.04 us on a 1987.

**Length of a white line (new in 1.7).** Measured on December 26 with the picture and the border all white:

| | 1986, composite | 1987, composite | 1987, R, G and B pins |
|---|---|---|---|
| White | 52.0 us | 52.0 us | 52.0 us |
| Blanking | 11.7 us | 11.75 us | 11.7 us |
| Start of blanking to start of sync | 1.9 us | 2.5 us | |

The error is about 0.2 us. A line is 63.695 us, so white lasts 93 CPU cycles and blanking 21. That is 372 dots of a 320-dot mode, the number gime-die reads in the gates of both chips. A CM-8 monitor shows about 356 of them: its front frame hides about 4 on the left and 12 on the right (section 15).

**`$FF98` bits 5 and 4 (new in 1.4).** Photographed on December 23 on a composite TV, the same TV for both machines. The two chips do the same:

- **Bit 5** turns every hue by half a circle: palette colours, artifact colours, and `PMODE 4` too, where blue and orange trade places. Black, greys and white don't change.
- **Bit 4** reduces the 64 colours to 4 grey levels, given by bits 5-4 of the colour. The hue no longer matters, and bit 5 has no visible effect.
- With bit 4 on, fine 640-pixel patterns still show colours on this TV, but the hues differ between the two machines and drift down the screen. That fits gime-die's reading of the gates, where bit 4 also turns off the colour burst: the TV has no colour reference left.

![Palette and 640-pixel patterns on a composite TV: normal, bit 5, bit 4](photos/composite_bits_1986_1987.jpg)

## 12. Marks left by palette accesses

Any access to a palette register while the picture is drawn leaves a small mark in the colour of that register. John Kowalski described these glitches long ago. Daniel Spears published on December 18 that the mark is the colour of the register accessed, for reads and writes, and lasts about 3/4 of a CPU cycle on a 1987 ([gime-data](https://github.com/coco-workshop/gime-data)). My 1987 agrees, and **the 1986 is different**:

| | 1986 | 1987 |
|---|---|---|
| Mark length, 0.89 MHz | **1.0 CPU cycle** | 0.7 cycle |
| Mark length, 1.79 MHz | **about 1 cycle** | 0.8 cycle |

I measured these on the photos, with an error of about 0.1 cycle. With the access moving one CPU cycle at a time, the marks of the 1986 touch each other corner to corner; those of the 1987 leave a gap. The mark was the same in the 2-colour and 16-colour modes tested, and for reads and writes. Writing the border register `$FF9A` leaves no mark.

**Why they differ.** The gime-die project read both palette selects after version 1.2 came out. On the 1986, the select looks only at the address (`$FFB0`-`$FFBF`), so it lasts the whole cycle. On the 1987 it also needs E or Q to be high, which is 3/4 of a cycle. Neither looks at R/W, which is why reads leave marks too, as Daniel Spears had seen.

**Where the extra quarter is.** When the access writes a new colour, the mark starts in the old colour and ends in the new one, as Daniel Spears described on a 1987. On both chips I find the change about 0.3 cycle after the mark starts. The extra quarter cycle of the 1986 is therefore at the **end** of the mark. This was the same in three modes (320 dots in 16 colours, 640 in 2, 256 in 16), over 36 to 48 marks per photo. My photos don't give the position against E and Q.

![Palette marks at 0.89 MHz: the 1986 marks touch, the 1987 marks leave a gap](photos/palette_marks_1986_1987.jpg)

## 13. Lines per field changed inside the frame

The GIME starts the picture when its line counter reaches the start line of the **current** setting, and ends it at the end line of the current setting. Changing `$FF99` bits 6-5 between the two therefore mixes them. The gime-die equations predicted the eight cases below, and both chips gave exactly these numbers. Lines are counted in HS pulses after FS, and the VBORD level was read on every line.

| Setting during the frame | First picture line | First border line |
|---|---|---|
| 192 lines (reference) | 43 | 235 |
| 225 lines (reference) | 26 | 251 |
| 225, then 192 from line 100 | 26 | 235 |
| 192, then 225 from line 100 | 43 | 251 |
| 192, then bits = 10 from 100, then 225 from 245 | 43 | 251 |
| 192, then bits = 10 from 100, then 192 from 245 | picture everywhere | never |
| Bits = 10, then 192 from line 120 | never | border everywhere |
| Bits = 10, then 192 with the 50 Hz bit from line 60 to 90 | 70 | 235 |

- Bits = 10 has no start and no end line. If the end line is missed, the picture never stops, and its address runs through all of memory.
- If the start line is missed, there is no picture at all.
- In the last case the 50 Hz bit is only on for 30 lines. It supplies a different start line, 70, and the frame stays at 60 Hz.

I haven't found an earlier description of these mixed cases. If you know one, please tell me.

![Picture height changed inside the frame, on both chips](photos/lines_per_field_1986_1987.jpg)

## 14. Underline row

With 8 lines per row (`$FF98` bits 2-0 = 3) the underline is on line 7 of the row. With setting 7 it is on line 9. Same on both chips. The gime-die project had read these rows from the die, and reports that Craig confirmed all eight settings on a 1986.

At gime-die's request, I ran their `LPRTEST.BAS` on a 1987 for the settings in between. All match the 1986:

| `$FF98` bits 2-0 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|
| Underline on line | 7 | 8 | 8 | 9 | 9 |

The lines below the letters are blank.

![Underline on a 1987, settings 4, 5 and 6](photos/underline_1987.jpg)

## 15. Pictures in the side borders

**The trick is John Kowalski's (Sock Master).** Long ago he found that switching the width from 320 to 256 dots and back on every line opens the picture into both side borders, but the picture came out scrambled. In December 2026 gime-die explained it from the gates. The picture ends at one exact place in the line, a different one for each width. If the width is wide at the narrow end and narrow at the wide end, both ends are missed, and the picture stays open through the border. They also worked out how to store a straight picture for a 1987, and predicted what a 1986 does. I wrote a test program, [`GIMEOVR`](programs/gimeovr/README.md), and ran it on both chips on December 26.

All of this is in 320 x 192, 16 colours, with 256-byte rows. A **position** is the CPU cycle, in the 114-cycle line, where the write to 256 dots ends. It is counted from the moment the CPU wakes from `SYNC` on FS. The write back to 320 dots comes 4 or 8 cycles later. gime-die's own count is the position + 22, modulo 114.

| | 1986 | 1987 |
|---|---|---|
| Positions that open the borders | 76 to 79 (4 cycles), 72 to 79 (8 cycles) | 80 (4 cycles) works; the limits were not measured |
| Lines per frame with N open lines | **263 + N**: 454 with 191 open lines | **263**, whatever N |
| Start of each open line | 28 bytes earlier than the line before | Same |
| Rows during open lines | Stop: the same row is read again | Go on normally |
| Picture | Too long: it rolls when all lines are open | Stable |

**On a 1987 the picture is usable.** If each row is stored turned by 28 bytes more than the row above, it comes out straight. gime-die's simulation gives 362 good dots per line. My CM-8 shows 350 of them, plus about 6 dots of garbage at the far left, and hides the rest.

The missing dots are not cut by the GIME: on its RGB pins a white line lasts 52.0 us, which is 372 dots (section 11). They are behind the front frame of the monitor (overscan). On December 27 I moved the picture to the left with the H center control: the right edge of the picture appears, and dots disappear behind the frame on the left. Another monitor may show more or less.

![The open picture on a 1987, before and after moving it left with H center](photos/overscan_1987_hcenter.jpg)

![The same test card on a 1987: normal, then with the side borders open](photos/overscan_1987.jpg)

**On a 1986 the start of the picture also counts the lines.** An open line has no start, so it isn't counted and the frame gets one line longer. gime-die had predicted 454 lines with 191 open ones, and that is what I measured. The report gives 263 + N for every N tested: 1, 2, 4, 8, 16, 32, 64, 128 and 191.

**Lines moved to the right, 1986.** The sweep also showed something I didn't expect: at position 111 the frame gets **shorter**. gime-die then found why. The narrow pulse cuts off the start of the picture, a second start comes 128 dots later in the same line, and both are counted. They predicted what the screen would show, and that one cycle earlier the first start would not happen at all, so the line would be counted only once. Photos and reports agree:

| 1986 | Position 110, 4 cycles | Position 111, 4 cycles | Position 111, 8 cycles |
|---|---|---|---|
| Lines per frame with N such lines | 263 (tested with N = 8) | 263 - N | 263 - 2N |
| Where these lines start | 128 dots late | 128 dots late | Not photographed |
| What they show | The first 192 dots of their own row | Same | |
| Height of the picture with 16 such lines | 192 | 176 | |

I measured the late start at dot 129, with an error of 1. The frame lengths at position 111 were measured up to N = 64.

So at position 110 a program can move any lines 128 dots to the right on a 1986 and keep a normal, stable picture. On a 1987 the frame stays at 263 lines at every position, but I took no photos at 110 and 111.

![On a 1986: 16 open lines; 16 lines moved at position 111, with bars and with one colour per row; 32 lines moved at position 110](photos/overscan_1986.jpg)

The reports are [`GIMEOVR_V0.2_1986.txt`](data/overscan/GIMEOVR_V0.2_1986.txt) and [`GIMEOVR_V0.1_1987.txt`](data/overscan/GIMEOVR_V0.1_1987.txt).

## What is not settled

- Row width changes on the 1986 where two or three bits change: the rule of section 5 is deduced from photos and leaves some misses.
- The position of a palette mark against E and Q.
- Side borders: the picture of a 1987 at positions 110 and 111.
- Behaviour with a 6309, and with more than 512K.

I searched public references for earlier work, but not exhaustively. If something here was published before, please tell me and I will credit it.

## Credits

- **John Kowalski (Sock Master)**, [GIME register reference](https://www.cococommunity.net/socks-gime-register-reference/): timer offsets, lines-per-field 10, palette glitches and much more. He also found how to open the side borders (section 15).
- **Tim Lindner**, [GIME timer tests](https://tlindner.macmess.org/?p=762): writing zero to the timer. He also ran [`GIMESCAN`](programs/gimescan/README.md) on his own CoCo 3 with both GIMEs.
- **Craig Allsop**: the CT3 video and sync tests, which I also ran on both revisions. They showed that writing to `$FF92` keeps flags already set.
- **Daniel Spears**, [gime-data](https://github.com/coco-workshop/gime-data): palette marks, HS position by mode, sync width and keyboard edge on the 1987.
- **The gime-die project** (Stephen Dennis): the logic of the 1986 and, more recently, of the 1987, and a simulation of both chips, which led to the corrections in versions 1.6 and 1.7. The explanation of the side borders and the predictions of section 15 are theirs. Its die images are the work of Sean Riddle, Erik Gavriluk and Roger Taylor.

## License

(C) 2026 Luc Dion. The text, data, photos, scripts and programs in this repository are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). You may share and adapt them, including commercially, if you credit **Luc Dion**, link to the license and say what you changed. Full text: [`LICENSE`](LICENSE).

The equations translated from gime-die keep their own MIT License: see [`THIRD_PARTY.md`](THIRD_PARTY.md).

Suggested credit: *Luc Dion, "Tandy GIME (TCC1014) timing, measured on working 1986 and 1987 chips", version 1.8, 2027, https://doi.org/10.5281/zenodo.25545154, CC BY 4.0.*
