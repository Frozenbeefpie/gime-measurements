# GIMESCAN: what is different from a real CoCo 3?

(C) 2026 Luc Dion - CC BY 4.0 - version 0.8.1

GIMESCAN is a validation program for the Tandy Color Computer 3. It runs on an emulator, an FPGA core or a real machine, compares 3328 values with a real 1986 or 1987 CoCo 3, and lists each one that differs, next to the value a real machine gives.

It covers the 6809, interrupts, memory mapping, the timer, and HBORD, VBORD and frame timing on both versions of the GIME chip (TCC1014).

## Download and run

1. Download [`GIMESCAN.DSK`](GIMESCAN.DSK) and work on a copy: the report is saved on the disk. 128K is enough.
2. Cold start the machine. Do not type `WIDTH 40` or `WIDTH 80`.
3. Type `RUN"GO"`.
4. Choose 1 (quick, about 2 minutes) or 2 (full, about 9 minutes), then R (real CoCo 3) or E (emulator or FPGA).
5. Do not touch the machine until the end. Press L to read the errors on the screen.

An error looks like this:

```
R00+8 WANT 3A GOT 3B
```

In test R00, value number 8 is `3A` on a real CoCo 3, and your machine gave `3B`.

## Files

| File | What it is |
|---|---|
| [`GIMESCAN.DSK`](GIMESCAN.DSK) | the program |
| [`README_GIMESCAN.txt`](README_GIMESCAN.txt) | complete instructions, and how to read a report |
| [`GIMESCAN_TESTS.txt`](GIMESCAN_TESTS.txt) | what each test does |
| [`GIMESCAN_REFERENCE.txt`](GIMESCAN_REFERENCE.txt) | all the values measured on the real 1986 and 1987 |

## How it was checked

Version 0.8 was run on four real CoCo 3s, two 1986 and two 1987: 3328 of 3328 in the full scan, twice on each. The values come from one machine of each year. The other two were used only to check them.

Version 0.8.1 only corrects a title on the last screen. The tests and the values are exactly those of 0.8.

Tim Lindner ran GIMESCAN V0.7 on his own CoCo 3 with a 1986 and then a 1987 GIME: every interrupt, timer, HBORD, VBORD and frame value matched. Three other values differed, the same three with both chips. His machine has a modified ROM, a CoCo SDC cartridge and a Cloud-9 Triad 2MB board.

## What it doesn't tell you

- No error means that your machine passed these tests. It doesn't prove that it is identical to a real one: most of the picture (pixels, colours, borders) is not tested.
- Correct the cause, not the value. The rules behind the numbers are in the [main note](../../README.md), and there is a model in C in [gime-twins](https://github.com/Frozenbeefpie/gime-twins).
- Versions 1.0 to 1.7 of the main note say that the 1987 sometimes gives 313 lines at 50 Hz. That was a counting error of a test program. The right value is 314, as in GIMESCAN.

If a real, unmodified CoCo 3 shows errors, please open an issue with the report, the GIME year, NTSC or PAL, the RAM size and the cartridge used.

## Thanks

- Tim Lindner, for his reports with both GIMEs.
- Daniel Spears, who tried it on CoCo 3s with 2MB boards.
- John Kowalski (Sock Master) for the width trick behind the last, information-only measurement, and the [gime-die](https://github.com/brazilofmux/gime-die) project, which explained it from the chip itself.
