# UART: the speed is a little off

[All samples](../README.md) ・ [日本語](README.ja.md) ・ [How a UART works](../uart-clean/#first-how-a-uart-works)

[![UART: the speed is a little off](picture.svg)](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/uart-baud/uart-baud.wireskein)

[**Open it in the browser**](https://open-embedded-probe.github.io/wireskein/?file=https://open-embedded-probe.github.io/wireskein-samples/uart-baud/uart-baud.wireskein) ・ [uart-baud.wireskein](uart-baud.wireskein) ・ [SVG](picture.svg) ・ [SVG, for print](print.svg)

The text of [the normal line](../uart-clean/), sent by a board whose clock runs 6 % slow: about 108300 baud, where both sides are set to 115200. WireSkein measures the speed from the line, so it reads the text. A receiver set to 115200 does not:

| Sent | A usual receiver at 115200 gets |
|---|---|
| `temp=25.5` | `ôåíð=25.5` |
| `humi=48.2` | `èõíé=48.2` |

The digits come through and the letters do not. **Text that is wrong only in places means a speed that is nearly right.** A speed that is far off gives nothing but rubbish. (Some of the *digits* wrong, always the same ones: [the parity](../uart-parity/).)

## What to look at

- One bit is 9.2 µs long, not 8.7 µs. You cannot see this by eye; read the speed beside the bus's name, measured from the line: `UART 108300 (115200 −6 %)`.
- A receiver starts counting anew at each start bit and looks at the middle of each bit. The error adds up along the byte: 6 % is half a bit at the ninth bit. So the last bits go wrong first: the top bit is read from the one before it. In a digit the two are 0 and 0, and nothing is noticed; in a small letter they are 1 and 0.
- The stop bit is missed too, so a receiver that counts framing errors counts one for every byte.

## Usual causes, and what to do

- The sender runs on an RC oscillator that is not trimmed, or is cold or hot. Up to about 4 % in all is fine for 8N1, both sides together; keep each under 2 %. Use a crystal, or trim the oscillator.
- The divider cannot make the speed. 16 MHz / 16 / 9 is 111111 baud, 3.5 % below 115200. Choose a speed the clock divides into (many parts can also divide by 8, or by fractions).
- The clock is not what the firmware thinks: a PLL not started, a crystal of another value on the board. Then the speed is off by a simple ratio, such as 2 or 1.5.
