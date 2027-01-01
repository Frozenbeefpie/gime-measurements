GIMESCAN V0.8.1 - what is different from a real CoCo 3?   (C) 2026 Luc Dion

WHAT IT DOES
  GIMESCAN runs the same measurement programs as GIMESCOR (CPU, interrupts, timer, memory mapping
  and other GIME registers) and compares every value with a real 1986 or 1987 CoCo 3.
  GIMESCOR gives a score. GIMESCAN also lists each wrong value, with the one a real CoCo 3 gives.
  It is meant for people who write or repair an emulator, an FPGA core or a real machine.

NEW IN V0.8.1
  One title on the last screen was partly covered by its result. The tests and the values are exactly those of V0.8.

NEW IN V0.8
  Two groups in the full scan: more timer rules, and HBORD, frame length (60 and 50 Hz) and field sync in many modes.
  The 8 groups of V0.7 are unchanged. One more measurement is printed for information only and never counts as an error.

FILES
  GIMESCAN.DSK             the program
  GIMESCAN_REFERENCE.txt   all the values measured on the real 1986 and 1987
  GIMESCAN_TESTS.txt       what each test does

HOW TO RUN IT
  1. Use GIMESCAN.DSK with a disk drive, a CoCoSDC or an emulator. 128K is enough.
     The disk must not be write protected: the report is saved on it. Work on a copy.
  2. Cold start the machine (power off and on). Do not type WIDTH 40 or WIDTH 80.
  3. RUN"GO"
  4. Choose 1 (quick, about 2 minutes) or 2 (full, about 9 minutes), then R (real CoCo 3) or
     E (emulator or FPGA). R or E only changes the name of the report.
  5. Do not touch the machine until the end. The screen may flicker, and the progress bar
     can stay still for more than a minute. This is normal.
  If it never ends, the name on the second or third line of the screen is the group where it stopped.
  In that case the report on the disk is not usable.

THE REPORT
  S87E1.TXT = scan, GIME 1987, E(mulator), number 1. The number goes up at each run.
  The disk has room for many normal reports, but only one if nearly everything is wrong. If you get
  a DF ERROR (disk full), start again with a fresh copy of the disk.
  At the end, press L to read the errors on the screen. To print the file again from BASIC:
    10 OPEN"I",#1,"S87E1.TXT"
    20 IF EOF(1) THEN CLOSE:END
    30 LINE INPUT#1,L$:PRINT L$:GOTO 20

HOW TO READ AN ERROR
  R00+8 WANT 3A GOT 3B
      Test R00, value number 8 (the name of the test itself is number 0). A real CoCo 3 gives 3A.
  F04+2 WANT 11000001 GOT 00000011 FROM CHARACTER 43
      Long values: 8 characters are shown, starting at the first difference.
  B25+3 WANT 203+-1 GOT 230        a difference of 1 is accepted
  M08+9 WANT 06 OR 36 GOT 00       two values are possible (here: 128K or 512K)
  C05 NOT FOUND, C05 CUT SHORT     the whole test is missing, or has fewer values than expected
  H00 (T000 for the timer) is the title of a group.
  Look for the same name in GIMESCAN_REFERENCE.txt to see the complete line of the real machines,
  and in GIMESCAN_TESTS.txt to see what it measures. One cause often makes many errors: a flag one
  cycle late can change a whole group. Start with the shortest lines.

THE TWO GIMES
  The program first looks at the timer to see which GIME yours behaves like, 1986 or 1987, then
  compares with that one. 226 values of the full scan differ between the two chips (8 in the quick
  one). The last lines of the report tell how many of them came out as 1986 and as 1987: if both
  numbers are not 0, your machine is a mix of the two chips.

READ IT WITH CARE
  - Correct the cause, not the value. The program is easy to fool, and that would help nobody.
    The rules behind these numbers are explained in
    https://github.com/Frozenbeefpie/gime-measurements
    Versions 1.0 to 1.7 of that document say that the 1987 sometimes gives 313 lines at 50 Hz. That was
    a counting error of a test program: the right value is 314, as in GIMESCAN.
  - No error means that your machine passed these tests. It does not prove that it is identical
    to a real one: most of the picture (pixels, colours, borders) is not tested.
  - V0.8 was run on four real CoCo 3s, two 1986 and two 1987: 3328 of 3328 in the full scan, twice on each. The values come
    from one machine of each year; the other two were used only to check them.
  - The references come from the author's own machines. A real CoCo 3 with other ROMs or added
    hardware can show a few errors without being faulty.
  - On a 6309 the CPU tests are skipped: they describe a 6809.
  - Memory upgrades: a 2MB board makes 5 values different (blocks that repeat on 512K, and two more
    MMU bits). They are not counted, and the report says so.
    Thanks to Daniel Spears, who found this on his CoCo 3s.

  If a real, unmodified CoCo 3 shows errors, please send the report to the author, with the GIME
  year, NTSC or PAL, the RAM size and the cartridge used: that is very useful information.
