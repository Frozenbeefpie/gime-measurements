# Tandy GIME (TCC1014) timing, measured on working 1986 and 1987 chips

**Luc Dion** - version 1.2, December 23, 2026 - (C) 2026 Luc Dion - DOI (all versions): [10.5281/zenodo.25545154](https://doi.org/10.5281/zenodo.25545154)

Since November 4, 2026, I have been measuring the CoCo 3's GIME from the outside: I run test programs on working machines and record what the chip does. The goal is a model of both revisions, 1986 and 1987, accurate enough for an emulator or an FPGA. This note gives the rules that are solid today. It also compares them with the logic now being read from the 1986 die by the [gime-die](https://github.com/brazilofmux/gime-die) project.

The two approaches complete each other. A die shows why a chip behaves as it does. Measurements show when things happen, and they work on both revisions.

## Main results

- **The two revisions latch the screen start address at different times.** The 1987 chip takes `$FF9D` about 4 lines after field sync. The 1986 chip waits for the first active line, up to 39 lines later at 60 Hz.
- **The timer is now described beyond the known "+2 / +1" rule:** pending reloads, write order, writing zero, and restarts close to horizontal sync.
- **The moment the CPU takes an interrupt is known to the cycle,** and is the same on both machines.
- **The 1986 chip has a row-step fault** when `$FF99` changes late in a line. The 1987 chip doesn't have it. The adder read from the die explains most of it.
- **Several readings of the 1986 die agree with measurements on real chips,** some made weeks earlier.
- **Two row-address faults, one per chip.** The 1986 loses a carry in 40-byte rows; the 1987 adds a false one in 32-byte rows. Both were predicted from the die and seen on real machines.
- Composite video levels and sync width of both chips, the cost of a CPU speed switch, the keyboard interrupt, and `$FF9C` / `$FF9E` in CoCo 1/2 modes.
- **New in 1.2: a palette mark lasts one full CPU cycle on the 1986 and about 3/4 of a cycle on the 1987** (section 12).
- **New in 1.2: the picture can start and end on lines the documented settings don't offer**, by changing the lines-per-field bits inside the frame. Both chips do the same (section 13).

The raw reports and a few photos are in this repository: see [`data/README.md`](data/README.md).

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

**Unused registers.** On the 1986, `$FF90`-`$FF9F` and `$FF80`-`$FF8F` read `$00` (`$FF92` and `$FF93` return the interrupt flags). On my 1987 machines they return what is left on the data bus, `$1B` in my test, except `$FF92` and `$FF93`. The leftover value depends on the program and the machine, so only the `$00` is worth relying on.

**CPU speed.** Only `$FFD8` (slow) and `$FFD9` (fast) change it. Writing `$FFD6` or `$FFD7` has no effect on speed. Going to slow and back costs 0 or 1 fast cycle more than the instruction times alone, depending on which half of the slow clock the write falls in. The same code placed an odd number of cycles later gives the other result. In my runs the 1986 and the 1987 were opposite: where one added a cycle, the other didn't. Two runs on each machine gave the same numbers. In other tests a 1987 powered up with its slow clock in either of two phases, so this difference may come from power-up rather than from the chip revision.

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

The graphics rule comes from the end-of-row logic of the 1986 die: a 3-line row ends as soon as bit 1 of its line counter is set, a 2-line row as soon as bit 0 is set. I tested all 16 values on both chips, with each row showing its own number, and read the photos line by line. They follow the rule, including where the value changes in the middle of a row ([photos](photos/ff9c_all_values_1986_1987.jpg)).

**Correction:** version 1.0 said that `$FF9C` in CoCo 1/2 graphics differs between the chips. It doesn't, as far as these photos show. With shorter rows the picture runs past the end of the page, and my first test had not filled the memory there. The part that differed was leftover memory, not the chip. A second test that fills the memory shows no difference.

![Row height against FF9C in CoCo 1/2 graphics](photos/ff9c_vdg_graphics_1986_1987.jpg)

**Colour depth depends on the SAM bits too.** GM is bits 6-4 of `$FF22`. Same on both chips ([photos](photos/sam_v_colours_1986_1987.jpg)):

| GM | SAM V = 6 | SAM V = 7 |
|---|---|---|
| 0 | 4 dots per byte, 4 colours | 4 dots per byte, 4 colours |
| 2, 4, 6 | 4 dots per byte, 4 colours | 8 dots per byte, 4 colours: colour = 2 x this bit + the bit before it |
| 1, 3, 5 | 4 dots per byte, 2 colours: only the low bit of each pair counts | 8 dots per byte, 2 colours |
| 7 | 8 dots per byte, 2 colours | 8 dots per byte, 2 colours |

I read these rules from one test pattern (`$1B`), so other bytes could still show an exception.

**`$FF99` bit 4 in CoCo 1/2 modes** ([photos](photos/ff99_bit4_1986_1987.jpg)), same on both chips:

- 32-column text shows 64 characters per row. Letters lose every other dot. A semigraphics block shows only its left half.
- PMODE 4 reads 128 bytes per row, and each byte shows only its bit 7. R. Gault had already reported this bit 7 effect on a 1986.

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

## 12. Marks left by palette accesses

Any access to a palette register while the picture is drawn leaves a small mark in the colour of that register. John Kowalski described these glitches long ago. Daniel Spears published on December 18 that the mark is the colour of the register accessed, for reads and writes, and lasts about 3/4 of a CPU cycle on a 1987 ([gime-data](https://github.com/coco-workshop/gime-data)). My 1987 agrees, and **the 1986 is different**:

| | 1986 | 1987 |
|---|---|---|
| Mark length, 0.89 MHz | **1.0 CPU cycle** | 0.7 cycle |
| Mark length, 1.79 MHz | **about 1 cycle** | 0.8 cycle |

I measured these on the photos, with an error of about 0.1 cycle. With the access moving one CPU cycle at a time, the marks of the 1986 touch each other corner to corner; those of the 1987 leave a gap. The mark was the same in the 2-colour and 16-colour modes tested, and for reads and writes. Writing the border register `$FF9A` leaves no mark.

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

## What is not settled

- The two unexplained row-width cases of section 5.
- Why a palette mark is shorter on the 1987, and its exact position against the CPU cycle on each chip.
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

Suggested credit: *Luc Dion, "Tandy GIME (TCC1014) timing, measured on working 1986 and 1987 chips", version 1.2, 2026, https://doi.org/10.5281/zenodo.25545154, CC BY 4.0.*
