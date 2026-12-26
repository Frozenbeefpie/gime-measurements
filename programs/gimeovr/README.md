# GIMEOVR V0.2 - pictures in the side borders of a CoCo 3

(C) 2026 Luc Dion - CC BY 4.0

The program switches `$FF99` from 320 to 256 dots and back on every line, so the GIME misses the end of the picture. The idea is John Kowalski's (Sock Master). The recipe for a straight picture on a 1987 comes from the gime-die project. The results are in section 15 of the [main note](../../README.md).

## Run

A CoCo 3 with 128K and a 6809, on an RGB monitor. Start it cold, with a disk that is not write-protected:

```
RUN"GO"
```

The program finds which GIME it runs on, measures the frame for about 10 seconds while the screen flickers, writes a report (`OVR61.TXT` on a 1986, `OVR71.TXT` on a 1987) and shows a menu.

| Key | Screen |
|---|---|
| 1 | Test card, normal 320 dots |
| 2 | Test card, open on all lines |
| 3 / 4 | Bars / one colour per row, with 16 open lines |
| 5 / 6 | Bars / one colour per row, open on all lines |
| 0 | Save the settings used and quit |

On a screen: left and right arrows move the writes by one CPU cycle, up and down change the first line, `W` switches between 4 and 8 cycles, space returns to the menu. `R` in the menu restores the settings.

**On a 1986, screens 2, 5 and 6 roll**, because the frame becomes much too long. Don't leave them on the monitor.

To see the moved lines on a 1986: screen 3 or 4, `W` for 4 cycles, then the right arrow to phase 110 or 111. The menu shows the phase.

## Files

- `GIMEOVR.DSK`: the disk that was run on the real 1986. The 1987 report and photos were made with V0.1, which has the same screens; V0.2 changes the measurements only.
- `gimeovr.asm`, `card.inc`, `gimeovr.bas`, `gimet.asm`: the sources (`gimet.asm` detects the GIME).
- `mkovr.py`: makes the disk again, byte for byte. `mkdsk.py` writes the disk image.
