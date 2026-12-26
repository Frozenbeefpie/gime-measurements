# GIMEP4 V0.1 - PMODE 4 with `$FF99` bit 4

(C) 2026 Luc Dion - CC BY 4.0

A small BASIC test: does the GIME show every byte, or one byte in two? Start with `RUN"GO"` on an RGB monitor. One key draws the picture, the next one sets bit 4 of `$FF99`. Then look at the top 48 lines:

- one full band and one empty band: one byte in two is shown;
- thin stripes in both bands: every byte is shown.

The real 1986 and 1987 both give the first answer. The full band has the colour of the border, so it seems to be missing. See section 9 of the [main note](../../README.md).

`go.bas` is the listing of the program on the disk.
